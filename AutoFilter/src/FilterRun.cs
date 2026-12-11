using System;
using System.Collections.Generic;
using UnityEngine;

namespace AutoFilterMod
{
    /// <summary>
    /// 一台机器的一次运行状态。和研磨机一样：不存档，读档后回到待机。
    ///
    /// 搬运语义（2026-12-09 玩家定）：
    /// - 从原料水箱按瓶内比例取一段，逐成分过**4 枚滤芯**（串联）；
    /// - 滤掉的那部分**消失**（照 `WaterHelper.TransferLiquid` 带滤芯时的做法），
    ///   所以 50 L 脏水不会出 50 L 干净水，差额就是被截留的污垢；
    /// - 滤芯耐久为 0 时原版 `HandleFilter` 会**放行**（水照样流过去），面板转红字说明。
    ///
    /// 速率照研磨机连续模式（K-129）：每秒搬「本次总量」的 20%，小容量保底 5 ml/s。
    /// </summary>
    internal sealed class FilterRun
    {
        private static readonly Dictionary<GameItem, FilterRun> runs = new Dictionary<GameItem, FilterRun>();

        private static readonly Color NormalColor = MachineryStyle.BODY_TEXT;
        private static readonly Color WarnColor = MachineryStyle.PROGRESS_FILL_WARNING;

        private readonly GameItem machine;
        private readonly GameSlotInventory battery;
        private readonly GameSlotInventory source;
        private readonly GameSlotInventory target;
        private readonly List<GameSlotInventory> filterSlots;
        private readonly MachineryButton runButton;
        private readonly MachineryProgressBar progress;
        private readonly MachineryText statusText;

        /// <summary>同机的自动上料实例（FilterMachine.Create 里接线）。滤水跑着时上料要让路，
        /// 上料开着时滤水启动不了——两个都在往成品罐灌液，同时跑会叠出超量（玩家 2026-12-10 实机报的）。</summary>
        internal AutoFeed Feed;

        private bool running;
        private float elapsed;
        private float nextMove;
        private float nextRefresh;
        private int planned;
        private int moved;
        private int removed;
        private float rate;

        internal FilterRun(
            GameItem machine,
            GameSlotInventory battery,
            GameSlotInventory source,
            GameSlotInventory target,
            List<GameSlotInventory> filterSlots,
            MachineryButton runButton,
            MachineryProgressBar progress,
            MachineryText statusText)
        {
            this.machine = machine;
            this.battery = battery;
            this.source = source;
            this.target = target;
            this.filterSlots = filterSlots;
            this.runButton = runButton;
            this.progress = progress;
            this.statusText = statusText;

            runs[machine] = this;
        }

        internal static FilterRun For(GameItem machine)
        {
            FilterRun run;
            return machine != null && runs.TryGetValue(machine, out run) ? run : null;
        }

        /// <summary>禁用模组 / 场景卸载时把正在跑的机器全部停掉，别让自定义 Tick 继续搬水。</summary>
        internal static void StopAll()
        {
            foreach (FilterRun run in new List<FilterRun>(runs.Values))
            {
                if (run == null)
                {
                    continue;
                }
                try
                {
                    run.Stop(Text.Get("af.status.stopped"), false);
                }
                catch (Exception e)
                {
                    AutoFilterMod.LogInfo("StopAll threw: " + e.Message);
                }
            }
            runs.Clear();
        }

        internal bool Running => running;

        // ── 按钮 ────────────────────────────────────────────────────

        internal void ToggleRun()
        {
            if (running)
            {
                Stop(Text.Get("af.status.stopped"), false);
                return;
            }
            Start();
        }

        /// <summary>运行前检查；null 表示可以启动。按钮禁用和启动前检查共用这一处。</summary>
        internal string Problem()
        {
            GameItem left = source.childItem;
            GameItem right = target.childItem;
            if (left == null || right == null)
            {
                return Text.Get("af.status.no_tanks");
            }

            int total = WaterHelper.GetCurrentCapacityUL(left);
            int room = WaterHelper.GetFreeCapacity(right);
            if (total <= 0)
            {
                return Text.Get("af.status.source_empty");
            }
            if (room <= 0)
            {
                return Text.Get("af.status.target_full");
            }

            // 不再要求必须放滤芯：没滤芯也能跑，水直接通过不过滤（照滤芯失效时的放行逻辑）。
            // 运行中 Refresh() 仍会用红字提示「滤芯已失效，水直接流过去」。

            // 互锁：上料模式开着时不能启动滤水（按钮禁用 + 悬停提示都走这里）。
            if (Feed != null && Feed.FeedOn)
            {
                return Text.Get("af.status.feed_on");
            }

            GameItem cell = battery.childItem;
            if (cell == null)
            {
                return Text.Get("af.status.no_power", Balance.PowerCost);
            }
            try
            {
                if (!PowerHelper.CanDrawPowerSource(cell, Balance.PowerCost))
                {
                    return Text.Get("af.status.no_power", Balance.PowerCost);
                }
            }
            catch (Exception e)
            {
                AutoFilterMod.LogInfo("CanDrawPowerSource threw: " + e.Message);
                return Text.Get("af.status.no_power", Balance.PowerCost);
            }
            return null;
        }

        private void Start()
        {
            string problem = Problem();
            if (problem != null)
            {
                Reject(problem);
                return;
            }

            GameItem left = source.childItem;
            GameItem right = target.childItem;
            GameItem cell = battery.childItem;
            int total = WaterHelper.GetCurrentCapacityUL(left);
            int room = WaterHelper.GetFreeCapacity(right);
            if (total <= 0 || room <= 0 || cell == null)
            {
                Reject(Problem() ?? Text.Get("af.status.no_tanks"));
                return;
            }

            bool drawn;
            try
            {
                drawn = PowerHelper.DrawPowerSource(cell, Balance.PowerCost);
            }
            catch (Exception e)
            {
                AutoFilterMod.LogInfo("DrawPowerSource threw: " + e.Message);
                drawn = false;
            }
            if (!drawn)
            {
                Reject(Text.Get("af.status.no_power", Balance.PowerCost));
                return;
            }

            planned = total < room ? total : room;
            rate = planned * Balance.MoveFraction;
            float floorRate = Balance.MoveFloorMlPerSecond * 1000f;
            if (rate < floorRate)
            {
                rate = floorRate;
            }

            running = true;
            elapsed = 0f;
            nextMove = 0f;
            nextRefresh = 0f;
            moved = 0;
            removed = 0;

            runButton.SetText(Text.Get("af.btn.stop"));
            runButton.SetDisabled(false);
            runButton.SetDescription(null);
            Tick.Add(Step);

            // 互锁：滤水跑起来后上料按钮禁用（AutoFeed 自己刷灯和提示）。
            Feed?.RefreshUi();

            statusText.SetColor(NormalColor);
            statusText.SetStatus(Text.Get("af.status.label"), Text.Get("af.status.running"));
            Refresh();
        }

        private void Stop(string message, bool warn, bool completed = false)
        {
            Tick.Remove(Step);
            running = false;
            elapsed = 0f;
            moved = 0;
            removed = 0;
            progress.SetValue(completed ? 1f : 0f);
            runButton.SetText(Text.Get("af.btn.run"));
            statusText.SetColor(warn ? WarnColor : NormalColor);
            statusText.SetStatus(Text.Get("af.status.label"), message ?? Text.Get("af.status.idle"));
            RefreshButton();
            // 互锁：滤水停了，上料按钮恢复可用。
            Feed?.RefreshUi();
        }

        /// <summary>根据当前槽位/电量更新按钮；运行中只保留“停止”。</summary>
        internal void RefreshButton()
        {
            if (runButton == null)
            {
                return;
            }
            if (running)
            {
                runButton.SetText(Text.Get("af.btn.stop"));
                runButton.SetDisabled(false);
                runButton.SetDescription(null);
                return;
            }
            string problem = Problem();
            runButton.SetText(Text.Get("af.btn.run"));
            runButton.SetDisabled(problem != null);
            runButton.SetDescription(problem);
        }

        private void Reject(string message)
        {
            statusText.SetColor(WarnColor);
            statusText.SetStatus(Text.Get("af.status.label"), message);
            RefreshButton();
        }

        // ── 循环 ────────────────────────────────────────────────────

        private void Step(float dt)
        {
            if (!running)
            {
                Tick.Remove(Step);
                return;
            }
            elapsed += dt;

            nextMove -= dt;
            if (nextMove <= 0f)
            {
                nextMove = Balance.MoveSeconds;
                Flush();
            }

            // 面板刷新比搬液便宜，0.25 s 一次（和研磨机一致）：搬运是重活，别每帧都算。
            nextRefresh -= dt;
            if (nextRefresh <= 0f)
            {
                nextRefresh = 0.25f;
                if (!running)
                {
                    return;
                }
                progress.SetValue(planned <= 0 ? 0f : Mathf.Clamp01((float)moved / planned));
                Refresh();
            }

            if (moved >= planned)
            {
                DrainResidue();
                progress.SetValue(1f);
                Stop(Text.Get("af.status.done"), false, completed: true);
            }
        }

        /// <summary>
        /// 收尾：把源桶里剩下的（拆分正确时应该已经是 0）按目标剩余容量再搬一次。
        /// 只兜底边界情况；目标一开始就是满的（room=0）时什么也不做，A 里剩水是对的。
        /// </summary>
        private void DrainResidue()
        {
            GameItem left = source.childItem;
            GameItem right = target.childItem;
            if (left == null || right == null)
            {
                return;
            }
            int total = WaterHelper.GetCurrentCapacityUL(left);
            if (total <= 0)
            {
                return;
            }
            int room = WaterHelper.GetFreeCapacity(right);
            if (room <= 0)
            {
                return;
            }
            Move(left, right, total < room ? total : room);
        }

        private void Flush()
        {
            GameItem left = source.childItem;
            GameItem right = target.childItem;
            if (left == null || right == null)
            {
                Stop(Text.Get("af.status.no_tanks"), true);
                return;
            }

            int total = WaterHelper.GetCurrentCapacityUL(left);
            if (total <= 0)
            {
                Stop(Text.Get("af.status.source_empty"), false);
                return;
            }
            if (WaterHelper.GetFreeCapacity(right) <= 0)
            {
                Stop(Text.Get("af.status.target_full"), false);
                return;
            }

            int goal = (int)(elapsed * rate);
            if (goal > planned)
            {
                goal = planned;
            }
            int want = goal - moved;
            if (want <= 0)
            {
                return;
            }
            Move(left, right, want);
        }

        /// <summary>
        /// 按瓶内比例取 <paramref name="want"/> 个内部单位，逐成分过 4 枚滤芯。
        ///
        /// 拆分用原版的 <c>WaterHelper.SplitProportionally</c>：它按最大余数把零头补齐，
        /// 各成分取走的量加起来**正好**是 <paramref name="want"/>。以前这里每个成分各自
        /// 取整，每次搬运每样都少零点几个 µL，`moved` 却按整数记，跑完就留下几 µL
        /// 水/矿物质倒不空（玩家 2026-12-10 报「A 水箱还剩 5 µL 水、1 µL 矿物质」）。
        /// </summary>
        private void Move(GameItem left, GameItem right, int want)
        {
            int total = WaterHelper.GetCurrentCapacityUL(left);
            if (total <= 0)
            {
                return;
            }
            int room = WaterHelper.GetFreeCapacity(right);
            if (room <= 0)
            {
                return;
            }
            if (want > total)
            {
                want = total;
            }
            if (want > room)
            {
                want = room;
            }
            if (want <= 0)
            {
                return;
            }

            List<GameItem> filters = ActiveFilters();
            int before = removed;
            int taken = 0;

            int[] parts = WaterHelper.GetLiquidParts(left);
            int[] shares = WaterHelper.SplitProportionally(parts, want);

            for (int i = 0; i < Liquid.Liquids.Count; i++)
            {
                Liquid liquid = Liquid.Liquids[i];
                if (liquid == null || string.IsNullOrEmpty(liquid.currentPart))
                {
                    continue;
                }
                int have = parts[i];
                int take = shares[i];
                if (have <= 0 || take <= 0)
                {
                    continue;
                }

                int remaining = take;
                for (int f = 0; f < filters.Count && remaining > 0; f++)
                {
                    remaining = WaterHelper.HandleFilter(liquid.identifier, remaining, left, filters[f]);
                }

                left.ModifyTag(liquid.currentPart, state => state.Enable().SetInt(have - take));
                if (remaining > 0)
                {
                    WaterHelper.AddLiquid(right, liquid.identifier, remaining);
                }
                removed += take - remaining;
                taken += take;
            }

            // 源瓶也要走 PourOutOf：它会更新 unitValue、水特征和贴图。
            // 只 ModifyTag 会让抽空后的瓶子继续显示/按原来的水计价。
            try
            {
                WaterFeatureHelper.OnLiquidContainerPourOutOf(left);
            }
            catch (Exception e)
            {
                AutoFilterMod.LogInfo("source container refresh threw: " + e.Message);
            }

            if (removed != before)
            {
                try
                {
                    WaterFeatureHelper.UpdateWaterFeature(right, false);
                    SpriteHelper.UpdateWaterContainerSprite(right);
                }
                catch (Exception e)
                {
                    AutoFilterMod.LogInfo("container refresh threw: " + e.Message);
                }
            }

            moved += taken;
        }

        /// <summary>四个槽里的有效滤芯，按槽位顺序（串联）。紫外线灯没有耐久，单独保留。</summary>
        private List<GameItem> ActiveFilters()
        {
            List<GameItem> list = new List<GameItem>();
            for (int i = 0; i < filterSlots.Count; i++)
            {
                GameItem filter = filterSlots[i].childItem;
                if (filter == null)
                {
                    continue;
                }
                if (filter.identifier != "uv_filter" && DurabilityHelper.GetRealDurability(filter) <= 0)
                {
                    continue;
                }
                list.Add(filter);
            }
            return list;
        }

        // ── 面板 ────────────────────────────────────────────────────

        internal void Refresh()
        {
            if (!running)
            {
                return;
            }
            if (ActiveFilters().Count == 0)
            {
                statusText.SetColor(WarnColor);
                statusText.SetStatus(Text.Get("af.status.label"), Text.Get("af.status.filters_spent"));
            }
            else
            {
                statusText.SetColor(NormalColor);
                statusText.SetStatus(Text.Get("af.status.label"), Text.Get("af.status.running"));
            }
        }

        internal void Restore()
        {
            Tick.Remove(Step);
            running = false;
            elapsed = 0f;
            moved = 0;
            removed = 0;
            progress.SetValue(0f);
            statusText.SetColor(NormalColor);
            statusText.SetStatus(Text.Get("af.status.label"), Text.Get("af.status.idle"));
            RefreshButton();
        }
    }
}

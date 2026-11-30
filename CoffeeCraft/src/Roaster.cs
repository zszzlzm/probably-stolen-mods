using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 咖啡烘焙机 `cc_roaster`（R§1–§7）。
    ///
    /// 一句话：一瓶浆进「唯一那个容器槽」，玩家挑火力、按开始，四盏灯按时间轴亮，
    /// 结束时**原地换相**——把瓶里的 <c>coffee_mush</c> 换成等体积的 <c>cc_*</c>，其余液体一个不动（R§3.3.1）。
    ///
    /// 三处容易写错的：
    /// * **槽位序号** 0 电池 / 1 模块仓 / 2 浆瓶（R§2），电池必须 0 号；
    /// * **两套边界**：真实档位 `25 / 50 / 75 %` 决定出哪一档；显示边界整体左移 `s = 0.025 × (n − 1)`，
    ///   决定灯、阶段文字、爆音、以及**自动结束点** `1 − s`（A§3.2）；
    /// * **一档的总时长在按下开始那一刻就定死**，中途拔模块不影响这一炉（R§4.3）。
    /// </summary>
    internal static class Roaster
    {
        internal const string ItemId = "cc_roaster";

        private const string SlotAtlas = "Items/water_container4";
        private const string SlotSprite = "xl";

        /// <summary>状态行的两种颜色：常规用原版正文色，卡点用原版「警告」色（不新增色值）。</summary>
        private static readonly Color NormalColor = MachineryStyle.BODY_TEXT;
        private static readonly Color WarnColor = MachineryStyle.PROGRESS_FILL_WARNING;

        /// <summary>机器实例 → 这一炉的运行状态。</summary>
        private static readonly Dictionary<GameItem, RoastRun> runs = new Dictionary<GameItem, RoastRun>();

        /// <summary>某台烘焙机的运行状态；不是我们造的机器返回 null。</summary>
        internal static RoastRun RunFor(GameItem machine)
        {
            if (machine == null)
            {
                return null;
            }
            RoastRun run;
            return runs.TryGetValue(machine, out run) ? run : null;
        }

        /// <summary>物品工厂。每次取物品都会造一件全新的。</summary>
        internal static GameItem Create()
        {
            GameSlotInventory battery = new GameSlotInventory();
            GameSlotInventory bottle = new GameSlotInventory();
            GameGridInventory bay = Modules.CreateBay();

            SetupPulpSlot(bottle);

            // ── 控件（顺序就是 R§7 那张表的顺序）───────────────────────
            // 一律关掉 uppercase：原版控件默认把文字转大写，读数会变成「40.0 S」，单位就错了。
            MachineryText modulesText = Lower(new MachineryText());
            MachineryText heatCapText = Lower(new MachineryText());
            MachinerySlider heatSlider = new MachinerySlider(1f);
            MachineryText heatValueText = Lower(new MachineryText());
            IndicatorElement lampGreen = new IndicatorElement().SetColor(IndicatorElement.IndicatorColor.Green);
            IndicatorElement lampYellow = new IndicatorElement().SetColor(IndicatorElement.IndicatorColor.Yellow);
            IndicatorElement lampOrange = new IndicatorElement().SetColor(IndicatorElement.IndicatorColor.Orange);
            IndicatorElement lampRed = new IndicatorElement().SetColor(IndicatorElement.IndicatorColor.Red);
            // 阶段 / 状态共用这一行：烘焙中是阶段名（脱水 / 一爆 …），其余时候是结果或卡点。
            MachineryText phaseText = Lower(new MachineryText());
            MachineryText remainText = Lower(MachineryText.Status(
                Text.Get("cc.panel.roaster.remain"), "0.00 s"));
            MachineryText progressCaption = Lower(new MachineryText(Text.Get("cc.panel.roaster.progress")));
            MachineryProgressBar progress = new MachineryProgressBar(0f);
            MachineryButton start = new MachineryButton(Text.Get("cc.panel.roaster.start"));
            MachineryButton stop = new MachineryButton(Text.Get("cc.panel.roaster.stop"));

            MachineryStack lamps = MachineryStack.Horizontal(lampGreen, lampYellow, lampOrange, lampRed);
            lamps.gap = 3;
            lamps.Validate();

            MachineryStack control = MachineryStack.Vertical(
                modulesText, heatCapText, heatSlider, heatValueText,
                lamps, phaseText, remainText, progressCaption, progress, start, stop);
            control.gap = 6;
            control.Validate();

            PixelWindow window = MachineHelper.CreateMachineryWindow(
                true,
                MachineHelper.PowerPanel(battery),
                MachineHelper.Panel(Text.Get("cc.panel.module"), bay, "module"),
                // 容器槽也带标题（原版蒸发器就是「容器 / 馏出液」，E§8.1）。
                MachineHelper.Panel(Text.Get("cc.panel.roaster.bottle"), bottle, "container"),
                MachineHelper.Panel(null, control, "control"));

            GameItem machine = ItemDirectory.CreateEmptyItem(ItemId)
                .SetContentWindow(window)
                .SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, "cc_roaster");

            machine.name = Text.Get("cc.machine.cc_roaster.name");
            machine.shortDescription = Text.Get("cc.machine.cc_roaster.short");
            machine.flavorText = Text.Get("cc.machine.cc_roaster.flavor");
            machine.unitValue = 0L;
            machine.SetGameItemType("MACHINE");
            machine.EnableTag("CONTAINER_TAG");
            // 不参与「模块仓扩建」：写 2 让它判定为不可升级（A§2.2）。
            machine.ModifyTag(MachineHelper.MODULE_UPGRADE_STAGE_INT, state =>
                state.Enable().SetInt(Balance.ModuleUpgradeStageLocked));
            MachineHelper.SetupBatterySlot(battery, machine);
            AudioHelper.InitSmallMachine(machine);

            RoastRun run = new RoastRun(machine, bay, bottle, battery,
                modulesText, heatCapText, heatSlider, heatValueText,
                new[] { lampGreen, lampYellow, lampOrange, lampRed },
                phaseText, remainText, progress, start, stop);
            runs[machine] = run;

            Modules.Setup(bay, machine, run.OnModulesChanged);
            bottle.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            bottle.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            battery.onSlotAddItemEndFunc += (item, inventory, slot) => run.RefreshStatic();
            battery.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.RefreshStatic();

            heatSlider.onChanged = value => run.OnHeatChanged(value);
            start.SetCallback(run.Start);
            stop.SetCallback(run.Stop);

            // 读档：计时与槽锁不会被存下来；档位在机器标签上，跟着机器走。
            machine.onLoaded += loaded =>
            {
                run.Reset();
                run.RefreshStatic();
            };

            machine.contentWindow.Validate();
            machine.Validate();
            run.RefreshStatic();
            return machine;
        }

        /// <summary>
        /// 关掉原版控件的自动大写。**必须**：默认会转大写，我们的读数「40.0 s」会渲染成
        /// 「40.0 S」、「ml」变「ML」，和附录 C 写的单位对不上。
        /// </summary>
        private static MachineryText Lower(MachineryText text)
        {
            return text.SetUppercase(false);
        }

        /// <summary>浆瓶槽：只收「带浆的液体容器」（R§2：含 `coffee_mush` 或 `cc_*`）。</summary>
        private static void SetupPulpSlot(GameSlotInventory slot)
        {
            slot.mayInventoryAddItemFunc = (item, inventory) =>
                item != null
                && GeneralHelper.IsItemOwned(item)
                && item.IsTag("LIQUID_CONTAINER_TAG")
                && Liquids.PulpAmount(item) > 0;
            slot.SetBackgroundFadeSprite(SlotAtlas, SlotSprite);
        }

        /// <summary>某档的总时长（秒）：`RoastSeconds / HeatHalving^(n−1)`（A§7.1）。</summary>
        internal static float TotalFor(int heat)
        {
            int level = heat < 1 ? 1 : heat;
            return Balance.RoastSeconds / Mathf.Pow(Balance.HeatHalving, level - 1);
        }

        /// <summary>这个模块数能到几档（A§2.3）：`2 + 2 × n`，封顶 `HeatLevels`。</summary>
        internal static int HeatCap(int modules)
        {
            int cap = Balance.HeatLevelsBase + Balance.HeatLevelsPerModule * modules;
            return cap > Balance.HeatLevels ? Balance.HeatLevels : cap;
        }

        /// <summary>显示边界整体左移量 `s`（A§3.2）。</summary>
        internal static float Lead(int heat)
        {
            return Balance.DisplayLeadPerLevel * (heat < 1 ? 0 : heat - 1);
        }

        /// <summary>两档以下用 2 位小数（「12.34 s」）；读数抖得快的档位也一样。</summary>
        internal static string Seconds(float seconds)
        {
            return Text.Decimal2(seconds) + " s";
        }

        /// <summary>档位读数用 1 位小数就够（「40.0 s」）。</summary>
        internal static string SecondsShort(float seconds)
        {
            return Text.Decimal1(seconds) + " s";
        }

        // ── 一台机器的一炉 ─────────────────────────────────────────────

        /// <summary>
        /// **每个机器实例一份**：两台并排放着各烘各的。没在烘焙时它也活着（面板要跟着槽位变），
        /// 只是不注册到 <see cref="Tick"/>。
        /// </summary>
        internal sealed class RoastRun
        {
            private enum Phase
            {
                Idle,
                Dehydrate,
                Crack1,
                Crack1Late,
                Crack2
            }

            private readonly GameItem machine;
            private readonly GameGridInventory bay;
            private readonly GameSlotInventory bottle;
            private readonly GameSlotInventory battery;
            private readonly MachineryText modulesText;
            private readonly MachineryText heatCapText;
            private readonly MachinerySlider heatSlider;
            private readonly MachineryText heatValueText;
            private readonly IndicatorElement[] lamps;
            private readonly MachineryText phaseText;
            private readonly MachineryText remainText;
            private readonly MachineryProgressBar progress;
            private readonly MachineryButton start;
            private readonly MachineryButton stop;

            private int heat = 1;
            private bool running;

            /// <summary>这一炉的总时长，按下开始时定死（R§4.3）。</summary>
            private float total;
            private float elapsed;
            private float nextCrackAt;
            private Phase phase = Phase.Idle;

            /// <summary>上一次动作的结果（「完成：浅烘咖啡浆」）；不随槽位事件消失。</summary>
            private string message;

            /// <summary>这条 message 是不是「卡点」（决定状态行的颜色）。</summary>
            private bool messageWarn;

            // 每帧刷新的文字：内容没变就不重排
            private string lastRemain;
            private string lastLine;
            private bool lastLineWarn;

            internal bool IsRunning => running;

            /// <summary>当前进度 `t / 总时长`（0–1）。自检用它决定什么时候按「结束」。</summary>
            internal float Progress => total <= 0f ? 0f : elapsed / total;

            internal RoastRun(GameItem machine, GameGridInventory bay, GameSlotInventory bottle,
                GameSlotInventory battery, MachineryText modulesText, MachineryText heatCapText,
                MachinerySlider heatSlider, MachineryText heatValueText, IndicatorElement[] lamps,
                MachineryText phaseText, MachineryText remainText, MachineryProgressBar progress,
                MachineryButton start, MachineryButton stop)
            {
                this.machine = machine;
                this.bay = bay;
                this.bottle = bottle;
                this.battery = battery;
                this.modulesText = modulesText;
                this.heatCapText = heatCapText;
                this.heatSlider = heatSlider;
                this.heatValueText = heatValueText;
                this.lamps = lamps;
                this.phaseText = phaseText;
                this.remainText = remainText;
                this.progress = progress;
                this.start = start;
                this.stop = stop;

                heat = Tags.GetInt(machine, Tags.HeatSetting);
                if (heat < 1)
                {
                    heat = 1;
                }
            }

            // ── 状态切换 ───────────────────────────────────────────────

            /// <summary>读档 / 重建 → 本次作废，浆原样留着，不留状态（R§3.4）。</summary>
            internal void Reset()
            {
                Tick.Remove(Step);
                RoastAudio.ReleaseLoop(this);
                running = false;
                elapsed = 0f;
                total = 0f;
                phase = Phase.Idle;
                message = null;
                progress.SetValue(0f);
                bottle.UnlockInv();
                battery.UnlockInv();
                SetLamps(false, false, false, false);
                SetLine("");
                SetRemain(0f);
            }

            internal void OnSlotChanged()
            {
                message = null;
                RefreshStatic();
            }

            internal void OnModulesChanged()
            {
                RefreshStatic();
            }

            internal void OnHeatChanged(float value)
            {
                if (running)
                {
                    return;
                }
                int next = Mathf.RoundToInt(value);
                int cap = Roaster.HeatCap(Modules.CountIn(bay));
                if (next < 1)
                {
                    next = 1;
                }
                if (next > cap)
                {
                    next = cap;
                }
                heat = next;
                Tags.SetInt(machine, Tags.HeatSetting, heat);
                RefreshStatic();
            }

            // ── 面板 ───────────────────────────────────────────────────

            /// <summary>
            /// 重算**不随时间变**的东西：模块数、上限、档位、按钮。
            /// 模块进出、换瓶、改档、开始、结束都会调它。
            /// </summary>
            internal void RefreshStatic()
            {
                int modules = Modules.CountIn(bay);
                int cap = Roaster.HeatCap(modules);
                if (heat > cap)
                {
                    // 模块少了 → 就地降档并写回，不报错（R§4.3）。
                    heat = cap;
                    Tags.SetInt(machine, Tags.HeatSetting, heat);
                }

                modulesText.SetText(Text.Get("cc.panel.modules", modules, Balance.ModuleSlots));
                heatCapText.SetText(Text.Get("cc.panel.roaster.heat_cap", cap));
                heatSlider.SetRange(1f, cap, 1f);
                heatSlider.SetInt(heat);
                heatSlider.SetDisabled(running);
                heatValueText.SetText(Text.Get("cc.panel.roaster.heat_value",
                    heat, Roaster.SecondsShort(Roaster.TotalFor(heat))));

                if (running)
                {
                    start.SetDisabled(true);
                    start.SetDescription(null);
                    stop.SetDisabled(false);
                    stop.SetDescription(null);
                    return;
                }

                stop.SetDisabled(true);
                stop.SetDescription(null);
                string problem = Problem();
                start.SetDisabled(problem != null);
                start.SetDescription(problem);
                // 空着、没电两种卡点在面板上直接说清（K-73）；焦浆不拦，只先提一句。
                string hint = Hint();
                if (message != null)
                {
                    SetLine(message, messageWarn);
                }
                else if (problem != null)
                {
                    SetLine(problem, true);
                }
                else
                {
                    SetLine(hint, hint.Length > 0);
                }
            }

            /// <summary>现在按「开始」会卡在哪；null = 可以开始（R§3.1）。</summary>
            internal string Problem()
            {
                GameItem pulp = bottle.childItem;
                if (pulp == null || Liquids.PulpAmount(pulp) <= 0)
                {
                    return Text.Get("cc.tooltip.roaster.no_pulp");
                }
                GameItem cell = battery.childItem;
                if (cell == null)
                {
                    return Text.Get("cc.tooltip.roaster.no_power", Balance.PowerRoast);
                }
                bool enough;
                try
                {
                    enough = PowerHelper.CanDrawPowerSource(cell, Balance.PowerRoast);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("CanDrawPowerSource threw: " + e.Message);
                    enough = false;
                }
                return enough ? null : Text.Get("cc.tooltip.roaster.no_power", Balance.PowerRoast);
            }

            // ── 开始 / 结束 ────────────────────────────────────────────

            internal void Start()
            {
                if (running)
                {
                    return;
                }
                string problem = Problem();
                if (problem != null)
                {
                    message = problem;
                    messageWarn = true;
                    RefreshStatic();
                    CoffeeCraftMod.Log.Log("roaster refused: " + problem);
                    return;
                }

                GameItem cell = battery.childItem;
                bool drawn;
                try
                {
                    drawn = PowerHelper.DrawPowerSource(cell, Balance.PowerRoast);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Error("DrawPowerSource threw: " + e.GetType().Name + ": " + e.Message);
                    drawn = false;
                }
                if (!drawn)
                {
                    message = Text.Get("cc.tooltip.roaster.no_power", Balance.PowerRoast);
                    messageWarn = true;
                    RefreshStatic();
                    return;
                }

                message = null;
                messageWarn = false;
                running = true;
                elapsed = 0f;
                total = Roaster.TotalFor(heat);
                nextCrackAt = 0f;
                phase = Phase.Dehydrate;
                progress.SetValue(0f);
                bottle.LockInv();
                battery.LockInv();
                SetLamps(true, false, false, false);
                ApplyPhaseLine();
                SetRemain(total);
                RefreshStatic();
                Tick.Add(Step);
                // 底噪全局只有一条，跟着最近开始的那台（R§6.3）。
                RoastAudio.AcquireLoop(this);

                CoffeeCraftMod.Log.Log("roast start: heat=" + heat + " total=" + Roaster.SecondsShort(total)
                    + " modules=" + Modules.CountIn(bay) + " pulp=" + Liquids.PulpAmount(bottle.childItem));
            }

            /// <summary>「结束」= 立刻按当前进度判定，不是作废也不是暂停（R§3.2）。</summary>
            internal void Stop()
            {
                if (running)
                {
                    Finish(false);
                }
            }

            private void Step(float dt)
            {
                if (!running)
                {
                    Tick.Remove(Step);
                    return;
                }

                elapsed += dt;
                float p = total <= 0f ? 1f : elapsed / total;
                if (p >= 1f - Roaster.Lead(heat))
                {
                    // 面板一提示烘焦，机器立刻停并出焦豆（A§3.2）。
                    Finish(true);
                    return;
                }

                Phase now = PhaseAt(p);
                if (now != phase)
                {
                    phase = now;
                    SetLampsForPhase();
                    ApplyPhaseLine();
                    nextCrackAt = elapsed; // 新阶段第一声马上响
                }
                CrackTick(p);

                progress.SetValue(p);
                SetRemain(total - elapsed);
            }

            /// <summary>阶段按**显示边界**走：`s` 只会让黄灯更早亮（A§3.2）。</summary>
            private Phase PhaseAt(float p)
            {
                float s = Roaster.Lead(heat);
                if (p < Balance.FirstCrackStart - s)
                {
                    return Phase.Dehydrate;
                }
                if (p < 0.5f - s)
                {
                    return Phase.Crack1;
                }
                if (p < 0.75f - s)
                {
                    return Phase.Crack1Late;
                }
                return Phase.Crack2;
            }

            /// <summary>爆音调度（A§3.1 / D§6.5）：间隔随阶段线性收紧或放松，再叠 ±20 % 抖动。</summary>
            private void CrackTick(float p)
            {
                if (phase != Phase.Crack1 && phase != Phase.Crack1Late && phase != Phase.Crack2)
                {
                    return;
                }
                if (elapsed < nextCrackAt)
                {
                    return;
                }

                float ratio = total / Balance.RoastSeconds; // 其它档等比缩（A§3.3）
                float s = Roaster.Lead(heat);
                float interval;
                if (phase == Phase.Crack1)
                {
                    float u = PhaseProgress(p, Balance.FirstCrackStart - s, 0.5f - s);
                    interval = Mathf.Lerp(Balance.Crack1SparseSeconds, Balance.Crack1DenseSeconds, u);
                    RoastAudio.PlayCrack1();
                }
                else if (phase == Phase.Crack1Late)
                {
                    float u = PhaseProgress(p, 0.5f - s, 0.75f - s);
                    interval = Mathf.Lerp(Balance.Crack1DenseSeconds, Balance.Crack1SparseSeconds, u);
                    RoastAudio.PlayCrack1();
                }
                else
                {
                    float u = PhaseProgress(p, 0.75f - s, 1f - s);
                    interval = Mathf.Lerp(Balance.Crack2SparseSeconds, Balance.Crack2DenseSeconds, u);
                    RoastAudio.PlayCrack2();
                }

                interval *= ratio;
                interval *= RoastAudio.Jitter();
                if (interval < 0.005f)
                {
                    interval = 0.005f;
                }
                nextCrackAt = elapsed + interval;
            }

            private static float PhaseProgress(float p, float from, float to)
            {
                float span = to - from;
                if (span <= 0f)
                {
                    return 1f;
                }
                float u = (p - from) / span;
                return u < 0f ? 0f : (u > 1f ? 1f : u);
            }

            private void Finish(bool burnt)
            {
                Tick.Remove(Step);
                RoastAudio.ReleaseLoop(this);
                running = false;

                float p = total <= 0f ? 1f : elapsed / total;
                int level = LevelByTime(burnt, p);
                GameItem pulp = bottle.childItem;
                int volume = pulp == null ? 0 : Liquids.PulpAmount(pulp);

                // 回炉只能往上走：瓶里已经有熟浆时，时间给的档位不许比它浅（K-75）。
                // 生浆的地板是 −1，所以这条对生浆不生效。
                int floor = Liquids.RoastLevelMax(pulp);
                if (level < floor)
                {
                    level = floor;
                }

                string outcome;
                messageWarn = false;
                if (level >= 0 && volume > 0)
                {
                    string target = Liquids.RoastIds[level];
                    // 已经整瓶都是这一档 → 不必再写一遍标签，只是「没有变化」。
                    bool pure = Liquids.AmountOf(pulp, target) == volume;
                    if (!pure)
                    {
                        SwapPulp(pulp, target);
                    }
                    message = Text.Get(
                        pure ? "cc.status.roaster.done_same" : "cc.status.roaster.done",
                        PulpName(target));
                    outcome = pure ? target + " (unchanged)" : target;
                }
                else
                {
                    // 不足 10 s 就结束：什么都不换，浆原样退回（R§3.3）。
                    message = Text.Get("cc.status.roaster.done_same", PulpName(Liquids.VanillaPulp));
                    outcome = "unchanged";
                }

                bottle.UnlockInv();
                battery.UnlockInv();
                progress.SetValue(0f);
                SetLamps(false, false, false, false);
                phase = Phase.Idle;
                SetRemain(0f);

                RoastAudio.PlayDone(burnt);

                CoffeeCraftMod.Log.Log("roast done: heat=" + heat + " t=" + Roaster.SecondsShort(elapsed)
                    + " p=" + Text.Decimal2(p) + " floor=" + floor + " -> " + outcome
                    + " volume=" + volume + " burnt=" + burnt);

                RefreshStatic();
            }

            /// <summary>取档位：先按「烘焦自动结束」，再按真实边界 25 / 50 / 75 %（A§3.1）。</summary>
            private static int LevelByTime(bool burnt, float p)
            {
                if (burnt)
                {
                    return 3;
                }
                if (p < 0.25f)
                {
                    return -1;
                }
                if (p < 0.5f)
                {
                    return 0;
                }
                if (p < 0.75f)
                {
                    return 1;
                }
                return 2;
            }

            /// <summary>
            /// 换相：`V = coffee_mush + 所有 cc_*`，把这几个相归零，再写入等体积的目标相（R§3.3.1）。
            /// **体积守恒**，所以同一个瓶子一定装得下。
            /// </summary>
            private static void SwapPulp(GameItem container, string targetId)
            {
                int volume = Liquids.PulpAmount(container);
                if (volume <= 0)
                {
                    return;
                }
                for (int i = 0; i < Liquids.PulpIds.Length; i++)
                {
                    string id = Liquids.PulpIds[i];
                    if (Liquids.AmountOf(container, id) <= 0)
                    {
                        continue;
                    }
                    string part = Liquid.GetCurrentPartFromId(id);
                    if (part != null)
                    {
                        container.ModifyTag(part, state => state.SetInt(0));
                    }
                }
                WaterHelper.AddLiquid(container, targetId, volume);
                for (int i = 0; i < Liquids.RoastIds.Length; i++)
                {
                    if (Liquids.RoastIds[i] == targetId)
                    {
                        Tags.SetInt(container, Tags.Roast, i);
                    }
                }
                try
                {
                    SpriteHelper.UpdateWaterContainerSprite(container);
                    WaterHelper.UpdateContainerGoodType(container);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("container refresh after roast threw: " + e.Message);
                }
            }

            /// <summary>
            /// 不拦但该说一句：瓶里最高档已经是焦，再烘也不会变（K-75）。
            /// 只提示，**不**禁用按钮——玩家想白烧一炉也随他。
            /// </summary>
            private string Hint()
            {
                GameItem pulp = bottle.childItem;
                if (pulp == null || Liquids.PulpAmount(pulp) <= 0)
                {
                    return "";
                }
                return Liquids.RoastLevelMax(pulp) >= Liquids.RoastIds.Length - 1
                    ? Text.Get("cc.status.roaster.already_burnt")
                    : "";
            }

            // ── 面板小工具 ─────────────────────────────────────────────

            private void SetRemain(float seconds)
            {
                string value = Roaster.Seconds(seconds < 0f ? 0f : seconds);
                if (value == lastRemain)
                {
                    return;
                }
                lastRemain = value;
                remainText.SetStatus(Text.Get("cc.panel.roaster.remain"), value);
            }

            /// <summary>中间那一行：烘焙中是阶段名，其余时候是结果 / 卡点 / 空。</summary>
            /// <param name="warn">卡点用警示色（`MachineryText.SetColor`，A 项）；结果与阶段用常规色。</param>
            private void SetLine(string value, bool warn = false)
            {
                if (value == lastLine && warn == lastLineWarn)
                {
                    return;
                }
                lastLine = value;
                lastLineWarn = warn;
                phaseText.SetText(value);
                phaseText.SetColor(warn ? WarnColor : NormalColor);
            }

            private void ApplyPhaseLine()
            {
                switch (phase)
                {
                    case Phase.Dehydrate:
                        SetLine(Text.Get("cc.panel.roaster.phase_dehydrate"));
                        break;
                    case Phase.Crack1:
                        SetLine(Text.Get("cc.panel.roaster.phase_crack1"));
                        break;
                    case Phase.Crack1Late:
                        SetLine(Text.Get("cc.panel.roaster.phase_crack1_late"));
                        break;
                    case Phase.Crack2:
                        SetLine(Text.Get("cc.panel.roaster.phase_crack2"));
                        break;
                    default:
                        SetLine("");
                        break;
                }
            }

            private void SetLampsForPhase()
            {
                switch (phase)
                {
                    case Phase.Dehydrate:
                        SetLamps(true, false, false, false);
                        break;
                    case Phase.Crack1:
                        SetLamps(false, true, false, false);
                        break;
                    case Phase.Crack1Late:
                        SetLamps(false, false, true, false);
                        break;
                    case Phase.Crack2:
                        SetLamps(false, false, false, true);
                        break;
                    default:
                        SetLamps(false, false, false, false);
                        break;
                }
            }

            private void SetLamps(bool green, bool yellow, bool orange, bool red)
            {
                if (lamps == null || lamps.Length < 4)
                {
                    return;
                }
                SetLamp(lamps[0], green);
                SetLamp(lamps[1], yellow);
                SetLamp(lamps[2], orange);
                SetLamp(lamps[3], red);
            }

            private static void SetLamp(IndicatorElement lamp, bool on)
            {
                if (lamp == null)
                {
                    return;
                }
                if (on)
                {
                    lamp.Light();
                }
                else
                {
                    lamp.Dark();
                }
            }

            /// <summary>液体在玩家语言里的名字（`coffee_mush` 也有原版译名）。</summary>
            private static string PulpName(string id)
            {
                Liquid liquid = Liquid.GetLiquidFromId(id);
                if (liquid == null || string.IsNullOrEmpty(liquid.displayName))
                {
                    return id;
                }
                return liquid.displayName;
            }
        }
    }
}

using System;

namespace AutoFilterMod
{
    /// <summary>
    /// 自动上料升级。拖拽装够 6 个电子元件后（拖拽闸门见 <see cref="AutoFeedPatches"/>），
    /// 每秒检查一次成品罐：原料糊总量低于一瓶（250 ml）时，从原料罐倒一整瓶过去。
    ///
    /// 搬法是磨豆机同款（Grinder.MoveTo）：读原料罐此刻的全部组分，按各自占比等比提取 250 ml。
    /// 不挑组分——只挑糊等于免费提纯前体，超模（2026-12-10 用户拍板）。
    ///
    /// 检查时钟复用游戏的全局每秒循环（EmporiumEntry.Update → onOneSecondItemFunc）：
    /// 所有已加载机器都被覆盖，卸载后自然停摆，不用自建计时器，也不占 FilterRun 的每帧 Tick。
    /// 上料与滤水、电量无关——反应发生在成品罐里，倒水本身不耗电。
    ///
    /// 升级计数存在机器 tag（<see cref="Balance.FeedTag"/>）里，随存档保存，
    /// 照冰箱 FRIDGE_POWER_UPGRADE_COUNT_TAG 的存法。
    ///
    /// 面板上有一行「上料模式」按钮 + 指示灯（照咖啡研磨机的连续研磨键，K-121）：
    /// 没装齐 6 个元件前整行藏掉；装齐后出现，默认开（灯绿），玩家可按纽关/开，
    /// 开关状态存在 <see cref="Balance.FeedOffTag"/> 里随存档保存。上料独立于滤水开关和电量。
    /// </summary>
    internal sealed class AutoFeed
    {
        /// <summary>一瓶的量换算成内部单位（µL）：WaterHelper 的 capacityInParts = capacityInMl * 1000。</summary>
        private const int BottleParts = Balance.FeedBottleMl * 1000;

        private static bool warned;

        private readonly GameItem machine;
        private readonly GameSlotInventory source;
        private readonly GameSlotInventory target;
        private readonly MachineryButton feedButton;
        private readonly IndicatorElement feedLamp;
        private readonly MachineryStack feedRow;

        /// <summary>同机的滤水实例（FilterMachine.Create 里接线）。
        /// 互锁：滤水跑着时上料不灌液、按钮禁用；上料开着时滤水启动不了。</summary>
        internal FilterRun Run;

        /// <summary>上料模式当前状态。装齐即默认开；只有玩家按纽关掉才变 false。</summary>
        private bool feedOn;

        /// <summary>滤水启动检查（FilterRun.Problem）读这个：上料开着时不让启动。</summary>
        internal bool FeedOn => feedOn;

        internal AutoFeed(GameItem machine, GameSlotInventory source, GameSlotInventory target,
            MachineryButton feedButton, IndicatorElement feedLamp, MachineryStack feedRow)
        {
            this.machine = machine;
            this.source = source;
            this.target = target;
            this.feedButton = feedButton;
            this.feedLamp = feedLamp;
            this.feedRow = feedRow;

            // 拖拽电子元件到机器上时触发（GameItem.Target 对双方都会 Invoke）。
            machine.onItemTargetItemFunc += OnPartTargeted;
            // 游戏全局每秒循环对每个已加载物品调用一次；lambda 参数类型由委托推断。
            machine.onOneSecondItemFunc += (self, inventory, slot) => StepGuarded();
        }

        /// <summary>已安装的电子元件数（0–6）。tag 不存在或读取失败按 0 算。</summary>
        internal static int PartsInstalled(GameItem machine)
        {
            if (machine == null)
            {
                return 0;
            }
            try
            {
                return Math.Max(0, machine.GetTagReadonly(Balance.FeedTag).GetInt());
            }
            catch (Exception e)
            {
                WarnOnce("PartsInstalled threw: " + e.Message);
                return 0;
            }
        }

        /// <summary>
        /// 这台机器还能不能再接收一个电子元件。拖拽闸门（AutoFeedPatches）和安装处理共用：
        /// 装够 6 个之后继续拒绝，免得玩家白扔元件。
        /// </summary>
        internal static bool CanAcceptPart(GameItem machine)
        {
            return machine != null
                && machine.identifier == FilterMachine.ItemId
                && GeneralHelper.IsItemOwned(machine)
                && PartsInstalled(machine) < Balance.FeedPartsNeeded;
        }

        // ── 拖拽安装（照 MachineFridge.UpgradePowerEfficiency 的模式） ─────────────────

        private void OnPartTargeted(GameItem part, GameItem targetItem)
        {
            try
            {
                if (part == null || targetItem != machine)
                {
                    return;
                }
                if (part.identifier != Balance.FeedPartId || !CanAcceptPart(machine))
                {
                    return;
                }

                int count = PartsInstalled(machine);
                machine.ModifyTag(Balance.FeedTag, state => state.Enable().SetInt(count + 1));
                machine.unitValue += part.unitValue;
                StartingPerkContent.ConsumeUpgradeMaterial(part);
                EmporiumAudioPlayer.Instance.ratchet.Play();
                AutoFilterMod.LogInfo("auto-feed part " + (count + 1) + "/" + Balance.FeedPartsNeeded + " installed");
                // 装上一个就重算面板：第 6 个落位时「上料模式」行出现、灯亮（默认开）。
                Restore();
            }
            catch (Exception e)
            {
                WarnOnce("install handler threw: " + e.Message);
            }
        }

        // ── 每秒上料检查 ────────────────────────────────────────────

        private void StepGuarded()
        {
            try
            {
                StepCore();
            }
            catch (Exception e)
            {
                // 这个回调跑在游戏的全局每秒循环里：抛出去会连累其他物品的每秒逻辑，
                // 所以在这里兜住，只报一次日志。
                WarnOnce("feed step threw: " + e.Message);
            }
        }

        private void StepCore()
        {
            if (PartsInstalled(machine) < Balance.FeedPartsNeeded || !feedOn)
            {
                return;
            }
            // 互锁：滤水跑着时不灌液（按钮已禁用，这里是双保险）。
            if (Run != null && Run.Running)
            {
                return;
            }
            GameItem left = source.childItem;   // 原料罐
            GameItem right = target.childItem;  // 成品罐
            if (left == null || right == null)
            {
                return;
            }

            int mush = MushTotal(right);
            if (mush >= BottleParts)
            {
                return;
            }

            int room = WaterHelper.GetFreeCapacity(right);
            if (room <= 0)
            {
                return;
            }

            // 补一整瓶（受成品罐余量封顶），不是「正好补到 250」——和手动「加一瓶」的习惯一致。
            int want = Math.Min(BottleParts, room);
            int moved = PourAll(left, right, want);
            // 诊断日志（0.1.7 上料不停问题）：读到的糊量、阈值、余量、实际搬量，跑一次就能定位。
            AutoFilterMod.LogInfo("feed step: mush=" + mush + " threshold=" + BottleParts
                + " room=" + room + " want=" + want + " moved=" + moved);
            if (moved <= 0)
            {
                return;
            }

            // 源瓶也要走 PourOutOf：它会更新 unitValue、水特征和贴图；只 ModifyTag 会让
            // 倒空后的瓶子继续按原来的水计价（同 FilterRun.Move 的收尾）。
            try
            {
                WaterFeatureHelper.OnLiquidContainerPourOutOf(left);
                WaterFeatureHelper.UpdateWaterFeature(right, false);
                SpriteHelper.UpdateWaterContainerSprite(right);
            }
            catch (Exception e)
            {
                WarnOnce("container refresh threw: " + e.Message);
            }
        }

        // ── 上料模式开关（面板按钮，照研磨机 ToggleContinuous）──────────

        /// <summary>面板按钮回调：开/关上料模式。没装齐时按钮是藏着的，这里再挡一道。</summary>
        internal void Toggle()
        {
            if (PartsInstalled(machine) < Balance.FeedPartsNeeded)
            {
                return;
            }
            // 互锁：滤水跑着时不让切上料（按钮已禁用，兜底）。
            if (Run != null && Run.Running)
            {
                return;
            }
            feedOn = !feedOn;
            try
            {
                int off = feedOn ? 0 : 1;
                machine.ModifyTag(Balance.FeedOffTag, state => state.Enable().SetInt(off));
            }
            catch (Exception e)
            {
                WarnOnce("toggle tag threw: " + e.Message);
            }
            AutoFilterMod.LogInfo("auto-feed " + (feedOn ? "on" : "off"));
            RefreshUi();
            // 互锁：上料开关一变，运行按钮的禁用/提示跟着刷。
            Run?.RefreshButton();
        }

        /// <summary>
        /// 读档/装机后重算开关状态：没装齐一律关；装齐时只有 tag 明确写了 1（玩家关过）才关，
        /// tag 缺失按开算（0.1.5 的存档没有这个 tag，行为维持「装齐即自动上料」）。
        /// </summary>
        internal void Restore()
        {
            if (PartsInstalled(machine) < Balance.FeedPartsNeeded)
            {
                feedOn = false;
            }
            else
            {
                feedOn = ReadOffTag() == 0;
            }
            RefreshUi();
        }

        private int ReadOffTag()
        {
            try
            {
                return Math.Max(0, machine.GetTagReadonly(Balance.FeedOffTag).GetInt());
            }
            catch (Exception e)
            {
                WarnOnce("ReadOffTag threw: " + e.Message);
                return 0;
            }
        }

        /// <summary>刷新「上料模式」行：没装齐藏整行（K-121），装齐亮灯/灭灯；
        /// 滤水跑着时按钮禁用 + 悬停提示（互锁）。FilterRun 启停时也会调这里。</summary>
        internal void RefreshUi()
        {
            bool installed = PartsInstalled(machine) >= Balance.FeedPartsNeeded;
            Ui.Show(feedRow, installed);
            if (feedButton != null)
            {
                bool blocked = installed && Run != null && Run.Running;
                feedButton.SetDisabled(blocked);
                feedButton.SetDescription(blocked ? Text.Get("af.status.run_running") : null);
            }
            if (feedLamp == null)
            {
                return;
            }
            if (installed && feedOn)
            {
                feedLamp.Light();
            }
            else
            {
                feedLamp.Dark();
            }
            // 上料开关状态影响运行按钮能不能按（互锁），这里跟着刷一次；
            // FilterRun.Start/Stop 回调 RefreshUi 时 running 已定，不会来回套娃。
            Run?.RefreshButton();
        }

        /// <summary>罐里原料糊的总量：所有 identifier 以 _mush 结尾的液体之和。</summary>
        private static int MushTotal(GameItem tank)
        {
            int[] parts = WaterHelper.GetLiquidParts(tank);
            int total = 0;
            for (int i = 0; i < Liquid.Liquids.Count; i++)
            {
                Liquid liquid = Liquid.Liquids[i];
                if (liquid == null || !IsMush(liquid.identifier))
                {
                    continue;
                }
                total += parts[i];
            }
            return total;
        }

        /// <summary>
        /// 磨豆机 MoveTo 同款：读原料罐此刻的全部组分，按各自占比等比提取 goal µL 倒进成品罐。
        /// 水、酒精、糊一起按比例走，不挑组分；逐相整除每相最多丢 1 µL，实际量可能比 goal 少几个，
        /// 下一轮触发自己补齐（研磨机靠 RoundTolerance 结算，这里靠每秒重查，同理）。
        /// </summary>
        private static int PourAll(GameItem left, GameItem right, int goal)
        {
            int[] parts = WaterHelper.GetLiquidParts(left);
            int total = 0;
            for (int i = 0; i < parts.Length; i++)
            {
                total += parts[i];
            }
            if (total <= 0)
            {
                return 0;
            }
            if (goal > total)
            {
                goal = total;
            }

            int moved = 0;
            for (int i = 0; i < parts.Length && moved < goal; i++)
            {
                Liquid liquid = Liquid.Liquids[i];
                if (liquid == null)
                {
                    continue;
                }
                int have = parts[i];
                if (have <= 0)
                {
                    continue;
                }
                // long 防溢出：have 最大 ~2e6、goal 最大 25 万，乘积超 int。
                int take = (int)((long)have * goal / total);
                if (take <= 0)
                {
                    continue;
                }
                left.ModifyTag(liquid.currentPart, state => state.Enable().SetInt(have - take));
                // AddLiquid 自动按容量截顶，并处理温度混合（HandleReceiveLiquidTemp）。
                WaterHelper.AddLiquid(right, liquid.identifier, take);
                moved += take;
            }
            return moved;
        }

        private static bool IsMush(string liquidId)
        {
            return !string.IsNullOrEmpty(liquidId)
                && liquidId.EndsWith(Balance.MushSuffix, StringComparison.Ordinal);
        }

        private static void WarnOnce(string message)
        {
            if (!warned)
            {
                warned = true;
                AutoFilterMod.LogInfo(message);
            }
        }
    }
}
using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 咖啡研磨机 `cc_grinder`（G§1–§7）。
    ///
    /// 一句话：左边原料瓶、右边空瓶，玩家挑**研磨度**（1–10）和**剂量**（0.00–11.00 s），
    /// 按「研磨」后按 5 ml 内容物/秒**整瓶等比**搬一段进右瓶，结束时往右瓶写两个标签
    /// `CC_GRIND` 与自定义名称（G§5.1）。
    ///
    /// 五处容易写错的：
    /// * **它是唯一不换液体的机器**：磨完液体种类不变，只多两个标签；
    /// * **搬的是内容物，记的是研磨度**：`d = 内容物 × share`（G§4.2.1），`CC_GRIND` 记档位；
    /// * **等比**：浆走多少，水 / 脂肪 / 蛋白 / 咖啡因 / 杂质按同一比例一起走（G§4.2.1）；
    /// * **两种失败要分开**：料的问题（没瓶 / 空瓶 / 不是浆 / 混了两种）→ 按钮照亮，按下去**空转 1.5 s**；
    ///   机器没准备好（右槽不空 / 没电 / 剂量 0）→ 按钮锁死 + 悬停说明（G§3.4 / G§7.3）；
    /// * **连续研磨**要 1 个化学模块才解锁，开着时不自停、没有截止（G§4.6）。
    /// </summary>
    internal static class Grinder
    {
        internal const string ItemId = "cc_grinder";

        private const string SlotAtlas = "Items/water_container4";
        private const string SlotSprite = "xl";

        /// <summary>状态行的两种颜色：常规用原版正文色，卡点用原版「警告」色（不新增色值）。</summary>
        private static readonly Color NormalColor = MachineryStyle.BODY_TEXT;
        private static readonly Color WarnColor = MachineryStyle.PROGRESS_FILL_WARNING;

        /// <summary>
        /// 逐相取整的容差（内部单位，0.02 ml）。每相最多丢 1 个内部单位，一瓶十来相也远小于这个数；
        /// 比它也大的缺口只可能是「原料真的不够」。用来判断「搬够了」和「是不是被截断」。
        /// </summary>
        private const int RoundTolerance = 20;

        /// <summary>搬液的固定节拍：和原版化学反应一样 1 秒一拍（K-128）。</summary>
        private const float MoveSeconds = 1f;

        /// <summary>连续模式每秒搬「本次总量」的 20%，10 L 五秒搬完；小瓶用 5 ml/s 保底（K-129）。</summary>
        private const float ContinuousFraction = 0.2f;

        /// <summary>进度条 / 读数的节拍。搬液是重活，这两样很便宜，留 0.25 s 免得读数一跳一跳。</summary>
        private const float UiSeconds = 0.25f;

        /// <summary>机器实例 → 这一台的状态。</summary>
        private static readonly Dictionary<GameItem, GrindRun> runs = new Dictionary<GameItem, GrindRun>();

        /// <summary>某台研磨机的状态；不是我们造的机器返回 null。</summary>
        internal static GrindRun RunFor(GameItem machine)
        {
            if (machine == null)
            {
                return null;
            }
            GrindRun run;
            return runs.TryGetValue(machine, out run) ? run : null;
        }

        /// <summary>物品工厂（G§1）。</summary>
        internal static GameItem Create()
        {
            GameSlotInventory battery = new GameSlotInventory();
            GameSlotInventory source = new GameSlotInventory();
            GameSlotInventory target = new GameSlotInventory();
            GameGridInventory bay = Modules.CreateBay();

            SetupContainerSlot(source);
            SetupContainerSlot(target);

            // ── 控件（G§7.2 的顺序）─────────────────────────────────────
            MachineryText grindCaption = Lower(new MachineryText(Text.Get("cc.panel.grinder.grind")));
            MachinerySlider grindSlider = new MachinerySlider(Balance.GrindDefaultLevel);
            MachineryText grindValue = Lower(new MachineryText());
            MachineryButton minusBig = new MachineryButton("-0.5", null, 24);
            MachineryButton minusSmall = new MachineryButton("-0.1", null, 24);
            MachineryButton plusSmall = new MachineryButton("+0.1", null, 24);
            MachineryButton plusBig = new MachineryButton("+0.5", null, 24);
            MachineryText doseText = Lower(new MachineryText());
            MachineryText concText = Lower(MachineryText.Status(Text.Get("cc.panel.grinder.conc"), "0 %"));
            MachineryText leftText = Lower(MachineryText.Status(Text.Get("cc.panel.grinder.left"), "0 ml"));
            MachineryText roomText = Lower(MachineryText.Status(Text.Get("cc.panel.grinder.room"), "0 ml"));
            MachineryText lineText = Lower(new MachineryText());
            MachineryText progressCaption = Lower(new MachineryText(Text.Get("cc.panel.grinder.progress")));
            MachineryProgressBar progress = new MachineryProgressBar(0f);
            MachineryButton grindButton = new MachineryButton(Text.Get("cc.panel.grinder.grind_btn"));
            MachineryButton continuousButton = new MachineryButton(Text.Get("cc.panel.grinder.continuous"));
            IndicatorElement continuousLamp = new IndicatorElement()
                .SetColor(IndicatorElement.IndicatorColor.Green);

            MachineryStack doseButtons = MachineryStack.Horizontal(minusBig, minusSmall, plusSmall, plusBig);
            doseButtons.gap = 2;
            doseButtons.Validate();

            MachineryStack continuousRow = MachineryStack.Horizontal(continuousButton, continuousLamp);
            continuousRow.gap = 4;
            continuousRow.Validate();

            MachineryStack control = MachineryStack.Vertical(
                grindCaption, grindSlider, grindValue,
                doseText, doseButtons,
                concText, leftText, roomText,
                progressCaption, progress,
                grindButton, continuousRow, lineText);
            control.gap = 5;
            control.Validate();

            PixelWindow window = MachineHelper.CreateMachineryWindow(
                true,
                MachineHelper.PowerPanel(battery),
                MachineHelper.Panel(Text.Get("cc.panel.module"), bay, "module"),
                // 两个容器槽各带标题（原版蒸发器的「容器 / 馏出液」，E§8.1）。
                MachineHelper.Panel(Text.Get("cc.panel.grinder.source"), source, "container"),
                MachineHelper.Panel(Text.Get("cc.panel.grinder.target"), target, "container"),
                MachineHelper.Panel(null, control, "control"));

            GameItem machine = ItemDirectory.CreateEmptyItem(ItemId)
                .SetContentWindow(window)
                .SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, "cc_grinder");

            machine.name = Text.Get("cc.machine.cc_grinder.name");
            machine.shortDescription = Text.Get("cc.machine.cc_grinder.short");
            machine.flavorText = Text.Get("cc.machine.cc_grinder.flavor");
            // 原价；套件发的那台打「破旧」（−75 %）后剩 175。
            machine.unitValue = Balance.CostGrinder;
            machine.SetGameItemType("MACHINE");
            machine.EnableTag("CONTAINER_TAG");
            // 不参与「模块仓扩建」：写 2 让它判定为不可升级（A§2.2）。
            machine.ModifyTag(MachineHelper.MODULE_UPGRADE_STAGE_INT, state =>
                state.Enable().SetInt(Balance.ModuleUpgradeStageLocked));
            MachineHelper.SetupBatterySlot(battery, machine);
            AudioHelper.InitSmallMachine(machine);

            GrindRun run = new GrindRun(machine, bay, source, target, battery,
                grindSlider, grindValue, doseText,
                new[] { minusBig, minusSmall, plusSmall, plusBig },
                concText, leftText, roomText, lineText, progress, grindButton,
                continuousButton, continuousLamp, doseButtons, continuousRow);
            runs[machine] = run;

            Modules.Setup(bay, machine, run.OnModulesChanged);
            source.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            source.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            target.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            target.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            battery.onSlotAddItemEndFunc += (item, inventory, slot) => run.Refresh();
            battery.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.Refresh();

            grindSlider.onChanged = value => run.OnGrindChanged(value);
            minusBig.SetCallback(() => run.NudgeDose(-Balance.GrindButtonStep * 5f));
            minusSmall.SetCallback(() => run.NudgeDose(-Balance.GrindButtonStep));
            plusSmall.SetCallback(() => run.NudgeDose(Balance.GrindButtonStep));
            plusBig.SetCallback(() => run.NudgeDose(Balance.GrindButtonStep * 5f));
            grindButton.SetCallback(run.Press);
            continuousButton.SetCallback(run.ToggleContinuous);

            // 读档：计时与槽锁不会被存下来；参数在机器标签上，跟着机器走（G§4.5）。
            machine.onLoaded += loaded =>
            {
                run.Reset();
                run.Refresh();
            };

            machine.contentWindow.Validate();
            machine.Validate();
            run.Refresh();
            return machine;
        }

        /// <summary>关掉控件的自动大写：读数里全是「ml」「s」，大写就错了（E§8.1）。</summary>
        private static MachineryText Lower(MachineryText text)
        {
            return text.SetUppercase(false);
        }

        private static void SetupContainerSlot(GameSlotInventory slot)
        {
            slot.mayInventoryAddItemFunc = (item, inventory) =>
                item != null
                && GeneralHelper.IsItemOwned(item)
                && item.IsTag("LIQUID_CONTAINER_TAG");
            slot.SetBackgroundFadeSprite(SlotAtlas, SlotSprite);
        }

        /// <summary>内容物 → 浆：`d = 内容物 × share`（G§4.2.1）。</summary>
        internal static float PulpOf(int contentUnits, float share)
        {
            return Liquids.Ml(contentUnits) * share;
        }

        /// <summary>某一档的音高：1 档 1.15、10 档 0.85（D§6.5）。</summary>
        internal static float PitchFor(int grind)
        {
            int span = Balance.GrindLevels - 1;
            if (span <= 0)
            {
                return Balance.GrindPitchMax;
            }
            float t = (grind - 1) / (float)span;
            return Balance.GrindPitchMax - (Balance.GrindPitchMax - Balance.GrindPitchMin) * t;
        }

        // ── 一台机器的一次研磨 ─────────────────────────────────────────

        /// <summary>
        /// **每个机器实例一份**：两台并排放着各磨各的。没在磨的时候它也活着（面板要跟着槽位变）。
        /// </summary>
        internal sealed class GrindRun
        {
            /// <summary>开始搬之前，瓶里每一种液体的初始量与已搬量。</summary>
            private sealed class Part
            {
                internal readonly string Id;
                internal readonly string Tag;
                internal readonly int Amount0;
                internal int Moved;

                internal Part(string id, string tag, int amount)
                {
                    Id = id;
                    Tag = tag;
                    Amount0 = amount;
                }
            }

            private readonly GameItem machine;
            private readonly GameGridInventory bay;
            private readonly GameSlotInventory source;
            private readonly GameSlotInventory target;
            private readonly GameSlotInventory battery;

            private readonly MachinerySlider grindSlider;
            private readonly MachineryText grindValue;
            private readonly MachineryText doseText;
            private readonly MachineryButton[] doseButtons;
            private readonly MachineryText concText;
            private readonly MachineryText leftText;
            private readonly MachineryText roomText;
            private readonly MachineryText lineText;
            private readonly MachineryProgressBar progress;
            private readonly MachineryButton grindButton;
            private readonly MachineryButton continuousButton;
            private readonly IndicatorElement continuousLamp;
            /// <summary>四个剂量键那一排、连续键那一排：没解锁时整排藏掉（K-121）。</summary>
            private readonly MachineryStack doseRow;
            private readonly MachineryStack continuousRow;
            private readonly GrindAudio audio;

            private readonly List<Part> parts = new List<Part>();

            private int grind = Balance.GrindDefaultLevel;
            private float doseSeconds = Balance.DoseDefaultSeconds;
            private bool continuous;

            /// <summary>面板读数是否解锁（≥ <c>GrindInfoModules</c> 个化学模块）。由 <c>Refresh</c> 写。</summary>
            private bool infoUnlocked;

            private bool running;
            private bool idleOnly;
            private float elapsed;
            private int total0;
            private int plannedUnits;
            private int contentTarget;
            private int movedContent;
            private int movedPulp;
            private float share;
            private bool loopStarted;
            private float nextRefresh;

        private float nextMove;
            private string message;
            private bool messageWarn;

            private string lastLine;
            private bool lastLineWarn;
            private string lastDose;

            internal bool IsRunning => running;

            /// <summary>自检用：这一炉搬到第几个内部单位了。</summary>
            internal int MovedContent => movedContent;

            internal int GrindLevel => grind;

            internal float DoseSeconds => doseSeconds;

            internal bool Continuous => continuous;

            internal GrindRun(GameItem machine, GameGridInventory bay, GameSlotInventory source,
                GameSlotInventory target, GameSlotInventory battery,
                MachinerySlider grindSlider, MachineryText grindValue,
                MachineryText doseText, MachineryButton[] doseButtons,
                MachineryText concText, MachineryText leftText, MachineryText roomText,
                MachineryText lineText, MachineryProgressBar progress, MachineryButton grindButton,
                MachineryButton continuousButton, IndicatorElement continuousLamp,
                MachineryStack doseRow, MachineryStack continuousRow)
            {
                this.machine = machine;
                this.bay = bay;
                this.source = source;
                this.target = target;
                this.battery = battery;
                this.grindSlider = grindSlider;
                this.grindValue = grindValue;
                this.doseText = doseText;
                this.doseButtons = doseButtons;
                this.concText = concText;
                this.leftText = leftText;
                this.roomText = roomText;
                this.lineText = lineText;
                this.progress = progress;
                this.grindButton = grindButton;
                this.continuousButton = continuousButton;
                this.continuousLamp = continuousLamp;
                this.doseRow = doseRow;
                this.continuousRow = continuousRow;
                this.audio = new GrindAudio();

                grind = Tags.GetInt(machine, Tags.GrindSetting);
                if (grind < 1 || grind > Balance.GrindLevels)
                {
                    grind = Balance.GrindDefaultLevel;
                }
                doseSeconds = Tags.GetFloat(machine, Tags.DoseSetting);
                if (doseSeconds <= 0f)
                {
                    doseSeconds = Balance.DoseDefaultSeconds;
                }
                doseSeconds = ClampSeconds(doseSeconds);
                continuous = Tags.GetInt(machine, Tags.ContinuousGrind) > 0;
                // 滑条不在这里碰：构造时窗口还没 Validate，Refresh() 里统一设（E§8.1 的坑）。
            }

            // ── 状态切换 ───────────────────────────────────────────────

            /// <summary>读档 / 重建 → 本次作废：已进瓶的浆留着但不带标签（G§3.5）。</summary>
            internal void Reset()
            {
                Tick.Remove(Step);
                running = false;
                idleOnly = false;
                elapsed = 0f;
                message = null;
                parts.Clear();
                progress.SetValue(0f);
                source.UnlockInv();
                target.UnlockInv();
                battery.UnlockInv();
                audio.Stop();
            }

            internal void OnSlotChanged()
            {
                message = null;
                Refresh();
            }

            internal void OnModulesChanged()
            {
                Refresh();
            }

            internal void OnGrindChanged(float value)
            {
                if (running)
                {
                    return;
                }
                int next = Mathf.RoundToInt(value);
                if (next < 1)
                {
                    next = 1;
                }
                if (next > Balance.GrindLevels)
                {
                    next = Balance.GrindLevels;
                }
                grind = next;
                Tags.SetInt(machine, Tags.GrindSetting, grind);
                Refresh();
            }

            /// <summary>±0.10 s / ±0.50 s（G§7.2）。开着连续时按钮是灰的，点不到。</summary>
            internal void NudgeDose(float delta)
            {
                if (running || continuous)
                {
                    return;
                }
                doseSeconds = ClampSeconds(doseSeconds + delta);
                Tags.SetFloat(machine, Tags.DoseSetting, doseSeconds);
                Refresh();
            }

            /// <summary>「研磨 / 停止」是同一个按钮（G§7.2）。</summary>
            internal void Press()
            {
                if (running)
                {
                    Stop("stopped");
                    return;
                }
                Start();
            }

            internal void ToggleContinuous()
            {
                if (running || Modules.CountIn(bay) < Balance.GrindContinuousModules)
                {
                    return;
                }
                continuous = !continuous;
                Tags.SetInt(machine, Tags.ContinuousGrind, continuous ? 1 : 0);
                Refresh();
            }

            // ── 面板 ───────────────────────────────────────────────────

            /// <summary>重算**不随时间变**的东西：模块、档位、剂量、按钮、三个读数。</summary>
            internal void Refresh()
            {
                int modules = Modules.CountIn(bay);
                // 四级梯度（2026-12-02 玩家定，A§2.3）：1 研磨度 / 2 读数 / 3 时间 / 4 连续。
                // 0 个模块机器照样能磨：档位固定在默认值、时间固定 8 s、读数只显示「—」。
                bool levelUnlocked = modules >= Balance.GrindLevelModules;
                infoUnlocked = modules >= Balance.GrindInfoModules;
                bool doseUnlocked = modules >= Balance.GrindDoseModules;
                bool unlocked = modules >= Balance.GrindContinuousModules;
                if (!levelUnlocked)
                {
                    grind = Balance.GrindDefaultLevel;
                }
                if (!doseUnlocked)
                {
                    doseSeconds = Balance.DoseDefaultSeconds;
                }
                if (!unlocked && continuous)
                {
                    // 模块拔掉（要抽取器）之后开关自动回落（G§4.6）。
                    continuous = false;
                    Tags.SetInt(machine, Tags.ContinuousGrind, 0);
                }


                // 锁定的三处**藏起来**，不是灰掉（K-121，照原版加热板 0/1 个模组时的 ±）：
                // 研磨度滑条、四个剂量键、连续键 + 灯。读数行留着——「5 · 细」「8.00 s → 24 ml」
                // 本身就说明了当前值，藏掉控件不会让人不知道机器在干什么。
                // `SetDisabled` 只留给「暂时不能用」（运行中、到量程边界）。
                Ui.Show(grindSlider, levelUnlocked);
                Ui.Show(doseRow, doseUnlocked);
                Ui.Show(continuousRow, unlocked);

                grindSlider.SetRange(1f, Balance.GrindLevels, 1f);
                grindSlider.SetInt(grind);
                grindSlider.SetDisabled(running || !levelUnlocked);
                grindValue.SetText(Text.Get("cc.panel.grinder.grind_value",
                    grind, Text.Get("cc.panel.grinder.grind_" + grind)));

                for (int i = 0; i < doseButtons.Length; i++)
                {
                    doseButtons[i].SetDisabled(running || continuous || !doseUnlocked);
                }
                SetDoseReading();

                continuousButton.SetDisabled(running || !unlocked);
                // 锁定状态不挂悬停：按钮已经藏了，挂了也悬不到（原来那句「需要 N 个化学模块」
                // 改由机器悬停的红字说，见 MachineTooltips.NextGrinderUpgrade）。
                continuousButton.SetDescription(null);
                if (continuous)
                {
                    continuousLamp.Light();
                }
                else
                {
                    continuousLamp.Dark();
                }

                UpdateReadings();

                if (running)
                {
                    grindButton.SetText(Text.Get("cc.panel.grinder.stop_btn"));
                    grindButton.SetDisabled(idleOnly);
                    grindButton.SetDescription(null);
                    return;
                }

                grindButton.SetText(Text.Get("cc.panel.grinder.grind_btn"));
                string problem = Problem();
                grindButton.SetDisabled(problem != null);
                grindButton.SetDescription(problem);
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
                    // 料不对时按钮照亮（要空转），但先把原因用警示色写在状态行上（G§3.4）。
                    string idle = IdleReason();
                    SetLine(idle ?? "", idle != null);
                }
            }

            /// <summary>剂量那一行：「8.00 s → 40.00 ml（含浆 18.00 ml）」（G§7.2）。</summary>
            private void SetDoseReading()
            {
                float plan;
                if (continuous && running)
                {
                    plan = Liquids.Ml(movedContent);
                }
                else if (continuous)
                {
                    plan = Balance.GrindMaxMl;
                }
                else
                {
                    plan = doseSeconds * Balance.GrindMlPerSecond;
                }
                float pulp = plan * CurrentShare();

                string text = infoUnlocked
                    ? Text.Get("cc.panel.grinder.dose_value",
                        Text.Decimal2(continuous ? 0f : doseSeconds),
                        Text.Decimal1(plan),
                        Text.Decimal1(pulp))
                    : Text.Get("cc.panel.grinder.dose_value_simple",
                        Text.Decimal2(continuous ? 0f : doseSeconds),
                        Text.Decimal1(plan));
                if (text == lastDose)
                {
                    return;
                }
                lastDose = text;
                doseText.SetText(text);
            }

            /// <summary>浆占比 / 余浆 / 可装三个读数（G§7.2）。未解锁时只写「—」，不动布局。</summary>
            private void UpdateReadings()
            {
                if (!infoUnlocked)
                {
                    concText.SetStatus(Text.Get("cc.panel.grinder.conc"), "—");
                    leftText.SetStatus(Text.Get("cc.panel.grinder.left"), "—");
                    roomText.SetStatus(Text.Get("cc.panel.grinder.room"), "—");
                    return;
                }
                GameItem left = source.childItem;
                GameItem right = target.childItem;
                float shareNow = CurrentShare();
                concText.SetStatus(Text.Get("cc.panel.grinder.conc"),
                    Text.Get("cc.panel.grinder.conc_value", Mathf.RoundToInt(shareNow * 100f)));
                leftText.SetStatus(Text.Get("cc.panel.grinder.left"),
                    Text.Decimal1(Liquids.Ml(Liquids.PulpAmount(left))) + " ml");
                int room = right == null ? 0 : WaterHelper.GetFreeCapacity(right);
                roomText.SetStatus(Text.Get("cc.panel.grinder.room"),
                    Text.Decimal1(Liquids.Ml(room)) + " ml");
            }

            private float CurrentShare()
            {
                GameItem left = source.childItem;
                int total = Liquids.TotalAmount(left);
                if (total <= 0)
                {
                    return 0f;
                }
                return Liquids.PulpAmount(left) / (float)total;
            }

            /// <summary>状态行：剩余 / 已搬 / 结果 / 卡点。卡点用警示色（`MachineryText.SetColor`）。</summary>
            private void SetLine(string value, bool warn = false)
            {
                if (value == lastLine && warn == lastLineWarn)
                {
                    return;
                }
                lastLine = value;
                lastLineWarn = warn;
                lineText.SetText(value);
                lineText.SetColor(warn ? WarnColor : NormalColor);
            }

            // ── 判定 ───────────────────────────────────────────────────

            /// <summary>
            /// 「机器没准备好」——这几种按钮直接锁住 + 悬停说明（G§3.4）：
            /// 右槽**满了** / 没电 / 剂量 0。料的问题**不在这里**，走 <see cref="IdleReason"/>。
            ///
            /// 右槽**不要求是空瓶**（2026-11-30 玩家定）：可以往已经磨过的瓶里接着磨，
            /// 标签只记这一次的档位（K-80）。只有真装不下（剩余容量 0）才锁。
            /// </summary>
            internal string Problem()
            {
                GameItem right = target.childItem;
                if (right != null && WaterHelper.GetFreeCapacity(right) <= 0)
                {
                    return Text.Get("cc.status.grinder.full");
                }
                if (!continuous && doseSeconds <= 0f)
                {
                    return Text.Get("cc.status.grinder.zero_dose");
                }
                // 按钮悬停 / 待机原因用 tooltip 键（和烘焙机、咖啡机一致，附录 C §3.8）；
                // 运行中掉电的 message 仍用 cc.status.grinder.no_power。
                GameItem cell = battery.childItem;
                if (cell == null)
                {
                    return Text.Get("cc.tooltip.grinder.no_power", Balance.PowerGrind);
                }
                bool enough;
                try
                {
                    enough = PowerHelper.CanDrawPowerSource(cell, Balance.PowerGrind);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("CanDrawPowerSource threw: " + e.Message);
                    enough = false;
                }
                return enough ? null : Text.Get("cc.tooltip.grinder.no_power", Balance.PowerGrind);
            }

            /// <summary>「料不对」——按钮照亮，按下去空转 1.50 s（G§3.4）。null = 有料可磨。</summary>
            internal string IdleReason()
            {
                GameItem left = source.childItem;
                if (left == null)
                {
                    return Text.Get("cc.status.grinder.no_slot");
                }
                if (Liquids.TotalAmount(left) <= 0)
                {
                    return Text.Get("cc.status.grinder.empty_bottle");
                }
                int kinds = RoastKindCount(left);
                if (kinds == 0)
                {
                    return Text.Get("cc.status.grinder.not_pulp");
                }
                if (kinds > 1)
                {
                    return Text.Get("cc.status.grinder.mixed");
                }
                return null;
            }

            /// <summary>瓶里有几种 `cc_*`（G§5.3：只有这一种算混液）。</summary>
            private static int RoastKindCount(GameItem bottle)
            {
                int kinds = 0;
                for (int i = 0; i < Liquids.RoastIds.Length; i++)
                {
                    if (Liquids.AmountOf(bottle, Liquids.RoastIds[i]) > 0)
                    {
                        kinds++;
                    }
                }
                return kinds;
            }

            // ── 开始 / 停止 ────────────────────────────────────────────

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
                    Refresh();
                    CoffeeCraftMod.Log.Log("grinder refused: " + problem);
                    return;
                }

                string idle = IdleReason();
                if (idle != null)
                {
                    StartIdle(idle);
                    return;
                }

                GameItem cell = battery.childItem;
                bool drawn;
                try
                {
                    drawn = PowerHelper.DrawPowerSource(cell, Balance.PowerGrind);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Error("DrawPowerSource threw: " + e.GetType().Name + ": " + e.Message);
                    drawn = false;
                }
                if (!drawn)
                {
                    message = Text.Get("cc.status.grinder.no_power", Balance.PowerGrind);
                    messageWarn = true;
                    Refresh();
                    return;
                }

                GameItem left = source.childItem;
                GameItem right = target.childItem;
                total0 = Liquids.TotalAmount(left);
                int room = WaterHelper.GetFreeCapacity(right);
                share = CurrentShare();

                int available = total0 < room ? total0 : room;
                plannedUnits = continuous
                    ? available
                    : Liquids.Ul(doseSeconds * Balance.GrindMlPerSecond);
                contentTarget = plannedUnits < available ? plannedUnits : available;

                CollectParts(left);

                message = null;
                messageWarn = false;
                running = true;
                idleOnly = false;
                elapsed = 0f;
                movedContent = 0;
                movedPulp = 0;
                loopStarted = false;
                nextRefresh = 0f;
                nextMove = 0f;
                progress.SetValue(0f);
                source.LockInv();
                target.LockInv();
                battery.LockInv();
                grindButton.SetText(Text.Get("cc.panel.grinder.stop_btn"));
                grindButton.SetDisabled(false);
                grindButton.SetDescription(null);
                grindSlider.SetDisabled(true);
                for (int i = 0; i < doseButtons.Length; i++)
                {
                    doseButtons[i].SetDisabled(true);
                }
                SetLine(Text.Get("cc.status.grinder.remain", Text.Decimal2(doseSeconds)));
                Tick.Add(Step);

                audio.Begin(continuous ? Balance.GrindPitchMin : PitchFor(grind));
                CoffeeCraftMod.Log.Log("grind start: grind=" + grind + " dose=" + Text.Decimal2(doseSeconds)
                    + " guess=" + (continuous ? "continuous" : "preset")
                    + " total=" + total0 + " plan=" + plannedUnits + " target=" + contentTarget);
            }

            /// <summary>空转：真转 1.50 s、不扣电、不锁槽、不出浆（G§3.4）。</summary>
            private void StartIdle(string reason)
            {
                message = reason;
                messageWarn = true;
                running = true;
                idleOnly = true;
                elapsed = 0f;
                progress.SetValue(0f);
                grindButton.SetText(Text.Get("cc.panel.grinder.stop_btn"));
                grindButton.SetDisabled(true);
                grindButton.SetDescription(null);
                SetLine(reason, true);
                Tick.Add(Step);
                audio.Empty();
                CoffeeCraftMod.Log.Log("grind idle: " + reason);
            }

            /// <summary>运行中按「停止」= 按已搬量立即结算（G§4.4）。</summary>
            internal void Stop(string reason)
            {
                if (!running)
                {
                    return;
                }
                if (idleOnly)
                {
                    FinishIdle();
                    return;
                }
                // 停止是「按已搬量立即结算」：先把不足 0.10 s 的最后一截补上，再结算（K-127）。
                FlushMove();
                Finish(reason);
            }

            private void Step(float dt)
            {
                if (!running)
                {
                    Tick.Remove(Step);
                    return;
                }
                elapsed += dt;

                if (idleOnly)
                {
                    if (elapsed >= Balance.GrindEmptySeconds)
                    {
                        FinishIdle();
                    }
                    return;
                }

                if (!loopStarted && elapsed >= Balance.GrindLoopDelaySeconds)
                {
                    loopStarted = true;
                    audio.StartLoop(continuous);
                }

                bool timeUp = !continuous && elapsed >= doseSeconds;

                // 搬液是重活：`WaterHelper.AddLiquid` 会刷新瓶身贴图和水体特性，按原版化学反应的
                // 1 秒一拍跑（K-128）；进度条 / 读数很便宜，留 0.25 s，别让倒计时按秒跳。
                nextMove -= dt;
                if (nextMove <= 0f || timeUp)
                {
                    nextMove = MoveSeconds;
                    FlushMove();
                }

                nextRefresh -= dt;
                if (nextRefresh <= 0f || timeUp)
                {
                    nextRefresh = UiSeconds;

                    // 进度条：预设看时间，连续看「已搬内容物 ÷ 55 ml」作参考刻度（G§4.6）。
                    if (continuous)
                    {
                        progress.SetValue(movedContent / (Balance.GrindMaxMl * 1000f));
                    }
                    else
                    {
                        progress.SetValue(doseSeconds <= 0f ? 0f : elapsed / doseSeconds);
                    }

                    SetDoseReading();
                    UpdateReadings();
                    if (continuous)
                    {
                        SetLine(Text.Get("cc.status.grinder.moved",
                            Text.Decimal2(Liquids.Ml(movedContent)),
                            Text.Decimal2(Liquids.Ml(movedPulp))));
                    }
                    else
                    {
                        float remain = doseSeconds - elapsed;
                        SetLine(Text.Get("cc.status.grinder.remain",
                            Text.Decimal2(remain < 0f ? 0f : remain)));
                    }
                }

                // 结束条件（G§3.2 / G§4.4）：
                // ① 预设模式**以时间为准**——剂量是时间定死的（`dose × 5`），不能靠「搬够了」：
                //    逐相取整时每相最多丢 1 个内部单位，累计量会永远差 0.001~0.007 ml，永远等不到相等。
                // ② 任何模式：搬够了（原料见底 / 瓶子装满），留 `RoundTolerance` 的取整余量。
                if (timeUp || movedContent >= contentTarget - RoundTolerance)
                {
                    Finish(timeUp ? "time" : "target");
                }
            }

            /// <summary>把已经到时间的那一截搬完；每 1 s 和结算前各调一次（K-128 / K-129）。</summary>
            private void FlushMove()
            {
                int goal;
                if (continuous)
                {
                    // 连续模式：每秒搬「本次总量」的 20%，10 L 五秒见底（K-129）。
                    // 小瓶 20% 会低于原来的 5 ml/s，用 5 ml/s 保底，免得打标那种 1 ml 反而变慢。
                    int rate = (int)(contentTarget * ContinuousFraction);
                    int floorRate = (int)(Balance.GrindMlPerSecond * 1000f);
                    if (rate < floorRate)
                    {
                        rate = floorRate;
                    }
                    goal = (int)(elapsed * rate);
                }
                else
                {
                    goal = (int)(elapsed * Balance.GrindMlPerSecond * 1000f);
                }
                if (goal > contentTarget)
                {
                    goal = contentTarget;
                }
                if (goal > movedContent)
                {
                    MoveTo(goal);
                }
            }

            /// <summary>把每种液体按初始比例搬到 `goalUnits`（整瓶等比，G§4.2.1）。</summary>
            private void MoveTo(int goalUnits)
            {
                GameItem left = source.childItem;
                GameItem right = target.childItem;
                if (left == null || right == null || total0 <= 0)
                {
                    return;
                }
                for (int i = 0; i < parts.Count; i++)
                {
                    Part part = parts[i];
                    int want = (int)((long)part.Amount0 * goalUnits / total0);
                    if (want > part.Amount0)
                    {
                        want = part.Amount0;
                    }
                    int delta = want - part.Moved;
                    if (delta <= 0)
                    {
                        continue;
                    }
                    PartStateRemove(left, part.Tag, delta);
                    WaterHelper.AddLiquid(right, part.Id, delta);
                    part.Moved = want;
                    movedContent += delta;
                    if (IsRoastPulp(part.Id))
                    {
                        movedPulp += delta;
                    }
                }
            }

            private static void PartStateRemove(GameItem container, string part, int units)
            {
                container.ModifyTag(part, state =>
                {
                    int left = state.GetInt() - units;
                    state.SetInt(left < 0 ? 0 : left);
                });
            }

            private static bool IsRoastPulp(string id)
            {
                for (int i = 0; i < Liquids.RoastIds.Length; i++)
                {
                    if (Liquids.RoastIds[i] == id)
                    {
                        return true;
                    }
                }
                return false;
            }

            /// <summary>读开始那一刻瓶里有什么：只读一次，之后每帧按这张表算比例。</summary>
            private void CollectParts(GameItem container)
            {
                parts.Clear();
                if (container == null)
                {
                    return;
                }
                for (int i = 0; i < Liquid.Liquids.Count; i++)
                {
                    Liquid liquid = Liquid.Liquids[i];
                    if (liquid == null || string.IsNullOrEmpty(liquid.currentPart))
                    {
                        continue;
                    }
                    int amount = container.GetTagReadonly(liquid.currentPart).GetInt();
                    if (amount > 0)
                    {
                        parts.Add(new Part(liquid.identifier, liquid.currentPart, amount));
                    }
                }
            }

            private void FinishIdle()
            {
                Tick.Remove(Step);
                running = false;
                idleOnly = false;
                elapsed = 0f;
                progress.SetValue(0f);
                audio.Stop();
                // message 就是空转的原因，Refresh 会把它放回状态行。
                Refresh();
            }

            /// <summary>
            /// 把「浅烘咖啡浆 · 研磨 3」写进原版自定义名称（CUSTOM_NAME_TAG），
            /// 玩家在物品栏、工具提示、容器标题里都能直接看到（和 Scanner Auto-Name 同一条通道）。
            /// 混了两种浆时不写：名字只能描述其中一种，反而误导。
            /// </summary>
            private static void SetPulpName(GameItem bottle, int grind)
            {
                int level = Liquids.RoastLevelOf(bottle);
                if (level < 0)
                {
                    ClearAutoName(bottle);
                    return;
                }
                Liquid liquid;
                string pulpName = Liquid.LiquidDict.TryGetValue(Liquids.RoastIds[level], out liquid)
                    && liquid != null && !string.IsNullOrEmpty(liquid.displayName)
                    ? liquid.displayName
                    : Liquids.RoastIds[level];
                GeneralHelper.SetCustomName(bottle, Text.Get("cc.name.pulp", pulpName, grind));
                Tags.SetInt(bottle, Tags.AutoName, 1);
            }

            /// <summary>只清研磨机自己起的名字；玩家用蓝色标签机起的名字不动。</summary>
            private static void ClearAutoName(GameItem bottle)
            {
                if (bottle == null || !Tags.IsOn(bottle, Tags.AutoName))
                {
                    return;
                }
                GeneralHelper.RemoveCustomName(bottle);
                bottle.ModifyTag(Tags.AutoName, state =>
                {
                    state.Reset();
                    state.Disable();
                });
            }

            private void Finish(string reason)
            {
                Tick.Remove(Step);
                running = false;
                elapsed = 0f;
                loopStarted = false;
                audio.Stop();

                bool truncated = !continuous && plannedUnits - movedContent > RoundTolerance;
                GameItem right = target.childItem;

                if (right != null && movedPulp > 0)
                {
                    // 可以往磨过的瓶里接着磨：标签只记**最近一次**（K-80）。
                    // 浆量不写标签——瓶里实际的浆量随时可读，咖啡机也按实际取料算分；
                    // 玩家要看的「研磨几档」写进原版自定义名称，物品栏和提示框里直接可见。
                    Tags.SetInt(right, Tags.Grind, grind);
                    SetPulpName(right, grind);
                }
                try
                {
                    SpriteHelper.UpdateWaterContainerSprite(source.childItem);
                    SpriteHelper.UpdateWaterContainerSprite(right);
                    WaterHelper.UpdateContainerGoodType(right);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("container refresh after grind threw: " + e.Message);
                }

                source.UnlockInv();
                target.UnlockInv();
                battery.UnlockInv();
                progress.SetValue(0f);
                grindSlider.SetDisabled(false);

                if (movedPulp <= 0)
                {
                    message = Text.Get("cc.status.grinder.short", Text.Decimal1(0f));
                    messageWarn = true;
                }
                else if (truncated && reason != "stopped")
                {
                    message = Text.Get("cc.status.grinder.short", Text.Decimal1(Liquids.Ml(movedContent)));
                    messageWarn = true;
                }
                else
                {
                    message = Text.Get("cc.status.grinder.done",
                        Text.Decimal1(Liquids.Ml(movedPulp)), grind);
                    messageWarn = false;
                }

                audio.PlayDone();
                CoffeeCraftMod.Log.Log("grind done: grind=" + grind + " reason=" + reason
                    + " content=" + movedContent + " (" + Text.Decimal1(Liquids.Ml(movedContent)) + " ml)"
                    + " pulp=" + movedPulp + " (" + Text.Decimal1(Liquids.Ml(movedPulp)) + " ml)"
                    + " share=" + Text.Decimal2(share) + " truncated=" + truncated);

                Refresh();
            }

            private static float ClampSeconds(float value)
            {
                if (value < 0f)
                {
                    return 0f;
                }
                if (value > Balance.GrindMaxSeconds)
                {
                    return Balance.GrindMaxSeconds;
                }
                // 0.01 s 精度（G§4.5）
                return Mathf.Round(value / Balance.GrindStepSeconds) * Balance.GrindStepSeconds;
            }
        }
    }
}

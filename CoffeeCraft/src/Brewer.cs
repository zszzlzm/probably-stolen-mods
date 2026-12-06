using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 咖啡机 `cc_brewer`（B§1–§7）。
    ///
    /// 一句话：左边浆瓶、中间水箱，玩家用两根滑条定**一杯多大**（剂量）和**一杯多淡**（水量），
    /// 按「萃取」后机器把浆按比例舀出一份、加 `W` ml 水，2.50 s 后压出一件 `cc_coffee`。
    ///
    /// 四条容易写错的：
    /// * **它是唯一出口不是液体的机器**：成品进 4×4 输出格，1×2 格；
    /// * **料在开始时一次扣掉**（B§3.2）：中途存档 / 拆机 = 这一杯作废、料不退；
    /// * **两种失败分开**（照 G§3.4）：料不对（没瓶 / 不是浆 / 混了两种 / 浆不够 / 水不对 / 水不够）
    ///   → 按钮照亮，按下去**干烧 2.50 s**；机器没准备好（输出满 / 缺电 / 水太脏）→ 直接锁；
    /// * **连续萃取**要 2 个化学模块，开着时只有五种停法（B§3.8）。
    /// </summary>
    internal static class Brewer
    {
        internal const string ItemId = "cc_brewer";

        private const string SlotAtlas = "Items/water_container4";
        private const string SlotSprite = "xl";
        private const int OutputWidth = 4;
        private const int OutputHeight = 4;

        private static readonly Color NormalColor = MachineryStyle.BODY_TEXT;
        private static readonly Color WarnColor = MachineryStyle.PROGRESS_FILL_WARNING;

        private static readonly Dictionary<GameItem, BrewRun> runs = new Dictionary<GameItem, BrewRun>();

        internal static BrewRun RunFor(GameItem machine)
        {
            if (machine == null)
            {
                return null;
            }
            BrewRun run;
            return runs.TryGetValue(machine, out run) ? run : null;
        }

        /// <summary>物品工厂（B§2）。槽位顺序 0 电池 / 1 模块 / 2 浆瓶 / 3 水箱 / 4 输出。</summary>
        internal static GameItem Create()
        {
            GameSlotInventory battery = new GameSlotInventory();
            GameSlotInventory pulp = new GameSlotInventory();
            GameSlotInventory water = new GameSlotInventory();
            GameGridInventory bay = Modules.CreateBay();
            GameGridInventory output = new GameGridInventory(OutputWidth, OutputHeight);

            SetupContainerSlot(pulp, false);
            SetupContainerSlot(water, true);

            MachineryText pulpText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.pulp"), "—"));
            MachineryText leftText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.left"), "0 ml"));
            MachineryText shareText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.share"), "0 %"));
            MachineryText drawText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.draw"), "0 ml"));
            MachineryText doseCaption = Lower(new MachineryText(Text.Get("cc.panel.brewer.dose")));
            // 剂量和水量都用四个按钮（2026-12-01 玩家：滑条不好用，照磨豆机那样）：
            // 剂量步长 0.1、量程 0.1–20；水量步长 1、量程 80–100。
            MachineryButton minusBig = new MachineryButton("-0.5", null, 24);
            MachineryButton minusSmall = new MachineryButton("-0.1", null, 24);
            MachineryButton plusSmall = new MachineryButton("+0.1", null, 24);
            MachineryButton plusBig = new MachineryButton("+0.5", null, 24);
            MachineryText doseValue = Lower(new MachineryText());
            MachineryText cupText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.cup"), "0 ml"));
            MachineryText waterQuality = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.water"), "—"));
            MachineryText waterCaption = Lower(new MachineryText(Text.Get("cc.panel.brewer.water_amount")));
            MachineryButton waterMinusBig = new MachineryButton("-10", null, 24);
            MachineryButton waterMinusSmall = new MachineryButton("-1", null, 24);
            MachineryButton waterPlusSmall = new MachineryButton("+1", null, 24);
            MachineryButton waterPlusBig = new MachineryButton("+10", null, 24);
            MachineryText waterValue = Lower(new MachineryText());
            MachineryText extractText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.extract"), "—"));
            MachineryText estimateText = Lower(MachineryText.Status(Text.Get("cc.panel.brewer.estimate"), "—"));
            MachineryText progressCaption = Lower(new MachineryText(Text.Get("cc.panel.brewer.progress")));
            MachineryProgressBar progress = new MachineryProgressBar(0f);
            MachineryButton brewButton = new MachineryButton(Text.Get("cc.panel.brewer.brew"));
            MachineryButton continuousButton = new MachineryButton(Text.Get("cc.panel.brewer.continuous"));
            IndicatorElement continuousLamp = new IndicatorElement()
                .SetColor(IndicatorElement.IndicatorColor.Green);
            MachineryText lineText = Lower(new MachineryText());

            MachineryStack doseButtons = MachineryStack.Horizontal(minusBig, minusSmall, plusSmall, plusBig);
            doseButtons.gap = 2;
            doseButtons.Validate();

            MachineryStack waterButtons = MachineryStack.Horizontal(
                waterMinusBig, waterMinusSmall, waterPlusSmall, waterPlusBig);
            waterButtons.gap = 2;
            waterButtons.Validate();

            MachineryStack continuousRow = MachineryStack.Horizontal(continuousButton, continuousLamp);
            continuousRow.gap = 4;
            continuousRow.Validate();

            // 控制区分成两块并排（2026-11-30，玩家反馈面板太高）：
            // 原来 23 个控件竖成一列，面板高度近 500 px，比槽位区高出一倍多。
            // 拆成「料与剂量」「水与结果」两栏后，面板高度由 4×4 输出格决定（约 200 px），
            // 宽度只多一列。2026-12-02 两栏高度差 200 px（左矮右高），把「萃出」「预估」
            // 挪到左栏剂量值下面：左边是「放料 → 拨剂量 → 这杯萃出多少、值多少」，
            // 右边是「水质 → 水量 → 进度 → 按钮」。K-116。
            MachineryStack recipeColumn = MachineryStack.Vertical(
                pulpText, leftText, shareText, drawText, cupText,
                doseCaption, doseButtons, doseValue, extractText, estimateText);
            recipeColumn.gap = 4;
            recipeColumn.Validate();

            MachineryStack brewColumn = MachineryStack.Vertical(
                waterQuality, waterCaption, waterButtons, waterValue,
                progressCaption, progress, brewButton, continuousRow, lineText);
            brewColumn.gap = 4;
            brewColumn.Validate();

            PixelWindow window = MachineHelper.CreateMachineryWindow(
                true,
                MachineHelper.PowerPanel(battery),
                MachineHelper.Panel(Text.Get("cc.panel.module"), bay, "module"),
                MachineHelper.Panel(Text.Get("cc.panel.brewer.pulp_slot"), pulp, "container"),
                MachineHelper.Panel(Text.Get("cc.panel.brewer.water_slot"), water, "container"),
                MachineHelper.Panel(Text.Get("cc.panel.brewer.output"), output, "output"),
                MachineHelper.Panel(null, recipeColumn, "control"),
                MachineHelper.Panel(null, brewColumn, "brew"));

            GameItem machine = ItemDirectory.CreateEmptyItem(ItemId)
                .SetContentWindow(window)
                .SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, "cc_brewer");

            machine.name = Text.Get("cc.machine.cc_brewer.name");
            machine.shortDescription = Text.Get("cc.machine.cc_brewer.short");
            machine.flavorText = Text.Get("cc.machine.cc_brewer.flavor");
            // 原价；套件发的那台打「破旧」（−75 %）后剩 300。
            machine.unitValue = Balance.CostBrewer;
            machine.SetGameItemType("MACHINE");
            machine.EnableTag("CONTAINER_TAG");
            machine.ModifyTag(MachineHelper.MODULE_UPGRADE_STAGE_INT, state =>
                state.Enable().SetInt(Balance.ModuleUpgradeStageLocked));
            MachineHelper.SetupBatterySlot(battery, machine);
            AudioHelper.InitSmallMachine(machine);

            BrewRun run = new BrewRun(machine, bay, pulp, water, battery, output,
                pulpText, leftText, shareText, drawText,
                minusBig, minusSmall, plusSmall, plusBig, doseValue, cupText, waterQuality,
                waterMinusBig, waterMinusSmall, waterPlusSmall, waterPlusBig, waterValue,
                extractText, estimateText,
                progress, brewButton, continuousButton, continuousLamp, lineText,
                doseButtons, waterButtons, continuousRow);
            runs[machine] = run;

            Modules.Setup(bay, machine, run.OnModulesChanged);
            pulp.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            pulp.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            water.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnWaterSlotChanged();
            water.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            battery.onSlotAddItemEndFunc += (item, inventory, slot) => run.Refresh();
            battery.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.Refresh();
            output.onSlotAddItemEndFunc += (item, inventory, slot) => run.Refresh();
            output.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.Refresh();

            minusBig.SetCallback(() => run.NudgeDose(-0.5f));
            minusSmall.SetCallback(() => run.NudgeDose(-0.1f));
            plusSmall.SetCallback(() => run.NudgeDose(0.1f));
            plusBig.SetCallback(() => run.NudgeDose(0.5f));
            waterMinusBig.SetCallback(() => run.NudgeWater(-10));
            waterMinusSmall.SetCallback(() => run.NudgeWater(-1));
            waterPlusSmall.SetCallback(() => run.NudgeWater(1));
            waterPlusBig.SetCallback(() => run.NudgeWater(10));
            brewButton.SetCallback(run.Press);
            continuousButton.SetCallback(run.ToggleContinuous);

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

        private static MachineryText Lower(MachineryText text)
        {
            return text.SetUppercase(false);
        }

        private static void SetupContainerSlot(GameSlotInventory slot, bool water)
        {
            slot.mayInventoryAddItemFunc = (item, inventory) =>
                item != null
                && GeneralHelper.IsItemOwned(item)
                && item.IsTag("LIQUID_CONTAINER_TAG");
            slot.SetBackgroundFadeSprite(SlotAtlas, SlotSprite);
            if (water)
            {
                slot.slotPriorityFunc = (item, inventory, marker) => 5;
            }
        }

        // ── 一台机器的状态 ───────────────────────────────────────────

        internal sealed class BrewRun
        {
            private const int RoundTolerance = 20;

            private readonly GameItem machine;
            private readonly GameGridInventory bay;
            private readonly GameSlotInventory pulpSlot;
            private readonly GameSlotInventory waterSlot;
            private readonly GameSlotInventory battery;
            private readonly GameGridInventory output;

            private readonly MachineryText pulpText;
            private readonly MachineryText leftText;
            private readonly MachineryText shareText;
            private readonly MachineryText drawText;
            private readonly MachineryButton minusBig;
            private readonly MachineryButton minusSmall;
            private readonly MachineryButton plusSmall;
            private readonly MachineryButton plusBig;
            private readonly MachineryText doseValue;
            private readonly MachineryText cupText;
            private readonly MachineryText waterQuality;
            private readonly MachineryButton waterMinusBig;
            private readonly MachineryButton waterMinusSmall;
            private readonly MachineryButton waterPlusSmall;
            private readonly MachineryButton waterPlusBig;
            private readonly MachineryText waterValue;
            private readonly MachineryText extractText;
            private readonly MachineryText estimateText;
            private readonly MachineryProgressBar progress;
            private readonly MachineryButton brewButton;
            private readonly MachineryButton continuousButton;
            private readonly IndicatorElement continuousLamp;
            private readonly MachineryText lineText;
            /// <summary>剂量四键 / 水量四键 / 连续键+灯：没解锁时整排藏掉（K-121）。</summary>
            private readonly MachineryStack doseRow;
            private readonly MachineryStack waterRow;
            private readonly MachineryStack continuousRow;
            private readonly BrewAudio audio = new BrewAudio();

            private float doseMl = Balance.UngroundDoseMl;
            private int waterMl = Balance.WaterDefaultMl;
            private bool continuous;

            /// <summary>预估行是否解锁（≥ <c>BrewInfoModules</c> 个化学模块）。由 <c>Refresh</c> 写。</summary>
            private bool infoUnlocked;

            private bool running;
            private bool idleOnly;
            private bool stopping;
            private bool loopStarted;
            private float elapsed;
            private float gapLeft;
            private float nextRefresh;
            private int cupIndex;
            private int cupsMade;
            private string message;
            private bool messageWarn;

            /// <summary>这一杯从浆瓶里实际扣走的成分。</summary>
            private readonly Coffee.Cup cup = new Coffee.Cup();
            /// <summary>这一杯从水箱抽走的成分（含杂质），退款时按原样还回去（K-120）。</summary>
            private readonly List<string> cupWaterIds = new List<string>();
            private readonly List<int> cupWaterPartUnits = new List<int>();
            private int cupPulpUnits;
            private int cupTotalUnits;
            private float cupQuality;
            private int cupPrice;
            private int cupRoast;

            private string lastLine;
            private bool lastLineWarn;
            private GameItem lastDirtyBottle;

            internal bool IsRunning => running;

            internal bool Continuous => continuous;

            internal float DoseMl => doseMl;

            internal int CupsMade => cupsMade;

            internal BrewRun(GameItem machine, GameGridInventory bay, GameSlotInventory pulpSlot,
                GameSlotInventory waterSlot, GameSlotInventory battery, GameGridInventory output,
                MachineryText pulpText, MachineryText leftText,
                MachineryText shareText, MachineryText drawText,
                MachineryButton minusBig, MachineryButton minusSmall,
                MachineryButton plusSmall, MachineryButton plusBig,
                MachineryText doseValue, MachineryText cupText, MachineryText waterQuality,
                MachineryButton waterMinusBig, MachineryButton waterMinusSmall,
                MachineryButton waterPlusSmall, MachineryButton waterPlusBig,
                MachineryText waterValue, MachineryText extractText,
                MachineryText estimateText,
                MachineryProgressBar progress, MachineryButton brewButton,
                MachineryButton continuousButton, IndicatorElement continuousLamp,
                MachineryText lineText,
                MachineryStack doseRow, MachineryStack waterRow, MachineryStack continuousRow)
            {
                this.machine = machine;
                this.bay = bay;
                this.pulpSlot = pulpSlot;
                this.waterSlot = waterSlot;
                this.battery = battery;
                this.output = output;
                this.pulpText = pulpText;
                this.leftText = leftText;
                this.shareText = shareText;
                this.drawText = drawText;
                this.minusBig = minusBig;
                this.minusSmall = minusSmall;
                this.plusSmall = plusSmall;
                this.plusBig = plusBig;
                this.doseValue = doseValue;
                this.cupText = cupText;
                this.waterQuality = waterQuality;
                this.waterMinusBig = waterMinusBig;
                this.waterMinusSmall = waterMinusSmall;
                this.waterPlusSmall = waterPlusSmall;
                this.waterPlusBig = waterPlusBig;
                this.waterValue = waterValue;
                this.extractText = extractText;
                this.estimateText = estimateText;
                this.progress = progress;
                this.brewButton = brewButton;
                this.continuousButton = continuousButton;
                this.continuousLamp = continuousLamp;
                this.lineText = lineText;
                this.doseRow = doseRow;
                this.waterRow = waterRow;
                this.continuousRow = continuousRow;

                doseMl = Tags.GetFloat(machine, Tags.PulpSetting);
                if (doseMl <= 0f)
                {
                    doseMl = Balance.UngroundDoseMl;
                }
                waterMl = Tags.GetInt(machine, Tags.WaterSetting);
                if (waterMl < Balance.WaterMinMl || waterMl > Balance.WaterMaxMl)
                {
                    waterMl = Balance.WaterDefaultMl;
                }
                continuous = Tags.GetInt(machine, Tags.ContinuousBrew) > 0;
            }

            // ── 生命周期 ───────────────────────────────────────────────

            internal void Reset()
            {
                Tick.Remove(Step);
                running = false;
                idleOnly = false;
                stopping = false;
                elapsed = 0f;
                gapLeft = 0f;
                cupsMade = 0;
                cupIndex = 0;
                message = null;
                progress.SetValue(0f);
                pulpSlot.UnlockInv();
                waterSlot.UnlockInv();
                battery.UnlockInv();
                audio.Stop();
            }

            internal void OnSlotChanged()
            {
                if (running)
                {
                    return;
                }
                message = null;
                Refresh();
            }

            internal void OnModulesChanged()
            {
                Refresh();
            }

            /// <summary>往水箱里放水：水质不达标就弹原版的单按钮窗（B§7.2）。</summary>
            internal void OnWaterSlotChanged()
            {
                GameItem bottle = waterSlot.childItem;
                if (!running && bottle != null && bottle != lastDirtyBottle)
                {
                    lastDirtyBottle = bottle;
                    float purity = WaterPurity(bottle);
                    if (purity > 0f && purity < Balance.WaterPurityFloor)
                    {
                        ShowDirty(purity);
                    }
                }
                else if (bottle == null)
                {
                    lastDirtyBottle = null;
                }
                OnSlotChanged();
            }

            private void ShowDirty(float purity)
            {
                try
                {
                    GenericConfirmationUIManager manager = GenericConfirmationUIManager.Instance;
                    if (manager == null)
                    {
                        return;
                    }
                    manager.OpenPanelSingleButton(
                        Text.Get("cc.dialog.dirty_water.body",
                            Mathf.RoundToInt(purity * 100f)),
                        Text.Get("cc.dialog.dirty_water.ok"),
                        () => GenericConfirmationUIManager.Instance.ClosePanel());
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("dirty water popup threw: " + e.Message);
                }
            }

            /// <summary>自检用：直接设一个绝对值（按钮只走 <see cref="NudgeDose"/>）。</summary>
            internal void SetDose(float value)
            {
                if (running)
                {
                    return;
                }
                ApplyDose(value);
                Refresh();
            }

            internal void NudgeDose(float delta)
            {
                if (running)
                {
                    return;
                }
                ApplyDose(doseMl + delta);
                Refresh();
            }

            /// <summary>自检用：直接设一个绝对值（按钮只走 <see cref="NudgeWater"/>）。</summary>
            internal void SetWater(int value)
            {
                if (running)
                {
                    return;
                }
                ApplyWater(value);
                Refresh();
            }

            internal void NudgeWater(int delta)
            {
                if (running || Modules.CountIn(bay) < Balance.BrewWaterModules)
                {
                    Refresh();
                    return;
                }
                ApplyWater(waterMl + delta);
                Refresh();
            }

            private void ApplyWater(int value)
            {
                int step = Mathf.Max(1, Balance.WaterStepMl);
                int next = Mathf.RoundToInt(value / (float)step) * step;
                if (next < Balance.WaterMinMl)
                {
                    next = Balance.WaterMinMl;
                }
                if (next > Balance.WaterMaxMl)
                {
                    next = Balance.WaterMaxMl;
                }
                waterMl = next;
                Tags.SetInt(machine, Tags.WaterSetting, waterMl);
            }

            private void ApplyDose(float value)
            {
                float min = DoseMin();
                float max = DoseMax();
                float next = Mathf.Round(value / Balance.DoseStepMl) * Balance.DoseStepMl;
                if (next < min)
                {
                    next = min;
                }
                if (next > max)
                {
                    next = max;
                }
                doseMl = next;
                Tags.SetFloat(machine, Tags.PulpSetting, doseMl);
            }

            internal void ToggleContinuous()
            {
                if (running || Modules.CountIn(bay) < Balance.BrewContinuousModules)
                {
                    return;
                }
                continuous = !continuous;
                Tags.SetInt(machine, Tags.ContinuousBrew, continuous ? 1 : 0);
                Refresh();
            }

            internal void Press()
            {
                if (running)
                {
                    if (continuous && !idleOnly)
                    {
                        RequestStop();
                    }
                    return;
                }
                Start();
            }

            private void RequestStop()
            {
                stopping = true;
                if (gapLeft > 0f)
                {
                    EndBatch("stopped");
                    return;
                }
                message = Text.Get("cc.status.brewer.stopping");
                messageWarn = false;
                Refresh();
            }

            // ── 判定 ───────────────────────────────────────────────────

            internal string Problem()
            {
                if (!output.HasFreeCell())
                {
                    return Text.Get("cc.status.brewer.output_full");
                }
                GameItem water = waterSlot.childItem;
                if (water != null)
                {
                    float purity = WaterPurity(water);
                    if (Liquids.AmountOf(water, "water") > 0 && purity < Balance.WaterPurityFloor)
                    {
                        return Text.Get("cc.status.brewer.dirty", Mathf.RoundToInt(purity * 100f));
                    }
                }
                GameItem cell = battery.childItem;
                if (cell == null)
                {
                    return Text.Get("cc.tooltip.brewer.no_power", Balance.PowerBrew);
                }
                bool enough;
                try
                {
                    enough = PowerHelper.CanDrawPowerSource(cell, Balance.PowerBrew);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("CanDrawPowerSource threw: " + e.Message);
                    enough = false;
                }
                return enough ? null : Text.Get("cc.tooltip.brewer.no_power", Balance.PowerBrew);
            }

            /// <summary>「料不对」——按钮照亮，按下去干烧 2.50 s（B§3.4）。</summary>
            internal string IdleReason()
            {
                GameItem pulp = pulpSlot.childItem;
                if (pulp == null)
                {
                    return Text.Get("cc.status.brewer.no_bottle");
                }
                if (Liquids.TotalAmount(pulp) <= 0)
                {
                    return Text.Get("cc.status.brewer.no_bottle");
                }
                int kinds = RoastKindCount(pulp);
                if (kinds == 0)
                {
                    return Text.Get("cc.status.brewer.not_pulp");
                }
                if (kinds > 1)
                {
                    return Text.Get("cc.status.brewer.mixed");
                }
                float pulpMl = PulpMl(pulp);
                if (pulpMl < Balance.BrewMinPulpMl)
                {
                    return Text.Get("cc.status.brewer.too_little", Text.Decimal1(Balance.BrewMinPulpMl));
                }
                GameItem water = waterSlot.childItem;
                if (water == null || Liquids.AmountOf(water, "water") <= 0)
                {
                    return Text.Get("cc.status.brewer.no_water");
                }
                if (!WaterIsDominant(water))
                {
                    return Text.Get("cc.status.brewer.not_water");
                }
                int need = WaterNeed();
                int have = Liquids.AmountOf(water, "water");
                if (have < need)
                {
                    return Text.Get("cc.status.brewer.water_short",
                        Text.Decimal1(Liquids.Ml(have)), Text.Decimal1(Liquids.Ml(need)));
                }
                return null;
            }

            /// <summary>BrewSeconds 干烧（B§3.4）：不扣电、不扣料、不锁槽。</summary>
            private void StartIdle(string reason)
            {
                message = reason;
                messageWarn = true;
                running = true;
                idleOnly = true;
                elapsed = 0f;
                progress.SetValue(0f);
                brewButton.SetText(Text.Get("cc.panel.brewer.stop"));
                brewButton.SetDisabled(true);
                brewButton.SetDescription(null);
                SetLine(reason, true);
                Tick.Add(Step);
                audio.Empty();
                CoffeeCraftMod.Log.Log("brew idle: " + reason);
            }

            private void Start()
            {
                string problem = Problem();
                if (problem != null)
                {
                    message = problem;
                    messageWarn = true;
                    Refresh();
                    CoffeeCraftMod.Log.Log("brewer refused: " + problem);
                    return;
                }
                string idle = IdleReason();
                if (idle != null)
                {
                    StartIdle(idle);
                    return;
                }
                BeginCup();
            }

            // ── 一杯 ───────────────────────────────────────────────────

            /// <summary>开始一杯：扣电 → 扣料 → 扣水 → 算分（B§3.2 / §4.2.1）。</summary>
            private bool BeginCup()
            {
                GameItem pulp = pulpSlot.childItem;
                GameItem water = waterSlot.childItem;
                if (pulp == null || water == null)
                {
                    return false;
                }

                int roast = Liquids.RoastLevelOf(pulp);
                if (roast < 0)
                {
                    return false;
                }
                float share = ShareOf(pulp);
                if (share <= 0f)
                {
                    return false;
                }

                float pulpMlNow = PulpMl(pulp);
                float dMax = Math.Min(pulpMlNow, Balance.BrewMaxPulpMl);
                float d = Math.Min(Math.Max(doseMl, DoseMin()), dMax);
                int takeUnits = Liquids.Ul(d / share);
                int bottleTotal = Liquids.TotalAmount(pulp);
                if (takeUnits > bottleTotal)
                {
                    takeUnits = bottleTotal;
                }
                int need = WaterNeed();
                int have = Liquids.AmountOf(water, "water");
                if (have < need)
                {
                    return false;
                }

                GameItem cell = battery.childItem;
                bool drawn;
                try
                {
                    drawn = PowerHelper.DrawPowerSource(cell, Balance.PowerBrew);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Error("DrawPowerSource threw: " + e.GetType().Name + ": " + e.Message);
                    drawn = false;
                }
                if (!drawn)
                {
                    message = Text.Get("cc.tooltip.brewer.no_power", Balance.PowerBrew);
                    messageWarn = true;
                    Refresh();
                    return false;
                }

                float purity = WaterPurity(water);

                // 等比舀出：每种液体按瓶内比例一起走（B§4.2.1）。
                cup.Ids.Clear();
                cup.Units.Clear();
                cupPulpUnits = 0;
                cupTotalUnits = 0;
                List<string> ids = new List<string>();
                List<int> units = new List<int>();
                CollectParts(pulp, ids, units);

                int moved = 0;
                for (int i = 0; i < ids.Count; i++)
                {
                    int want = (int)((long)units[i] * takeUnits / bottleTotal);
                    if (want <= 0)
                    {
                        continue;
                    }
                    if (want > units[i])
                    {
                        want = units[i];
                    }
                    PartStateRemove(pulp, Liquid.GetCurrentPartFromId(ids[i]), want);
                    cup.Add(ids[i], want);
                    moved += want;
                    if (IsRoastPulp(ids[i]))
                    {
                        cupPulpUnits += want;
                    }
                }
                cupTotalUnits = moved;
                float cupCaffeineMl = Liquids.Ml(cup.UnitsOf("caffeine"));

                // 水：按比例抽（和水培机的 WaterHelper.RemoveMl 同一个思路），杂质跟着一起走，
                // 所以瓶里水质不会越用越差（2026-12-02，K-120）。
                // 面板设定的是 W ml「水」，按比例要倒出的液体是 W / purity，多出来的是杂质。
                cupWaterIds.Clear();
                cupWaterPartUnits.Clear();
                int waterTotal = Liquids.TotalAmount(water);
                int waterTake = purity > 0f ? (int)Math.Ceiling(need / purity) : need;
                if (waterTake > waterTotal)
                {
                    waterTake = waterTotal;
                }
                List<string> wIds = new List<string>();
                List<int> wUnits = new List<int>();
                CollectParts(water, wIds, wUnits);
                int waterMoved = 0;
                for (int i = 0; i < wIds.Count; i++)
                {
                    int want = (int)((long)wUnits[i] * waterTake / waterTotal);
                    if (want <= 0)
                    {
                        continue;
                    }
                    if (want > wUnits[i])
                    {
                        want = wUnits[i];
                    }
                    PartStateRemove(water, Liquid.GetCurrentPartFromId(wIds[i]), want);
                    cup.Add(wIds[i], want);
                    cupWaterIds.Add(wIds[i]);
                    cupWaterPartUnits.Add(want);
                    waterMoved += want;
                }

                float actualPulpMl = Liquids.Ml(cupPulpUnits);
                float actualTotalMl = Liquids.Ml(cupTotalUnits) + Liquids.Ml(waterMoved);
                float extractRate = Balance.WaterPerPulp * actualPulpMl <= 0f
                    ? 0f
                    : Liquids.Ml(need) / (Balance.WaterPerPulp * actualPulpMl);
                if (extractRate > 1f)
                {
                    extractRate = 1f;
                }
                float extracted = actualPulpMl * extractRate;

                int grind = Tags.GetInt(pulp, Tags.Grind);
                bool grounded = grind > 0;
                float s1 = Coffee.GrindScore(roast, grind, grounded);
                float s2 = Coffee.DoseScore(roast, extracted, grounded);
                float s3 = Coffee.WaterScore(purity);
                float conc = Coffee.ConcentrationFactor(actualPulpMl, actualTotalMl);
                cupQuality = Coffee.Quality(s1, s2, s3, conc);
                cupPrice = Coffee.PriceOf(extracted, cupCaffeineMl, cupQuality);
                cupRoast = roast;

                message = null;
                messageWarn = false;
                running = true;
                idleOnly = false;
                stopping = false;
                loopStarted = false;
                elapsed = 0f;
                gapLeft = 0f;
                // 新一批的第一杯：把上一批的「已出 N 杯」清零。`EndBatch` 只清 cupIndex，
                // 不清 cupsMade；不在这里清，连续模式第二茬会从旧数字接着数（K-124）。
                if (cupIndex == 0)
                {
                    cupsMade = 0;
                }
                cupIndex++;
                nextRefresh = 0f;
                progress.SetValue(0f);
                pulpSlot.LockInv();
                waterSlot.LockInv();
                battery.LockInv();
                brewButton.SetDisabled(false);
                brewButton.SetDescription(null);
                brewButton.SetText(continuous ? Text.Get("cc.panel.brewer.stop") : Text.Get("cc.panel.brewer.brew"));
                Tick.Add(Step);

                // 连续模式只在第一杯打起转音，之后泵声一直连着（K-101）。
                if (!continuous || cupIndex == 1)
                {
                    audio.Begin();
                }
                SetLine(Text.Get("cc.status.brewer.remain", Text.Decimal2(Balance.BrewSeconds)), false);
                CoffeeCraftMod.Log.Log("brew start: roast=" + roast + " grind=" + grind
                    + " dose=" + Text.Decimal2(d) + " ml water=" + Text.Decimal1(Liquids.Ml(need))
                    + " ml purity=" + Mathf.RoundToInt(purity * 100f) + " %"
                    + " share=" + Text.Decimal2(share)
                    + " taken=" + cupTotalUnits + " pulp=" + cupPulpUnits
                    + " Q=" + Text.Decimal1(cupQuality) + " price=" + cupPrice);
                Refresh();
                return true;
            }

            private void Step(float dt)
            {
                if (!running)
                {
                    Tick.Remove(Step);
                    return;
                }
                if (idleOnly)
                {
                    elapsed += dt;
                    if (elapsed >= Balance.BrewSeconds)
                    {
                        FinishIdle();
                    }
                    return;
                }
                if (gapLeft > 0f)
                {
                    gapLeft -= dt;
                    if (gapLeft <= 0f)
                    {
                        gapLeft = 0f;
                        if (CanStartNext())
                        {
                            BeginCup();
                        }
                        else
                        {
                            EndBatch("materials");
                        }
                    }
                    return;
                }

                elapsed += dt;
                // 起转音播完再接泵声（D§6.5 的 +0.27 s）。M3 落地时漏了这一句，
                // 结果 brewer_run 一次都没响过，咖啡机只剩「咔」一声——2026-12-01 玩家发现。
                if (!loopStarted && elapsed >= Balance.BrewLoopDelaySeconds)
                {
                    loopStarted = true;
                    audio.StartLoop(continuous);
                }
                progress.SetValue(elapsed / Balance.BrewSeconds);
                nextRefresh -= dt;
                if (nextRefresh <= 0f)
                {
                    nextRefresh = 0.1f;
                    float remain = Balance.BrewSeconds - elapsed;
                    SetLine(Text.Get("cc.status.brewer.remain",
                        Text.Decimal2(remain < 0f ? 0f : remain)), false);
                }
                if (elapsed >= Balance.BrewSeconds)
                {
                    FinishCup();
                }
            }

            private bool CanStartNext()
            {
                return Problem() == null && IdleReason() == null;
            }

            private void FinishCup()
            {
                GameItem item = Coffee.Create(cup, cupRoast, cupQuality, cupPrice);
                int leftover = GraphUtils.TryAcceptAll(output, item);
                if (leftover > 0)
                {
                    item.Destroy();
                    RefundCup();
                    message = Text.Get("cc.status.brewer.refund");
                    messageWarn = true;
                    EndBatch("output");
                    return;
                }

                cupsMade++;
                bool continuing = continuous && !stopping && CanStartNext();
                // 连续萃取不点结束就不会停，所以杯间不叮：只在整批结束（或料没了）时响一次（K-101）。
                if (!continuing)
                {
                    audio.PlayDone();
                }
                message = Text.Get("cc.status.brewer.done",
                    Text.Decimal1(cupQuality), cupPrice);
                messageWarn = false;

                if (continuing)
                {
                    gapLeft = Balance.BrewGapSeconds;
                    // 连续模式不停：杯间那 0.6 s 泵声继续转，听感才是「一直萃取」（K-101）。
                    progress.SetValue(0f);
                    SetLine(Text.Get("cc.status.brewer.cups", cupsMade), false);
                    Refresh();
                    return;
                }
                EndBatch(stopping ? "stopped" : "done");
            }

            /// <summary>输出格真放失败：把这一杯的料倒回原瓶（B§3.6，不退电）。</summary>
            private void RefundCup()
            {
                try
                {
                    GameItem pulp = pulpSlot.childItem;
                    GameItem water = waterSlot.childItem;
                    if (pulp != null)
                    {
                        for (int i = 0; i < cup.Ids.Count; i++)
                        {
                            // 水侧成分（含杂质）按 cupWaterIds 还回水箱，剩下的是浆（K-120）。
                            int fromWater = 0;
                            for (int k = 0; k < cupWaterIds.Count; k++)
                            {
                                if (cupWaterIds[k] == cup.Ids[i])
                                {
                                    fromWater += cupWaterPartUnits[k];
                                }
                            }
                            int toPulp = cup.Units[i] - fromWater;
                            if (toPulp > 0)
                            {
                                WaterHelper.AddLiquid(pulp, cup.Ids[i], toPulp);
                            }
                        }
                    }
                    if (water != null)
                    {
                        for (int i = 0; i < cupWaterIds.Count; i++)
                        {
                            WaterHelper.AddLiquid(water, cupWaterIds[i], cupWaterPartUnits[i]);
                        }
                    }
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("refund after output full threw: " + e.Message);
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
                Refresh();
            }

            private void EndBatch(string reason)
            {
                Tick.Remove(Step);
                running = false;
                idleOnly = false;
                stopping = false;
                elapsed = 0f;
                gapLeft = 0f;
                audio.Stop();
                pulpSlot.UnlockInv();
                waterSlot.UnlockInv();
                battery.UnlockInv();
                progress.SetValue(0f);
                CoffeeCraftMod.Log.Log("brew batch end: reason=" + reason + " cups=" + cupsMade);
                cupIndex = 0;
                Refresh();
            }

            // ── 面板 ───────────────────────────────────────────────────

            internal void Refresh()
            {
                int modules = Modules.CountIn(bay);
                // 四级梯度（2026-12-02 玩家定，A§2.3）：1 剂量 / 2 水量 / 3 面板信息 / 4 连续。
                // 0 个模块照样能萃：剂量固定在默认值、水量固定 90、预估只写「—」。
                bool doseUnlocked = modules >= Balance.BrewDoseModules;
                bool waterUnlocked = modules >= Balance.BrewWaterModules;
                infoUnlocked = modules >= Balance.BrewInfoModules;
                bool continuousUnlocked = modules >= Balance.BrewContinuousModules;
                if (!continuousUnlocked && continuous)
                {
                    continuous = false;
                    Tags.SetInt(machine, Tags.ContinuousBrew, 0);
                }
                if (!doseUnlocked)
                {
                    doseMl = Balance.UngroundDoseMl;
                }
                if (!waterUnlocked)
                {
                    waterMl = Balance.WaterDefaultMl;
                }


                // 锁定的三处**藏起来**，不是灰掉（K-121，照原版加热板 0/1 个模组时的 ±）：
                // 剂量四键、水量四键、连续键 + 灯。三行的读数（「18.50 ml · 每杯」「90 ml」）留着——
                // 和加热板「目标温度 99°C」一样：值还在，只是没有东西可拨。
                // `SetDisabled` 只留给「暂时不能用」（运行中、到量程边界）。
                Ui.Show(doseRow, doseUnlocked);
                Ui.Show(waterRow, waterUnlocked);
                Ui.Show(continuousRow, continuousUnlocked);

                GameItem pulp = pulpSlot.childItem;
                float dMin = DoseMin();
                float dMax = DoseMax();
                if (doseMl < dMin)
                {
                    doseMl = dMin;
                }
                if (doseMl > dMax)
                {
                    doseMl = dMax;
                }
                if (dMax <= dMin)
                {
                    dMax = dMin + Balance.DoseStepMl;
                }
                // 到边界就把那个方向的两个按钮灰掉，玩家一眼知道还能不能加。
                bool doseLocked = running || pulp == null || !doseUnlocked;
                minusBig.SetDisabled(doseLocked || doseMl <= dMin + 0.0001f);
                minusSmall.SetDisabled(doseLocked || doseMl <= dMin + 0.0001f);
                plusSmall.SetDisabled(doseLocked || doseMl >= dMax - 0.0001f);
                plusBig.SetDisabled(doseLocked || doseMl >= dMax - 0.0001f);
                doseValue.SetText(Text.Get("cc.panel.brewer.dose_value",
                    Text.Decimal2(doseMl), Text.Get("cc.panel.brewer.dose_hint")));

                // 水量也是四个按钮：到 80 / 100 把该方向两个灰掉（和剂量那排同一个约定）。
                bool waterLocked = running || !waterUnlocked;
                waterMinusBig.SetDisabled(waterLocked || waterMl <= Balance.WaterMinMl);
                waterMinusSmall.SetDisabled(waterLocked || waterMl <= Balance.WaterMinMl);
                waterPlusSmall.SetDisabled(waterLocked || waterMl >= Balance.WaterMaxMl);
                waterPlusBig.SetDisabled(waterLocked || waterMl >= Balance.WaterMaxMl);

                continuousButton.SetDisabled(running || !continuousUnlocked);
                // 锁定状态不挂悬停：按钮已经藏了（K-121），下一级提示由机器悬停的红字说，
                // 见 MachineTooltips.NextBrewerUpgrade。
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
                    brewButton.SetText(continuous ? Text.Get("cc.panel.brewer.stop")
                        : Text.Get("cc.panel.brewer.brew"));
                    brewButton.SetDisabled(!continuous || idleOnly);
                    brewButton.SetDescription(null);
                    if (idleOnly && message != null)
                    {
                        SetLine(message, true);
                    }
                    return;
                }

                brewButton.SetText(Text.Get("cc.panel.brewer.brew"));
                string problem = Problem();
                brewButton.SetDisabled(problem != null);
                brewButton.SetDescription(problem);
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
                    string idle = IdleReason();
                    SetLine(idle ?? ReadyLine(), idle != null);
                }
            }

            private void UpdateReadings()
            {
                GameItem pulp = pulpSlot.childItem;
                int roast = Liquids.RoastLevelOf(pulp);
                int grind = Tags.GetInt(pulp, Tags.Grind);
                string state;
                if (roast < 0)
                {
                    // 没有单一烘焙档：空瓶说「空」，混了两种浆说「混合」。
                    // 原来这里硬套「— · 未研磨」，那个破折号在游戏字体里像「一」，读成「浆:一」。
                    state = Text.Get(Liquids.PulpAmount(pulp) <= 0
                        ? "cc.panel.brewer.pulp_empty"
                        : "cc.panel.brewer.pulp_mixed");
                }
                else
                {
                    string name = Text.Get("cc.liquid." + Liquids.RoastIds[roast] + ".name");
                    state = grind > 0
                        ? Text.Get("cc.panel.brewer.grind", name, grind)
                        : Text.Get("cc.panel.brewer.unground", name);
                }
                pulpText.SetStatus(Text.Get("cc.panel.brewer.pulp"), state);
                leftText.SetStatus(Text.Get("cc.panel.brewer.left"),
                    Text.Decimal1(Liquids.Ml(Liquids.PulpAmount(pulp))) + " ml");
                float share = ShareOf(pulp);
                shareText.SetStatus(Text.Get("cc.panel.brewer.share"),
                    Mathf.RoundToInt(share * 100f) + " %");
                float draw = share <= 0f ? 0f : doseMl / share;
                drawText.SetStatus(Text.Get("cc.panel.brewer.draw"), Text.Decimal1(draw) + " ml");

                float waterNow = Mathf.Min(waterMl, Liquids.Ml(Liquids.AmountOf(waterSlot.childItem, "water")));
                cupText.SetStatus(Text.Get("cc.panel.brewer.cup"),
                    Text.Decimal1(draw + waterNow) + " ml");

                GameItem water = waterSlot.childItem;
                float purity = WaterPurity(water);
                waterQuality.SetStatus(Text.Get("cc.panel.brewer.water"),
                    Mathf.RoundToInt(purity * 100f) + " %");

                // 这一杯实际能萃出的量：剂量和水两头夹，和开工时同一条式子
                // （Brew 里是 min(actualPulp, 水量 / WaterPerPulp)）。
                // 2026-12-01：原来这里只夹了瓶内浆量，没夹 doseMl，所以拨剂量时
                // 剂量分 s2 与整行预估一动不动。
                float extracted = Balance.WaterPerPulp <= 0f
                    ? 0f
                    : Mathf.Min(doseMl, waterNow / Balance.WaterPerPulp);
                extractText.SetStatus(Text.Get("cc.panel.brewer.extract"),
                    Text.Decimal1(extracted) + " / " + Text.Decimal1(doseMl) + " ml");

                // 2026-12-02：浓度百分比这一行删了（K-109）。阈值 0.1311 不显示在界面上，
                // 所以「20 %」只会让人以为还有加成，其实 ≥13.11 % 就封顶 ×1.00。
                // 系数本身仍有意义（直接乘在 Q 上），并进下一行「预估」。
                // 2026-12-02：系数挪到水量行（它是水加多了的直接后果），
                // 「推荐 N ml」一并去掉（K-115）。水量行要等 factor 算出来才刷。
                float total = draw + waterNow;
                float factor = Coffee.ConcentrationFactor(doseMl, total);
                waterValue.SetText(Text.Get("cc.panel.brewer.water_value",
                    waterMl, Text.Decimal2(factor)));

                // 这一杯能带走的咖啡因：按比例舀出（§4.2.1），和成杯时同一个比。
                int bottleTotal = Liquids.TotalAmount(pulp);
                float cupCaffeineMl = bottleTotal <= 0
                    ? 0f
                    : Liquids.Ml(Liquids.AmountOf(pulp, "caffeine")) * draw / Liquids.Ml(bottleTotal);

                float s1 = Coffee.GrindScore(roast, grind, grind > 0);
                float s2 = Coffee.DoseScore(roast, extracted, grind > 0);
                float s3 = Coffee.WaterScore(purity);
                float q = Coffee.Quality(s1, s2, s3, factor);
                if (infoUnlocked)
                {
                    estimateText.SetStatus(Text.Get("cc.panel.brewer.estimate"),
                        Text.Get("cc.panel.brewer.estimate_value", Text.Decimal1(q),
                            Coffee.PriceOf(extracted, cupCaffeineMl, q)));
                }
                else
                {
                    // 3 个模块才给「这杯值多少」（K-119）；没解锁时留一个破折号，行高不变。
                    estimateText.SetStatus(Text.Get("cc.panel.brewer.estimate"), "—");
                }
            }

            private string ReadyLine()
            {
                string idle = IdleReason();
                if (idle != null)
                {
                    return idle;
                }
                float share = ShareOf(pulpSlot.childItem);
                float draw = share <= 0f ? 0f : doseMl / share;
                return Text.Get("cc.status.brewer.ready", Text.Decimal1(doseMl));
            }

            private void SetLine(string value, bool warn)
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

            // ── 读数 ───────────────────────────────────────────────────

            private int RoastLevel()
            {
                return Liquids.RoastLevelOf(pulpSlot.childItem);
            }

            internal float DoseMin()
            {
                // 2026-12-01：剂量自由，下限就是 0.1 ml（不再要求「至少一份」）。
                // 注意：不足一份时价格暂时仍按 Q 算（0.1 ml 也能卖近百），价格重构时一起收。
                return Math.Min(Balance.DoseFloorMl, DoseMax());
            }

            internal float DoseMax()
            {
                float pulpMl = PulpMl(pulpSlot.childItem);
                if (pulpMl <= 0f)
                {
                    return Balance.UngroundDoseMl;
                }
                return Math.Min(pulpMl, Balance.BrewMaxPulpMl);
            }

            private int WaterNeed()
            {
                return Liquids.Ul(waterMl);
            }

            private static float PulpMl(GameItem bottle)
            {
                return Liquids.Ml(Liquids.PulpAmount(bottle));
            }

            private static float ShareOf(GameItem bottle)
            {
                int total = Liquids.TotalAmount(bottle);
                if (total <= 0)
                {
                    return 0f;
                }
                return Liquids.PulpAmount(bottle) / (float)total;
            }

            /// <summary>`GetWaterPurity` 是 per-10000，除以 10000 才是 0–1（B§4.1）。</summary>
            internal static float WaterPurity(GameItem bottle)
            {
                if (bottle == null)
                {
                    return 0f;
                }
                return WaterHelper.GetWaterPurity(bottle) / 10000f;
            }

            private static bool WaterIsDominant(GameItem bottle)
            {
                int water = Liquids.AmountOf(bottle, "water");
                if (water <= 0)
                {
                    return false;
                }
                for (int i = 0; i < Liquid.Liquids.Count; i++)
                {
                    Liquid liquid = Liquid.Liquids[i];
                    if (liquid == null || liquid.identifier == "water")
                    {
                        continue;
                    }
                    if (Liquids.AmountOf(bottle, liquid.identifier) > water)
                    {
                        return false;
                    }
                }
                return true;
            }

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

            private static void CollectParts(GameItem container, List<string> ids, List<int> units)
            {
                ids.Clear();
                units.Clear();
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
                        ids.Add(liquid.identifier);
                        units.Add(amount);
                    }
                }
            }

            private static void PartStateRemove(GameItem container, string part, int units)
            {
                if (container == null || part == null || units <= 0)
                {
                    return;
                }
                container.ModifyTag(part, state =>
                {
                    int left = state.GetInt() - units;
                    state.SetInt(left < 0 ? 0 : left);
                });
            }
        }
    }
}

using System;
using System.Collections.Generic;

namespace CoffeeCraft
{
    /// <summary>
    /// 技术验证机 `cc_probe` —— **M0 的探针，不是给玩家玩的东西**。
    ///
    /// 它做两件事：左右两只液体瓶，按一下把左瓶能装的量搬进右瓶，搬的时候进度条走两秒；
    /// 外加一块和三台真机器同款的 4×4 化学模块仓。这两件事就是整套骨架要验证的东西：
    ///
    /// * 模组物品能不能注册出来、能不能建带电池 + 多容器槽的机器窗口（E§7）；
    /// * **化学模块仓能不能建、插进去是否真的锁住**（E§8）——三台真机器共用的那块骨架；
    /// * 自建时钟能不能驱动面板**每帧刷新**（R§3.5）；
    /// * <c>WaterHelper.TransferLiquid</c> 搬完之后瓶子、贴图、读数对不对；
    /// * 搬运动作里把两个槽 <c>LockInv()</c> 住，瓶子和电池拔不走（R§2 的「烘焙中锁槽」）；
    /// * Harmony 的倒浆清标签 postfix（<see cref="PourTags"/>）真的会触发。
    ///
    /// 只用调试菜单生成（F§1 最后一条），不上架、不进网络升级、不出现在任何配方里。
    /// 真机器落地后这个文件留着当测试台；要撤掉的话，删掉 <see cref="CoffeeCraftMod"/> 里
    /// 那一行 <c>directory.Add</c> 就够了。
    /// </summary>
    internal static class ProbeMachine
    {
        internal const string ItemId = "cc_probe";

        /// <summary>每次搬运的耗电。调试机专用，不进附录 A。</summary>
        private const int PowerCost = 4;

        /// <summary>搬运动画时长（现实秒）。调试机专用，不进附录 A。</summary>
        private const float TransferSeconds = 2f;

        private const string SlotAtlas = "Items/water_container4";
        private const string SlotSprite = "xl";

        /// <summary>机器实例 → 运行状态。给自检用（<see cref="ProbeSelfTest"/>），不然它拿不到那个实例。</summary>
        private static readonly Dictionary<GameItem, ProbeRun> runs = new Dictionary<GameItem, ProbeRun>();

        /// <summary>取某台机器的运行状态；不是我们造的机器就返回 null。</summary>
        internal static ProbeRun RunFor(GameItem machine)
        {
            if (machine == null)
            {
                return null;
            }
            ProbeRun run;
            return runs.TryGetValue(machine, out run) ? run : null;
        }

        /// <summary>物品工厂。<c>ModItemDirectory</c> 每造一件都会调这里，所以每次都是全新实例。</summary>
        internal static GameItem Create()
        {
            GameSlotInventory battery = new GameSlotInventory();
            GameSlotInventory left = new GameSlotInventory();
            GameSlotInventory right = new GameSlotInventory();
            GameGridInventory bay = Modules.CreateBay();

            SetupLiquidSlot(left);
            SetupLiquidSlot(right);

            MachineryText volumes = new MachineryText();
            MachineryText status = MachineryText.Status(
                Text.Get("cc.panel.probe.status"), Text.Get("cc.status.probe.idle"));
            MachineryText modules = new MachineryText();
            MachineryText caption = new MachineryText(Text.Get("cc.panel.probe.progress"));
            MachineryProgressBar progress = new MachineryProgressBar(0f);
            MachineryButton transfer = new MachineryButton(Text.Get("cc.panel.probe.transfer"));

            MachineryStack control = MachineryStack.Vertical(volumes, modules, status, caption, progress, transfer);
            control.gap = 6;
            control.Validate();

            PixelWindow window = MachineHelper.CreateMachineryWindow(
                true,
                MachineHelper.PowerPanel(battery),
                MachineHelper.Panel(Text.Get("cc.panel.module"), bay, "module"),
                MachineHelper.Panel(Text.Get("cc.panel.probe.left"), left, "left"),
                MachineHelper.Panel(Text.Get("cc.panel.probe.right"), right, "right"),
                MachineHelper.Panel(Text.Get("cc.panel.probe.control"), control, "control"));

            GameItem machine = ItemDirectory.CreateEmptyItem(ItemId)
                .SetContentWindow(window)
                // 复用原版蒸发器的贴图：这台机器本来就是「照蒸发器抄结构」的产物，
                // 不给它单独画图（附录 D 只认六张图）。
                .SetSpriteAndShape("Items/items_tool2", "evaporator");

            machine.name = Text.Get("cc.probe.name");
            machine.shortDescription = Text.Get("cc.probe.desc");
            machine.flavorText = Text.Get("cc.probe.flavor");
            machine.unitValue = 0L;
            machine.SetGameItemType("MACHINE");
            machine.EnableTag("CONTAINER_TAG");
            // 没有模块仓：写 2 让「模块仓扩建套件」判定为不可升级（A§2.2）。
            machine.ModifyTag(MachineHelper.MODULE_UPGRADE_STAGE_INT, state =>
                state.Enable().SetInt(Balance.ModuleUpgradeStageLocked));
            MachineHelper.SetupBatterySlot(battery, machine);
            AudioHelper.InitSmallMachine(machine);

            ProbeRun run = new ProbeRun(bay, left, right, battery, volumes, modules, status, progress, transfer);
            runs[machine] = run;
            Modules.Setup(bay, machine, run.Refresh);
            left.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            left.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            right.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            right.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            battery.onSlotAddItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            battery.onSlotRemoveItemEndFunc += (item, inventory, slot) => run.OnSlotChanged();
            transfer.SetCallback(run.Start);

            // 读档时旧实例的计时和槽锁不会存下来，重建一次就好。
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

        private static void SetupLiquidSlot(GameSlotInventory slot)
        {
            slot.mayInventoryAddItemFunc = (item, inventory) =>
                item != null && GeneralHelper.IsItemOwned(item) && item.IsTag("LIQUID_CONTAINER_TAG");
            slot.SetBackgroundFadeSprite(SlotAtlas, SlotSprite);
        }

        /// <summary>
        /// 一台机器实例的运行状态。**不是静态的**：每件机器各有一份，
        /// 所以两台并排放着各搬各的，不存在「哪台是当前机器」的问题。
        /// </summary>
        internal sealed class ProbeRun
        {
            private readonly GameGridInventory bay;
            private readonly GameSlotInventory left;
            private readonly GameSlotInventory right;
            private readonly GameSlotInventory battery;
            private readonly MachineryText volumes;
            private readonly MachineryText modules;
            private readonly MachineryText status;
            private readonly MachineryProgressBar progress;
            private readonly MachineryButton button;

            private bool running;
            private float elapsed;

            /// <summary>上一次动作的结果（「已转移 X ml」），不随槽位事件消失。</summary>
            private string message;

            /// <summary>自检用：还在搬吗。</summary>
            internal bool IsRunning => running;

            /// <summary>自检用：左瓶槽锁着吗。</summary>
            internal bool LeftLocked => left != null && (left.IsInsertLocked() || left.IsRemoveLocked());

            /// <summary>自检用：右瓶槽锁着吗。</summary>
            internal bool RightLocked => right != null && (right.IsInsertLocked() || right.IsRemoveLocked());

            internal ProbeRun(GameGridInventory bay, GameSlotInventory left, GameSlotInventory right,
                GameSlotInventory battery, MachineryText volumes, MachineryText modules, MachineryText status,
                MachineryProgressBar progress, MachineryButton button)
            {
                this.bay = bay;
                this.left = left;
                this.right = right;
                this.battery = battery;
                this.volumes = volumes;
                this.modules = modules;
                this.status = status;
                this.progress = progress;
                this.button = button;
            }

            /// <summary>读档 / 重建后回到干净状态：停止计时、解槽锁、进度归零。</summary>
            internal void Reset()
            {
                Tick.Remove(Step);
                running = false;
                elapsed = 0f;
                message = null;
                progress.SetValue(0f);
                left.UnlockInv();
                right.UnlockInv();
            }

            /// <summary>瓶子换了 → 旧的结果信息作废，再重算面板。</summary>
            internal void OnSlotChanged()
            {
                message = null;
                Refresh();
            }

            /// <summary>
            /// 重算面板。槽位事件、模块进出、按钮、搬运结束都会调，所以面板永远跟瓶子一致。
            /// 状态行只显示一条：动作结果 &gt; 当前卡点 &gt; 待机。
            /// </summary>
            internal void Refresh()
            {
                if (modules != null)
                {
                    modules.SetText(Text.Get("cc.panel.modules",
                        Modules.CountIn(bay), Balance.ModuleSlots));
                }
                if (volumes != null)
                {
                    volumes.SetText(Text.Get("cc.panel.probe.volumes",
                        Text.Decimal1(Liquids.Ml(Liquids.TotalAmount(left.childItem))),
                        Text.Decimal1(Liquids.Ml(Liquids.TotalAmount(right.childItem)))));
                }

                if (running)
                {
                    button.SetDisabled(true);
                    button.SetDescription(null);
                    return;
                }

                string problem = Problem();
                button.SetDisabled(problem != null);
                button.SetDescription(problem);
                if (message != null)
                {
                    status.SetStatus(Text.Get("cc.panel.probe.status"), message);
                }
                else
                {
                    status.SetStatus(Text.Get("cc.panel.probe.status"),
                        problem ?? Text.Get("cc.status.probe.idle"));
                }
            }

            /// <summary>现在按下去会卡在哪一步；null = 可以开始。</summary>
            internal string Problem()
            {
                if (left.childItem == null || right.childItem == null)
                {
                    return Text.Get("cc.status.probe.no_bottle");
                }
                if (WaterHelper.GetFreeCapacity(right.childItem) <= 0)
                {
                    return Text.Get("cc.status.probe.blocked");
                }
                if (Liquids.TotalAmount(left.childItem) <= 0)
                {
                    return Text.Get("cc.status.probe.empty");
                }
                GameItem cell = battery.childItem;
                if (cell == null)
                {
                    return Text.Get("cc.status.probe.no_power", PowerCost);
                }
                bool enough;
                try
                {
                    enough = PowerHelper.CanDrawPowerSource(cell, PowerCost);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Warning("CanDrawPowerSource threw: " + e.Message);
                    enough = false;
                }
                return enough ? null : Text.Get("cc.status.probe.no_power", PowerCost);
            }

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
                    Refresh();
                    CoffeeCraftMod.Log.Log("probe refused: " + problem);
                    return;
                }

                GameItem cell = battery.childItem;
                bool drawn;
                try
                {
                    drawn = PowerHelper.DrawPowerSource(cell, PowerCost);
                }
                catch (Exception e)
                {
                    CoffeeCraftMod.Log.Error("DrawPowerSource threw: " + e.GetType().Name + ": " + e.Message);
                    drawn = false;
                }
                if (!drawn)
                {
                    message = Text.Get("cc.status.probe.no_power", PowerCost);
                    Refresh();
                    return;
                }

                message = null;
                running = true;
                elapsed = 0f;
                progress.SetValue(0f);
                left.LockInv();
                right.LockInv();
                status.SetStatus(Text.Get("cc.panel.probe.status"), Text.Get("cc.status.probe.running"));
                button.SetDisabled(true);
                button.SetDescription(null);
                Tick.Add(Step);

                CoffeeCraftMod.Log.Log("probe start: left=" + Liquids.TotalAmount(left.childItem)
                    + " room=" + WaterHelper.GetFreeCapacity(right.childItem));
            }

            private void Step(float dt)
            {
                if (!running)
                {
                    Tick.Remove(Step);
                    return;
                }
                elapsed += dt;
                float p = elapsed / TransferSeconds;
                if (p >= 1f)
                {
                    Finish();
                    return;
                }
                progress.SetValue(p);
            }

            private void Finish()
            {
                Tick.Remove(Step);
                running = false;
                elapsed = 0f;

                GameItem source = left.childItem;
                GameItem target = right.childItem;
                int moved = 0;
                if (source != null && target != null)
                {
                    int before = Liquids.TotalAmount(target);
                    WaterHelper.TransferLiquid(source, target);
                    moved = Liquids.TotalAmount(target) - before;
                    try
                    {
                        SpriteHelper.UpdateWaterContainerSprite(source);
                        SpriteHelper.UpdateWaterContainerSprite(target);
                    }
                    catch (Exception e)
                    {
                        CoffeeCraftMod.Log.Warning("container sprite refresh threw: " + e.Message);
                    }
                }

                left.UnlockInv();
                right.UnlockInv();
                progress.SetValue(0f);

                message = moved > 0
                    ? Text.Get("cc.status.probe.done", Text.Decimal1(Liquids.Ml(moved)))
                    : Text.Get("cc.status.probe.empty");
                CoffeeCraftMod.Log.Log("probe done: moved=" + moved + " (" + Text.Decimal1(Liquids.Ml(moved))
                    + " ml), left now=" + Liquids.TotalAmount(left.childItem)
                    + ", right now=" + Liquids.TotalAmount(right.childItem));

                Refresh();
            }
        }
    }
}

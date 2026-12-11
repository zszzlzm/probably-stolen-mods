using System;

namespace AutoFilterMod
{
    /// <summary>
    /// 自动滤水机的物品悬停提示：耗电（每次运行 2）和电量不足。
    ///
    /// 这台机器是电池机，没有走 `MachineryHelper.InitMachinery`（那会接进原版
    /// 每晚电网耗电那套），所以原版 `CreatePowerInsufficientTooltip` 不会对它生效。
    /// 照 CoffeeCraft 的做法挂 `ModHook.OnCreateTooltipEarly`，只对 af_filter 加行。
    /// </summary>
    internal static class AutoFilterTooltips
    {
        private static readonly RenderHandler.ColorPalette Red = RenderHandler.ColorPalette.LightRed;
        private static readonly RenderHandler.ColorPalette UpgradeCyan = RenderHandler.ColorPalette.LightCyan;

        private static bool hooked;
        private static bool warned;

        internal static void Hook()
        {
            if (hooked)
            {
                return;
            }
            hooked = true;
            ModHook.OnCreateTooltipEarly += AddLines;
        }

        internal static void Unhook()
        {
            if (!hooked)
            {
                return;
            }
            hooked = false;
            ModHook.OnCreateTooltipEarly -= AddLines;
        }

        private static void AddLines(RichTextBuilder builder, GameItem item)
        {
            if (builder == null || item == null || item.identifier != FilterMachine.ItemId)
            {
                return;
            }
            try
            {
                builder.AddLine(Text.Get("af.tooltip.power", Balance.PowerCost), true, Red);

                // 自动上料升级进度（照冰箱 CreateTooltip 的升级行样式，青色）。
                int parts = AutoFeed.PartsInstalled(item);
                builder.AddLine(" ");
                if (parts >= Balance.FeedPartsNeeded)
                {
                    builder.AddLine(Text.Get("af.feed.tooltip.done"), true, UpgradeCyan);
                }
                else
                {
                    builder.AddLine(
                        Text.Get("af.feed.tooltip.progress", parts, Balance.FeedPartsNeeded),
                        true,
                        UpgradeCyan);
                }

                GameSlotInventory battery = MachineHelper.GetBatterySlot(item);
                if (battery == null)
                {
                    return;
                }
                GameItem cell = battery.childItem;
                bool enough = false;
                if (cell != null)
                {
                    try
                    {
                        enough = PowerHelper.CanDrawPowerSource(cell, Balance.PowerCost);
                    }
                    catch (Exception e)
                    {
                        if (!warned)
                        {
                            warned = true;
                            AutoFilterMod.LogInfo("CanDrawPowerSource threw in tooltip: " + e.Message);
                        }
                    }
                }
                if (!enough)
                {
                    builder.AddLine(
                        LocHelper.GetLocalizedMechanic("mech_machinery_power_insufficient"),
                        true,
                        Red);
                }
            }
            catch (Exception e)
            {
                if (!warned)
                {
                    warned = true;
                    AutoFilterMod.LogInfo("machine tooltip threw: " + e.Message);
                }
            }
        }
    }
}

using System;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 三台机器的**物品悬停提示**里那几行红字（照原版加热板）。
    ///
    /// 原版加热板在 `MachineHeatingPlate.CreateTooltip` 里往提示框加「最高温度：99°C，加热速度：慢」，
    /// 用的是 `builder.AddLine(..., RenderHandler.ColorPalette.LightRed)`。它由 `GameItemElement` 逐个调用，
    /// 模组接不上那条链——但加载器留了两个**公开事件**：
    /// <c>ModHook.OnCreateTooltipEarly</c> / <c>OnCreateTooltipLate</c>（`ModInternal.CreateTooltipEarly` 触发），
    /// 签名是 <c>Action&lt;RichTextBuilder, GameItem&gt;</c>。这里挂在 Early 上：
    /// Early 正好在「售价 / 性价比」之后、风味文字之前——和加热板那几行的位置一样。
    ///
    /// 每台机器两行（全部红字）：
    /// * **耗电**：玩家要算成本，面板上又不显示（A§2.2 的 8 / 12）；
    /// * **当前能力**：烘焙机是火力上限，研磨机是单次上限 + 连续研磨是否解锁——
    ///   和加热板「最高温度 / 加热速度」同一个意思：**没插满模块的机器一眼看得出来**。
    /// </summary>
    internal static class MachineTooltips
    {
        private static readonly RenderHandler.ColorPalette Red = RenderHandler.ColorPalette.LightRed;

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
            if (builder == null || item == null || string.IsNullOrEmpty(item.identifier))
            {
                return;
            }
            try
            {
                if (item.identifier == Roaster.ItemId)
                {
                    AddRoaster(builder, item);
                }
                else if (item.identifier == Grinder.ItemId)
                {
                    AddGrinder(builder, item);
                }
                else if (item.identifier == Brewer.ItemId)
                {
                    AddBrewer(builder, item);
                }
            }
            catch (Exception e)
            {
                // 提示框每帧都会重建，异常只记一次，别刷屏。
                if (!warned)
                {
                    warned = true;
                    CoffeeCraftMod.Log.Error("machine tooltip threw " + e.GetType().Name + ": " + e.Message);
                }
            }
        }

        private static void AddRoaster(RichTextBuilder builder, GameItem machine)
        {
            int modules = Modules.Count(machine);
            builder.AddLine(Text.Get("cc.tooltip.machine.power_roast", Balance.PowerRoast), true, Red);
            builder.AddLine(Text.Get("cc.panel.roaster.heat_cap", Roaster.HeatCap(modules)), true, Red);
        }

        private static void AddBrewer(RichTextBuilder builder, GameItem machine)
        {
            int modules = Modules.Count(machine);
            builder.AddLine(Text.Get("cc.tooltip.machine.power_brew", Balance.PowerBrew), true, Red);
            builder.AddLine(Text.Get("cc.tooltip.machine.brew_cap",
                Balance.WaterMinMl, Balance.WaterMaxMl), true, Red);
            if (modules < Balance.BrewContinuousModules)
            {
                builder.AddLine(Text.Get("cc.tooltip.need_module",
                    Balance.BrewContinuousModules), true, Red);
            }
        }

        private static void AddGrinder(RichTextBuilder builder, GameItem machine)
        {
            int modules = Modules.Count(machine);
            builder.AddLine(Text.Get("cc.tooltip.machine.power_grind", Balance.PowerGrind), true, Red);
            builder.AddLine(Text.Get("cc.tooltip.machine.grind_max",
                Text.Decimal1(Balance.GrindMaxMl)), true, Red);
            if (modules < Balance.GrindContinuousModules)
            {
                builder.AddLine(Text.Get("cc.tooltip.grinder.need_module",
                    Balance.GrindContinuousModules), true, Red);
            }
        }
    }
}

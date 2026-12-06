using HarmonyLib;

namespace HeatNights
{
    /// <summary>
    /// 替换原版 `StolenHelper.CreateStolenItemTooltip`：
    /// 「[赃物（25% 热度）]」→「[赃物（剩余 2 晚）]」。
    ///
    /// 原方法在 `GameItemElement` 拼悬停提示时调用（`GameItemElement.cs:1001`），
    /// 只对带 `STOLEN_TAG` 的物品加这一行；非赃物直接放行给原版处理。
    /// 颜色仍用原版的 `LightRed`，行位置也不变。
    /// </summary>
    [HarmonyPatch(typeof(StolenHelper), "CreateStolenItemTooltip")]
    internal static class StolenTooltipPatch
    {
        // ReSharper disable once InconsistentNaming - Harmony 按参数类型注入，名字可以保留原样。
        private static bool Prefix(RichTextBuilder builder, GameItem item)
        {
            if (item == null || !item.IsTag(StolenHelper.STOLEN_TAG))
            {
                return true;
            }

            int heat = item.GetTagReadonly(StolenHelper.STOLEN_VALUE_INT).GetInt();
            int nights = HeatMath.NightsLeft(heat);
            if (nights <= 0)
            {
                // 标签还在但热度已归零：交给原版，保持和游戏其它地方一致。
                return true;
            }

            string key = (nights == 1) ? "heat.tooltip.one" : "heat.tooltip.many";
            builder.Add(Text.Get(key, nights), RenderHandler.ColorPalette.LightRed);
            return false;
        }
    }
}

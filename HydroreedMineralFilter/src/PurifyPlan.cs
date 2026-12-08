using System;

namespace HydroreedMineralFilter
{
    /// <summary>
    /// 净化的「决策部分」——不碰游戏类型，纯函数，方便离线复跑（`tools/VerifyPlan`）。
    ///
    /// 原版规则写在 `PlantWaterQuality.IsPlantFilterable`：
    /// 可被净化器去除、且有去除量的液体**全都清，只有 `mineral` 例外**。
    /// 这里只改例外是谁：`organic_waste` 被放过，矿物质回到「清」的那一边。
    /// </summary>
    internal static class PurifyPlan
    {
        /// <summary>本模块下唯一被放过的液体。</summary>
        internal const string RetainedLiquid = "organic_waste";

        /// <summary>原版放过的液体，留在这里只为对账/测试用。</summary>
        internal const string VanillaRetainedLiquid = "mineral";

        /// <summary>原版 `Purify` 里单种液体每次最少去掉的量。</summary>
        internal const int MinimumRemoval = 1000;

        internal static bool ShouldRemove(string liquidId, bool canBeRemovedByPurifier, int basePurifierRemoveAmount)
        {
            if (string.IsNullOrEmpty(liquidId))
            {
                return false;
            }
            // 水本身不是污染物：原版靠 canBeRemovedByPurifier=false 挡，这里再挡一次。
            if (string.Equals(liquidId, "water", StringComparison.Ordinal))
            {
                return false;
            }
            if (!canBeRemovedByPurifier || basePurifierRemoveAmount <= 0)
            {
                return false;
            }
            return !string.Equals(liquidId, RetainedLiquid, StringComparison.Ordinal);
        }

        /// <summary>照抄原版：`Mathf.Max(1000, Mathf.RoundToInt(amount * share))`。</summary>
        internal static int VolumeToRemove(int amount, float share)
        {
            int scaled = (int)Math.Round((float)amount * share);
            return scaled < MinimumRemoval ? MinimumRemoval : scaled;
        }
    }
}

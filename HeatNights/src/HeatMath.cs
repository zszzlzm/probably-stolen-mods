namespace HeatNights
{
    /// <summary>
    /// 热度 → 剩余晚数。口径必须和 `StolenHelper.UpdateStolenItem` 的衰减保持一致：
    /// 每晚扣 <see cref="StolenHelper.DEFAULT_HEAT_LOSS"/>（18），扣到 ≤ 0 时清掉
    /// `STOLEN_TAG`，所以剩余晚数 = ceil(heat / 18)。
    ///
    /// 例：25 → 2、50 → 3、75 → 5、100 → 6；25 过一夜变 7，再显示就是 1 晚。
    /// </summary>
    internal static class HeatMath
    {
        internal static int NightsLeft(int heat)
        {
            if (heat <= 0)
            {
                return 0;
            }
            int loss = StolenHelper.DEFAULT_HEAT_LOSS;
            return (heat + loss - 1) / loss;
        }
    }
}

namespace HeatNights
{
    /// <summary>
    /// 热度 → 剩余晚数。口径和 `StolenHelper.UpdateStolenItem` 的衰减一致：
    /// 默认每晚扣 <see cref="BaseLossPerNight"/>，扣到 ≤ 0 时清掉 `STOLEN_TAG`，
    /// 所以剩余晚数 = ceil(heat / 每晚实际扣减)。
    ///
    /// 1.0.2 起只面向 open_beta，`DEFAULT_HEAT_LOSS` 直接引用；游戏改了这个值，
    /// 重新编译就会跟着变，不再用运行时反射去读。
    /// </summary>
    internal static class HeatMath
    {
        /// <summary>原版每晚自然衰减（当前 beta 为 18）。</summary>
        internal static int BaseLossPerNight()
        {
            return StolenHelper.DEFAULT_HEAT_LOSS;
        }

        /// <summary>只按自然衰减算。</summary>
        internal static int NightsLeft(int heat)
        {
            return NightsLeft(heat, BaseLossPerNight());
        }

        /// <summary>按每晚实际扣减算；lossPerNight 必须是正数。</summary>
        internal static int NightsLeft(int heat, int lossPerNight)
        {
            if (heat <= 0)
            {
                return 0;
            }
            if (lossPerNight <= 0)
            {
                lossPerNight = BaseLossPerNight();
            }
            return (heat + lossPerNight - 1) / lossPerNight;
        }
    }
}

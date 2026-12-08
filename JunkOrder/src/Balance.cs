namespace JunkOrder
{
    /// <summary>
    /// 数值都在这里，改完重编译即可（买垃圾的总价也能在游戏内的模组设置里改）。
    ///
    /// 为什么定价按「面值批发」（3/份）：垃圾本身价值 3，装了垃圾模块的熔炉是 6 份垃圾 → 4 份废金属，
    /// 废金属价值 10，所以 16 份垃圾的实际产出价值约 92。原版向你批发矿石也是「批发价进货、精炼后赚差价」，
    /// 这模组照同一套经济逻辑走：批发价 = 面值，利润留在加工/售卖环节，不靠抬价把玩家挡在门外。
    /// </summary>
    internal static class Balance
    {
        /// <summary>一次送多少份垃圾。</summary>
        internal const int OrderAmount = 16;

        /// <summary>一单总价（默认 16 × 3）。</summary>
        internal const int OrderPrice = 48;

        /// <summary>两次下单之间隔几天。1 = 每天一次。</summary>
        internal const int OrderCooldownDays = 1;

        /// <summary>游戏里的物品 id（`MaterialDirectory.Junk()`）。</summary>
        internal const string JunkId = "junk";
    }
}

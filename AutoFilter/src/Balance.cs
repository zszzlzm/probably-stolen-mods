namespace AutoFilterMod
{
    /// <summary>数值都在这里，别散落在面板代码里。</summary>
    internal static class Balance
    {
        /// <summary>机器本身的标价（商店里买升级时给一台）。</summary>
        internal const long MachineValue = 100L;

        /// <summary>网络升级的价格（`AddNetworkUpgrade` 要 int）。</summary>
        internal const int UpgradeCost = 100;

        /// <summary>滤芯槽位数量，照原版 RAS（循环水养殖）的 4 槽。</summary>
        internal const int FilterSlots = 4;

        /// <summary>每次运行耗电（和咖啡研磨机 PowerGrind 同口径，不是每秒）。</summary>
        internal const int PowerCost = 2;

        /// <summary>杰克逊商店有货时的刷新概率（%）。玩家一台都找不到时强制 100%。</summary>
        internal const int JacksonStockChance = 25;

        /// <summary>
        /// 每秒搬运「本次总量」的比例，照研磨机连续模式（K-129）：
        /// <c>Grinder.cs</c> 的 <c>ContinuousFraction = 0.2</c>，5 秒见底。
        /// </summary>
        internal const float MoveFraction = 0.2f;

        /// <summary>
        /// 小容量的保底速率（ml/s），照 <c>Balance.GrindMlPerSecond</c>：
        /// 20% 算出来低于这个值时用它，免得几百毫升反而比大罐还慢。
        /// </summary>
        internal const float MoveFloorMlPerSecond = 5f;

        /// <summary>搬运节奏（秒），照研磨机的 1 秒一拍（K-128：搬液是重活）。</summary>
        internal const float MoveSeconds = 1f;

        /// <summary>源槽/目标槽的合法物品：能装液体的容器。</summary>
        internal const string LiquidContainerTag = "LIQUID_CONTAINER_TAG";

        /// <summary>滤芯槽的合法物品。</summary>
        internal const string FilterTag = "WATER_FILTER";

        // ── 自动上料升级 ────────────────────────────────────────────

        /// <summary>升级需要的电子元件总数（拖拽安装，每个元件装一个）。</summary>
        internal const int FeedPartsNeeded = 6;

        /// <summary>升级用部件：原版电子元件。</summary>
        internal const string FeedPartId = "common_electronic";

        /// <summary>一瓶的量（ml）：触发阈值和单次搬运量都用它。内部单位是 µL（×1000，见 WaterHelper capacityInParts）。</summary>
        internal const int FeedBottleMl = 250;

        /// <summary>机器身上记录已装元件数的 tag（0–6），照冰箱 FRIDGE_POWER_UPGRADE_COUNT_TAG 的存法。</summary>
        internal const string FeedTag = "AF_AUTO_FEED_PARTS";

        /// <summary>
        /// 面板「上料模式」开关的 tag（1 = 玩家按纽关掉了上料）。存「关」而不是存「开」：
        /// 上料模式默认开（装齐 6 个元件即用，照 0.1.4 的承诺），只有玩家按纽关才写 tag；
        /// tag 缺失（比如 0.1.5 时代的存档）按开算。照咖啡研磨机 CC_CONTINUOUS_GRIND 的存法。
        /// </summary>
        internal const string FeedOffTag = "AF_AUTO_FEED_OFF";

        /// <summary>触发判定用：成品罐里糊总量低于一瓶就补。后缀匹配 dream_cap_mush / coffee_mush /
        /// nightmare_cap_mush，新前体自动覆盖。只用于「要不要补」，搬运本身不挑组分（全部组份等比）。</summary>
        internal const string MushSuffix = "_mush";
    }
}

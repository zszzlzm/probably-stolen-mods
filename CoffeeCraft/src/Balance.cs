namespace CoffeeCraft
{
    /// <summary>
    /// 唯一的常量表。**数字先写进 <c>APPENDIX_A_balance.md</c> §7，再抄到这里**，不许反过来。
    ///
    /// 现在只放已经用得到的那几组（M0 用不到平衡数值）；研磨机 / 咖啡机落地时，
    /// 把 A§7.2 / A§7.3 的整组补进来，别在机器代码里写裸数字。
    /// </summary>
    internal static class Balance
    {
        // ── A§7.1 烘焙 ────────────────────────────────────────────────
        /// <summary>一档的总时长；n 档 = RoastSeconds / HeatHalving^(n-1)。</summary>
        internal const float RoastSeconds = 40f;
        internal const int HeatLevels = 10;
        internal const int HeatHalving = 2;

        /// <summary>每升一档，显示边界提前的进度量（A§3.2）。</summary>
        internal const float DisplayLeadPerLevel = 0.025f;

        /// <summary>一爆起点（进度 0–1）。</summary>
        internal const float FirstCrackStart = 0.25f;

        /// <summary>一爆间隔：最疏 → 最密（A§3.1，按一档；其它档等比缩）。</summary>
        internal const float Crack1SparseSeconds = 1.20f;
        internal const float Crack1DenseSeconds = 0.25f;

        /// <summary>二爆间隔：最疏 → 最密（A§3.1）。</summary>
        internal const float Crack2SparseSeconds = 1.00f;
        internal const float Crack2DenseSeconds = 0.30f;

        /// <summary>一档每次烘焙的耗电。</summary>
        internal const int PowerRoast = 12;

        /// <summary>爆音间隔抖动 ±20 %。</summary>
        internal const float CrackJitter = 0.2f;

        /// <summary>没有化学模块时的火力档数（A§2.3）。</summary>
        internal const int HeatLevelsBase = 2;

        /// <summary>每插一个化学模块多出的档数（4 个封顶 = HeatLevels）。</summary>
        internal const int HeatLevelsPerModule = 2;

        // ── A§7.2 研磨 ────────────────────────────────────────────────
        /// <summary>上游内容物的流速（ml/s，不分相）。</summary>
        internal const float GrindMlPerSecond = 5f;

        /// <summary>预设模式单次上限（内容物 ml）。</summary>
        internal const float GrindMaxMl = 55f;

        internal const float GrindMaxSeconds = 11f;
        internal const float GrindStepSeconds = 0.01f;
        internal const float GrindButtonStep = 0.10f;
        internal const int GrindLevels = 10;
        internal const int GrindDefaultLevel = 5;
        internal const float DoseDefaultSeconds = 8f;
        internal const int PowerGrind = 8;

        /// <summary>解锁「连续研磨」需要的化学模块数（A§2.3）。</summary>
        internal const int GrindContinuousModules = 1;

        /// <summary>空转时长（G§3.4）：料不对时机器真转这么久，再停。</summary>
        internal const float GrindEmptySeconds = 1.5f;

        /// <summary>起转音接循环音的延迟（G§6.2）：比起转文件短 0.03 s，留 30 ms 叠接。</summary>
        internal const float GrindLoopDelaySeconds = 0.37f;

        /// <summary>音高随研磨度：pitch = Max − (Max − Min) × (g − 1) / (GrindLevels − 1)（D§6.5）。</summary>
        internal const float GrindPitchMax = 1.15f;
        internal const float GrindPitchMin = 0.85f;

        // ── A§7.3 萃取 ────────────────────────────────────────────────
        /// <summary>解锁水量滑条需要的化学模块数（A§2.3）。</summary>
        internal const int BrewWaterModules = 1;

        /// <summary>解锁连续萃取需要的化学模块数（A§2.3）。</summary>
        internal const int BrewContinuousModules = 2;

        // ── A§7.4 机器与物品 ──────────────────────────────────────────
        /// <summary>网络升级链的解锁价：烘焙 → 研磨 → 萃取。</summary>
        internal const int CostRoaster = 900;
        internal const int CostGrinder = 700;
        internal const int CostBrewer = 1200;

        /// <summary>物品 unitValue（成品价格是运行时算的，不在这里）。</summary>
        internal const long ValueBean = 28;
        internal const long ValueBook = 50;

        /// <summary>
        /// 三台机器都写这个值，防止「模块仓扩建套件」误判可升级（Coffee Delight 踩过）。
        /// </summary>
        internal const int ModuleUpgradeStageLocked = 2;

        /// <summary>模块仓的化学模块上限（4×4 仓 ÷ 2×2 一个 = 4，A§7.4）。</summary>
        internal const int ModuleSlots = 4;
    }
}

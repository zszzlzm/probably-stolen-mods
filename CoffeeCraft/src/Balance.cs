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

        /// <summary>一档每次烘焙的耗电。</summary>
        internal const int PowerRoast = 12;

        /// <summary>爆音间隔抖动 ±20 %。</summary>
        internal const float CrackJitter = 0.2f;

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
    }
}

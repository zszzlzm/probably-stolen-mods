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

        /// <summary>解锁「研磨度调节」需要的化学模块数（A§2.3，2026-12-02 四级梯度）。</summary>
        internal const int GrindLevelModules = 1;

        /// <summary>解锁「面板读数」需要的化学模块数：料占比 / 余量 / 可装 / 剂量行里的「含料 ml」。</summary>
        internal const int GrindInfoModules = 2;

        /// <summary>解锁「时间调节」需要的化学模块数。不够时固定 <c>DoseDefaultSeconds</c>。</summary>
        internal const int GrindDoseModules = 3;

        /// <summary>解锁「连续研磨」需要的化学模块数（A§2.3）。</summary>
        internal const int GrindContinuousModules = 4;

        /// <summary>空转时长（G§3.4）：料不对时机器真转这么久，再停。</summary>
        internal const float GrindEmptySeconds = 1.5f;

        /// <summary>起转音接循环音的延迟（G§6.2）：比起转文件短 0.03 s，留 30 ms 叠接。</summary>
        internal const float GrindLoopDelaySeconds = 0.37f;

        /// <summary>音高随研磨度：pitch = Max − (Max − Min) × (g − 1) / (GrindLevels − 1)（D§6.5）。</summary>
        internal const float GrindPitchMax = 1.15f;
        internal const float GrindPitchMin = 0.85f;

        // ── A§7.3 萃取 ────────────────────────────────────────────────
        /// <summary>解锁剂量调节需要的化学模块数（2026-12-02 四级梯度，A§2.3）。</summary>
        internal const int BrewDoseModules = 1;

        /// <summary>解锁水量调节需要的化学模块数（A§2.3）。不够时固定 <c>WaterDefaultMl</c>。</summary>
        internal const int BrewWaterModules = 2;

        /// <summary>解锁「面板信息（预估 Q / 价）」需要的化学模块数（A§2.3）。</summary>
        internal const int BrewInfoModules = 3;

        /// <summary>解锁连续萃取需要的化学模块数（A§2.3）。</summary>
        internal const int BrewContinuousModules = 4;

        /// <summary>每杯耗时（B§3.2）。</summary>
        internal const float BrewSeconds = 2.5f;

        /// <summary>瓶里至少要这么多浆才肯开工（B§4.2）。2026-12-01 起剂量自由，绝对下限只剩它。</summary>
        internal const float BrewMinPulpMl = 0.1f;

        /// <summary>单杯浆量上限 = 水量上限 ÷ 5（A§4.3.1）。2026-12-01 水量改成 5 倍规则后从 55 收到 20。</summary>
        internal const float BrewMaxPulpMl = 20f;

        /// <summary>剂量滑条步长（B§4.2）。</summary>
        internal const float DoseStepMl = 0.1f;

        /// <summary>剂量滑条下限（2026-12-01 玩家定：自由调整，最低 0.1 ml）。</summary>
        internal const float DoseFloorMl = 0.1f;

        /// <summary>连续萃取的杯间间隔（B§3.8）。</summary>
        internal const float BrewGapSeconds = 0.6f;

        /// <summary>起转音播多久之后接泵声（D§6.5）。</summary>
        internal const float BrewLoopDelaySeconds = 0.27f;

        /// <summary>一批上限（= 输出格 4×4 的物理上限）。</summary>
        internal const int BrewMaxCups = 8;

        /// <summary>水量四按钮的量程（2026-12-01 玩家定：80–100，步长 1，默认 90）。</summary>
        internal const int WaterMinMl = 80;
        internal const int WaterMaxMl = 100;
        internal const int WaterStepMl = 1;
        internal const int WaterDefaultMl = 90;

        /// <summary>
        /// 1 ml 浆要多少 ml 水才萃干净（B§4.3.1）。
        /// 2026-12-01 换成原版 `HandleCoffeeBeanExtractionWater` 的 5 倍水；
        /// 原来的 1.62 是「30 ÷ 18.5」倒推出来的，不是原版数。
        /// </summary>
        internal const float WaterPerPulp = 5f;

        /// <summary>水太脏：低于它拒绝开工（B§5.5，0–1）。</summary>
        internal const float WaterPurityFloor = 0.80f;

        /// <summary>水质分的零点（B§5.5）。</summary>
        internal const float WaterPurityZero = 0.96f;

        /// <summary>
        /// 一杯的基准浓度（B§4.3.1）：`18.5 ÷ (41.1 + 100) = 0.1311`。
        /// **分母 41.1 是杯里继承的全部悬浮液**（浆 18.5 只占 45 %，其余是脂肪/蛋白/咖啡因/杂质/水），
        /// 加水 100 之后总液量 141.1 ml —— 不是 18.5 + 100。
        /// 水改成 5 倍规则后必须从 0.26 降下来，否则标准杯的浓度系数只剩 0.50（价掉一半）。改配方要重算。
        /// </summary>
        internal const float TargetConcentration = 0.1311f;

        /// <summary>浓度系数最低扣到多少。2026-12-01 起取消兜底（0.1 ml 剂量不再白拿底价）。</summary>
        internal const float ConcentrationFloor = 0f;

        /// <summary>每杯耗电（开始即扣，不退）。</summary>
        internal const int PowerBrew = 10;

        /// <summary>`s1` 的中心：浅 3 / 中 5 / 深 8；焦不用（固定 0）。</summary>
        internal static readonly float[] OptimalGrindByRoast = { 3f, 5f, 8f, 5f };

        /// <summary>`s2` 的中心：浅 18.5 / 中 18 / 深 17.5；焦与未研磨按 18.5 处理（B§4.2）。</summary>
        internal static readonly float[] OptimalDoseMlByRoast = { 18.5f, 18f, 17.5f, 18.5f };

        internal const float GrindTolerance = 6f;
        internal const float DoseToleranceMl = 4f;

        /// <summary>三项权重 45 / 25 / 30。</summary>
        internal const float WeightGrind = 45f;
        internal const float WeightDose = 25f;
        internal const float WeightWater = 30f;

        /// <summary>
        /// 价格 = round(m · Q / 100)，`m = 本次生成的植物质 × 12.666 + 杯里的咖啡因 × 5.39`（A§5、K-106）。
        /// 一份 18.5 ml 萃出 = 16.19 植物质（205.0）+ 3.15 咖啡因（17.0）= 222。
        /// </summary>
        internal const float PricePerPlantMatterMl = 12.666f;

        /// <summary>
        /// 咖啡因单价 = 植物质单价 × **42.55 %**：原版 60 % 纯度档（`street_standard`，+0 %）
        /// ÷ 99 % 档（`lab_pure`，+135 %）= 1 / 2.35（`ChemicalProductHelper.GradeProduct`）。
        /// </summary>
        internal const float PricePerCaffeineMl = 5.39f;

        /// <summary>原版萃取产率：1 ml 浆 → 0.125 ml 咖啡因 + 0.875 ml 植物质（K-106）。</summary>
        internal const float ExtractCaffeineYield = 0.125f;

        /// <summary>区域修正（0–1 的比例，用整数百分比写进 ItemFeature）。</summary>
        internal const int RegionUpPercent = 30;
        internal const int RegionDownPercent = -30;
        internal const int RegionBurntPercent = -50;

        /// <summary>一杯的热量。</summary>
        internal const int BrewCalories = 12;

        /// <summary>无研磨标签 / 焦浆时用的「一份」——不给拆份的机会（B§4.2）。</summary>
        internal const float UngroundDoseMl = 18.5f;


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

        /// <summary>
        /// 网络升级「咖啡工艺套件」的价格（A§7.4、K-86）：三台原价 900 + 700 + 1200 = 2800 的四分之一，
        /// 对应三台全打「破旧」特性。**只在这里写一次**，`Upgrade.cs` 引用它。
        /// </summary>
        internal const int KitCost = 700;

        // ── A§7.5 起始专精「咖啡师」 ──────────────────────────────────
        /// <summary>开局扣的现金（A§7.5）：原版水培农夫 −150、枪匠 −450，我们取中间。</summary>
        internal const int ScenarioCashPenalty = 250;

        /// <summary>开局周租上浮（A§7.5）：和水培农夫同档（原版基租 200 → 240）。</summary>
        internal const int ScenarioRentPenalty = 40;

        /// <summary>每台机器预装电量（A§7.5）：烘焙 12/炉、研磨 8/次、萃取 10/杯，够头一天跑一轮。</summary>
        internal const int ScenarioPowerPerMachine = 100;

        /// <summary>起手生豆颗数（A§7.5）：一颗 80 g 出 25.84 ml 糊，约 8 杯；同时每颗都能当种子。</summary>
        internal const int ScenarioBeans = 6;

        /// <summary>起手饮用水瓶数（A§7.5）：一杯 90 ml；每瓶 750 ml 基础水（98–99 %，K-109）。</summary>
        internal const int ScenarioWaters = 2;
    }
}

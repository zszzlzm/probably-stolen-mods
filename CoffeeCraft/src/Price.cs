using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 评分与价格的**纯函数**（A§5）：只吃 <see cref="Balance"/> 的常数，不碰 Unity、不碰物品。
    ///
    /// 单独成文件是为了让 `tools/PriceTable` 能**原样编译同一份源码**——
    /// 文档里的算例必须由同一份代码算出来，而不是在检查脚本里重写一遍公式
    /// （账本不重造测量；参照小说项目 `审查规程` §7 的做法）。
    /// 项目代码仍然经 <see cref="Coffee"/> 的同名方法调用，调用点不变。
    /// </summary>
    internal static class Price
    {
        /// <summary>`s1 = clamp(1 − |g − g*| / 6, 0, 1)`；没磨过或焦浆固定 0（B§4.2）。</summary>
        internal static float GrindScore(int roast, int grind, bool grounded)
        {
            if (!grounded || roast < 0 || roast > 2 || grind <= 0)
            {
                return 0f;
            }
            float best = Balance.OptimalGrindByRoast[roast];
            return Clamp01(1f - Math.Abs(grind - best) / Balance.GrindTolerance);
        }

        /// <summary>
        /// `s2 = 1 − |萃出 − d*| / 4`，**不夹下限**（K-104）：淡杯可以是负分，和水质分 s3 一致。
        /// 夹了 0 的话，0.1 ml 与 14.5 ml 拿一样的分，拆杯就白赚。分子是**实际萃出**，不是滑条值。
        /// </summary>
        internal static float DoseScore(int roast, float extractedMl, bool grounded)
        {
            if (!grounded || roast < 0 || roast > 2)
            {
                return 0f;
            }
            float best = Balance.OptimalDoseMlByRoast[roast];
            return 1f - Math.Abs(extractedMl - best) / Balance.DoseToleranceMl;
        }

        /// <summary>`s3`：96 % 是零点，80 % 是 −1（B§5.5）。入参 0–1。</summary>
        internal static float WaterScore(float purity01)
        {
            if (purity01 >= Balance.WaterPurityZero)
            {
                return (purity01 - Balance.WaterPurityZero) / (1f - Balance.WaterPurityZero);
            }
            return (purity01 - Balance.WaterPurityZero) / Balance.WaterPurityZero;
        }

        /// <summary>浓度系数：`clamp(浓度 / 0.1311, 0, 1)`（B§4.3.1）。</summary>
        internal static float ConcentrationFactor(float pulpMl, float cupTotalMl)
        {
            if (cupTotalMl <= 0f)
            {
                return Balance.ConcentrationFloor;
            }
            float conc = pulpMl / cupTotalMl;
            float factor = conc / Balance.TargetConcentration;
            if (factor < Balance.ConcentrationFloor)
            {
                return Balance.ConcentrationFloor;
            }
            return factor > 1f ? 1f : factor;
        }

        /// <summary>`Q = (45·s1 + 25·s2 + 30·s3) · 浓度系数`，钳到 [0, 100]。</summary>
        internal static float Quality(float s1, float s2, float s3, float concentrationFactor)
        {
            float q = (Balance.WeightGrind * s1 + Balance.WeightDose * s2 + Balance.WeightWater * s3)
                * concentrationFactor;
            if (q < 0f)
            {
                return 0f;
            }
            return q > 100f ? 100f : q;
        }

        /// <summary>
        /// `价值 = round(m · Q / 100)`，`m = 植物质 × 12.666 + 咖啡因 × 5.39`（A§5、K-106）。
        /// **植物质只认这次萃出来的**（`(1 − 0.125) × 萃出量`）——瓶里提前倒进去的植物质不算；
        /// **咖啡因认杯里全部**（豆子带来的 + 提前掺的），按原版 60 % 纯度档折价。
        /// </summary>
        internal static int Of(float extractedMl, float caffeineMl, float quality)
        {
            float plantMatterMl = (1f - Balance.ExtractCaffeineYield) * extractedMl;
            float materials = Balance.PricePerPlantMatterMl * plantMatterMl
                + Balance.PricePerCaffeineMl * caffeineMl;
            return (int)Math.Round(materials * quality / 100f);
        }

        /// <summary>把 `[0,1]` 之外的值夹回边界。</summary>
        internal static float Clamp01(float value)
        {
            if (value < 0f)
            {
                return 0f;
            }
            return value > 1f ? 1f : value;
        }
    }
}

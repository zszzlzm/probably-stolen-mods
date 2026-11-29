using System;
using System.Collections.Generic;

namespace CoffeeCraft
{
    /// <summary>
    /// 模组自己造的那四种液体，以及「体积」的唯一换算口。
    ///
    /// 为什么要自己造液体：原版 <c>Liquid</c> 的字段全是 public，但 <c>SetIdentifier</c> 是 private，
    /// 所以只能照着它的写法手拼 identifier / part / currentPart 三个串（附录 E §2）。
    /// 注册完必须重建 <c>Liquid.LiquidDict</c>，否则 <c>GetCurrentPartFromId</c> 找不到我们。
    ///
    /// 体积有两套单位（A§0）：容器标签里是 **0.001 ml 的整数**，化学 API 里是 **浮点 ml**。
    /// 全模组只在这里换：<see cref="Ml"/> / <see cref="Ul"/>，别的地方不许写 *1000 或 /1000。
    /// </summary>
    internal static class Liquids
    {
        /// <summary>原版咖啡浆——我们的输入原料，数值一律不动。</summary>
        internal const string VanillaPulp = "coffee_mush";

        internal const string Light = "cc_light";
        internal const string Medium = "cc_medium";
        internal const string Dark = "cc_dark";
        internal const string Burnt = "cc_burnt";

        /// <summary>四种熟浆，顺序 = <see cref="Tags.Roast"/> 的 0/1/2/3。</summary>
        internal static readonly string[] RoastIds = { Light, Medium, Dark, Burnt };

        /// <summary>能进烘焙机的那些（生浆 + 熟浆，回炉也算）。</summary>
        internal static readonly string[] PulpIds = { VanillaPulp, Light, Medium, Dark, Burnt };

        private static bool registered;

        /// <summary>
        /// 注册进 <c>Liquid.Liquids</c> 并重建字典。幂等：重复调用只会走一遍检查。
        /// 时机是 <c>OnGameLoadedEarly</c>（E§2）——那时本地化已经读进来了，displayName 能取到译文。
        /// </summary>
        internal static void Register()
        {
            if (registered)
            {
                return;
            }
            registered = true;

            Add(Light, "cc.liquid.cc_light.name", "8a5a3b", 1.0);
            Add(Medium, "cc.liquid.cc_medium.name", "4a2f38", 0.9);
            Add(Dark, "cc.liquid.cc_dark.name", "2a1a16", 0.8);
            Add(Burnt, "cc.liquid.cc_burnt.name", "14100e", 0.3);

            Liquid.LiquidDict = Liquid.InitLiquidDict();

            CoffeeCraftMod.Log.Log("registered " + RoastIds.Length + " coffee liquids, LiquidDict="
                + Liquid.LiquidDict.Count);
        }

        private static void Add(string id, string nameKey, string color, double euphoria)
        {
            // 上一次会话注册过、或者和别的模组（ChemX）撞了 id：不重复加。
            for (int i = 0; i < Liquid.Liquids.Count; i++)
            {
                if (Liquid.Liquids[i] != null && Liquid.Liquids[i].identifier == id)
                {
                    CoffeeCraftMod.Log.Warning("liquid '" + id + "' already exists, left untouched");
                    return;
                }
            }

            Liquid liquid = new Liquid();
            liquid.identifier = id;
            liquid.part = "PART_" + id.ToUpperInvariant();
            liquid.currentPart = "CURRENT_PART_" + id.ToUpperInvariant();
            liquid.displayName = Text.Get(nameKey);

            // A§1.1
            liquid.color = color;
            liquid.colorMultiplier = 1;
            liquid.particleSize = 200;
            liquid.euphoria = euphoria;
            liquid.lethality = 0.0;
            liquid.addictiveness = 0;
            liquid.metabolismRatePerDay = 0;
            liquid.baseMaxPurityFromMachine = 12;
            liquid.basePurifierRemoveAmount = 4000;
            liquid.canBeRemovedByPurifier = true;
            liquid.boilingPoint = 100.0;
            liquid.filterDurabilityUsage = 2;
            liquid.filterVolumeRemoved = 1000;

            // isEvaporative 故意留在 false：蒸发器不该把咖啡浆当溶剂蒸走。
            // boilingPoint 只是个数值字段，不设它就不会被当成可蒸发液体。

            Liquid.Liquids.Add(liquid);
        }

        // ── 换算（唯一一处）──────────────────────────────────────────

        /// <summary>容器标签里的整数 → 浮点 ml。</summary>
        internal static float Ml(int internalUnits)
        {
            return internalUnits / 1000f;
        }

        /// <summary>浮点 ml → 容器标签里的整数。</summary>
        internal static int Ul(float ml)
        {
            return (int)Math.Round(ml * 1000f);
        }

        // ── 读瓶 ────────────────────────────────────────────────────

        /// <summary>某一种液体的体积（内部单位）。</summary>
        internal static int AmountOf(GameItem container, string liquidId)
        {
            if (container == null)
            {
                return 0;
            }
            string part = Liquid.GetCurrentPartFromId(liquidId);
            return part == null ? 0 : container.GetTagReadonly(part).GetInt();
        }

        /// <summary>能进烘焙机的浆合计（生浆 + 四种熟浆），内部单位。</summary>
        internal static int PulpAmount(GameItem container)
        {
            int total = 0;
            for (int i = 0; i < PulpIds.Length; i++)
            {
                total += AmountOf(container, PulpIds[i]);
            }
            return total;
        }

        /// <summary>瓶里全部液体的合计，内部单位。</summary>
        internal static int TotalAmount(GameItem container)
        {
            return container == null ? 0 : WaterHelper.GetCurrentCapacityUL(container);
        }

        /// <summary>瓶里唯一那种熟浆的档位（0–3）；没有或混了两种返回 −1。</summary>
        internal static int RoastLevelOf(GameItem container)
        {
            int found = -1;
            for (int i = 0; i < RoastIds.Length; i++)
            {
                if (AmountOf(container, RoastIds[i]) <= 0)
                {
                    continue;
                }
                if (found >= 0)
                {
                    return -1;
                }
                found = i;
            }
            return found;
        }

        /// <summary>
        /// 瓶里**最高**那一档熟浆（0–3）；全是生浆或没有熟浆返回 −1。
        /// 回炉的地板用它：「只能往上走」按最熟的那部分算（K-75）。
        /// </summary>
        internal static int RoastLevelMax(GameItem container)
        {
            for (int i = RoastIds.Length - 1; i >= 0; i--)
            {
                if (AmountOf(container, RoastIds[i]) > 0)
                {
                    return i;
                }
            }
            return -1;
        }
    }
}

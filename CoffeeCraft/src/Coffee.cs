using System;
using System.Collections.Generic;
using HarmonyLib;

namespace CoffeeCraft
{
    /// <summary>
    /// 成品 `cc_coffee`（B§4–§5）：一杯的构造、品质公式、价格，以及**顾客区域加价**。
    ///
    /// 三件事分得很清楚：
    /// * **品质**在萃取那一刻算完，写进 `CC_QUALITY`，之后不再变（B§5.1）；
    /// * **价格**同时刻算完写进 `unitValue`（`round(12 · 萃出浆量 · Q / 100)`，A§7.3）；
    /// * **区域修正**没法在萃取时定——那时还不知道谁会买。所以挂在原版
    ///   `GameItem.OnAddedToClientArea`：物品进顾客区的瞬间，顾客蓝图已经在了，
    ///   按 `clientFaction` 与 `CC_ROAST` 往 `ItemFeature`（Market 段）里写 ±30 / −50。
    ///
    /// **不要用 `ItemFeatureList.Discount`**：它只设 `preExposeValueModifier`，物品被「识破」后
    /// `GetCurrentValueMod()` 返回的 `valueModifier` 是 0，加价会凭空消失（B§4.4）。
    /// 这里两个字段都写，识破前后同价。
    /// </summary>
    internal static class Coffee
    {
        internal const string ItemId = "cc_coffee";

        private const string Sprite = "cc_coffee";
        private const string RegionFeatureId = "cc_roast_region";
        private const string FactionUpper = "FACTION_UPPER_LEVEL";
        private const string FactionLower = "FACTION_LOWER_LEVEL";

        /// <summary>一杯里有什么：液体 id → 内部单位（0.001 ml）。</summary>
        internal sealed class Cup
        {
            internal readonly List<string> Ids = new List<string>();
            internal readonly List<int> Units = new List<int>();

            internal void Add(string id, int units)
            {
                if (units <= 0)
                {
                    return;
                }
                int at = Ids.IndexOf(id);
                if (at >= 0)
                {
                    Units[at] += units;
                    return;
                }
                Ids.Add(id);
                Units.Add(units);
            }

            internal int TotalUnits()
            {
                int total = 0;
                for (int i = 0; i < Units.Count; i++)
                {
                    total += Units[i];
                }
                return total;
            }

            /// <summary>这一杯里某种液体的量（ul）；不在杯里就是 0。</summary>
            internal int UnitsOf(string id)
            {
                int at = Ids.IndexOf(id);
                return at < 0 ? 0 : Units[at];
            }
        }

        /// <summary>造一件成品。成分全部继承自浆瓶 + 机器加的水（B§4.3）。</summary>
        internal static GameItem Create(Cup cup, int roast, float quality, int price)
        {
            GameItem item = ItemDirectory.CreateEmptyItem(ItemId)
                .SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, Sprite);

            item.name = Text.Get("cc.item.cc_coffee.name");
            item.shortDescription = Text.Get("cc.item.cc_coffee.desc");
            item.flavorText = Text.Get("cc.item.cc_coffee.flavor");
            item.SetGameItemType("BREVAGE");
            item.SetGameItemType("FOOD");

            ChemicalHelper.InitChemItem(item, isBlendable: true, isSoluble: true);
            if (cup != null)
            {
                for (int i = 0; i < cup.Ids.Count; i++)
                {
                    ChemicalHelper.AddChemContentUL(item, cup.Ids[i], cup.Units[i]);
                }
            }
            FoodItemHelper.InitFoodItem(item, Balance.BrewCalories, isCanned: false);

            item.unitValue = price;
            Tags.SetInt(item, Tags.Quality, (int)Math.Round(quality));
            Tags.SetInt(item, Tags.Roast, roast);

            // 拥有标记：工厂从 `ItemDirectory.CreateEmptyItem` 起步，拿不到 `DirectoryMaster.Item`
            // 默认给的那条 `IS_OWNED_TAG`，不补的话工具提示第一行会挂红字「（未拥有）」，
            // 玩家会以为这杯不是自己的（还原蕨踩过同一个坑，见其 RETROSPECTIVE §3.1）。
            // `onLoaded` 再补一次，顺手修好本次修复之前做出来的旧档成品。
            item.onLoaded += MarkOwned;
            MarkOwned(item);
            CoffeeCraftMod.Log.Log("coffee: roast=" + roast + " Q=" + Text.Decimal1(quality)
                + " value=" + price + " ml=" + Text.Decimal1(Liquids.Ml(cup == null ? 0 : cup.TotalUnits())));
            return item;
        }

        /// <summary>补 `IS_OWNED_TAG`。创建时调一次，读档时经 `onLoaded` 再调一次。</summary>
        private static void MarkOwned(GameItem item)
        {
            if (item != null)
            {
                GeneralHelper.SetItemOwned(item);
            }
        }

        // ── 评分（A§5）──────────────────────────────────────────────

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

        /// <summary>浓度系数：`clamp(浓度 / 0.26, 0.5, 1)`（B§4.3.1）。</summary>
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
        /// `价值 = round(c · Q / 100)`，`c = 植物质 × 12.666 + 咖啡因 × 5.39`（A§5、K-106）。
        /// **植物质只认这次萃出来的**（`(1 − 0.125) × 萃出量`）——瓶里提前倒进去的植物质不算；
        /// **咖啡因认杯里全部**（豆子带来的 + 提前掺的），按原版 60 % 纯度档折价。
        /// </summary>
        internal static int PriceOf(float extractedMl, float caffeineMl, float quality)
        {
            float plantMatterMl = (1f - Balance.ExtractCaffeineYield) * extractedMl;
            float materials = Balance.PricePerPlantMatterMl * plantMatterMl
                + Balance.PricePerCaffeineMl * caffeineMl;
            return (int)Math.Round(materials * quality / 100f);
        }

        /// <summary>区域修正（B§4.4）：浅上层 +30 / 深下层 +30 / 焦 −50 / 其余 0。</summary>
        internal static int RegionModifier(int roast, string faction)
        {
            if (roast == 3)
            {
                return Balance.RegionBurntPercent;
            }
            bool upper = string.Equals(faction, FactionUpper, StringComparison.Ordinal);
            bool lower = string.Equals(faction, FactionLower, StringComparison.Ordinal);
            if (roast == 0)
            {
                return upper ? Balance.RegionUpPercent : (lower ? Balance.RegionDownPercent : 0);
            }
            if (roast == 2)
            {
                return upper ? Balance.RegionDownPercent : (lower ? Balance.RegionUpPercent : 0);
            }
            return 0;
        }

        private static float Clamp01(float value)
        {
            if (value < 0f)
            {
                return 0f;
            }
            return value > 1f ? 1f : value;
        }
    }

    /// <summary>
    /// 顾客区域加价：物品放进**称重区**时，`currentClientInstance` 已经是这一位顾客，
    /// 此时按 `clientFaction` 把修正写进 Market 段的 `ItemFeature`（B§4.4）。
    ///
    /// **必须挂 `OnAddedToWeightedArea`，不能挂 `OnAddedToClientArea`**：原版自己的
    /// 零售加价 / 小费（`ItemFeatureList.RetailMarkUp` / `Pourboire`）都加在称重区那个方法里，
    /// 玩家把咖啡拖去议价走的也是这条；`OnAddedToClientArea` 是「放到顾客面前」，
    /// 直接把物品拖到称重台时不经过它，加价会凭空消失（2026-11-30 实测：卖价 250 正好是
    /// 192 × (15 % 零售 + 15 % 小费)，我们的 30 % 一点没进）。
    ///
    /// 同一个物品会被不同顾客反复看：已有同 id 的特性就地改值，不重复添加。
    /// 用 `FeatureType.TemporarySelling` 跟原版保持一致，离开柜台时由原版一并清掉。
    /// </summary>
    [HarmonyPatch(typeof(GameItem), nameof(GameItem.OnAddedToWeightedArea))]
    internal static class RoastRegionPatch
    {
        private static void Postfix(GameItem __instance)
        {
            try
            {
                Apply(__instance);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("region price threw: " + e.GetType().Name + ": " + e.Message);
            }
        }

        private static void Apply(GameItem item)
        {
            if (item == null || item.identifier != Coffee.ItemId)
            {
                return;
            }
            PlayerStore store = PlayerStore.Instance;
            StoreClientInstance instance = store == null ? null : store.currentClientInstance;
            StoreClient client = instance == null ? null : instance.GetClientBlueprint();
            if (client == null)
            {
                return;
            }

            int roast = Tags.GetInt(item, Tags.Roast);
            int percent = Coffee.RegionModifier(roast, client.clientFaction);
            if (percent == 0)
            {
                return;
            }

            ItemFeature feature = item.FindItemFeatureByID("cc_roast_region");
            if (feature == null)
            {
                feature = new ItemFeature(ItemFeature.FeatureType.TemporarySelling);
                feature.identifier = "cc_roast_region";
                feature.category = "cc_roast_region";
                feature.SetValueStage(ItemFeature.ValueStage.Market);
                feature.isFeatureMatch = true;
                feature.SetPublicDisplay(Text.Get("cc.coffee.region"));
                feature.SetActualDisplay(Text.Get("cc.coffee.region"));
                item.AddItemFeature(feature);
            }
            // 两个都写：识破前用 preExpose，识破后用 value，价格不会因为议价而消失。
            feature.SetValueModifier(percent);
            feature.SetPreExposedValueMod(percent);
            CoffeeCraftMod.Log.Log("region: faction=" + client.clientFaction + " roast=" + roast
                + " -> " + percent + " % on " + item.identifier);
        }
    }
}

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

        /// <summary>
        /// 四档成品图，顺序对应 <c>CC_ROAST</c> 的 0 浅 / 1 中 / 2 深 / 3 焦（K-125）。
        /// 四张图只有内框那条深灰线（#79746e）换成浆色，其余像素和 `cc_coffee.png` 完全相同；
        /// 生成脚本是 `scripts/make_coffee_roasts.py`。
        /// </summary>
        private static readonly string[] RoastSprites =
        {
            "cc_coffee_light",
            "cc_coffee_medium",
            "cc_coffee_dark",
            "cc_coffee_burnt",
        };

        /// <summary>按烘焙度取图；越界（老档/异常）退回基图，不把物品弄成占位图。</summary>
        private static string SpriteForRoast(int roast)
        {
            return (roast >= 0 && roast < RoastSprites.Length) ? RoastSprites[roast] : Sprite;
        }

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

        /// <summary>
        /// 成品的基础件：工厂和读档共用。
        ///
        /// **必须登记进物品目录**（`CoffeeCraftMod.OnItemDirectoryInit`）：`SaveManager.DecodeNodesInternal`
        /// 读档只用 `SetSprite(atlas, path)` 还原贴图，**不还原 `useSpriteFromMod`**；没登记的 id 会走
        /// `DirectoryMaster.Item` 的兜底 `CreateEmptyItem("Items/itematlas", "unknown")`，那个 item 的
        /// `useSpriteFromMod = false`，于是按原版图集去 `harness.coffee-craft` 里找图 → null，
        /// 读档后成品贴图整块空白（2026-12-02 实机）。登记之后读档先跑这个工厂（mod 贴图设好），
        /// 再由 `SetSprite` 覆盖路径，`onLoaded` 再补一次（和 `BeanRecolor` 同一招）。
        /// </summary>
        internal static GameItem CreateBase()
        {
            GameItem item = ItemDirectory.CreateEmptyItem(ItemId)
                .SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, Sprite);

            item.name = Text.Get("cc.item.cc_coffee.name");
            item.shortDescription = Text.Get("cc.item.cc_coffee.desc");
            item.flavorText = Text.Get("cc.item.cc_coffee.flavor");
            item.SetGameItemType("BREVAGE");
            item.SetGameItemType("FOOD");

            ChemicalHelper.InitChemItem(item, isBlendable: true, isSoluble: true);
            FoodItemHelper.InitFoodItem(item, Balance.BrewCalories, isCanned: false);

            // 拥有标记：工厂从 `ItemDirectory.CreateEmptyItem` 起步，拿不到 `DirectoryMaster.Item`
            // 默认给的那条 `IS_OWNED_TAG`，不补的话工具提示第一行会挂红字「（未拥有）」，
            // 玩家会以为这杯不是自己的（还原蕨踩过同一个坑，见其 RETROSPECTIVE §3.1）。
            item.onLoaded += OnLoaded;
            return item;
        }

        /// <summary>造一件成品。成分全部继承自浆瓶 + 机器加的水（B§4.3）。</summary>
        internal static GameItem Create(Cup cup, int roast, float quality, int price)
        {
            GameItem item = CreateBase();

            if (cup != null)
            {
                for (int i = 0; i < cup.Ids.Count; i++)
                {
                    ChemicalHelper.AddChemContentUL(item, cup.Ids[i], cup.Units[i]);
                }
            }

            item.unitValue = price;
            Tags.SetInt(item, Tags.Quality, (int)Math.Round(quality));
            Tags.SetInt(item, Tags.Roast, roast);
            // 内框颜色跟着烘焙度走（K-125）。`CreateBase` 先用基图，这里再换成四档之一。
            item.SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, SpriteForRoast(roast));

            // 拥有标记（读档时由 `OnLoaded` 再补一次）。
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

        /// <summary>
        /// 读档补丁：贴图 + 拥有标记。存档只存了 `spriteAtlasPath` / `spritePath` 两个字符串，
        /// `useSpriteFromMod` 不在存档里（`SaveManager.DecodeNodesInternal` 用 `SetSprite` 还原），
        /// 所以这里用 `SetSpriteAndShapeFromMod` 重新设一次；形状也从贴图重算（同 `BeanRecolor`）。
        /// 贴图按 `CC_ROAST` 取（K-125）——老存档里写成 `cc_coffee` 的成品也会在这里换成四档之一。
        /// </summary>
        private static void OnLoaded(GameItem item)
        {
            if (item == null)
            {
                return;
            }
            item.SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, SpriteForRoast(Tags.GetInt(item, Tags.Roast)));
            MarkOwned(item);
        }

        // ── 评分（A§5）──────────────────────────────────────────────

        // 评分与价格的实现在 `Price.cs`（纯函数）：`tools/PriceTable` 会原样编译那一份，
        // 文档里的算例因此和游戏用同一个算式。这里只留入口，调用点不变。

        /// <summary>`s1 = clamp(1 − |g − g*| / 6, 0, 1)`；没磨过或焦浆固定 0（B§4.2）。</summary>
        internal static float GrindScore(int roast, int grind, bool grounded)
        {
            return Price.GrindScore(roast, grind, grounded);
        }

        /// <summary>
        /// `s2 = 1 − |萃出 − d*| / 4`，**不夹下限**（K-104）：淡杯可以是负分，和水质分 s3 一致。
        /// 夹了 0 的话，0.1 ml 与 14.5 ml 拿一样的分，拆杯就白赚。分子是**实际萃出**，不是滑条值。
        /// </summary>
        internal static float DoseScore(int roast, float extractedMl, bool grounded)
        {
            return Price.DoseScore(roast, extractedMl, grounded);
        }

        /// <summary>`s3`：96 % 是零点，80 % 是 −1（B§5.5）。入参 0–1。</summary>
        internal static float WaterScore(float purity01)
        {
            return Price.WaterScore(purity01);
        }

        /// <summary>浓度系数：`clamp(浓度 / 0.26, 0.5, 1)`（B§4.3.1）。</summary>
        internal static float ConcentrationFactor(float pulpMl, float cupTotalMl)
        {
            return Price.ConcentrationFactor(pulpMl, cupTotalMl);
        }

        /// <summary>`Q = (45·s1 + 25·s2 + 30·s3) · 浓度系数`，钳到 [0, 100]。</summary>
        internal static float Quality(float s1, float s2, float s3, float concentrationFactor)
        {
            return Price.Quality(s1, s2, s3, concentrationFactor);
        }

        /// <summary>
        /// `价值 = round(m · Q / 100)`，`m = 植物质 × 12.666 + 咖啡因 × 5.39`（A§5、K-106）。
        /// **植物质只认这次萃出来的**（`(1 − 0.125) × 萃出量`）——瓶里提前倒进去的植物质不算；
        /// **咖啡因认杯里全部**（豆子带来的 + 提前掺的），按原版 60 % 纯度档折价。
        /// </summary>
        internal static int PriceOf(float extractedMl, float caffeineMl, float quality)
        {
            return Price.Of(extractedMl, caffeineMl, quality);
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

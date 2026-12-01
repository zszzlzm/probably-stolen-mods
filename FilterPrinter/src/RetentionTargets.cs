using System.Collections.Generic;

namespace FilterPrinterMod
{
    internal sealed class RetentionCategory
    {
        internal readonly string CaptionKey;
        internal readonly List<string> Liquids = new List<string>();

        internal RetentionCategory(string captionKey)
        {
            CaptionKey = captionKey;
        }
    }

    internal static class RetentionTargets
    {
        /// <summary>水也是一种普通截留目标：拦住水，其余物质通过（脱水 / 浓缩）。</summary>
        internal const string WaterId = "water";

        /// <summary>
        /// 「全部污染物」——**不是液体 id**，是一个跨 9 种污染物的组合目标（1.2.1 加）。
        /// 放在污染物页第一格。它只覆盖 <see cref="ContaminantIds"/>，不含水、不含原料（蘑菇糊）。
        /// </summary>
        internal const string AllContaminantsId = "contaminants_all";

        internal static readonly string[] ContaminantIds =
        {
            "microbe", "heavy_metal", "organic_waste", "mineral", "chemical_contaminant",
            "physical_contaminant", "microplastic", "plant_matter", "debris",
        };

        private static readonly string[] FoodIds =
        {
            "protein", "fat", "starch", "sugar", "wine_extract", WaterId,
        };

        private static readonly string[] PrecursorIds =
        {
            "dream_cap_mush", "coffee_mush", "nightmare_cap_mush",
        };

        private static readonly string[] ActiveIngredientIds =
        {
            "dream_cap_extract", "nightmare_extract", "caffeine", "fanta", "synaprest",
            "nomore", "zyanide", "contraceptive", "livestock_steroid", "livestock_immunity",
        };

        private static readonly string[] ChemicalIds =
        {
            "acid", "base", "chlorine", "reducing_agent", "stabilizing_agent",
            "methylol", "lipobond_agent", "alcohol",
        };

        internal static readonly string[] CartridgeTargetIds = Combine(
            new[] { AllContaminantsId }, ContaminantIds, FoodIds, PrecursorIds, ActiveIngredientIds, ChemicalIds);

        internal static List<RetentionCategory> BuildCategories()
        {
            List<RetentionCategory> result = new List<RetentionCategory>();
            HashSet<string> known = new HashSet<string>();

            // 污染物页：第一格是「全部污染物」（组合目标，不是某一种液体），后面接 9 种单体。
            // 它不能走 AddCategory——那里会按 LiquidDict 过滤掉非液体 id。
            RetentionCategory contaminants = new RetentionCategory("tab.contaminants");
            contaminants.Liquids.Add(AllContaminantsId);
            AddInto(contaminants, known, ContaminantIds);
            if (contaminants.Liquids.Count > 0)
            {
                result.Add(contaminants);
            }

            AddCategory(result, known, "tab.food", FoodIds);
            AddCategory(result, known, "tab.precursors", PrecursorIds);
            AddCategory(result, known, "tab.actives", ActiveIngredientIds);
            AddCategory(result, known, "tab.chemicals", ChemicalIds);
            return result;
        }

        private static string[] Combine(params string[][] groups)
        {
            List<string> list = new List<string>();
            foreach (string[] group in groups)
            {
                list.AddRange(group);
            }
            return list.ToArray();
        }

        private static void AddCategory(List<RetentionCategory> result, HashSet<string> known, string captionKey, string[] ids)
        {
            RetentionCategory category = new RetentionCategory(captionKey);
            AddInto(category, known, ids);
            if (category.Liquids.Count > 0)
            {
                result.Add(category);
            }
        }

        /// <summary>只把「本局真的存在」的液体塞进分类；重复的（如 water 同时在食品与水处理里）只收一次。</summary>
        private static void AddInto(RetentionCategory category, HashSet<string> known, string[] ids)
        {
            foreach (string id in ids)
            {
                if (!Liquid.LiquidDict.ContainsKey(id))
                {
                    continue;
                }
                if (known.Add(id))
                {
                    category.Liquids.Add(id);
                }
            }
        }

        internal static bool Blocks(string target, string liquidId)
        {
            if (string.IsNullOrEmpty(target) || string.IsNullOrEmpty(liquidId))
            {
                return false;
            }
            if (string.Equals(target, AllContaminantsId))
            {
                return IsContaminant(liquidId);
            }
            return string.Equals(target, liquidId);
        }

        private static bool IsContaminant(string liquidId)
        {
            for (int i = 0; i < ContaminantIds.Length; i++)
            {
                if (string.Equals(ContaminantIds[i], liquidId))
                {
                    return true;
                }
            }
            return false;
        }

        internal static string DisplayName(string liquidId)
        {
            if (string.Equals(liquidId, AllContaminantsId))
            {
                return Text.Get("target.all_contaminants");
            }
            Liquid liquid;
            if (!string.IsNullOrEmpty(liquidId) && Liquid.LiquidDict.TryGetValue(liquidId, out liquid) && liquid != null && !string.IsNullOrEmpty(liquid.displayName))
            {
                return liquid.displayName;
            }
            return string.IsNullOrEmpty(liquidId) ? "?" : liquidId;
        }
    }
}

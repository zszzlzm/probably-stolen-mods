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
            ContaminantIds, FoodIds, PrecursorIds, ActiveIngredientIds, ChemicalIds);

        internal static List<RetentionCategory> BuildCategories()
        {
            List<RetentionCategory> result = new List<RetentionCategory>();
            HashSet<string> known = new HashSet<string>();
            AddCategory(result, known, "tab.contaminants", ContaminantIds);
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
            if (category.Liquids.Count > 0)
            {
                result.Add(category);
            }
        }

        internal static bool Blocks(string target, string liquidId)
        {
            if (string.IsNullOrEmpty(target) || string.IsNullOrEmpty(liquidId))
            {
                return false;
            }
            return string.Equals(target, liquidId);
        }

        internal static string DisplayName(string liquidId)
        {
            Liquid liquid;
            if (!string.IsNullOrEmpty(liquidId) && Liquid.LiquidDict.TryGetValue(liquidId, out liquid) && liquid != null && !string.IsNullOrEmpty(liquid.displayName))
            {
                return liquid.displayName;
            }
            return string.IsNullOrEmpty(liquidId) ? "?" : liquidId;
        }
    }
}

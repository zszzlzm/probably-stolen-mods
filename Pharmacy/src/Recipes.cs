using System.Collections.Generic;

namespace PharmacyMod
{
    internal sealed class RecipeDef
    {
        internal readonly string Id;
        internal readonly string NameKey;
        internal readonly int Volume;
        internal readonly string IngredientId;

        internal RecipeDef(string id, string nameKey, int volume, string ingredientId)
        {
            Id = id;
            NameKey = nameKey;
            Volume = volume;
            IngredientId = ingredientId;
        }
    }

    /// <summary>
    /// 往化学精制机的配方表里加两条配方。界面每次打开都会重新读取这张表，
    /// 所以只要在本地化加载完成后追加即可，不需要 Harmony。
    /// </summary>
    internal static class Recipes
    {
        internal static readonly RecipeDef[] All =
        {
            new RecipeDef(Items.CalmAgentId, "item.calm_agent.name", Balance.CalmAgentVolume, "dream_cap_extract"),
            new RecipeDef(Items.PainkillerId, "item.painkiller_pill.name", Balance.PainkillerVolume, "fanta"),
            new RecipeDef(Items.HealingGelId, "item.healing_gel.name", Balance.HealingGelVolume, "reducing_agent")
        };

        /// <summary>本进程里由本模组实际加进表的 id；Uninstall 只删这些，避免误删同 id 的别人配方。</summary>
        private static readonly HashSet<string> installedIds = new HashSet<string>();

        /// <summary>每个 id 的冲突只警告一次，别因为 Install 被调三次刷屏。</summary>
        private static readonly HashSet<string> warnedCollisions = new HashSet<string>();

        /// <summary>把缺失的配方加进去，返回新增条数。</summary>
        internal static int Install()
        {
            int added = 0;
            for (int i = 0; i < All.Length; i++)
            {
                RecipeDef def = All[i];
                ChemFinisherRecipe existing = ChemFinisherRecipe.GetRecipeById(def.Id);
                if (existing != null)
                {
                    if (!installedIds.Contains(def.Id))
                    {
                        // 同 id 但不是本模组加的（原版、别的模组、或旧进程残留）：
                        // 不改名、不覆盖、不删除，只警告一次。
                        if (warnedCollisions.Add(def.Id))
                        {
                            PharmacyMod.LogWarning("Chem recipe id '" + def.Id
                                + "' is already registered by another source (displayName='"
                                + existing.displayName + "'); leaving it untouched.");
                        }
                        continue;
                    }
                    // 本模组自己加的（重复 Install，例如读档 / 切换语言）：刷新全部字段。
                    existing.displayName = Text.Get(def.NameKey);
                    existing.requiredVolume = def.Volume;
                    existing.isRequireDry = Balance.RequireDry;
                    existing.activeIngredientId = def.IngredientId;
                    continue;
                }
                ChemFinisherRecipe recipe = new ChemFinisherRecipe
                {
                    identifier = def.Id,
                    displayName = Text.Get(def.NameKey),
                    requiredVolume = def.Volume,
                    isRequireDry = Balance.RequireDry,
                    activeIngredientId = def.IngredientId
                };
                ChemFinisherRecipe.chemFinisherRecipes.Add(recipe);
                installedIds.Add(def.Id);
                added++;
            }
            return added;
        }

        internal static void Uninstall()
        {
            foreach (string id in installedIds)
            {
                ChemFinisherRecipe.chemFinisherRecipes.RemoveAll(
                    (ChemFinisherRecipe recipe) => recipe.identifier == id);
            }
            installedIds.Clear();
            warnedCollisions.Clear();
        }

        internal static int Total()
        {
            return ChemFinisherRecipe.chemFinisherRecipes.Count;
        }
    }
}

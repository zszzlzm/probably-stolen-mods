using System;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 和「水培种子预览 | Hydroponic Seed Preview」(3835902034) 的兼容层，做法照抄还原蕨的
    /// `SeedPreviewCompat`（那个模组自己踩过同一个坑）。
    ///
    /// 冲突原因：那个模组在种子还没发芽时画一层半透明幽灵，取图的顺序是
    /// 「先按收获物 id 查原版水培贴图 → 查不到就用**种子自己的图**」。它的判断里有一句
    /// `if (string.IsNullOrEmpty(harvestItemId) || seed.useSpriteFromMod) sprite = null;`
    /// —— 只要种子带 `useSpriteFromMod`，它就直接跳过原版贴图，退到种子图。我们把原版
    /// `coffee_bean` 换成了模组里的青绿豆贴图（`BeanRecolorPatch`），于是水培机里那颗没发芽的
    /// 咖啡豆会显示成一粒绿豆，而不是原版的咖啡树苗。
    ///
    /// 解法：不打硬引用，用反射找到 `HydroponicSeedPreview.ModEntry.AddPreview`，挂一个 postfix：
    /// 当机器里是**我们换过皮的** `coffee_bean` 时，把幽灵换成原版水培图集里的
    /// `<harvestItemId>_p`（`coffee_bean_p`），透明度和偏移沿用原 mod 刚加的那一条。
    /// 预览 mod 不在、改名或更新了，就安静地什么都不做。
    /// </summary>
    internal static class SeedPreviewCompat
    {
        private const string PreviewModEntryType = "HydroponicSeedPreview.ModEntry";
        private const string PreviewMethodName = "AddPreview";

        /// <summary>被 `BeanRecolorPatch` 换过皮的原版种子 id。</summary>
        private const string RecoloredSeedId = "coffee_bean";

        private static Harmony harmony;
        private static bool installed;
        private static bool reportedSuccess;
        private static bool reportedError;

        internal static void Install()
        {
            if (installed)
            {
                return;
            }
            try
            {
                MethodInfo target = FindPreviewMethod();
                if (target == null)
                {
                    // 预览 mod 还没加载（或没装）；OnGameLoadedInit 会再试一次。
                    return;
                }
                Harmony instance = new Harmony(CoffeeCraftMod.ModId + ".seedpreviewcompat");
                instance.Patch(target, postfix: new HarmonyMethod(typeof(SeedPreviewCompat), "Postfix"));
                harmony = instance;
                installed = true;
                if (!reportedSuccess)
                {
                    reportedSuccess = true;
                    CoffeeCraftMod.Log.Log("Hydroponic Seed Preview found; its ghost will show the vanilla coffee plant");
                }
            }
            catch (Exception e)
            {
                if (reportedError)
                {
                    return;
                }
                reportedError = true;
                CoffeeCraftMod.Log.Warning("Could not hook the Hydroponic Seed Preview mod: " + e.Message);
            }
        }

        internal static void Uninstall()
        {
            if (harmony == null)
            {
                return;
            }
            try
            {
                harmony.UnpatchAll(harmony.Id);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("Could not remove the seed preview hook: " + e.Message);
            }
            harmony = null;
            installed = false;
        }

        private static MethodInfo FindPreviewMethod()
        {
            Assembly[] assemblies = AppDomain.CurrentDomain.GetAssemblies();
            for (int i = 0; i < assemblies.Length; i++)
            {
                Type type;
                try
                {
                    type = assemblies[i].GetType(PreviewModEntryType, false);
                }
                catch (Exception)
                {
                    continue;
                }
                if (type == null)
                {
                    continue;
                }
                return AccessTools.Method(type, PreviewMethodName);
            }
            return null;
        }

        // ReSharper disable once InconsistentNaming - Harmony 按名字注入 __0/__1。
        private static void Postfix(GameItem __0, ref List<ItemSpriteModifier> __1)
        {
            try
            {
                GameItem machine = __0;
                List<ItemSpriteModifier> result = __1;
                if (machine == null || result == null || result.Count == 0)
                {
                    return;
                }
                // 生长中的机器原版自己就画真植物，预览 mod 也不会加东西。
                if (MachineProgressHelper.GetMachineState(machine) == "STATE_WORKING")
                {
                    return;
                }
                GameSlotInventory slot = MachineHydroponic.GetInputSlot(machine);
                GameItem seed = slot == null ? null : slot.childItem;
                if (seed == null || !string.Equals(seed.identifier, RecoloredSeedId, StringComparison.Ordinal))
                {
                    return;
                }
                // 只接管我们自己换过皮的豆子；别的模组改过的（或原版豆）不碰。
                if (!seed.useSpriteFromMod || !string.Equals(seed.spriteAtlasPath, CoffeeCraftMod.ModId, StringComparison.Ordinal))
                {
                    return;
                }
                string harvest = HydroponicHelper.GetHarvestItemId(seed);
                if (string.IsNullOrEmpty(harvest))
                {
                    return;
                }
                Sprite plant = RenderHandler.TryLoadFromAtlas(MachineHydroponic.ATLAS, harvest + "_p");
                if (plant == null)
                {
                    return;
                }
                // 预览 mod 的兜底幽灵就是种子自己的模组贴图；只换这一张，别碰别人的叠加层。
                CustomUIManager ui = CustomUIManager.Instance;
                Sprite ghost = ui == null ? null : ui.GetModSprite(seed.spriteAtlasPath, seed.spritePath, true);
                if (ghost == null)
                {
                    return;
                }
                for (int i = 0; i < result.Count; i++)
                {
                    ItemSpriteModifier modifier = result[i];
                    if (modifier.sprite == null || modifier.sprite == plant || modifier.sprite != ghost)
                    {
                        continue;
                    }
                    // 保留原 mod 算好的透明度（color.a 就是不透明度设置）。
                    result[i] = new ItemSpriteModifier(plant, modifier.position, modifier.orientation,
                        modifier.isFlipped, modifier.priority, modifier.haveMask, modifier.color);
                }
            }
            catch (Exception e)
            {
                if (reportedError)
                {
                    return;
                }
                reportedError = true;
                CoffeeCraftMod.Log.Warning("Seed preview compatibility failed: " + e.Message);
            }
        }
    }
}

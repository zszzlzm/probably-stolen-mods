using System;
using HarmonyLib;

namespace NutrifruitSlim
{
    /// <summary>
    /// 收获时把巨型营养果换成 32×32 的贴图（形状随之变成 2×2）。
    /// 价值、成分、卡路里都由原版工厂写好，这里一概不碰。
    /// </summary>
    [HarmonyPatch(typeof(PreBuiltItemHelper), "CreateNutrifruitHuge")]
    internal static class HugeNutrifruitPatch
    {
        /// <summary>`mod/Textures/Items/nf_huge.png`（32×32，原版 48×48 的最近邻缩小）。</summary>
        internal const string SpriteKey = "nf_huge";

        // ReSharper disable once InconsistentNaming - Harmony 按名字注入 __result。
        private static void Postfix(ref GameItem __result)
        {
            Apply(__result);
        }

        internal static void Apply(GameItem item)
        {
            if (item == null)
            {
                return;
            }
            item.SetSpriteAndShapeFromMod(NutrifruitSlimMod.ModId, SpriteKey);
        }
    }

    /// <summary>
    /// 读档补图：`useSpriteFromMod` 不写进存档，`SaveManager` 读档时只调 `SetSprite(atlas, path)`，
    /// 不补一次 `useSpriteFromMod` 图标会走原版图集、落到占位图。
    ///
    /// 只修「存档里记的就是我们这张图」的果子；老存档里原版 48×48 的巨型果
    /// （`spritePath = nutrifruit_xl`）直接跳过，保持 3×3 不动——形状在容器里就地改小有风险。
    /// </summary>
    [HarmonyPatch(typeof(HydroponicDirectory), "Nutrifruit")]
    internal static class NutrifruitLoadPatch
    {
        // ReSharper disable once InconsistentNaming - Harmony 按名字注入 __result。
        private static void Postfix(ref GameItem __result)
        {
            if (__result == null)
            {
                return;
            }
            __result.onLoaded = (Action<GameItem>)Delegate.Combine(
                __result.onLoaded, new Action<GameItem>(OnLoaded));
        }

        private static void OnLoaded(GameItem item)
        {
            if (item == null
                || !string.Equals(item.spriteAtlasPath, NutrifruitSlimMod.ModId, StringComparison.Ordinal)
                || !string.Equals(item.spritePath, HugeNutrifruitPatch.SpriteKey, StringComparison.Ordinal))
            {
                return;
            }
            HugeNutrifruitPatch.Apply(item);
        }
    }
}

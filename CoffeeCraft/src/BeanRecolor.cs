using System;
using HarmonyLib;

namespace CoffeeCraft
{
    /// <summary>
    /// 把原版咖啡豆换成青绿的生豆贴图。
    ///
    /// 原版工厂是 HydroponicDirectory.CoffeeBean()（私有，返回 1×1 的 coffee_bean）。
    /// 新造出来的豆子在 Postfix 里换皮；老存档的豆子要等 onLoaded —— 存档会把
    /// spriteAtlasPath / spritePath 覆盖回原版值，只看 useSpriteFromMod 会漏。
    /// </summary>
    [HarmonyPatch(typeof(HydroponicDirectory), "CoffeeBean")]
    internal static class BeanRecolorPatch
    {
        internal const string Sprite = "cc_bean_green";

        private static void Postfix(ref GameItem __result)
        {
            if (__result == null)
            {
                return;
            }

            GameItem item = __result;
            Apply(item);
            item.onLoaded = (Action<GameItem>)Delegate.Combine(item.onLoaded, new Action<GameItem>(Apply));
        }

        /// <summary>三个字段全对上才算换过：标志、atlas、key（见 docs/SPRITES.md §9）。</summary>
        private static void Apply(GameItem item)
        {
            if (item == null)
            {
                return;
            }

            if (item.useSpriteFromMod
                && item.spriteAtlasPath == CoffeeCraftMod.ModId
                && item.spritePath == Sprite)
            {
                return;
            }

            item.SetSpriteAndShapeFromMod(CoffeeCraftMod.ModId, Sprite);
        }
    }
}

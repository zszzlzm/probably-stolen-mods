using HarmonyLib;

namespace CoffeeCraft
{
    /// <summary>
    /// 把原版两种咖啡液体的颜色换到生豆色阶（<c>cc_bean_green</c> 的那条 ramp）。
    ///
    /// 原版这两色是**熟豆棕**：<c>caffeine</c> 的 <c>7d4f4a</c> 正是 D§3.2 里咖啡包装上印的
    /// 「豆·中」，<c>coffee_mush</c> 的 <c>4a2f38</c> 也贴着「豆·暗」。豆子既然换成了生豆绿
    /// （<see cref="BeanRecolorPatch"/>），液体跟着换，逻辑才闭环。
    ///
    /// 色值直接取贴图 ramp（D§3.1）：次暗 <c>#364F0E</c> 给豆糊（主体 <c>#5E7332</c> 太接近氯的
    /// <c>#84A251</c>，2026-11-30 换深一档），高光 <c>#BCC591</c> 给咖啡因。
    /// **只改 <c>color</c> 字符串**，不动任何数值、配方、名字。
    ///
    /// 两个必须知道的后果：
    /// * 颜色不进存档，是渲染时从 <c>Liquid</c> 静态表读的，所以老存档的瓶子下一帧就变，不用迁移；
    /// * <c>Liquid.GetColorBase</c> 把色相 60–170（绿）一律归 <c>dark</c> 瓶底，所以豆糊那瓶的底图
    ///   会从 <c>red</c> 变 <c>dark</c>——这是预期内的，原版微生物 / 氯也是绿 + dark；
    ///   咖啡因例外：它是浅色，落在 dark 上会发灰，所以由 <see cref="CaffeineBasePatch"/> 特判成 <c>blue</c>。
    /// </summary>
    internal static class LiquidRecolor
    {
        private const string CoffeeMushId = "coffee_mush";
        private const string CaffeineId = "caffeine";

        /// <summary>贴图 ramp 的次暗色（D§3.1）。比主体深、比描边浅，和氯的 `84a251` 拉开距离。</summary>
        internal const string BeanDark = "364f0e";

        /// <summary>贴图 ramp 的高光色（D§3.1）——咖啡因是提纯物，取最浅那一档。</summary>
        internal const string BeanHighlight = "bcc591";

        /// <summary>
        /// 幂等；必须在 <see cref="Liquids.Register"/> **之后**调用——那边会把
        /// <c>LiquidDict</c> 整个重建，但建的是同一批对象，所以只要顺序对，改完就一直在。
        /// </summary>
        internal static void Apply()
        {
            SetColor(CoffeeMushId, BeanDark);
            SetColor(CaffeineId, BeanHighlight);
            CoffeeCraftMod.Log.Log("recolored vanilla liquids: " + CoffeeMushId + "=#" + BeanDark
                + ", " + CaffeineId + "=#" + BeanHighlight);
        }

        private static void SetColor(string id, string hex)
        {
            Liquid liquid;
            if (!Liquid.LiquidDict.TryGetValue(id, out liquid) || liquid == null)
            {
                CoffeeCraftMod.Log.Log("recolor skipped: liquid not found " + id);
                return;
            }

            liquid.color = hex;
        }

        /// <summary>
        /// 是不是咖啡因那管浅色。入参可能是 <c>#bcc591</c> 也可能是 <c>BCC591</c>（`ColorToHex` 的格式不保证），
        /// 所以先去掉 <c>#</c> 再忽略大小写比较。
        /// </summary>
        internal static bool IsBeanHighlight(string hex)
        {
            if (string.IsNullOrEmpty(hex))
            {
                return false;
            }

            string value = hex.Trim();
            if (value.StartsWith("#"))
            {
                value = value.Substring(1);
            }

            return string.Equals(value, BeanHighlight, System.StringComparison.OrdinalIgnoreCase);
        }
    }

    /// <summary>
    /// 让**纯咖啡因**的瓶子用 <c>blue</c> 底图。
    ///
    /// 原版 <c>Liquid.GetColorBase</c> 只认 blue / red / dark 三档，绿色一律归 dark；而
    /// `#BCC591` 这种浅色压在 dark 底图上会发灰。原版对纯白酒精就是这个处理——`ffffff` 特判成 blue。
    /// 这里照抄同一招：**只改瓶底分类，不改色值**，tint 仍然是 `#BCC591`。
    ///
    /// 局限：入参是**瓶内混色后的平均色**，不是单个液体的颜色。所以
    /// * 纯咖啡因 → 平均色就是 `bcc591` → 命中，走 blue；
    /// * 兑水不影响（水没有 `color`，不参与加权平均），仍是 blue；
    /// * 和别的有色液体混 → 平均色变了，退回 dark（和原版稀释酒精一样的行为）。
    /// </summary>
    [HarmonyPatch(typeof(Liquid), nameof(Liquid.GetColorBase))]
    internal static class CaffeineBasePatch
    {
        private static void Postfix(string hexColor, ref string __result)
        {
            if (__result != "dark" || !LiquidRecolor.IsBeanHighlight(hexColor))
            {
                return;
            }

            __result = "blue";
        }
    }
}

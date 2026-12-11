using HarmonyLib;

namespace AutoFilterMod
{
    /// <summary>
    /// 电子元件的 may/can 目标函数都指向原版 <c>ModuleHelper.CanElectronicPartTarget</c>——
    /// 一个封闭白名单（提取器、冰箱、售货机、扫地机器人、RAS、反应堆等），MOD 机器在
    /// 物品侧就被一票否决，电子元件根本拖不上自动滤水机。
    ///
    /// 这里用 postfix 放行「把电子元件拖到还没升满的 af_filter 上」；装够 6 个后继续
    /// 拒绝，免得玩家白扔元件。只认 common_electronic 本身，避免误放其他共用此白名单的部件。
    ///
    /// 加载器会对本程序集自动 harmony.PatchAll（ModLoader.cs，禁用时按 id 卸载），
    /// 无需手动注册；ChemResale 的补丁类是同样的先例。
    /// </summary>
    [HarmonyPatch(typeof(ModuleHelper), nameof(ModuleHelper.CanElectronicPartTarget))]
    internal static class AutoFeedPatch
    {
        // postfix 参数名必须和原方法一字不差：反编译里是
        // CanElectronicPartTarget(GameItem electronicPart, GameItem target)（ModuleHelper.cs:608）。
        // Harmony 按名字绑定 postfix 参数，写成 part 会在打补丁时抛
        // "Parameter \"part\" not found"，进而整个模组加载失败（0.1.4 的事故）。
        private static void Postfix(GameItem electronicPart, GameItem target, ref bool __result)
        {
            if (__result || electronicPart == null || target == null)
            {
                return;
            }
            if (electronicPart.identifier != Balance.FeedPartId)
            {
                return;
            }
            __result = AutoFeed.CanAcceptPart(target);
        }
    }
}
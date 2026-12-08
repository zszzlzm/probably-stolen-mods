namespace HydroreedMineralFilter
{
    /// <summary>
    /// 水培芦苇保留有机废物模组：一个 MODULE_TYPE_HYDROPONIC 模块，走原版水培机的模块槽
    /// （`MachineHydroponic.cs:53` 的 `SetupModuleBay` 接受 MODULE_TYPE_UNIVERSAL / MODULE_TYPE_HYDROPONIC）。
    ///
    /// 模块本身不带任何数值加成（三个 bonus 全 0）：它改的是净化目标，不是产量。
    /// 和原版「水培芦苇滤芯模组」不冲突——那个走收获回调，这个走净化回调，可以同时装。
    /// </summary>
    internal static class MineralModule
    {
        internal const string ItemId = "hmf_mineral_module";
        internal const string SpriteKey = "hmf_module";
        internal const long Value = 120L;

        internal static GameItem Create()
        {
            GameItem item = ItemDirectory.CreateEmptyItem(ItemId);
            item.SetSpriteAndShapeFromMod(HydroreedMineralFilterMod.ModId, SpriteKey);
            item.name = Text.Get("module.name");
            item.shortDescription = Text.Get("module.desc");
            item.unitValue = Value;
            item.SetGameItemType("HYDROPONIC_MODULE");
            ModuleHelper.InitModuleItem(item, "MODULE_TYPE_HYDROPONIC", 0, 0, 0, isShipModule: true, Text.Get("module.effect"));
            return item;
        }
    }
}

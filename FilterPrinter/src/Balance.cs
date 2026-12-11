namespace FilterPrinterMod
{
    internal static class Balance
    {
        internal const int PrintPowerCost = 120;
        internal const int UpgradeCost = 900;
        internal const int CartridgeDurability = 900;
        internal const int CartridgeValue = 120;
        internal const int CartridgeFilterSize = 999;

        /// <summary>
        /// 「全部污染物」组合滤水器 = **单体耗电 × 3**（1.2.1）。
        /// 定为 3 倍：它一次覆盖 9 种，同价的话那 9 张单体卡就作废了；
        /// 但比买 9 张（1080）便宜，因为玩家买的是「不用先知道液体成分」的保险，不是更多吞吐。
        /// 耐久不翻倍——吞吐这个维度不白送。
        ///
        /// **用倍数而不是写死 360**：单体耗电可以在模组设置里改（`print_power`），
        /// 写死的话设置一改，组合芯就和单体脱节；用倍数则设置 0 时组合也免费。
        /// </summary>
        internal const int AllContaminantsCostMultiplier = 3;

        /// <summary>组合芯的物品价值（单体 120 的 3 倍，不随耗电设置变）。</summary>
        internal const int AllContaminantsValue = 360;

        /// <summary>打印耗电：`singleCost` 由调用方传当前生效的单体耗电（模组设置已夹取）。</summary>
        internal static int PrintCost(string target, int singleCost)
        {
            if (string.Equals(target, RetentionTargets.AllContaminantsId))
            {
                return singleCost * AllContaminantsCostMultiplier;
            }
            return singleCost;
        }

        internal static int ValueOf(string target)
        {
            return string.Equals(target, RetentionTargets.AllContaminantsId) ? AllContaminantsValue : CartridgeValue;
        }
    }
}

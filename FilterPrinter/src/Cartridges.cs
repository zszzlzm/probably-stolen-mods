namespace FilterPrinterMod
{
    internal static class Cartridges
    {
        internal const string Tag = "FP_CARTRIDGE_TAG";
        internal const string TargetTag = "FP_CARTRIDGE_TARGET_TAG";
        internal const string FilterSizeTag = "FILTER_SIZE_TAG";
        internal const int Durability = Balance.CartridgeDurability;
        internal const long Value = Balance.CartridgeValue;

        internal static string ItemId(string target)
        {
            return "fp_cartridge_" + target;
        }

        internal static bool IsCartridge(GameItem item)
        {
            return item != null && item.IsTag(Tag);
        }

        internal static string TargetOf(GameItem item)
        {
            if (item == null)
            {
                return null;
            }
            TagState state = item.GetTagReadonly(TargetTag);
            return state == null ? null : state.GetString();
        }

        internal static GameItem Create(string target)
        {
            GameItem item = ItemDirectory.CreateEmptyItem(ItemId(target));
            item.SetSpriteAndShape("Items/items_amenities", "water_filter");
            string targetName = RetentionTargets.DisplayName(target);
            item.name = Text.Get("cartridge.name", targetName);
            // 「全部污染物」是组合目标，用专门的说明：模板那句「只截留{0}，其余直接通过」
            // 读起来像「只拦一个名字叫『全部污染物』的东西」，玩家会误会它拦不拦水。
            item.shortDescription = string.Equals(target, RetentionTargets.AllContaminantsId)
                ? Text.Get("cartridge.desc.all_contaminants")
                : Text.Get("cartridge.desc", targetName);
            item.flavorText = Text.Get("cartridge.flavor");
            item.SetGameItemType("HOUSEHOLD_GOOD");
            item.SetGameItemType("FILTER");
            item.SetGameItemType("WATER_PURIFICATION_SUPPLY");
            item.ModifyTag(FilterSizeTag, (TagState state) =>
            {
                state.Enable().SetInt(Balance.CartridgeFilterSize);
            });
            item.EnableTag("WATER_FILTER");
            item.EnableTag(Tag);
            item.ModifyTag(TargetTag, (TagState state) =>
            {
                state.Enable().SetString(target);
            });
            DurabilityHelper.InitItemWithDurabilityPricingMode2(item, Durability, 0);
            item.SetValue(Balance.ValueOf(target));
            AudioHelper.InitPlasticContainer(item);
            GeneralHelper.SetItemOwned(item);
            item.onLoaded = (GameItem loaded) =>
            {
                GeneralHelper.SetItemOwned(loaded);
            };
            item.ValidateShapeState();
            return item;
        }
    }
}

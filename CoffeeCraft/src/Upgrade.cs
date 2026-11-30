using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 上架：王尔德人脉网络里的「咖啡工艺套件」（2026-11-30 玩家定）。
    ///
    /// **一个升级项给整套**：烘焙机、研磨机、咖啡机各一台 + 一本手册，直接送到后厨柜台。
    /// 三台机器都打上「破旧」特性（`ItemConditionList.SHABBY_VALUE_MOD = -75`，价值只剩四分之一），
    /// 所以 A§7.4 那条 900 + 700 + 1200 = 2800 的链，改成一次 700 —— 价格和「旧货」的叙事是对上的。
    ///
    /// 三个必须知道的点：
    ///
    /// 1. **解锁状态存在存档的 upgrade 字典里**，所以每次加载都要重新注册；
    ///    `NetworkUpgrade.RegisterModUpgrade` 按 id 幂等，重复调不会多出项（还原蕨 / 滤芯打印机同做法）。
    /// 2. **id 不能叫 `BREWER`**：原版 `NetworkUpgrade.BREWER` 是「红魔鬼酿酒厂（啤酒供应）」。
    /// 3. **`tab` 传的是 id**（`coffee_craft`），显示名走 `SetNetworkTabLabel` 的闭包；
    ///    不注册的话页签会把 id 原样显示，而且会落进原版的 Basic 页。
    /// </summary>
    internal static class Upgrade
    {
        internal const string KitId = "harness.coffee_craft.kit";

        /// <summary>整套 700 —— 三台原价合计 2800 的四分之一（旧货 −75 %）。</summary>
        internal const int KitCost = 700;

        private const string TabId = "coffee_craft";
        private const string ManualBookId = "cc_manual";

        private static bool registered;

        /// <summary>注册（幂等）。加载与开新档各调一次。</summary>
        internal static void Ensure()
        {
            if (registered)
            {
                return;
            }
            try
            {
                ModHelper.SetNetworkTabLabel(TabId, () => Text.Get("cc.upgrade.tab"));
                ModHelper.AddNetworkUpgrade(
                    CoffeeCraftMod.ModId,
                    KitId,
                    KitCost,
                    Text.Get("cc.upgrade.kit.subtitle"),
                    () => Text.Get("cc.upgrade.kit.title"),
                    () => Text.Get("cc.upgrade.kit.desc"),
                    GrantKit,
                    tab: TabId,
                    iconKey: CoffeeCraftMod.ModId + ":cc_roaster",
                    alreadyBought: () => Text.Get("cc.upgrade.bought"));
                registered = true;
                CoffeeCraftMod.Log.Log("network upgrade registered: " + KitId + " (" + KitCost + " cr)");
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("could not register the network upgrade: "
                    + e.GetType().Name + ": " + e.Message);
            }
        }

        /// <summary>关模组时把项撤掉，避免留下点不动的死项。</summary>
        internal static void Remove()
        {
            if (!registered)
            {
                return;
            }
            try
            {
                ModHelper.RemoveNetworkUpgrades(CoffeeCraftMod.ModId);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("could not remove the network upgrade: " + e.Message);
            }
            registered = false;
        }

        /// <summary>王尔德把整套旧设备送到后厨柜台：三台机器 + 一本手册。</summary>
        private static void GrantKit()
        {
            Grant(Roaster.ItemId);
            Grant(Grinder.ItemId);
            Grant(Brewer.ItemId);

            // 手册物品由 `PaperBookRegistry` 按 Books/cc_manual.json 里的 item 定义自动注册，
            // 这里直接 spawn，不用自己造工厂。
            GameItem book = PaperBookRegistry.SpawnItem(
                PaperBookRegistry.FullId(CoffeeCraftMod.ModId, ManualBookId));
            if (book == null)
            {
                CoffeeCraftMod.Log.Warning("kit: could not spawn " + ManualBookId);
                return;
            }
            ModHelper.MoveItemToBackCounter(ModHelper.SetItemOwnerShip(book, true));
            CoffeeCraftMod.Log.Log("kit granted: 3 machines (shabby) + " + ManualBookId);
        }

        private static void Grant(string itemId)
        {
            GameItem item = ModHelper.SpawnItem(itemId);
            if (item == null)
            {
                CoffeeCraftMod.Log.Error("kit: could not create " + itemId);
                return;
            }
            // 旧货：价值 −75 %，tooltip 里会多一行「破旧」。
            ItemFeatureHelper.SetShabby(item);
            ModHelper.MoveItemToBackCounter(ModHelper.SetItemOwnerShip(item, true));
        }
    }
}

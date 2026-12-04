using System;
using System.Collections.Generic;

namespace FilterPrinterMod
{
    /// <summary>
    /// 杰克逊补货（防丢），和咖啡工艺 v1.0.3 的 `InventorStock` 同一套做法（那边 K-122）。
    ///
    /// 原版夜里进店时 <c>StoreClientList.PlaceInventorInventory</c> 会摆「你现在没有的东西」，
    /// 模组用 <c>ModHook.OnPlaceInventorInventoryItemEarly</c> 插进同一张柜台。规则：
    /// - 只在**解锁过这台机器**（`harness.filter_printer.unlock` 已买）之后才摆，
    ///   没买过的人不能从这里绕过升级直接买机器；
    /// - 手上已经没有 `fp_printer` 时才摆，有就不摆；
    /// - 补的是**新机**（价值 1200，不打破旧），`isOwend: false` 摆柜台谈价买；
    /// - 买走即进入自持列表，下次进店不会再摆第二台。
    /// </summary>
    internal static class Restock
    {
        private static bool hooked;

        internal static void Hook()
        {
            if (hooked)
            {
                return;
            }
            ModHook.OnPlaceInventorInventoryItemEarly += OnInventorOffers;
            hooked = true;
        }

        internal static void Unhook()
        {
            if (!hooked)
            {
                return;
            }
            ModHook.OnPlaceInventorInventoryItemEarly -= OnInventorOffers;
            hooked = false;
        }

        private static void OnInventorOffers(List<GameItem> owned)
        {
            try
            {
                Offer(owned);
            }
            catch (Exception e)
            {
                // 摆货失败不能把整张柜台拖垮：原版还没摆完，异常会一路抛回 Arrive()。
                FilterPrinterMod.LogInfo("inventor stock failed: " + e.GetType().Name + ": " + e.Message);
            }
        }

        private static void Offer(List<GameItem> owned)
        {
            if (PlayerStore.Instance == null || EmporiumEntry.Instance == null)
            {
                return;
            }
            NetworkUpgrade upgrade = ModHelper.GetNetworkUpgrade(FilterPrinterMod.UpgradeId);
            if (upgrade == null || !upgrade.IsUnlocked())
            {
                return;
            }
            if (Owns(owned, FilterPrinterMachine.ItemId))
            {
                return;
            }
            GameItem printer = ModHelper.SpawnItem(FilterPrinterMachine.ItemId);
            if (printer == null)
            {
                return;
            }
            PlayerStore.Instance.AddDirectSellingItemToTable(printer);
            FilterPrinterMod.LogInfo("inventor stock: offered a replacement printer");
        }

        private static bool Owns(List<GameItem> owned, string itemId)
        {
            if (owned == null)
            {
                return false;
            }
            for (int i = 0; i < owned.Count; i++)
            {
                GameItem item = owned[i];
                if (item != null && string.Equals(item.identifier, itemId, StringComparison.Ordinal))
                {
                    return true;
                }
            }
            return false;
        }
    }
}

using System;
using System.Collections.Generic;

namespace CoffeeCraft
{
    /// <summary>
    /// 杰克逊补货（防丢）。原版夜里进店时 <c>StoreClientList.PlaceInventorInventory</c> 会按
    /// 「你现在有的 → 25% 概率再上架 / 你没有的 → 一定上架」摆货，模组用
    /// <c>ModHook.OnPlaceInventorInventoryItemEarly</c> 插进同一张柜台。
    ///
    /// 我们只补**买过套件、但手上已经没有**的东西：三台机器各缺一台补一台，手册缺了补一本。
    /// - 套件没买过 → 一件都不摆（杰克逊卖的是「你曾经有过、现在丢了」的东西，不是新渠道）；
    /// - 补的是**新机**，不打「破旧」（2026-12-04 玩家定：丢垃圾桶的补货该是好的才合理）；
    ///   价格就是原价 900 / 700 / 1200，手册按 <c>cc_manual.json</c> 的 50；
    /// - 补出来的东西是 <c>isOwend: false</c>：摆在柜台上要谈价买，和原版 <c>storage_bay</c> 一样。
    ///
    /// 不重复：买走之后物品变成 owned，下一次进店就进 `have`，不会再摆第二份；
    /// 没买直接走的话，<c>DrJacksonLocation.Leave</c> 会把未拥有的柜台货清掉，也不会堆积。
    /// </summary>
    internal static class InventorStock
    {
        /// <summary>手册物品 id（`mod/Books/cc_manual.json` 里 `item.id`）；书本身叫 `cc_manual`。</summary>
        private const string BookItemId = "cc_book";

        private const string BookFileId = "cc_manual";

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
                // 摆货失败绝不能把整张柜台拖垮：原版还没摆完，异常会一路抛回 Arrive()。
                CoffeeCraftMod.Log.Warning("inventor stock: " + e.GetType().Name + ": " + e.Message);
            }
        }

        private static void Offer(List<GameItem> owned)
        {
            if (PlayerStore.Instance == null || EmporiumEntry.Instance == null)
            {
                return;
            }
            NetworkUpgrade kit = ModHelper.GetNetworkUpgrade(Upgrade.KitId);
            if (kit == null || !kit.IsUnlocked())
            {
                return;
            }

            HashSet<string> have = Collect(owned);
            int offered = 0;
            if (!have.Contains(Roaster.ItemId))
            {
                offered += OfferMachine(Roaster.ItemId);
            }
            if (!have.Contains(Grinder.ItemId))
            {
                offered += OfferMachine(Grinder.ItemId);
            }
            if (!have.Contains(Brewer.ItemId))
            {
                offered += OfferMachine(Brewer.ItemId);
            }
            if (!have.Contains(BookItemId))
            {
                offered += OfferBook();
            }
            if (offered > 0)
            {
                CoffeeCraftMod.Log.Log("inventor stock: offered " + offered + " replacement(s)");
            }
        }

        private static HashSet<string> Collect(List<GameItem> owned)
        {
            HashSet<string> set = new HashSet<string>(StringComparer.Ordinal);
            if (owned == null)
            {
                return set;
            }
            for (int i = 0; i < owned.Count; i++)
            {
                GameItem item = owned[i];
                if (item != null && !string.IsNullOrEmpty(item.identifier))
                {
                    set.Add(item.identifier);
                }
            }
            return set;
        }

        /// <summary>再造一台**新**机器摆上柜台（不打破旧）。价格由 <c>Create()</c> 写好的原价决定。</summary>
        private static int OfferMachine(string itemId)
        {
            GameItem machine = ModHelper.SpawnItem(itemId);
            if (machine == null)
            {
                return 0;
            }
            PlayerStore.Instance.AddDirectSellingItemToTable(machine);
            return 1;
        }

        private static int OfferBook()
        {
            GameItem book = PaperBookRegistry.SpawnItem(
                PaperBookRegistry.FullId(CoffeeCraftMod.ModId, BookFileId));
            if (book == null)
            {
                return 0;
            }
            PlayerStore.Instance.AddDirectSellingItemToTable(book);
            return 1;
        }
    }
}

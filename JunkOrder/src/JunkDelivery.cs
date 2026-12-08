using System;

namespace JunkOrder
{
    /// <summary>
    /// 把一单垃圾送到玩家手上。
    ///
    /// 去处：库存（`invElement`）→ 后柜台（`backInvinvElement`）→ 前柜台（`frontInvinvElement`）。
    /// 三处都满时不销毁玩家的货，而是记进 `pending_junk`，下次读档/睡醒再补；玩家已经付过钱，
    /// 不能静默吞掉。
    ///
    /// 注意：**不要**用 `afterhourInventory`。它的窗口标题是「地面」，是夜间外出的临时地面格；
    /// 回店时 `EmporiumEntry.TransferAfterhourToInv` 只会把它 `Expel` 出去，并不会送回库存，
    /// 把垃圾塞进去等于丢在夜外地面上。
    ///
    /// 判定成功用 `item.parentInventory != null`，**不能**用 `GraphUtils.TryAcceptAll` 的返回值：
    /// 它返回的是“没塞进去的数量”，0 才是全部接收。之前这里把 0 当失败、把 1 当成功，
    /// 结果后柜台回退永远走不到，日志也把已送达的货记成 lost。
    /// </summary>
    internal static class JunkDelivery
    {
        private const string PendingKey = "pending_junk";

        /// <summary>还没送到的数量（存在存档 ModData 里）。</summary>
        internal static int PendingCount
        {
            get { return ModHelper.GetModDataInt(JunkOrderMod.ModId, PendingKey, 0); }
        }

        /// <summary>玩家买下一单后调用：先尝试送达，送不下的进入待补发队列。</summary>
        internal static void DeliverOrder(int amount)
        {
            if (amount <= 0)
            {
                return;
            }
            int placed = DeliverInternal(amount, "order");
            int pending = amount - placed;
            if (pending > 0)
            {
                AddPending(pending);
            }
            JunkOrderMod.LogInfo($"order settled: {placed}/{amount} placed, {pending} pending");
        }

        /// <summary>读档/睡醒时调用：把上次没送到的货再试一遍。</summary>
        internal static void DeliverPending()
        {
            int pending = PendingCount;
            if (pending <= 0)
            {
                return;
            }

            // 先清零再投递：宁可崩溃时少一批，也不要在读档后把同一批货重复发两次。
            SetPending(0);
            int placed = DeliverInternal(pending, "pending");
            int remaining = pending - placed;
            if (remaining > 0)
            {
                AddPending(remaining);
            }
            JunkOrderMod.LogInfo($"pending settled: {placed}/{pending} placed, {remaining} still pending");
        }

        private static int DeliverInternal(int amount, string source)
        {
            if (amount <= 0)
            {
                return 0;
            }
            if (EmporiumEntry.Instance == null)
            {
                JunkOrderMod.LogWarning("delivery skipped: EmporiumEntry is null (not in game yet?)");
                return 0;
            }

            int stocked = 0;
            int countered = 0;
            int fronted = 0;
            int unplaced = 0;
            for (int i = 0; i < amount; i++)
            {
                GameItem item = ModHelper.SpawnItem(Balance.JunkId);
                if (item == null)
                {
                    unplaced = amount - i;
                    break;
                }
                ModHelper.SetItemOwnerShip(item, true);

                if (TryPlace(EmporiumEntry.Instance.invElement, item))
                {
                    stocked++;
                    continue;
                }
                if (TryPlace(EmporiumEntry.Instance.backInvinvElement, item))
                {
                    countered++;
                    continue;
                }
                if (TryPlace(EmporiumEntry.Instance.frontInvinvElement, item))
                {
                    fronted++;
                    continue;
                }

                // 三处都满：清掉这个没挂进物品图的实例，数量记进待补发队列。
                GraphUtils.DestroyIfUnplaced(item, "JunkOrder: stock, back counter and front counter are full");
                unplaced++;
            }

            JunkOrderMod.LogInfo(
                $"delivery ({source}): {stocked} to stock, {countered} to back counter, {fronted} to front counter, {unplaced} unplaced");
            if (unplaced > 0)
            {
                JunkOrderMod.LogWarning($"delivery: {unplaced} junk kept for the next retry (stock, back counter and front counter are full)");
            }
            return stocked + countered + fronted;
        }

        private static bool TryPlace(GraphNodeStorage node, GameItem item)
        {
            if (node == null || item == null)
            {
                return false;
            }
            // TryAcceptAll 返回“剩余未接收数量”，但这里再用 parentInventory 确认一次：
            // 空节点、形状不合、物品已经挂到别处，都不能算成功。
            GraphUtils.TryAcceptAll(node, item);
            return item.parentInventory != null;
        }

        private static void AddPending(int amount)
        {
            if (amount <= 0)
            {
                return;
            }
            SetPending(PendingCount + amount);
        }

        private static void SetPending(int amount)
        {
            ModHelper.SetModDataInt(JunkOrderMod.ModId, PendingKey, Math.Max(0, amount));
        }
    }
}

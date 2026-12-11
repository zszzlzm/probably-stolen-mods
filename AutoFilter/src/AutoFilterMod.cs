using System;
using System.Collections.Generic;

namespace AutoFilterMod
{
    public sealed class AutoFilterMod : IMod
    {
        internal const string ModId = "harness.auto-filter";
        internal const string UpgradeId = "harness.auto_filter.unlock";

        private const string PendingKey = "pending_machines";

        private static ModLog log;
        private static bool upgradeRegistered;
        private static bool hooksInstalled;
        private static bool itemDirectoryHooked;
        private static int pendingMachines;
        private static bool pendingLoaded;

        internal static void LogInfo(string message)
        {
            if (log != null)
            {
                log.Log(message);
            }
        }

        public void Init(ModManifest manifest)
        {
            log = new ModLog(manifest);
            if (!itemDirectoryHooked)
            {
                ModHook.OnModItemDirectoryInit += OnItemDirectoryInit;
                itemDirectoryHooked = true;
            }
            log.Log("Initialized");
        }

        public void OnEnable()
        {
            if (!itemDirectoryHooked)
            {
                ModHook.OnModItemDirectoryInit += OnItemDirectoryInit;
                itemDirectoryHooked = true;
            }
            if (!hooksInstalled)
            {
                hooksInstalled = true;
                ModHook.OnGameLoadedInit += OnGameLoaded;
                ModHook.OnGameLoadedLate += OnGameLoadedLate;
                ModHook.OnNewGameStarted += OnNewGameStarted;
                ModHook.OnWakingUpLate += OnWakingUpLate;
                ModHook.OnPlaceInventorInventoryItemLate += OnJacksonStock;
            }
            AutoFilterTooltips.Hook();
            log.Log("Enabled. Filter registered: " + DirectoryMaster.Has<GameItem>(FilterMachine.ItemId));
        }

        public void OnDisable()
        {
            FilterRun.StopAll();
            Tick.Clear();
            AutoFilterTooltips.Unhook();

            if (itemDirectoryHooked)
            {
                ModHook.OnModItemDirectoryInit -= OnItemDirectoryInit;
                itemDirectoryHooked = false;
            }
            if (hooksInstalled)
            {
                hooksInstalled = false;
                ModHook.OnGameLoadedInit -= OnGameLoaded;
                ModHook.OnGameLoadedLate -= OnGameLoadedLate;
                ModHook.OnNewGameStarted -= OnNewGameStarted;
                ModHook.OnWakingUpLate -= OnWakingUpLate;
                ModHook.OnPlaceInventorInventoryItemLate -= OnJacksonStock;
            }
            if (pendingLoaded)
            {
                SavePending();
            }
            pendingMachines = 0;
            pendingLoaded = false;

            ModHelper.RemoveNetworkUpgrades(ModId);
            upgradeRegistered = false;
        }

        private static void OnGameLoaded()
        {
            EnsureUpgrade();
            LoadPending();
            DeliverPending();
        }

        private static void OnGameLoadedLate()
        {
            // Init 可能早于 EmporiumEntry 建好；Late 再补一次，pending 已清零时是 no-op。
            DeliverPending();
        }

        private static void OnNewGameStarted(string scenarioId)
        {
            pendingMachines = 0;
            pendingLoaded = true;
            SavePending();
            EnsureUpgrade();
        }

        private static void OnWakingUpLate()
        {
            DeliverPending();
        }

        /// <summary>
        /// 杰克逊的商店货架：解锁后 25% 概率带一台；如果玩家已经找不到任何一台
        /// （卖掉 / 丢垃圾桶且垃圾桶已清空等），则是 100%。
        ///
        /// 这段照原版 PlaceInventorInventory 对 water_purifier / hydroponic 的写法：
        /// `IsPlayerOwnThisItem` 会查库存、前后柜台、展示柜、垃圾桶、隐藏格、夜间地面等；
        /// 只有这些地方都没有时才是“真的没了”。
        /// </summary>
        private static void OnJacksonStock(List<GameItem> ownedItems)
        {
            if (PlayerStore.Instance == null)
            {
                return;
            }
            // 只在玩家去杰克逊店里时补货；杰克逊来玩家店里时不要往柜台塞货。
            if (MapUIManager.Instance == null
                || MapUIManager.Instance.Current == null
                || MapUIManager.Instance.Current.Id != "dr_jackson")
            {
                return;
            }
            if (!NetworkUpgrade.IsUnlocked(UpgradeId))
            {
                return;
            }

            bool anywhere = PlayerStore.Instance.IsPlayerOwnThisItem(FilterMachine.ItemId);
            if (anywhere && !RNG.Roll(Balance.JacksonStockChance))
            {
                return;
            }

            PlayerStore.Instance.AddDirectSellingItemToTable(FilterMachine.ItemId);
            LogInfo("Jackson stock: filter machine added (" + (anywhere ? "25%" : "guaranteed") + ")");
        }

        private static void EnsureUpgrade()
        {
            if (upgradeRegistered)
            {
                return;
            }
            try
            {
                ModHelper.AddNetworkUpgrade(
                    ModId,
                    UpgradeId,
                    Balance.UpgradeCost,
                    Text.Get("upgrade.subtitle"),
                    () => Text.Get("upgrade.title"),
                    () => Text.Get("upgrade.desc"),
                    GrantMachine,
                    iconKey: ModId + ":" + FilterMachine.CardSpriteName);
                upgradeRegistered = true;
                log.Log("Network upgrade registered");
            }
            catch (Exception e)
            {
                log.Warning("Could not register the network upgrade: " + e.Message);
            }
        }

        private static void OnItemDirectoryInit(ModItemDirectory directory)
        {
            if (directory == null)
            {
                return;
            }
            directory.Add(FilterMachine.ItemId, () => FilterMachine.Create());
            log.Log("Registered 1 item id");
        }

        /// <summary>解锁时先记 pending，再尝试送达；三个仓库都满时不会把机器弄丢。</summary>
        private static void GrantMachine()
        {
            pendingMachines++;
            SavePending();
            DeliverPending();
        }

        /// <summary>
        /// 库存 → 后柜台 → 前柜台。TryAcceptAll 返回剩余未接收数量，0 才是成功；
        /// 再用 parentInventory 确认物品真的挂进了物品图。
        /// </summary>
        private static void DeliverPending()
        {
            if (!pendingLoaded)
            {
                LoadPending();
            }
            if (pendingMachines <= 0)
            {
                return;
            }

            EmporiumEntry store = EmporiumEntry.Instance;
            if (store == null || PlayerStore.Instance == null)
            {
                return;
            }

            int delivered = 0;
            while (pendingMachines > 0)
            {
                GameItem item = ModHelper.SpawnItem(FilterMachine.ItemId);
                if (item == null)
                {
                    break;
                }
                ModHelper.SetItemOwnerShip(item, true);
                if (!TryPlace(store, item))
                {
                    item.Destroy();
                    break;
                }
                pendingMachines--;
                delivered++;
            }

            if (delivered > 0)
            {
                LogInfo("Delivered " + delivered + " filter machine(s); pending " + pendingMachines);
            }
            if (pendingMachines > 0)
            {
                LogInfo(pendingMachines + " machine(s) kept for the next retry (stock, back counter and front counter are full)");
            }
            SavePending();
        }

        private static bool TryPlace(EmporiumEntry store, GameItem item)
        {
            return TryStorage(store.invElement, item)
                || TryStorage(store.backInvinvElement, item)
                || TryStorage(store.frontInvinvElement, item);
        }

        private static bool TryStorage(GraphNodeStorage storage, GameItem item)
        {
            return storage != null
                && GraphUtils.TryAcceptAll(storage, item) == 0
                && item.parentInventory != null;
        }

        private static void LoadPending()
        {
            pendingLoaded = true;
            try
            {
                pendingMachines = Math.Max(0, ModHelper.GetModDataInt(ModId, PendingKey, 0));
            }
            catch (Exception e)
            {
                pendingMachines = 0;
                LogInfo("Could not read the pending machine count: " + e.Message);
            }
        }

        private static void SavePending()
        {
            try
            {
                ModHelper.SetModDataInt(ModId, PendingKey, Math.Max(0, pendingMachines));
            }
            catch (Exception e)
            {
                LogInfo("Could not save the pending machine count: " + e.Message);
            }
        }
    }
}

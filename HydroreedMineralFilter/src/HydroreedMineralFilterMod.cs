using System;

namespace HydroreedMineralFilter
{
    /// <summary>
    /// 水培芦苇保留有机废物模组。
    ///
    /// 一句话：给水培机加一个模块，装上之后这台机器里的**水培芦苇**净化水质时，
    /// 保留 `organic_waste` 而把 `mineral` 一起滤掉——正好和原版相反。
    ///
    /// 依赖：芦苇身上必须还有 `purifying` 基因。没有基因就不会走到 `PlantWaterQuality.Purify`，
    /// 模块也就没有东西可改（这是刻意的：模块是滤芯，不是泵）。
    /// </summary>
    public sealed class HydroreedMineralFilterMod : IMod
    {
        internal const string ModId = "harness.hydroreed-mineral-filter";
        internal const string UpgradeId = "harness.hydroreed_mineral_filter.unlock";

        /// <summary>
        /// 解锁价：600。参照原版「退休农夫」350（水培本体）和滤芯打印机的 900（一台机器）；
        /// 这是一个单件配件，价格放在「半个水培解锁」的位置。
        /// </summary>
        internal const int UpgradeCost = 600;

        /// <summary>解锁之后的每日复购卡：120，冷却 1 天。</summary>
        internal const string PackId = "harness.hydroreed_mineral_filter.pack";
        internal const int PackCost = 120;
        internal const int PackCooldownDays = 1;

        private const string PendingKey = "pending_modules";

        private static ModLog log;
        private static bool hooksInstalled;
        private static bool upgradeRegistered;
        private static bool packRegistered;
        private static bool debugRegistered;
        private static bool itemDirectoryHooked;

        /// <summary>已经付过钱、但后柜台/库存都放不下的模块数；读档 / 过夜时补发。</summary>
        private static int pendingModules;
        private static bool pendingLoaded;

        internal static void LogInfo(string message)
        {
            if (log != null)
            {
                log.Log(message);
            }
        }

        internal static void LogWarning(string message)
        {
            if (log != null)
            {
                log.Warning(message);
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
            LogInfo("Initialized");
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
                ModHook.OnNewGameStarted += OnNewGameStarted;
                ModHook.OnModAssetsLoaded += OnModAssetsLoaded;
            }
            // OnEnable 发生在主菜单、PlayerStore 还没构造时；这里绝不能碰
            // PlayerStore.Instance（getter 会 new PlayerStore，抛 NullReferenceException）。
            // 解锁注册和 pending 补发都放到 OnGameLoaded 里。
            LogInfo("Enabled. Module registered: " + DirectoryMaster.Has<GameItem>(MineralModule.ItemId));
        }

        public void OnDisable()
        {
            if (itemDirectoryHooked)
            {
                ModHook.OnModItemDirectoryInit -= OnItemDirectoryInit;
                itemDirectoryHooked = false;
            }
            if (hooksInstalled)
            {
                hooksInstalled = false;
                ModHook.OnGameLoadedInit -= OnGameLoaded;
                ModHook.OnNewGameStarted -= OnNewGameStarted;
                ModHook.OnModAssetsLoaded -= OnModAssetsLoaded;
            }
            ModHelper.RemoveNetworkUpgrades(ModId);
            ModHelper.RemoveDebugFunctions(ModId);
            if (pendingLoaded)
            {
                SavePending();
            }
            pendingModules = 0;
            pendingLoaded = false;
            upgradeRegistered = false;
            packRegistered = false;
            debugRegistered = false;
        }

        private static void OnItemDirectoryInit(ModItemDirectory directory)
        {
            if (directory == null)
            {
                return;
            }
            directory.Add(MineralModule.ItemId, () => MineralModule.Create());
            LogInfo("Registered item " + MineralModule.ItemId);
        }

        private static void OnGameLoaded()
        {
            EnsureUpgrade();
            LoadPending();
            DeliverPending();
        }

        private static void OnNewGameStarted(string scenarioId)
        {
            pendingModules = 0;
            pendingLoaded = true;
            SavePending();
            EnsureUpgrade();
        }

        private static void OnModAssetsLoaded(LoadedMod mod)
        {
            if (mod == null || mod.Manifest == null || mod.Manifest.ID != ModId || debugRegistered)
            {
                return;
            }
            debugRegistered = true;
            try
            {
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN, Text.Get("debug.spawn"), SpawnModule, true);
            }
            catch (Exception e)
            {
                LogWarning("Could not add the debug button: " + e.Message);
            }
        }

        private static void EnsureUpgrade()
        {
            if (!upgradeRegistered)
            {
                try
                {
                    ModHelper.AddNetworkUpgrade(
                        ModId,
                        UpgradeId,
                        UpgradeCost,
                        Text.Get("upgrade.subtitle"),
                        () => Text.Get("upgrade.title"),
                        () => Text.Get("upgrade.desc"),
                        GrantModule,
                        iconKey: ModId + ":hmf_card",
                        // 先解锁水培（退休农夫）才看得到这张卡，跟原版农场模块的获取节奏一致。
                        prerequisites: new string[1] { "RETIRED_FARMER" });
                    upgradeRegistered = true;
                    LogInfo("Network upgrade registered");
                }
                catch (Exception e)
                {
                    LogWarning("Could not register the network upgrade: " + e.Message);
                }
            }

            if (packRegistered)
            {
                return;
            }
            try
            {
                ModHelper.AddNetworkUpgrade(
                    ModId,
                    PackId,
                    PackCost,
                    Text.Get("upgrade.pack.subtitle"),
                    () => Text.Get("upgrade.pack.title"),
                    () => Text.Get("upgrade.pack.desc"),
                    GrantModule,
                    iconKey: ModId + ":hmf_card",
                    prerequisites: new string[1] { UpgradeId },
                    cooldownDays: PackCooldownDays);
                packRegistered = true;
                LogInfo("Daily refill registered (" + PackCost + " cr, cooldown " + PackCooldownDays + " day)");
            }
            catch (Exception e)
            {
                LogWarning("Could not register the daily refill: " + e.Message);
            }
        }

        /// <summary>买断解锁时送一枚：放不下就记 pending，读档 / 过夜再补，不会凭空消失。</summary>
        private static void GrantModule()
        {
            pendingModules++;
            SavePending();
            DeliverPending();
        }

        /// <summary>
        /// 先放库存，再放后柜台、前柜台；三个都满就留在 pending，
        /// 下一夜或读档时再试。没有位置时把这一枚销毁，避免留下无父节点的孤儿物品。
        /// </summary>
        private static void DeliverPending()
        {
            if (!pendingLoaded)
            {
                LoadPending();
            }
            if (pendingModules <= 0)
            {
                return;
            }
            EmporiumEntry store = EmporiumEntry.Instance;
            if (store == null || PlayerStore.Instance == null)
            {
                return;
            }

            int delivered = 0;
            while (pendingModules > 0)
            {
                GameItem item = ModHelper.SpawnItem(MineralModule.ItemId);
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
                pendingModules--;
                delivered++;
            }

            if (delivered > 0)
            {
                LogInfo("Delivered " + delivered + " organic-waste module(s); pending " + pendingModules);
            }
            if (pendingModules > 0)
            {
                LogWarning(pendingModules + " module(s) could not fit in the store; will retry on load / next night.");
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
            pendingModules = 0;
            pendingLoaded = true;
            try
            {
                int n;
                if (int.TryParse(ModHelper.GetModData(ModId, PendingKey), out n) && n > 0)
                {
                    pendingModules = n;
                }
            }
            catch (Exception e)
            {
                LogWarning("Could not read the pending module count: " + e.Message);
            }
        }

        private static void SavePending()
        {
            try
            {
                if (PlayerStore.Instance != null)
                {
                    ModHelper.SetModData(ModId, PendingKey, pendingModules.ToString());
                }
            }
            catch (Exception e)
            {
                LogWarning("Could not save the pending module count: " + e.Message);
            }
        }

        private static void SpawnModule()
        {
            GameItem item = ModHelper.SpawnItem(MineralModule.ItemId);
            if (item == null)
            {
                return;
            }
            ModHelper.SetItemOwnerShip(item, true);
            EmporiumEntry store = EmporiumEntry.Instance;
            if (store == null || !TryPlace(store, item))
            {
                item.Destroy();
                LogWarning("Could not place the debug module anywhere.");
            }
        }
    }
}

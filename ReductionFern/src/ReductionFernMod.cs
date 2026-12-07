using System;
using System.Collections.Generic;
using UnityEngine;

namespace ReductionFernMod
{
    public sealed class ReductionFernMod : IMod
    {
        internal const string ModId = "harness.reduction-fern";
        internal const string SeedId = "restoring_fern_seed";
        internal const string ProduceId = "restoring_fern";
        internal const string UpgradeId = "harness.reduction_fern.unlock";
        internal const string PackId = "harness.reduction_fern.spores";
        internal const int UpgradeCost = 450;
        /// <summary>2 颗孢子按各自 28 cr 的材料价；重复补给不赚玩家的钱。</summary>
        internal const int PackCost = 56;
        private const int PackCooldownDays = 1;
        private const int SporesPerUnlock = 2;
        private const string PendingKey = "pending_spores";

        internal static ModLog Log { get; private set; }

        private static bool hooksInstalled;
        private static bool debugRegistered;
        private static bool unlockRegistered;
        private static bool packRegistered;
        /// <summary>已经付过钱、但柜台放不下的孢子数；读档 / 过夜时补发。</summary>
        private static int pendingSpores;
        private static readonly List<(ModItemDirectory directory, string id)> registered =
            new List<(ModItemDirectory, string)>();

        public void Init(ModManifest manifest)
        {
            Log = new ModLog(manifest);
            ModHook.OnModItemDirectoryInit += OnItemDirectoryInit;
            ModHook.OnModAssetsLoaded += OnModAssetsLoaded;
            try
            {
                FernTraits.Register();
                FernPlant.Register();
            }
            catch (Exception e)
            {
                Log.Error("Could not register the plant or its trait: " + e);
            }
            HydroponicPlantArt.Install();
            SeedPreviewCompat.Install();
            Log.Log("Initialized");
        }

        public void OnEnable()
        {
            if (!hooksInstalled)
            {
                hooksInstalled = true;
                ModHook.OnGameLoadedInit += EnsureItemDirectories;
                ModHook.OnGameLoadedInit += EnsureUpgrade;
                ModHook.OnGameLoadedInit += OnLoadedDeliver;
                ModHook.OnHandlingNightlyServicesEarly += DeliverPending;
                ModHook.OnNewGameStarted += OnNewGameStarted;
            }
            EnsureItemDirectories();
            Log.Log("Enabled. Seed registered: " + DirectoryMaster.Has<GameItem>(SeedId)
                + ", fronds registered: " + DirectoryMaster.Has<GameItem>(ProduceId));
        }

        public void OnDisable()
        {
            ModHook.OnModItemDirectoryInit -= OnItemDirectoryInit;
            ModHook.OnModAssetsLoaded -= OnModAssetsLoaded;
            if (hooksInstalled)
            {
                hooksInstalled = false;
                ModHook.OnGameLoadedInit -= EnsureItemDirectories;
                ModHook.OnGameLoadedInit -= EnsureUpgrade;
                ModHook.OnGameLoadedInit -= OnLoadedDeliver;
                ModHook.OnHandlingNightlyServicesEarly -= DeliverPending;
                ModHook.OnNewGameStarted -= OnNewGameStarted;
            }
            UnregisterItems();
            HydroponicPlantArt.Uninstall();
            SeedPreviewCompat.Uninstall();
            FernPlant.Unregister();
            FernTraits.Unregister();
            ModHelper.RemoveNetworkUpgrades(ModId);
            unlockRegistered = false;
            packRegistered = false;
            SavePending();
            pendingSpores = 0;
            ModHelper.RemoveDebugFunctions(ModId);
            debugRegistered = false;
            Log.Log("Disabled");
        }

        private static void OnNewGameStarted(string scenarioId)
        {
            pendingSpores = 0;
            SavePending();
            EnsureItemDirectories();
            EnsureUpgrade();
        }

        private static void OnLoadedDeliver()
        {
            LoadPending();
            DeliverPending();
        }

        private static void LoadPending()
        {
            pendingSpores = 0;
            try
            {
                int n;
                if (int.TryParse(ModHelper.GetModData(ModId, PendingKey), out n) && n > 0)
                {
                    pendingSpores = n;
                }
            }
            catch (Exception e)
            {
                Log.Warning("Could not read the pending spore count: " + e.Message);
            }
        }

        private static void SavePending()
        {
            try
            {
                if (PlayerStore.Instance != null)
                {
                    ModHelper.SetModData(ModId, PendingKey, pendingSpores.ToString());
                }
            }
            catch (Exception e)
            {
                Log.Warning("Could not save the pending spore count: " + e.Message);
            }
        }

        /// <summary>
        /// The network offers live in the save's upgrade dictionary, so they have to be (re)registered
        /// after every load; RegisterModUpgrade is idempotent by id (NetworkUpgrade.cs:267-289).
        ///
        /// Two offers:
        /// * the one-time unlock (450 cr, 2 starter spores);
        /// * a repeatable refill (56 cr, 2 spores, 1-day cooldown) for expansion and for players
        ///   whose first grant was lost while the store was full.
        /// </summary>
        private static void EnsureUpgrade()
        {
            if (!unlockRegistered)
            {
                try
                {
                    ModHelper.AddNetworkUpgrade(
                        ModId,
                        UpgradeId,
                        UpgradeCost,
                        Text.Get("upgrade.subtitle"),
                        title: () => Text.Get("upgrade.title"),
                        description: () => Text.Get("upgrade.desc"),
                        onUnlock: GrantSpores,
                        iconKey: ModId + ":" + SeedId);
                    unlockRegistered = true;
                    Log.Log("Network upgrade registered: " + UpgradeId + " (" + UpgradeCost + " cr, "
                        + SporesPerUnlock + " spores)");
                }
                catch (Exception e)
                {
                    Log.Warning("Could not register the network upgrade: " + e.Message);
                }
            }
            if (!packRegistered)
            {
                try
                {
                    ModHelper.AddNetworkUpgrade(
                        ModId,
                        PackId,
                        PackCost,
                        Text.Get("upgrade.pack.subtitle"),
                        title: () => Text.Get("upgrade.pack.title"),
                        description: () => Text.Get("upgrade.pack.desc"),
                        onUnlock: GrantSpores,
                        iconKey: ModId + ":" + SeedId,
                        prerequisites: new[] { UpgradeId },
                        cooldownDays: PackCooldownDays);
                    packRegistered = true;
                    Log.Log("Repeatable spore refill registered: " + PackId + " (" + PackCost
                        + " cr, " + PackCooldownDays + "-day cooldown)");
                }
                catch (Exception e)
                {
                    Log.Warning("Could not register the spore refill: " + e.Message);
                }
            }
        }

        private static void GrantSpores()
        {
            pendingSpores += SporesPerUnlock;
            DeliverPending();
        }

        /// <summary>
        /// 先试柜台下的库存，再试后仓 / 前柜 / 展示柜 / 打烊仓；全满就留在 pending，
        /// 读档或过夜再发。绝不再出现「扣了钱、孢子被销毁」。
        /// </summary>
        private static void DeliverPending()
        {
            if (pendingSpores <= 0)
            {
                return;
            }
            EmporiumEntry store = EmporiumEntry.Instance;
            if (store == null)
            {
                return;
            }
            int delivered = 0;
            while (pendingSpores > 0)
            {
                GameItem item = ModHelper.SpawnItem(SeedId);
                if (item == null)
                {
                    break;
                }
                ModHelper.SetItemOwnerShip(item, true);
                if (TryPlaceSpore(store, item))
                {
                    pendingSpores--;
                    delivered++;
                    continue;
                }
                item.Destroy();
                break;
            }
            if (delivered > 0)
            {
                Log.Log("Delivered " + delivered + " spore(s); pending " + pendingSpores);
            }
            if (pendingSpores > 0)
            {
                Log.Warning(pendingSpores + " spore(s) could not fit in the store; will retry on load / next night.");
            }
            SavePending();
        }

        private static bool TryPlaceSpore(EmporiumEntry store, GameItem item)
        {
            return TryStorage(store.invElement, item)
                || TryStorage(store.backInvinvElement, item)
                || TryStorage(store.frontInvinvElement, item)
                || TryStorage(store.showcaseElement, item)
                || TryStorage(store.afterhourInventory, item);
        }

        private static bool TryStorage(GraphNodeStorage storage, GameItem item)
        {
            return storage != null && GraphUtils.TryAcceptAll(storage, item) == 0;
        }

        private static void EnsureItemDirectories()
        {
            // The preview mod's assembly may finish loading after our Init; retry the shim.
            SeedPreviewCompat.Install();
            ModItemDirectory[] directories = Resources.FindObjectsOfTypeAll<ModItemDirectory>();
            for (int i = 0; i < directories.Length; i++)
            {
                RegisterItems(directories[i]);
            }
        }

        private static void OnItemDirectoryInit(ModItemDirectory directory)
        {
            RegisterItems(directory);
        }

        private static void RegisterItems(ModItemDirectory directory)
        {
            if (directory == null)
            {
                return;
            }
            AddItem(directory, SeedId, FernItems.CreateSeed);
            AddItem(directory, ProduceId, FernItems.CreateNormal);
        }

        private static void AddItem(ModItemDirectory directory, string id, Func<GameItem> factory)
        {
            for (int i = 0; i < registered.Count; i++)
            {
                if (registered[i].directory == directory && registered[i].id == id)
                {
                    return;
                }
            }
            if (DirectoryMaster.Has<GameItem>(id))
            {
                Log.Warning("Item id '" + id + "' is already registered by someone else; not touching it.");
                return;
            }
            if (directory.Add(id, factory))
            {
                registered.Add((directory, id));
                Log.Log("Registered item id: " + id);
            }
            else
            {
                Log.Warning("Could not register item id: " + id);
            }
        }

        private static void UnregisterItems()
        {
            for (int i = 0; i < registered.Count; i++)
            {
                ModItemDirectory directory = registered[i].directory;
                if (directory != null && directory.Has(registered[i].id))
                {
                    directory.Remove(registered[i].id);
                }
            }
            registered.Clear();
        }

        private static void OnModAssetsLoaded(LoadedMod mod)
        {
            if (mod == null || mod.Manifest == null || mod.Manifest.ID != ModId)
            {
                return;
            }
            FernPlant.RefreshName();
            // Sprites only exist once the asset bundle is loaded; forget any earlier negative lookups.
            HydroponicPlantArt.ClearCache();
            // Another mod's assembly may only be loadable now; retry the preview shim (no-op once installed).
            SeedPreviewCompat.Install();
            if (debugRegistered)
            {
                return;
            }
            debugRegistered = true;
            try
            {
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN, Text.Get("debug.spawn"), SpawnSeed, true);
            }
            catch (Exception e)
            {
                Log.Warning("Could not add the debug button: " + e.Message);
            }
        }

        private static void SpawnSeed()
        {
            pendingSpores++;
            DeliverPending();
        }
    }
}

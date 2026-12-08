using System;

namespace JunkOrder
{
    /// <summary>
    /// 买垃圾。
    ///
    /// 载体是王尔德人脉网络里的一张**可重复购买、带冷却**的卡：`NetworkUpgrade` 的
    /// `cooldownDuration` 本来就是为这种「每天一次」的服务准备的（`WildNetworkUI` 会显示
    /// 「冷却：N 天」），买一次跑一次 `onUnlock`，然后 `state` 回到 1、重新可买。
    ///
    /// 为什么不照搬原版「电话订购 + 快递员上门」（`StorePhoneClient` + 供货商客户端）：
    /// 那套要新建一个供货商客户端、一套电话库存和一组对话，为一个「补缺口」的功能太重了。
    /// 人脉卡是原版现成的入口，玩家点两下就到手，也不会和以后的拾荒探险队抢生态位。
    /// </summary>
    public sealed class JunkOrderMod : IMod
    {
        internal const string ModId = "harness.junk-order";
        internal const string UpgradeId = "harness.junk_order.deliver";

        private static ModLog log;
        private static ConfigEntry<int> orderPrice;
        private static bool hooksInstalled;
        private static bool upgradeRegistered;
        private static bool debugRegistered;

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

        /// <summary>实际生效的单价总额：模组设置优先，非法值退回常量。</summary>
        internal static int OrderPrice
        {
            get
            {
                int value = orderPrice != null ? orderPrice.Value : Balance.OrderPrice;
                if (value < 0)
                {
                    return 0;
                }
                return value > 10000 ? 10000 : value;
            }
        }

        public void Init(ModManifest manifest)
        {
            log = new ModLog(manifest);
            try
            {
                orderPrice = ModHelper.GetConfig(manifest.ID).Define(
                    "order_price",
                    Balance.OrderPrice,
                    "买垃圾",
                    () => Text.Get("config.price", orderPrice != null ? orderPrice.Value : Balance.OrderPrice),
                    min: 0,
                    max: 10000,
                    tooltip: () => Text.Get("config.price_help"),
                    requiresRestart: true);
            }
            catch (Exception e)
            {
                LogWarning("Could not define the price setting: " + e.Message);
            }
            LogInfo("Initialized");
        }

        public void OnEnable()
        {
            if (!hooksInstalled)
            {
                hooksInstalled = true;
                ModHook.OnGameLoadedInit += OnGameLoaded;
                ModHook.OnGameLoadedLate += OnGameLoadedLate;
                ModHook.OnNewGameStarted += OnNewGameStarted;
                ModHook.OnModAssetsLoaded += OnModAssetsLoaded;
                ModHook.OnWakingUpLate += OnWakingUpLate;
            }
            LogInfo("Enabled");
        }

        public void OnDisable()
        {
            if (hooksInstalled)
            {
                hooksInstalled = false;
                ModHook.OnGameLoadedInit -= OnGameLoaded;
                ModHook.OnGameLoadedLate -= OnGameLoadedLate;
                ModHook.OnNewGameStarted -= OnNewGameStarted;
                ModHook.OnModAssetsLoaded -= OnModAssetsLoaded;
                ModHook.OnWakingUpLate -= OnWakingUpLate;
            }
            ModHelper.RemoveNetworkUpgrades(ModId);
            ModHelper.RemoveDebugFunctions(ModId);
            upgradeRegistered = false;
            debugRegistered = false;
        }

        private static void OnGameLoaded()
        {
            EnsureUpgrade();
            JunkDelivery.DeliverPending();
        }

        private static void OnGameLoadedLate()
        {
            // Init 可能早于 EmporiumEntry 建好；Late 再补一次，pending 已清零时是 no-op。
            JunkDelivery.DeliverPending();
        }

        private static void OnNewGameStarted(string scenarioId)
        {
            EnsureUpgrade();
        }

        private static void OnWakingUpLate()
        {
            JunkDelivery.DeliverPending();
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
                // 冷却是一天，实机验证不该等一整天：给一个直接跑「下单」的调试按钮。
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN, Text.Get("debug.deliver"), DeliverNow, true);
            }
            catch (Exception e)
            {
                LogWarning("Could not add the debug button: " + e.Message);
            }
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
                    OrderPrice,
                    Text.Get("order.subtitle"),
                    () => Text.Get("order.title"),
                    () => Text.Get("order.desc"),
                    DeliverNow,
                    // 走 mod 自己的 48×48 图标；不传的话 ResolveIcon 会退到原版「买家推荐」那张脸，
                    // 和这张卡说的是两件事。
                    iconKey: ModId + ":jo_scrap",
                    cooldownDays: Balance.OrderCooldownDays,
                    // 进「推荐」条：`NetworkUpgradeLayout.Build` 会把 `recommended` 的卡从普通网格里
                    // 抽出来、单独排成一张通栏卡插到本页最上面（`cards.Insert(0, ...)`），
                    // 标题是 UI 的「推荐」二字。不放进来的话，它只能混在下面 3×N 的网格里，
                    // 玩家每天都要往下滚去找。
                    recommended: true);
                upgradeRegistered = true;
                LogInfo("Network upgrade registered (price " + OrderPrice + ", cooldown " + Balance.OrderCooldownDays + "d)");
            }
            catch (Exception e)
            {
                LogWarning("Could not register the network upgrade: " + e.Message);
            }
        }

        private static void DeliverNow()
        {
            try
            {
                JunkDelivery.DeliverOrder(Balance.OrderAmount);
            }
            catch (Exception e)
            {
                LogWarning("delivery failed: " + e.GetType().Name + ": " + e.Message);
            }
        }
    }
}

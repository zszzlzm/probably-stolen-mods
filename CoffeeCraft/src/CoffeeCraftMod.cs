using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 入口。加载器会对本程序集跑 harmony.PatchAll，所以 BeanRecolor 和 PourTags 里
    /// 那几个 patch 不用在这里注册。
    ///
    /// 三件事按顺序发生，顺序不能换：
    /// 1. <c>OnModItemDirectoryInit</c> —— 物品目录初始化时把 id 登记进去（早于任何取物品）；
    /// 2. <c>OnGameLoadedEarly</c>    —— 注册液体 + 起时钟（此时本地化已读入，displayName 才有译文）；
    /// 3. <c>OnModAssetsLoaded</c>    —— 贴图/音效加载完，再挂调试菜单。
    /// </summary>
    public sealed class CoffeeCraftMod : IMod
    {
        internal const string ModId = "harness.coffee-craft";


        internal static ModLog Log;

        private static bool hooksInstalled;
        private static bool debugRegistered;

        public void Init(ModManifest manifest)
        {
            Log = new ModLog(manifest);
            ModHook.OnModItemDirectoryInit += OnItemDirectoryInit;
            // 预览 mod 的程序集可能在我们的 Init 之后才加载；OnGameLoadedInit 里会再试一次。
            SeedPreviewCompat.Install();
            Log.Log("Initialized");
        }

        public void OnEnable()
        {
            if (!hooksInstalled)
            {
                hooksInstalled = true;
                ModHook.OnGameLoadedEarly += OnGameLoadedEarly;
                ModHook.OnModAssetsLoaded += OnModAssetsLoaded;
                // 上架项存在存档的 upgrade 字典里，加载与开新档都要重注册一次（幂等）。
                ModHook.OnGameLoadedInit += OnGameLoadedInit;
                ModHook.OnNewGameStarted += OnNewGameStarted;
            }
            MachineTooltips.Hook();
            // 防丢：买过套件但手上丢了的机器/手册，进店时补到杰克逊的柜台上。
            InventorStock.Hook();
            // 起始专精：必须在加载时就注册，新游戏界面的图标栏读完就固定了（Scenario 类头注释）。
            Scenario.Ensure();
            Log.Log("Enabled: vanilla coffee beans use the green (unroasted) sprite; coffee pulp exists as 4 liquids");
        }

        public void OnDisable()
        {
            ModHook.OnModItemDirectoryInit -= OnItemDirectoryInit;
            MachineTooltips.Unhook();
            InventorStock.Unhook();
            if (hooksInstalled)
            {
                hooksInstalled = false;
                ModHook.OnGameLoadedEarly -= OnGameLoadedEarly;
                ModHook.OnModAssetsLoaded -= OnModAssetsLoaded;
                ModHook.OnGameLoadedInit -= OnGameLoadedInit;
                ModHook.OnNewGameStarted -= OnNewGameStarted;
            }
            Upgrade.Remove();
            SeedPreviewCompat.Uninstall();
            Scenario.Remove();
            ModHelper.RemoveDebugFunctions(ModId);
            debugRegistered = false;
        }

        private static void OnGameLoadedInit()
        {
            Upgrade.Ensure();
            // 幂等：预览 mod 先加载的话 Init 那次就已经挂上了。
            SeedPreviewCompat.Install();
        }

        private static void OnNewGameStarted(string scenarioId)
        {
            Upgrade.Ensure();
        }

        private static void OnItemDirectoryInit(ModItemDirectory directory)
        {
            if (directory == null)
            {
                return;
            }
            // M0 的探针只在本机用（K-68 / K-99）：发布版用 -NoProbe 编译，这一段根本不进 DLL。
            // 别用「放个文件就打开」那招——任何 System.IO 调用都会被加载器记成
            // 「读取或写入此电脑上任意位置的文件」这个未声明权限，模组直接不加载（E§8.5）。
            string ids = Roaster.ItemId + ", " + Grinder.ItemId + ", " + Brewer.ItemId + ", " + Coffee.ItemId;
#if COFFEE_PROBE
            directory.Add(ProbeMachine.ItemId, ProbeMachine.Create);
            ids = ProbeMachine.ItemId + ", " + ids;
#endif
            directory.Add(Roaster.ItemId, Roaster.Create);
            directory.Add(Grinder.ItemId, Grinder.Create);
            directory.Add(Brewer.ItemId, Brewer.Create);
            // 成品也要登记：读档 `SaveManager` 只调 `SetSprite`，不还原 `useSpriteFromMod`，
            // 没登记的 id 会拿到兜底空物品、贴图变空白（E§4 / K-110）。
            directory.Add(Coffee.ItemId, Coffee.CreateBase);
            Log.Log("registered item ids: " + ids);
        }

        private static void OnGameLoadedEarly()
        {
            Liquids.Register();
            // 顺序不能反：Register 会重建 LiquidDict，颜色必须在它之后写。
            LiquidRecolor.Apply();
            Tick.Ensure();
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
#if COFFEE_PROBE
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.probe.name"), SpawnProbe, true);
                // 自检：拖拽在 Unity 里没法用脚本复现（F§3），所以让游戏自己把瓶子放进槽位再跑一遍。
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.probe.selftest"), ProbeSelfTest.Run, true);
#endif
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.machine.cc_roaster.name"), SpawnRoaster, true);
                // M1 的四个档位边界与体积守恒：手拖做不了（F§3），让游戏自己灌浆、按开始、按结束。
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.roaster.selftest"), RoastSelfTest.Run, true);
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.machine.cc_grinder.name"), SpawnGrinder, true);
                // M2 的等比搬运 / 标签 / 空转 / 连续模式：同样让游戏自己跑。
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.grinder.selftest"), GrindSelfTest.Run, true);
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.machine.cc_brewer.name"), SpawnBrewer, true);
                ModHelper.AddDebugFunction(ModId, ModHelper.DEBUG_CATEGORY_SPAWN,
                    Text.Get("cc.brewer.selftest"), BrewSelfTest.Run, true);
            }
            catch (Exception e)
            {
                Log.Warning("could not add the debug spawn button: " + e.Message);
            }
        }

        private static void SpawnProbe()
        {
            GameItem item = ModHelper.SpawnItem(ProbeMachine.ItemId);
            if (item == null)
            {
                Log.Error("could not create " + ProbeMachine.ItemId);
                return;
            }
            ModHelper.MoveItemToInventory(ModHelper.SetItemOwnerShip(item, true));
            Log.Log("spawned " + ProbeMachine.ItemId + " into the player inventory");
        }

        private static void SpawnRoaster()
        {
            GameItem item = ModHelper.SpawnItem(Roaster.ItemId);
            if (item == null)
            {
                Log.Error("could not create " + Roaster.ItemId);
                return;
            }
            ModHelper.MoveItemToInventory(ModHelper.SetItemOwnerShip(item, true));
            Log.Log("spawned " + Roaster.ItemId + " into the player inventory");
        }

        private static void SpawnBrewer()
        {
            GameItem item = ModHelper.SpawnItem(Brewer.ItemId);
            if (item == null)
            {
                Log.Error("could not create " + Brewer.ItemId);
                return;
            }
            ModHelper.MoveItemToInventory(ModHelper.SetItemOwnerShip(item, true));
            Log.Log("spawned " + Brewer.ItemId + " into the player inventory");
        }

        private static void SpawnGrinder()
        {
            GameItem item = ModHelper.SpawnItem(Grinder.ItemId);
            if (item == null)
            {
                Log.Error("could not create " + Grinder.ItemId);
                return;
            }
            ModHelper.MoveItemToInventory(ModHelper.SetItemOwnerShip(item, true));
            Log.Log("spawned " + Grinder.ItemId + " into the player inventory");
        }
    }
}

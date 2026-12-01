using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 起始专精「咖啡师」（新游戏 → 专精图标栏，2026-12-01 玩家定：对标原版专精）。
    ///
    /// **一条定义，四件事**：标题 / 正文 / 三条「初始拥有」/ `onStart`。界面自己会画，
    /// 我们只管把 `StartingScenario` 注册进去（`ModHelper.AddStartingScenario`）。
    ///
    /// 三条容易漏的：
    ///
    /// 1. **必须在 `OnEnable` 注册**——新游戏界面的图标栏是 `StartingScenario.GetVisible()`，
    ///    进入主菜单之后再注册就晚了（`OnEnable` 在模组加载时跑，早于任何界面）。
    /// 2. **`onStart` 在 `NewGameData.StartGame` 里跑**，时机和原版专精发东西相同（`invElement` 已在），
    ///    所以照原版用 `GraphUtils.EmporiumTryAdd` 把东西放进店里，不走后厨柜台——原版枪匠 / 水培
    ///    的机器也是散在店面上，玩家自己搬。
    /// 3. **文案是 `Func<string>`**，切语言时重新取，所以别在注册时就把 `Text.Get` 的结果存下来。
    ///
    /// 数值（现金 −250 / 租金 +40 / 每台 100 电 / 豆 6 / 水 2）的理由见 A§7.5；
    /// 为什么这样定价、为什么给原版搅拌机和水培机，见 K-108。
    /// </summary>
    internal static class Scenario
    {
        internal const string Id = "harness.coffee-craft.barista";

        private const string IconKey = CoffeeCraftMod.ModId + ":cc_icon_barista";
        private const string ManualBookId = "cc_manual";

        /// <summary>原版搅拌机：豆子打成糊这一步用的是它，不给就断链（A§2.1）。</summary>
        private const string BlenderId = "blender";

        /// <summary>原版水培机的水槽要灌水才开工，这里用原版大瓶水。</summary>
        private const string LargeWaterId = "large_bottled_water";

        /// <summary>原版水培指南。</summary>
        private const string HydroponicGuideId = "hydroponic_guide";

        // ── 起手数值（A§7.5）──────────────────────────────────────────
        /// <summary>起步少拿的现金：水培农场主 −150、枪械匠 −450，我们取中间（整条产线四件设备）。</summary>
        private const int CashPenalty = 250;

        /// <summary>每周租金上浮：和水培农场主 / 养鱼场主同一档（原版基租 200）。</summary>
        private const int RentPenalty = 40;

        /// <summary>每台机器预装多少电：烘焙 12/炉、研磨 8/次、萃取 10/杯，100 够头一天跑一轮。</summary>
        private const int PowerPerMachine = 100;

        /// <summary>起手豆子：一颗 80 g 出 25.84 ml 糊（`SetCoffeeBeanComposition` 传的就是 80，A§1），6 颗全做咖啡约 8 杯（A§6：一颗 1.40 件）；每颗同时都能当种子。</summary>
        private const int Beans = 6;

        /// <summary>起手饮用水：一杯 90 ml，两瓶够开张（瓶子本身也是咖啡机的水箱容器）。</summary>
        private const int WaterBottles = 2;

        private static bool registered;

        /// <summary>注册（幂等）。只在 <see cref="CoffeeCraftMod.OnEnable"/> 调一次。</summary>
        internal static void Ensure()
        {
            if (registered)
            {
                return;
            }
            try
            {
                ModHelper.AddStartingScenario(
                    CoffeeCraftMod.ModId,
                    Id,
                    title: () => Text.Get("cc.scenario.barista.name"),
                    description: () => Text.Get("cc.scenario.barista.desc"),
                    startWith: new Func<string>[]
                    {
                        () => Text.Get("cc.scenario.barista.gear1"),
                        () => Text.Get("cc.scenario.barista.gear2"),
                        () => Text.Get("cc.scenario.barista.gear3"),
                    },
                    onStart: OnStart,
                    iconKey: IconKey,
                    tag: () => Text.Get("cc.scenario.barista.tag"),
                    // 原版进阶开局（枪匠 / 化学师）都是 Warning 橙色。
                    tagTone: StartingScenario.TagTone.Warning);
                registered = true;
                CoffeeCraftMod.Log.Log("starting scenario registered: " + Id);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("could not register the starting scenario: "
                    + e.GetType().Name + ": " + e.Message);
            }
        }

        /// <summary>关模组时撤掉，免得新游戏界面留一个点了没反应的图标。</summary>
        internal static void Remove()
        {
            if (!registered)
            {
                return;
            }
            try
            {
                ModHelper.RemoveStartingScenarios(CoffeeCraftMod.ModId);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("could not remove the starting scenario: " + e.Message);
            }
            registered = false;
        }

        /// <summary>开局那一刻发东西。顺序照原版：先扣钱 / 涨租，再发物。</summary>
        private static void OnStart()
        {
            PlayerStore store = PlayerStore.Instance;
            if (store == null)
            {
                CoffeeCraftMod.Log.Warning("scenario: no PlayerStore at start, nothing granted");
                return;
            }

            store.playerCash -= CashPenalty;
            store.startingRent += RentPenalty;
            store.rentValue = store.startingRent;

            // 三台机器 + 原版搅拌机 + 原版水培机：全是旧货，和三台上架同一套「破旧」说法（K-86）。
            GiveMachine(Roaster.ItemId);
            GiveMachine(Grinder.ItemId);
            GiveMachine(Brewer.ItemId);
            GiveMachine(BlenderId);
            GiveHydroponic();
            GiveGuide();
            GiveNutrients();

            GiveBook();
            GiveStock("coffee_bean", Beans);
            GiveStock("bottled_water", WaterBottles);

            CoffeeCraftMod.Log.Log("scenario '" + Id + "' started: cash " + store.playerCash
                + ", rent " + store.rentValue);
        }

        /// <summary>
        /// 原版水培机：咖啡豆**本身就是种子**（`HydroponicDirectory.CoffeeBean` 里 `SetGameItemType("SEED")`
        /// + `InitSeedItem(..., "coffee_bean")`），所以它是「自己种豆」的入口，不是摆设。
        ///
        /// 照原版水培农夫的三件套：破旧 + 100 电 + **水槽里灌好一大瓶水**。
        /// 不灌水的话 `MachineHydroponic.CanWater` 直接返回 false，机器摆在那儿永远不动。
        /// </summary>
        private static void GiveHydroponic()
        {
            GameItem hydro = PreBuiltItemHelper.CreateHydroponic();
            if (hydro == null)
            {
                CoffeeCraftMod.Log.Error("scenario: could not create hydroponic");
                return;
            }
            ItemFeatureHelper.SetShabby(hydro);
            ModHelper.SetItemOwnerShip(hydro, true);

            GameItem credit = PreBuiltItemHelper.EnergyCredit(PowerPerMachine);
            if (credit != null)
            {
                GraphUtils.TryAcceptAll(hydro, credit);
            }

            GameItem water = ModHelper.SpawnItem(LargeWaterId);
            if (water == null)
            {
                CoffeeCraftMod.Log.Warning("scenario: could not create " + LargeWaterId);
            }
            else
            {
                WaterHelper.FillWithGhostwater(water);
                GraphUtils.TryAcceptAll(hydro, water);
            }

            GraphUtils.EmporiumTryAdd(hydro);
        }

        /// <summary>水培指南：告诉玩家水槽、营养片、模块怎么用（原版水培农夫也给这本）。</summary>
        private static void GiveGuide()
        {
            GameItem guide = ModHelper.SpawnItem(HydroponicGuideId);
            if (guide == null)
            {
                CoffeeCraftMod.Log.Warning("scenario: could not create " + HydroponicGuideId);
                return;
            }
            GraphUtils.EmporiumTryAdd(ModHelper.SetItemOwnerShip(guide, true));
        }

        /// <summary>营养片：原版给一整盒（容器 + 9 片），水培每轮要消耗。</summary>
        private static void GiveNutrients()
        {
            GameItem box = PreBuiltItemHelper.FullNutrientTabletBox();
            if (box == null)
            {
                CoffeeCraftMod.Log.Warning("scenario: could not create the nutrient tablet box");
                return;
            }
            GraphUtils.EmporiumTryAdd(ModHelper.SetItemOwnerShip(box, true));
        }

        /// <summary>机器：破旧 + 预装一格电，然后散到店里（原版专精就是这么发的）。</summary>
        private static void GiveMachine(string itemId)
        {
            GameItem machine = ModHelper.SpawnItem(itemId);
            if (machine == null)
            {
                CoffeeCraftMod.Log.Error("scenario: could not create " + itemId);
                return;
            }
            ItemFeatureHelper.SetShabby(machine);
            ModHelper.SetItemOwnerShip(machine, true);

            // 预装电：烘焙机 / 研磨机 / 咖啡机 / 搅拌机的 0 号槽都是电池槽（`MachineHelper.SetupBatterySlot`）。
            GameItem credit = PreBuiltItemHelper.EnergyCredit(PowerPerMachine);
            if (credit != null)
            {
                GraphUtils.TryAcceptAll(machine, credit);
            }
            GraphUtils.EmporiumTryAdd(machine);
        }

        /// <summary>手册：物品由 `PaperBookRegistry` 按 Books/cc_manual.json 注册，这里只 spawn。</summary>
        private static void GiveBook()
        {
            GameItem book = PaperBookRegistry.SpawnItem(
                PaperBookRegistry.FullId(CoffeeCraftMod.ModId, ManualBookId));
            if (book == null)
            {
                CoffeeCraftMod.Log.Warning("scenario: could not spawn " + ManualBookId);
                return;
            }
            GraphUtils.EmporiumTryAdd(ModHelper.SetItemOwnerShip(book, true));
        }

        /// <summary>原料：原版物品，直接一件一件发（和原版专精的发法一样，不做堆叠）。</summary>
        private static void GiveStock(string itemId, int count)
        {
            for (int i = 0; i < count; i++)
            {
                GameItem item = ModHelper.SpawnItem(itemId);
                if (item == null)
                {
                    CoffeeCraftMod.Log.Error("scenario: could not create " + itemId);
                    return;
                }
                GraphUtils.EmporiumTryAdd(ModHelper.SetItemOwnerShip(item, true));
            }
        }
    }
}

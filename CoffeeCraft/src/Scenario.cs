using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 起始专精「咖啡师」（新游戏 → 专精图标栏，2026-12-01 玩家定：对标原版专精）。
    ///
    /// **一条定义，四件事**：标题 / 正文 / 五条「初始拥有」/ `onStart`。界面自己会画，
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

        /// <summary>
        /// 开局饮用水瓶：原版 `bottled_water` 只是 750 ml 的**空容器**
        /// （`FoodItemDirectory.BottledWater` 只 `InitLiquidContainerItem(750)`），必须自己灌满（K-109）。
        /// </summary>
        private const string BottledWaterId = "bottled_water";

        // ── 起手数值 ──────────────────────────────────────────────────
        // 全部来自 `Balance`（A§7.5 是唯一权威，Balance 是唯一常量表）：
        // `ScenarioCashPenalty` / `ScenarioRentPenalty` / `ScenarioPowerPerMachine` /
        // `ScenarioBeans` / `ScenarioWaters`。别在这里写裸数字。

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
                        () => Text.Get("cc.scenario.barista.gear4"),
                        () => Text.Get("cc.scenario.barista.gear5"),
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

            store.playerCash -= Balance.ScenarioCashPenalty;
            store.startingRent += Balance.ScenarioRentPenalty;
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
            GiveStock("coffee_bean", Balance.ScenarioBeans);
            GiveWater();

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

            GameItem credit = PreBuiltItemHelper.EnergyCredit(Balance.ScenarioPowerPerMachine);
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
            GameItem credit = PreBuiltItemHelper.EnergyCredit(Balance.ScenarioPowerPerMachine);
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

        /// <summary>
        /// 开局饮用水：一只空瓶在开局是**接不到水**的——`bottled_water` 只建 750 ml 容量
        /// （`FoodItemDirectory.BottledWater`），而水龙头要 `RUSTWATER_TAP` / `GUTTERFLOW_TAP`
        /// 解锁才出水（`EmporiumEntry.LoadFaucetUpdate`），前者 350，正好等于开局剩余现金。
        /// 所以这里灌满**基础水**（98–99 %，`WaterHelper.FillWithBaseWater`），
        /// 和原版水培农夫给的两袋 `water_ration_small` 同档（K-109）。
        /// </summary>
        private static void GiveWater()
        {
            for (int i = 0; i < Balance.ScenarioWaters; i++)
            {
                GameItem bottle = ModHelper.SpawnItem(BottledWaterId);
                if (bottle == null)
                {
                    CoffeeCraftMod.Log.Error("scenario: could not create " + BottledWaterId);
                    return;
                }
                WaterHelper.FillWithBaseWater(bottle);
                GraphUtils.EmporiumTryAdd(ModHelper.SetItemOwnerShip(bottle, true));
            }
        }
    }
}

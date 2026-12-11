using System.Collections.Generic;

namespace AutoFilterMod
{
    /// <summary>
    /// 自动滤水机：原料水箱的水经过 4 枚滤芯流进成品水箱。
    ///
    /// 面板照咖啡机（CoffeeCraft）的排法，滤芯四格照原版 RAS 的
    /// <c>GridPixelElement(4, 1)</c> + <c>Attach(slot, i, 0, 5, 5)</c>。
    /// 机器贴图 48×48（3×3 格）；网络解锁卡另用 36×36 的 af_card。
    /// </summary>
    internal static class FilterMachine
    {
        internal const string ItemId = "af_filter";
        internal const string SpriteName = "af_filter";
        internal const string CardSpriteName = "af_card";

        // 槽位示意图借原版图集（MachineRAS.cs:122/127 用的就是这两张）。
        private const string TankAtlas = "Items/items_aquaculture";
        private const string TankSprite = "ras_tank";
        private const string FilterAtlas = "Items/items_amenities";
        private const string FilterSprite = "water_filter";

        internal static GameItem Create()
        {
            GameSlotInventory battery = new GameSlotInventory();
            GameSlotInventory source = new GameSlotInventory();
            GameSlotInventory target = new GameSlotInventory();

            // 两个水箱槽只收「能装液体」的容器。同一瓶不能同时插两边——
            // 原版的槽位绑定本来就不允许同一件物品出现在两个 inventory 里。
            source.mayInventoryAddItemFunc = (GameItem item, GameInventory _) => IsTank(item);
            target.mayInventoryAddItemFunc = (GameItem item, GameInventory _) => IsTank(item);

            // 槽位示意图：不设的话是纯黑方块（2026-12-09 玩家指出）。
            // 原版 RAS（循环水养殖）就是这么给水箱槽和滤芯槽加背景图的（MachineRAS.cs:122/127），
            // 直接借原版图集，不额外画素材。
            source.SetBackgroundFadeSprite(TankAtlas, TankSprite);
            target.SetBackgroundFadeSprite(TankAtlas, TankSprite);

            List<GameSlotInventory> filterSlots = new List<GameSlotInventory>();
            GridPixelElement filterGrid = new GridPixelElement(Balance.FilterSlots, 1);
            for (int i = 0; i < Balance.FilterSlots; i++)
            {
                GameSlotInventory slot = new GameSlotInventory();
                slot.mayInventoryAddItemFunc = (GameItem item, GameInventory _) => IsFilter(item);
                slot.SetBackgroundFadeSprite(FilterAtlas, FilterSprite);
                filterSlots.Add(slot);
                filterGrid.Attach(slot, i, 0, 5, 5);
            }

            // 没有「读数」那块（2026-12-09 玩家定）：显示「已过多少升 / 滤除多少 / 滤芯百分比」
            // 的面板块去掉。操作照旧——按钮 + 进度 + 状态行。
            MachineryButton runButton = new MachineryButton(Text.Get("af.btn.run"));
            MachineryProgressBar progress = new MachineryProgressBar(0f);
            MachineryText statusText = MachineryText.Status(Text.Get("af.status.label"), Text.Get("af.status.idle"));

            // 上料模式按钮 + 指示灯，照咖啡研磨机的连续研磨键排法（按钮 + 灯一行，gap 4）。
            // 没装齐 6 个电子元件前整行藏掉（AutoFeed.RefreshUi），装齐才出现。
            MachineryButton feedButton = new MachineryButton(Text.Get("af.btn.feed"));
            IndicatorElement feedLamp = new IndicatorElement()
                .SetColor(IndicatorElement.IndicatorColor.Green);
            MachineryStack feedRow = MachineryStack.Horizontal(feedButton, feedLamp);
            feedRow.gap = 4;
            feedRow.Validate();

            MachineryStack control = MachineryStack.Vertical(progress, statusText, runButton, feedRow);
            control.gap = 8;
            control.Validate();

            PixelWindow window = MachineHelper.CreateMachineryWindow(
                true,
                MachineHelper.PowerPanel(battery),
                MachineHelper.Panel(Text.Get("af.panel.source"), source, "container"),
                MachineHelper.Panel(Text.Get("af.panel.target"), target, "container"),
                MachineHelper.Panel(Text.Get("af.panel.filters"), filterGrid, "filters"),
                MachineHelper.Panel(null, control, "control"));

            GameItem machine = ItemDirectory.CreateEmptyItem(ItemId)
                .SetContentWindow(window)
                .SetSpriteAndShapeFromMod(AutoFilterMod.ModId, SpriteName);

            machine.name = Text.Get("af.name");
            machine.shortDescription = Text.Get("af.desc");
            machine.flavorText = Text.Get("af.flavor");
            machine.unitValue = Balance.MachineValue;
            machine.EnableTag("CONTAINER_TAG");
            machine.EnableTag("manufacture");
            machine.EnableTag("STANDARD_MACHINE_TAG");
            machine.EnableTag("IMPORTANT_TAG");
            machine.SetGameItemType("MACHINE");
            MachineHelper.SetupBatterySlot(battery, machine);

            FilterRun run = new FilterRun(
                machine, battery, source, target, filterSlots,
                runButton, progress, statusText);
            runButton.SetCallback(run.ToggleRun);

            // 自动上料升级：拖电子元件上机器安装（共 6 个），装齐后面板出现「上料模式」开关，
            // 开着时每秒检查、自动补一瓶糊。实例由机器的 onItemTargetItemFunc / onOneSecondItemFunc
            // 委托保活，不用另外登记。
            AutoFeed feed = new AutoFeed(machine, source, target, feedButton, feedLamp, feedRow);
            feedButton.SetCallback(feed.Toggle);

            // 互锁接线：滤水和上料不能同时跑——两个都在往成品罐灌液，
            // 同时跑会叠出超量（玩家 2026-12-10 实机报的 3800 ml 糊）。
            run.Feed = feed;
            feed.Run = run;

            HookRefresh(source, run);
            HookRefresh(target, run);
            HookRefresh(battery, run);
            for (int i = 0; i < filterSlots.Count; i++)
            {
                HookRefresh(filterSlots[i], run);
            }

            machine.onLoaded = (GameItem loaded) =>
            {
                FilterRun.For(loaded)?.Restore();
                feed.Restore();
            };
            run.Restore();
            feed.Restore();

            machine.contentWindow.Validate();
            machine.Validate();
            AudioHelper.InitSmallMachine(machine);
            return machine;
        }

        private static void HookRefresh(GameSlotInventory slot, FilterRun run)
        {
            if (slot == null || run == null)
            {
                return;
            }
            slot.onSlotAddItemEndFunc += (GameItem _, GameInventory _, SlotMarker _) => run.RefreshButton();
            slot.onSlotRemoveItemEndFunc += (GameItem _, GameInventory _, SlotMarker _) => run.RefreshButton();
        }

        /// <summary>能装液体的、玩家拥有的容器。</summary>
        private static bool IsTank(GameItem item)
        {
            return item != null
                && GeneralHelper.IsItemOwned(item)
                && item.IsTag(Balance.LiquidContainerTag);
        }

        /// <summary>滤芯：原版滤水器、紫外线灯都带这个 tag。</summary>
        private static bool IsFilter(GameItem item)
        {
            return item != null
                && GeneralHelper.IsItemOwned(item)
                && item.IsTag(Balance.FilterTag);
        }
    }
}

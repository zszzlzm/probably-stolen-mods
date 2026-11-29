using System;

namespace CoffeeCraft
{
    /// <summary>
    /// 化学模块仓：三台机器共用的那一块 4×4 网格（附录 A§2.3 / E§8）。
    ///
    /// 两个必须知道的点：
    ///
    /// 1. **建仓直接用原版的方法** <c>MachineBlender.SetupChemModuleGrid</c>——原版加热板调的就是它。
    ///    它顺手做了三件事：只收 <c>MODULE_TYPE_CHEM</c>、槽位优先级 3、插进去 <c>SetModuleStuck</c>
    ///    （模块拔不出来，要「模块抽取器·高级」）。自己抄一遍只会漏掉其中一件。
    /// 2. **数模块不能借 <c>MachineBlender.GetUpgradeCount</c>**：那个读的是 <c>GetBodyStorage(item, 0)</c>，
    ///    而我们的 0 号是电池槽，永远返回 0。这里自己数仓里的 <c>MODULE_TAG</c> 子物品。
    /// </summary>
    internal static class Modules
    {
        /// <summary>模块仓在三台机器里的槽位序号（0 号留给电池）。</summary>
        internal const int BayIndex = 1;

        private const string ModuleTag = "MODULE_TAG";
        private const int BayWidth = 4;
        private const int BayHeight = 4;

        /// <summary>造一个空仓。装进 <c>MachineHelper.Panel(label, bay, "module")</c> 就是面板。</summary>
        internal static GameGridInventory CreateBay()
        {
            return new GameGridInventory(BayWidth, BayHeight);
        }

        /// <summary>
        /// 把仓绑到机器上。**必须在机器造出来之后调**（原版加热板也是这个顺序）。
        /// <paramref name="onChanged"/> 在模块进出后触发，用来重算面板（滑条上限、按钮可用性）。
        /// </summary>
        internal static void Setup(GameGridInventory bay, GameItem machine, Action onChanged)
        {
            if (bay == null || machine == null)
            {
                return;
            }
            MachineBlender.SetupChemModuleGrid(bay, machine);

            // 原版那两个回调是赋值，我们追加：不覆盖它维护 CHEMICAL_MACHINE_UPGRADE_COUNT 的逻辑。
            bay.onSlotAddItemEndFunc += (item, inventory, slot) =>
            {
                WarnIfOverflow(bay);
                Notify(onChanged);
            };
            bay.onSlotRemoveItemEndFunc += (item, inventory, slot) => Notify(onChanged);
        }

        /// <summary>
        /// 仓里能塞进多于 <c>ModuleSlots</c> 个模块的唯一途径是绕过格子碰撞的强塞
        /// （自检用的 <c>UncheckedAccept</c>，或别的 mod）。真发生时只记一行日志，
        /// 不搬动玩家的东西——读档回滚时删物品比多算一个档位更糟。
        /// </summary>
        private static void WarnIfOverflow(GameInventory bay)
        {
            int raw = RawCountIn(bay);
            if (raw <= Balance.ModuleSlots)
            {
                return;
            }
            CoffeeCraftMod.Log.Warning("module bay overflow: raw=" + raw
                + " slots=" + Balance.ModuleSlots + " (effects capped)");
        }

        private static void Notify(Action onChanged)
        {
            if (onChanged == null)
            {
                return;
            }
            try
            {
                onChanged();
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("module bay refresh threw: " + e.GetType().Name + ": " + e.Message);
            }
        }

        /// <summary>
        /// 这台机器**有效**的化学模块数：封顶在 <c>Balance.ModuleSlots</c>。
        /// 所有门槛（火力档位、连续研磨、水量、连续萃取）都只准读这个数。
        /// </summary>
        internal static int Count(GameItem machine)
        {
            return Cap(RawCount(machine));
        }

        /// <summary>仓里实际的模块个数，**不封顶**。只用于日志与自检对答案。</summary>
        internal static int RawCount(GameItem machine)
        {
            if (machine == null)
            {
                return 0;
            }
            return RawCountIn(MachineHelper.GetBodyStorage(machine, BayIndex) as GameInventory);
        }

        /// <summary>某个仓里**有效**的模块数（封顶）。面板显示用这个。</summary>
        internal static int CountIn(GameInventory bay)
        {
            return Cap(RawCountIn(bay));
        }

        /// <summary>某个仓里的实际模块个数，不封顶。</summary>
        internal static int RawCountIn(GameInventory bay)
        {
            if (bay == null || bay.childItems == null)
            {
                return 0;
            }
            int count = 0;
            for (int i = 0; i < bay.childItems.Count; i++)
            {
                GameItem module = bay.childItems[i];
                if (module != null && module.IsTag(ModuleTag))
                {
                    count++;
                }
            }
            return count;
        }

        /// <summary>把任意计数夹进 [0, ModuleSlots]。</summary>
        internal static int Cap(int raw)
        {
            int cap = Balance.ModuleSlots;
            if (raw < 0)
            {
                return 0;
            }
            return raw > cap ? cap : raw;
        }
    }
}

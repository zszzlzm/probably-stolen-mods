using System;
using System.Collections.Generic;

namespace PharmacyMod
{
    /// <summary>
    /// 游戏内自检：ModData 里有 selftest.flag 时跑一组治愈凝胶断言，写 selftest.txt。
    /// 触发点 OnGameLoadedLate / OnShutterOpenedLate / OnNewGameStarted，一个进程只跑一次；
    /// 加载时 UI 还没好（EmporiumEntry 为空）就留到开闸那一下再跑，flag 不消费。
    /// </summary>
    internal static class SelfTest
    {
        private const string FlagFile = "selftest.flag";
        private const string ReportFile = "selftest.txt";

        private static bool ran;
        private static int fails;
        private static readonly List<string> lines = new List<string>();

        internal static void TryRun(string reason)
        {
            if (ran)
            {
                return;
            }
            if (PlayerStore.Instance == null || PlayerStore.Instance.healthData == null)
            {
                return;
            }
            if (EmporiumEntry.Instance == null || EmporiumEntry.Instance.invElement == null)
            {
                return;
            }
            if (!ModHelper.ModDataFileExists(PharmacyMod.ModId, FlagFile))
            {
                return;
            }
            ran = true;
            fails = 0;
            lines.Clear();
            lines.Add("reason=" + reason);
            try
            {
                RunAll();
            }
            catch (Exception e)
            {
                Check("exception " + e.GetType().Name + ": " + e.Message, false);
            }
            lines.Add("RESULT " + (fails == 0 ? "PASS" : "FAIL(" + fails + ")"));
            ModHelper.WriteModDataFileText(PharmacyMod.ModId, ReportFile, string.Join("\n", lines.ToArray()));
        }

        private static void Check(string name, bool ok, string detail = "")
        {
            if (!ok)
            {
                fails++;
            }
            lines.Add((ok ? "PASS " : "FAIL ") + name + (detail.Length > 0 ? " | " + detail : ""));
        }

        private static void RunAll()
        {
            HealthData hd = PlayerStore.Instance.healthData;
            int origWound = hd.woundState;
            bool origStable = hd.isWoundStable;
            bool origFresh = hd.isWoundedFresh;

            // 1. 配方
            ChemFinisherRecipe recipe = ChemFinisherRecipe.GetRecipeById(Items.HealingGelId);
            Check("recipe registered", recipe != null);
            if (recipe != null)
            {
                Check("recipe fields 10ml/reducing_agent/dry",
                    recipe.requiredVolume == Balance.HealingGelVolume
                    && recipe.activeIngredientId == "reducing_agent"
                    && recipe.isRequireDry);
            }

            // 2. 物品注册与属性
            Check("item registered", DirectoryMaster.Item(Items.HealingGelId) != null);
            GameItem probe = Items.CreateHealingGel();
            Check("value = 8", probe.unitValue == Balance.HealingGelValue, probe.unitValue.ToString());
            List<string> types = probe.GetGameItemType();
            Check("types MEDICAL only",
                types.Contains("MEDICAL") && !types.Contains("NARCOTIC")
                && !types.Contains("SUBSTANCE") && !types.Contains("CONTRABAND"),
                string.Join(",", types.ToArray()));
            Check("ITEM_MEDICAL_TAG", probe.IsTag("ITEM_MEDICAL_TAG"));
            Check("CHEM_ITEM_TAG", probe.IsTag("CHEM_ITEM_TAG"));
            Check("has purity feature", ChemicalProductHelper.HasChemicalPurity(probe));
            double purity = ChemicalProductHelper.GetPurity(probe);
            Check("purity 60-80", purity >= Balance.MinPurity && purity <= Balance.MaxPurity, purity.ToString("F1"));

            // 3. 不稳定伤：稳定 + 减 1 + 清 fresh + 消耗
            hd.isWoundStable = false;
            hd.woundState = 7;
            hd.isWoundedFresh = true;
            GameItem gel = Items.CreateHealingGel();
            ModHelper.SetItemOwnerShip(gel, true);
            ModHelper.MoveItemToInventory(gel);
            Check("gel lands in inventory", EmporiumEntry.Instance.invElement.childItems.Contains(gel));
            Check("mayActivate on unstable wound", Invoke(gel, true));
            gel.onActivateSlotItemFunc?.Invoke(gel, null, null);
            Check("unstable heal: stable + woundState 6 + fresh cleared",
                hd.isWoundStable && hd.woundState == 6 && !hd.isWoundedFresh);
            Check("gel consumed", !EmporiumEntry.Instance.invElement.childItems.Contains(gel));

            // 4. 稳定伤也能敷（本次改动点）：仍减 1
            hd.isWoundStable = true;
            hd.woundState = 4;
            hd.isWoundedFresh = false;
            GameItem gel2 = Items.CreateHealingGel();
            ModHelper.SetItemOwnerShip(gel2, true);
            ModHelper.MoveItemToInventory(gel2);
            Check("mayActivate on stable wound", Invoke(gel2, true));
            gel2.onActivateSlotItemFunc?.Invoke(gel2, null, null);
            Check("stable wound still -1", hd.woundState == 3 && hd.isWoundStable);

            // 5. 满血不穿负数
            hd.woundState = 0;
            hd.isWoundStable = true;
            GameItem gel3 = Items.CreateHealingGel();
            ModHelper.SetItemOwnerShip(gel3, true);
            ModHelper.MoveItemToInventory(gel3);
            gel3.onActivateSlotItemFunc?.Invoke(gel3, null, null);
            Check("full health no negative", hd.woundState == 0);

            // 6. 精制机：10ml 还原剂可出、不够不可出、带水不可出
            if (recipe != null)
            {
                GameItem jar = MakeJar(50000);
                WaterHelper.AddLiquid(jar, "reducing_agent", 10000);
                Check("finisher: 10ml reducing agent -> output", recipe.CanOutput(jar));
                GameItem jar2 = MakeJar(50000);
                WaterHelper.AddLiquid(jar2, "reducing_agent", 9999);
                Check("finisher: 9999ml -> no output", !recipe.CanOutput(jar2));
                GameItem jar3 = MakeJar(50000);
                WaterHelper.AddLiquid(jar3, "water", 10000);
                Check("finisher: wet -> no output", !recipe.CanOutput(jar3));
                jar.Destroy();
                jar2.Destroy();
                jar3.Destroy();
            }

            probe.Destroy();

            // 还原存档状态
            hd.woundState = origWound;
            hd.isWoundStable = origStable;
            hd.isWoundedFresh = origFresh;
        }

        /// <summary>mayActivateSlotItemFunc 为 null 视为没限制（true）。</summary>
        private static bool Invoke(GameItem item, bool expect)
        {
            if (item.mayActivateSlotItemFunc == null)
            {
                return expect;
            }
            return item.mayActivateSlotItemFunc(item, null, null) == expect;
        }

        private static GameItem MakeJar(int capacity)
        {
            GameItem jar = ItemDirectory.CreateEmptyItem("selftest_jar");
            jar.ModifyTag("LIQUID_CONTAINER_TAG", (TagState state) => state.Enable());
            jar.ModifyTag("LIQUID_CONTAINER_CAPACITY", (TagState state) => state.Enable().SetInt(capacity));
            return jar;
        }
    }
}
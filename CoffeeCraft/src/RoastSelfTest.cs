using System;
using System.Collections.Generic;
using System.Text;

namespace CoffeeCraft
{
    /// <summary>
    /// 烘焙机 `cc_roaster` 的**游戏内自检**（F§3 的分工：能断言的交给自检，拖放留给手）。
    ///
    /// 它验的是 M1 真正难对的那几条数字：
    /// * 四个真实档位边界 `25 / 50 / 75 %` → 浅 / 中 / 深 / 焦；
    /// * **体积守恒**（R§3.3.1）：进 20 ml 浆，出来还是 20 ml，只是换了个相；
    /// * 一瓶里永远只有一种 `cc_*`（研磨机「恰好一种」判据靠它）；
    /// * 自动结束走的是「显示烘焦点」而不是 100 %（A§3.2）。
    ///
    /// 为了快，自检把火力拨到 5 档（一炉 2.5 s），并且插 2 个化学模块把上限抬到 6 档——
    /// 玩家侧没有这条捷径，这是测试专用。
    ///
    /// 结果写进 ModData 文件夹的 <c>roastselftest.txt</c>。
    /// </summary>
    internal static class RoastSelfTest
    {
        private const string ReportFile = "roastselftest.txt";

        private const string BottleId = "bottled_water";
        private const string BatteryId = "energy_credit";
        private const string ModuleId = "chem_module";

        /// <summary>放 20 ml 浆：够读出体积，又不至于把瓶子灌满。</summary>
        private const int PulpMl = 20;

        /// <summary>自检用 5 档：一炉 2.5 s，四个档位七八秒跑完。</summary>
        private const int Heat = 5;

        /// <summary>抬上限用的模块数：2 个 → 2 + 2×2 = 6 档 ≥ 5。</summary>
        private const int ModulesForHeat = 2;

        private sealed class Case
        {
            internal readonly float At;
            internal readonly string Expect;
            internal readonly bool AutoEnd;

            internal Case(float at, string expect, bool autoEnd = false)
            {
                At = at;
                Expect = expect;
                AutoEnd = autoEnd;
            }
        }

        private static readonly Case[] cases =
        {
            new Case(0.30f, Liquids.Light),
            new Case(0.55f, Liquids.Medium),
            new Case(0.80f, Liquids.Dark),
            // 不按结束：让它自己走到显示烘焦点 1 − s = 90 %（A§3.2）。
            new Case(0f, Liquids.Burnt, true)
        };

        private static readonly List<string> lines = new List<string>();
        private static int failures;

        internal static void Run()
        {
            lines.Clear();
            failures = 0;

            GameItem machine = null;
            try
            {
                machine = Setup();
            }
            catch (Exception e)
            {
                Fail("setup threw " + e.GetType().Name + ": " + e.Message);
            }

            Roaster.RoastRun run = Roaster.RunFor(machine);
            if (machine == null || run == null)
            {
                if (machine != null)
                {
                    Fail("no run state for the spawned machine");
                }
                Flush();
                return;
            }

            GameInventory bottleSlot = MachineHelper.GetBodyStorage(machine, 2) as GameInventory;
            GameItem bottle = bottleSlot != null && bottleSlot.childItems.Count > 0 ? bottleSlot.childItems[0] : null;
            if (bottle == null)
            {
                Fail("the pulp bottle did not land in slot 2");
                Flush();
                return;
            }

            int index = 0;
            bool awaiting = false;
            float waited = 0f;

            Action startNext = () =>
            {
                run.Start();
                awaiting = run.IsRunning;
                if (!awaiting)
                {
                    Fail("start refused for case " + cases[index].Expect);
                }
            };

            Action<float> watch = null;
            watch = dt =>
            {
                waited += dt;
                if (waited > 40f)
                {
                    Fail("timeout at case " + cases[index].Expect);
                    Tick.Remove(watch);
                    Flush();
                    return;
                }

                if (run.IsRunning)
                {
                    Case current = cases[index];
                    if (!current.AutoEnd && run.Progress >= current.At)
                    {
                        run.Stop();
                    }
                    return;
                }

                if (!awaiting)
                {
                    Tick.Remove(watch);
                    Flush();
                    return;
                }
                awaiting = false;

                Verify(bottle, cases[index]);
                index++;
                if (index >= cases.Length)
                {
                    Tick.Remove(watch);
                    Flush();
                    return;
                }
                startNext();
            };

            startNext();
            if (!awaiting)
            {
                Flush();
                return;
            }
            Tick.Add(watch);
        }

        /// <summary>造机器、灌浆、插模块、放电池与瓶子。</summary>
        private static GameItem Setup()
        {
            GameItem machine = ModHelper.SpawnItem(Roaster.ItemId);
            if (machine == null)
            {
                Fail("SpawnItem(" + Roaster.ItemId + ") returned null");
                return null;
            }
            ModHelper.SetItemOwnerShip(machine, true);
            Ok("spawn", Roaster.ItemId);

            GameItem bottle = Owned(BottleId);
            GameItem cell = Owned(BatteryId);
            if (bottle == null || cell == null)
            {
                return null;
            }

            WaterHelper.AddLiquid(bottle, Liquids.VanillaPulp, PulpMl * 1000);
            int pulp = Liquids.PulpAmount(bottle);
            Ok("fill", "coffee_mush=" + Text.Decimal1(Liquids.Ml(pulp)) + " ml (expected " + PulpMl + ")");
            if (Math.Abs(Liquids.Ml(pulp) - PulpMl) > 0.5f)
            {
                Fail("bottle holds " + Text.Decimal1(Liquids.Ml(pulp)) + " ml, expected " + PulpMl);
            }

            bool cellOk = Accept(machine, 0, cell);
            bool bottleOk = Accept(machine, 2, bottle);
            Ok("place", "battery=" + Flag(cellOk) + " bottle=" + Flag(bottleOk));
            if (!cellOk || !bottleOk)
            {
                return null;
            }

            for (int i = 0; i < ModulesForHeat; i++)
            {
                GameItem module = Owned(ModuleId);
                if (module == null)
                {
                    return null;
                }
                if (!Accept(machine, Modules.BayIndex, module))
                {
                    Fail("module " + (i + 1) + " rejected by the bay");
                    return null;
                }
            }
            Ok("modules", "count=" + Modules.Count(machine) + " (expected " + ModulesForHeat + ")");

            Roaster.RoastRun run = Roaster.RunFor(machine);
            int cap = Roaster.HeatCap(Modules.Count(machine));
            if (cap < Heat)
            {
                Fail("heat cap " + cap + " is below the test heat " + Heat);
            }
            if (run != null)
            {
                run.OnHeatChanged(Heat);
            }
            Ok("heat", Heat + " (cap " + cap + ", total "
                + Roaster.SecondsShort(Roaster.TotalFor(Heat)) + ")");
            return machine;
        }

        /// <summary>一炉结束后的对答案：只有期望的那一种浆、体积不变、标签对得上。</summary>
        private static void Verify(GameItem bottle, Case done)
        {
            float total = 0f;
            int others = 0;
            for (int i = 0; i < Liquids.PulpIds.Length; i++)
            {
                int amount = Liquids.AmountOf(bottle, Liquids.PulpIds[i]);
                total += Liquids.Ml(amount);
                if (amount > 0 && Liquids.PulpIds[i] != done.Expect)
                {
                    others++;
                }
            }
            float want = Liquids.Ml(Liquids.AmountOf(bottle, done.Expect));

            string tag = "case " + done.Expect;
            if (others == 0 && Math.Abs(want - PulpMl) <= 0.5f)
            {
                Ok(tag, "ok " + Text.Decimal1(want) + " ml, no other pulp, total "
                    + Text.Decimal1(total) + " ml");
            }
            else
            {
                Fail(tag + ": " + Text.Decimal1(want) + " ml of it, " + others
                    + " other pulp phase(s), total " + Text.Decimal1(total) + " ml");
            }

            int level = Liquids.RoastLevelOf(bottle);
            int wantLevel = Array.IndexOf(Liquids.RoastIds, done.Expect);
            if (level == wantLevel)
            {
                Ok(tag + " tag", "CC_ROAST=" + level);
            }
            else
            {
                Fail(tag + " tag: CC_ROAST=" + level + ", expected " + wantLevel);
            }
        }

        // ── 小工具（与 ProbeSelfTest 同一套口径）─────────────────────

        private static GameItem Owned(string id)
        {
            GameItem item = ModHelper.SpawnItem(id);
            if (item == null)
            {
                Fail("SpawnItem(" + id + ") returned null");
                return null;
            }
            ModHelper.SetItemOwnerShip(item, true);
            return item;
        }

        private static bool Accept(GameItem machine, int index, GameItem item)
        {
            GameInventory slot = MachineHelper.GetBodyStorage(machine, index) as GameInventory;
            if (slot == null)
            {
                Fail("storage index " + index + " is not an inventory");
                return false;
            }
            try
            {
                return slot.UncheckedAccept(item);
            }
            catch (Exception e)
            {
                Fail("index " + index + " accept threw " + e.GetType().Name + ": " + e.Message);
                return false;
            }
        }

        private static string Flag(bool value)
        {
            return value ? "ok" : "REJECTED";
        }

        private static void Ok(string key, string value)
        {
            lines.Add(Pad(key) + "ok     " + value);
        }

        private static void Fail(string message)
        {
            failures++;
            lines.Add(Pad("FAIL") + "FAIL   " + message);
        }

        private static string Pad(string key)
        {
            return key.Length >= 12 ? key + " " : key + new string(' ', 12 - key.Length);
        }

        private static void Flush()
        {
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("cc_roaster selftest @ " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            for (int i = 0; i < lines.Count; i++)
            {
                sb.AppendLine(lines[i]);
            }
            sb.AppendLine(failures == 0 ? "RESULT       PASS" : "RESULT       FAIL (" + failures + ")");
            string text = sb.ToString();

            try
            {
                ModHelper.WriteModDataFileText(CoffeeCraftMod.ModId, ReportFile, text);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("could not write " + ReportFile + ": " + e.Message);
            }

            string folder = "<unknown>";
            try
            {
                folder = ModHelper.GetModDataFolder(CoffeeCraftMod.ModId);
            }
            catch
            {
            }
            CoffeeCraftMod.Log.Log("roast selftest " + (failures == 0 ? "PASS" : "FAIL(" + failures + ")")
                + " -> " + folder + "\\" + ReportFile);
            for (int i = 0; i < lines.Count; i++)
            {
                CoffeeCraftMod.Log.Log("  " + lines[i]);
            }
        }
    }
}

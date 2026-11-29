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
    /// 后五炉专测**浆与浆之间的转化**（K-75：回炉只能往上走，焦浆是终点）：
    /// * `cc_medium → cc_dark`：整瓶熟浆回炉，往上换一档；
    /// * 深烘只烤到 30 %：时间只够浅烘，但地板是深烘 → **仍是深烘**，掉不回去；
    /// * `cc_light 12 ml + coffee_mush 8 ml`：混合瓶合并成同一档，合计仍是 20 ml；
    /// * `p < 0.25`：生浆与熟浆都原样退回，连 `CC_ROAST` 都不动；
    /// * 最后放一瓶 `cc_burnt`：按「开始」必须被拒（焦浆换不成任何东西）。
    ///
    /// 瓶里另外常驻 100 ml 水——每炉都验它一分不少，证明换相只碰「浆」这一相（R§2）。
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

        /// <summary>瓶里常驻的水：每炉都验它没被动过（R§2「其余液体一个不动」）。</summary>
        private const int WaterMl = 100;

        private const string WaterId = "water";

        /// <summary>自检用 5 档：一炉 2.5 s，四个档位七八秒跑完。</summary>
        private const int Heat = 5;

        /// <summary>抬上限用的模块数：2 个 → 2 + 2×2 = 6 档 ≥ 5。</summary>
        private const int ModulesForHeat = 2;

        /// <summary>一炉开火前把瓶子重灌成什么；null = 沿用上一炉留下的浆。</summary>
        private sealed class Fill
        {
            internal readonly string[] Ids;
            internal readonly float[] Ml;

            internal Fill(float[] ml, params string[] ids)
            {
                Ids = ids;
                Ml = ml;
            }
        }

        private sealed class Case
        {
            internal readonly string Label;
            internal readonly float At;
            internal readonly string Expect;
            internal readonly bool AutoEnd;
            internal readonly Fill Input;

            internal Case(string label, float at, string expect, bool autoEnd = false, Fill input = null)
            {
                Label = label;
                At = at;
                Expect = expect;
                AutoEnd = autoEnd;
                Input = input;
            }
        }

        /// <summary>
        /// 八炉 + 一次「拒绝开始」。
        ///
        /// 后半段测的是 K-75 那张转化表：**回炉只能往上走**，而且焦浆是终点。
        /// </summary>
        private static readonly Case[] cases =
        {
            // ① 生浆 → 四档（M1 的验收点，后三炉都是拿上一炉的成品接着烘）
            new Case("mush->light", 0.30f, Liquids.Light),
            new Case("mush->medium", 0.55f, Liquids.Medium),
            new Case("mush->dark", 0.80f, Liquids.Dark),
            // 不按结束：让它自己走到显示烘焦点 1 − s = 90 %（A§3.2）。
            new Case("mush->burnt", 0f, Liquids.Burnt, true),

            // ② 熟浆往上走：中 → 深（K-75 允许的那条边）
            new Case("medium->dark", 0.80f, Liquids.Dark, false,
                new Fill(new[] { 20f }, Liquids.Medium)),
            // ③ 时间只够浅烘，但地板是深烘 → 仍是深烘，掉不回去（K-75）
            new Case("dark->dark", 0.30f, Liquids.Dark, false,
                new Fill(new[] { 20f }, Liquids.Dark)),

            // ④ 混合瓶：浅烘 12 + 生浆 8 一起进，合并成同一档 20（R§3.3.1）
            new Case("mixed->medium", 0.55f, Liquids.Medium, false,
                new Fill(new[] { 12f, 8f }, Liquids.Light, Liquids.VanillaPulp)),

            // ⑤ 不足 25 %：生浆与熟浆都原样退回，标签也不动
            new Case("mush->noop", 0.10f, Liquids.VanillaPulp, false,
                new Fill(new[] { 20f }, Liquids.VanillaPulp)),
            new Case("dark->noop", 0.10f, Liquids.Dark, false,
                new Fill(new[] { 20f }, Liquids.Dark))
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
                Prepare(bottle, cases[index].Input);
                TopUpBattery(machine);
                run.Start();
                awaiting = run.IsRunning;
                if (!awaiting)
                {
                    Fail("start refused for case " + cases[index].Label);
                }
            };

            Action<float> watch = null;
            watch = dt =>
            {
                waited += dt;
                if (waited > 40f)
                {
                    Fail("timeout at case " + cases[index].Label);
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
                    CheckBurntRefused(bottle, run);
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

            WaterHelper.AddLiquid(bottle, Liquids.VanillaPulp, Liquids.Ul(PulpMl));
            WaterHelper.AddLiquid(bottle, WaterId, Liquids.Ul(WaterMl));
            int pulp = Liquids.PulpAmount(bottle);
            float water = Liquids.Ml(Liquids.AmountOf(bottle, WaterId));
            Ok("fill", "coffee_mush=" + Text.Decimal1(Liquids.Ml(pulp)) + " ml, water="
                + Text.Decimal1(water) + " ml (expected " + PulpMl + " + " + WaterMl + ")");
            if (Math.Abs(Liquids.Ml(pulp) - PulpMl) > 0.5f || Math.Abs(water - WaterMl) > 0.5f)
            {
                Fail("bottle holds " + Text.Decimal1(Liquids.Ml(pulp)) + " ml pulp + "
                    + Text.Decimal1(water) + " ml water, expected " + PulpMl + " + " + WaterMl);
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

        /// <summary>一炉结束后的对答案：只有期望的那一种浆、浆体积不变、水没被碰、标签对得上。</summary>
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
            float water = Liquids.Ml(Liquids.AmountOf(bottle, WaterId));

            string tag = "case " + done.Label;
            if (others == 0 && Math.Abs(want - PulpMl) <= 0.5f && Math.Abs(water - WaterMl) <= 0.5f)
            {
                Ok(tag, "ok " + Text.Decimal1(want) + " ml of it, no other pulp, pulp total "
                    + Text.Decimal1(total) + " ml, water " + Text.Decimal1(water) + " ml kept");
            }
            else
            {
                Fail(tag + ": " + Text.Decimal1(want) + " ml of it, " + others
                    + " other pulp phase(s), pulp total " + Text.Decimal1(total)
                    + " ml, water " + Text.Decimal1(water) + " ml");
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

        /// <summary>把电池充满：一炉扣 12，八炉会超过一块电池的量（测试专用捷径）。</summary>
        private static void TopUpBattery(GameItem machine)
        {
            GameInventory slot = MachineHelper.GetBodyStorage(machine, 0) as GameInventory;
            GameItem cell = slot != null && slot.childItems.Count > 0 ? slot.childItems[0] : null;
            if (cell == null)
            {
                Fail("no battery in slot 0");
                return;
            }
            int max = cell.GetTagReadonly("power_source_item_max_energy").GetInt();
            PowerHelper.SetPowerSourceAt(cell, max > 0 ? max : 100);
        }

        /// <summary>焦浆是终点：放进烘焙机按「开始」必须被拒（K-75）。</summary>
        private static void CheckBurntRefused(GameItem bottle, Roaster.RoastRun run)
        {
            Prepare(bottle, new Fill(new[] { 20f }, Liquids.Burnt));
            string problem = run.Problem();
            if (string.IsNullOrEmpty(problem))
            {
                Fail("burnt refused: Problem() was null, a burnt bottle must not start");
            }
            else
            {
                Ok("burnt refused", "start disabled: " + problem);
            }

            run.Start();
            if (run.IsRunning)
            {
                Fail("burnt refused: Start() actually began roasting");
                run.Stop();
            }
        }

        /// <summary>把瓶子里的浆清空，换成本炉的输入（水不动，`CC_ROAST` 跟浆走）。</summary>
        private static void Prepare(GameItem bottle, Fill input)
        {
            if (bottle == null || input == null)
            {
                return;
            }
            for (int i = 0; i < Liquids.PulpIds.Length; i++)
            {
                string id = Liquids.PulpIds[i];
                if (Liquids.AmountOf(bottle, id) <= 0)
                {
                    continue;
                }
                string part = Liquid.GetCurrentPartFromId(id);
                if (part != null)
                {
                    bottle.ModifyTag(part, state => state.SetInt(0));
                }
            }

            int level = 0;
            for (int i = 0; i < input.Ids.Length; i++)
            {
                WaterHelper.AddLiquid(bottle, input.Ids[i], Liquids.Ul(input.Ml[i]));
                int roast = Array.IndexOf(Liquids.RoastIds, input.Ids[i]);
                if (roast >= 0)
                {
                    level = roast;
                }
            }
            Tags.SetInt(bottle, Tags.Roast, level);
            RefreshBottle(bottle);

            Ok("refill " + input.Ids[0], Text.Decimal1(Liquids.Ml(Liquids.PulpAmount(bottle)))
                + " ml pulp, " + input.Ids.Length + " phase(s)");
        }

        /// <summary>改完标签要重算瓶子的贴图与「装的是什么」（R§3.3.1 收尾那条）。</summary>
        private static void RefreshBottle(GameItem bottle)
        {
            try
            {
                SpriteHelper.UpdateWaterContainerSprite(bottle);
                WaterHelper.UpdateContainerGoodType(bottle);
            }
            catch (Exception e)
            {
                Fail("bottle refresh threw " + e.GetType().Name + ": " + e.Message);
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

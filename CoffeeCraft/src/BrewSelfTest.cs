using System;
using System.Collections.Generic;
using System.Text;

namespace CoffeeCraft
{
    /// <summary>
    /// 咖啡机 `cc_brewer` 的游戏内自检（B§4 / F§1 第 9、13、18 条）。
    ///
    /// 验的是能自动断言的几条：
    /// * **评分与价格**：浅烘 + 研磨 3 + 纯水 18.50 ml → Q 100 / 222（A§5）；
    /// * **一杯的结算**：浆扣 18.50 ml、水扣 93.00 ml、出一件带 `CC_QUALITY` / `CC_ROAST` 的成品；
    /// * **连续萃取**：2 个模块解锁，开着不自停，做完一杯接下一杯；
    /// * **水太脏**：纯度低于 80 % 时 `Problem()` 非空（按钮锁死）。
    ///
    /// 结果写进 ModData 文件夹的 <c>brewselftest.txt</c>。
    /// </summary>
    internal static class BrewSelfTest
    {
        private const string ReportFile = "brewselftest.txt";

        private const string BottleId = "bottled_water";
        private const string BatteryId = "energy_credit";
        private const string ModuleId = "chem_module";

        private static readonly List<string> lines = new List<string>();
        private static int failures;
        private static int step;
        private static float timer;

        private static GameItem machine;
        private static Brewer.BrewRun run;
        private static GameSlotInventory pulpSlot;
        private static GameSlotInventory waterSlot;
        private static GameInventory output;
        private static GameItem pulp;
        private static GameItem water;
        private static GameItem cell;

        internal static void Run()
        {
            lines.Clear();
            failures = 0;
            step = 0;
            timer = 0f;

            try
            {
                Setup();
            }
            catch (Exception e)
            {
                Fail("setup threw " + e.GetType().Name + ": " + e.Message);
            }

            if (machine == null || run == null || pulp == null || water == null)
            {
                Flush();
                return;
            }
            step = 1;
            Tick.Add(Watch);
        }

        private static void Setup()
        {
            machine = ModHelper.SpawnItem(Brewer.ItemId);
            if (machine == null)
            {
                Fail("SpawnItem(" + Brewer.ItemId + ") returned null");
                return;
            }
            ModHelper.SetItemOwnerShip(machine, true);
            run = Brewer.RunFor(machine);
            if (run == null)
            {
                Fail("no run state for the spawned brewer");
                return;
            }
            Ok("spawn", Brewer.ItemId);

            cell = Owned(BatteryId);
            pulp = Owned(BottleId);
            water = Owned(BottleId);
            if (cell == null || pulp == null || water == null)
            {
                return;
            }
            // 四级门槛（K-119）：插满，让剂量 / 水量 / 预估 / 连续全部解锁。
            bool bayModules = true;
            for (int i = 0; i < Balance.ModuleSlots && bayModules; i++)
            {
                GameItem module = Owned(ModuleId);
                bayModules = module != null && Accept(machine, Modules.BayIndex, module);
            }
            Ok("place", "battery=" + Flag(Accept(machine, 0, cell))
                + " pulp=" + Flag(Accept(machine, 2, pulp))
                + " water=" + Flag(Accept(machine, 3, water))
                + " modules=" + Flag(bayModules));
            Ok("modules", "count=" + Modules.Count(machine) + " (expected " + Balance.ModuleSlots + ")");

            pulpSlot = MachineHelper.GetBodyStorage(machine, 2) as GameSlotInventory;
            waterSlot = MachineHelper.GetBodyStorage(machine, 3) as GameSlotInventory;
            output = MachineHelper.GetBodyStorage(machine, 4) as GameInventory;
            if (pulpSlot == null || waterSlot == null || output == null)
            {
                Fail("could not resolve the brewer storages (0/2/3/4)");
                return;
            }

            // 完美浅烘：浆 40 ml、只用浆（share = 100 %）、研磨 3、纯水 100 ml。
            WaterHelper.AddLiquid(pulp, Liquids.Light, Liquids.Ul(40f));
            Tags.SetInt(pulp, Tags.Grind, 3);
            WaterHelper.AddLiquid(water, "water", Liquids.Ul(100f));
            Ok("fill", "pulp=40.0 ml grind=3, water=100.0 ml");
        }

        private static void Watch(float dt)
        {
            timer += dt;
            if (timer > 40f)
            {
                Fail("selftest timed out at step " + step);
                Flush();
                Tick.Remove(Watch);
                return;
            }

            switch (step)
            {
                case 1:
                    MathCase();
                    return;
                case 2:
                    SingleStartCase();
                    return;
                case 3:
                    SingleResultCase();
                    return;
                case 4:
                    ContinuousStartCase();
                    return;
                case 5:
                    ContinuousRunCase();
                    return;
                case 6:
                    ContinuousResultCase();
                    return;
                case 7:
                    DirtyCase();
                    return;
                default:
                    Flush();
                    Tick.Remove(Watch);
                    return;
            }
        }

        // ── ① 公式本身 ─────────────────────────────────────────────

        private static void MathCase()
        {
            float s1 = Coffee.GrindScore(0, 3, true);
            float s2 = Coffee.DoseScore(0, 18.5f, true);
            float s3 = Coffee.WaterScore(1.0f);
            // 3.1502 = 一颗豆 4.4 ml 咖啡因 × (18.5 / 25.84)，标准杯咖啡因含量
            float q = Coffee.Quality(s1, s2, s3, Coffee.ConcentrationFactor(18.5f, 108.5f));
            Check("case math", Math.Abs(q - 100f) < 0.5f && Coffee.PriceOf(18.5f, 3.1502f, q) == 222,
                "s1=" + Text.Decimal2(s1) + " s2=" + Text.Decimal2(s2) + " s3=" + Text.Decimal2(s3)
                + " Q=" + Text.Decimal1(q) + " price=" + Coffee.PriceOf(18.5f, 3.1502f, q) + " (expected 100 / 222)");

            float un = Coffee.Quality(Coffee.GrindScore(0, 0, false),
                Coffee.DoseScore(0, 0f, false), Coffee.WaterScore(0.984f),
                Coffee.ConcentrationFactor(18.5f, 108.5f));
            Check("case unground", Math.Abs(un - 18f) < 1.2f,
                "Q=" + Text.Decimal1(un) + " (expected about 18)");
            Next();
        }

        // ── ② 单杯：开始 / 结束 ────────────────────────────────────

        private static void SingleStartCase()
        {
            run.SetWater(93);          // 93 = ceil(5 × 18.5)：把 18.5 ml 浆泡干净的最小水量
            run.SetDose(18.5f);
            Ok("case single", "dose=18.50 ml water=93.00 ml");
            run.Press();
            if (!run.IsRunning)
            {
                Fail("case single: brew refused (" + (run.Problem() ?? run.IdleReason() ?? "?") + ")");
                Next();
                return;
            }
            Next();
        }

        private static void SingleResultCase()
        {
            if (run.IsRunning)
            {
                return;
            }
            int cups = CountOutput();
            GameItem cup = FirstOutput();
            int quality = cup == null ? -1 : Tags.GetInt(cup, Tags.Quality);
            int roast = cup == null ? -1 : Tags.GetInt(cup, Tags.Roast);
            long value = cup == null ? -1 : cup.unitValue;
            // 自检的瓶子是纯 cc_light（没有咖啡因），所以只有植物质那 205：0.875 × 18.5 × 12.666
            Check("case single", cups == 1 && quality == 100 && roast == 0 && value == 205,
                "cups=" + cups + " Q=" + quality + " roast=" + roast + " value=" + value + " (expected 205)");

            // 浅烘成品的内框图必须是 cc_coffee_light（K-125：四档各一张，按 CC_ROAST 选）。
            Check("case sprite", cup != null && cup.spritePath == "cc_coffee_light",
                "sprite=" + (cup == null ? "-" : cup.spritePath));

            // 工具提示的「（未拥有）」只有当 IS_OWNED_TAG 在时才不出现（还原蕨 §3.1 同一个坑）。
            Check("case owned", cup != null && GeneralHelper.IsItemOwned(cup),
                "IS_OWNED_TAG=" + (cup == null ? "-" : cup.IsTag("IS_OWNED_TAG").ToString()));

            float leftPulp = Liquids.Ml(Liquids.PulpAmount(pulp));
            float leftWater = Liquids.Ml(Liquids.AmountOf(water, "water"));
            Check("case single drain", Math.Abs(leftPulp - 21.5f) < 0.05f && Math.Abs(leftWater - 7f) < 0.05f,
                "pulp=" + Text.Decimal1(leftPulp) + " ml (expected 21.5), water="
                + Text.Decimal1(leftWater) + " ml (expected 7.0)");
            Next();
        }

        // ── ③ 连续：两杯 ───────────────────────────────────────────

        private static void ContinuousStartCase()
        {
            WaterHelper.AddLiquid(pulp, Liquids.Light, Liquids.Ul(40f));
            // 连续两杯要 2 × 93 = 186 ml 水，所以这次多补一些（瓶容量会把多余的夹掉）。
            WaterHelper.AddLiquid(water, "water", Liquids.Ul(300f));
            run.ToggleContinuous();
            Ok("case continuous", "on=" + run.Continuous + " (module count=" + Modules.Count(machine) + ")");
            if (!run.Continuous)
            {
                Fail("case continuous: could not switch on with 2 modules");
                Next();
                return;
            }
            run.Press();
            if (!run.IsRunning)
            {
                Fail("case continuous: start refused");
                Next();
            }
            Next();
        }

        private static void ContinuousRunCase()
        {
            if (run.IsRunning && run.CupsMade < 2)
            {
                return;
            }
            if (run.IsRunning)
            {
                run.Press();
            }
            Next();
        }

        private static void ContinuousResultCase()
        {
            if (run.IsRunning)
            {
                return;
            }
            Check("case continuous cups", run.CupsMade >= 2 && CountOutput() >= 2,
                "cups=" + run.CupsMade + " in output=" + CountOutput() + " (expected 2)");
            Next();
        }

        // ── ④ 水太脏 → 锁 ─────────────────────────────────────────

        private static void DirtyCase()
        {
            ClearLiquids(water);
            WaterHelper.AddLiquid(water, "water", Liquids.Ul(50f));
            WaterHelper.AddLiquid(water, "organic_waste", Liquids.Ul(50f));
            string problem = run.Problem();
            Check("case dirty", !string.IsNullOrEmpty(problem),
                "Problem()=" + (problem ?? "<null>") + " (expected a dirty-water lock)");
            Next();
        }

        // ── 工具 ───────────────────────────────────────────────────

        private static int CountOutput()
        {
            if (output == null || output.childItems == null)
            {
                return 0;
            }
            int count = 0;
            for (int i = 0; i < output.childItems.Count; i++)
            {
                if (output.childItems[i] != null)
                {
                    count++;
                }
            }
            return count;
        }

        private static GameItem FirstOutput()
        {
            if (output == null || output.childItems == null)
            {
                return null;
            }
            for (int i = 0; i < output.childItems.Count; i++)
            {
                if (output.childItems[i] != null)
                {
                    return output.childItems[i];
                }
            }
            return null;
        }

        private static void ClearLiquids(GameItem bottle)
        {
            for (int i = 0; i < Liquid.Liquids.Count; i++)
            {
                Liquid liquid = Liquid.Liquids[i];
                if (liquid == null || string.IsNullOrEmpty(liquid.currentPart))
                {
                    continue;
                }
                bottle.ModifyTag(liquid.currentPart, state =>
                {
                    state.SetInt(0);
                });
            }
        }

        private static void Next()
        {
            step++;
            timer = 0f;
        }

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

        private static bool Accept(GameItem machineItem, int index, GameItem item)
        {
            GameInventory slot = MachineHelper.GetBodyStorage(machineItem, index) as GameInventory;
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

        private static void Check(string label, bool ok, string detail)
        {
            if (ok)
            {
                Ok(label, detail);
            }
            else
            {
                Fail(label + ": " + detail);
            }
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
            sb.AppendLine("cc_brewer selftest @ " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            for (int i = 0; i < lines.Count; i++)
            {
                sb.AppendLine(lines[i]);
            }
            sb.AppendLine(failures == 0 ? "RESULT       PASS" : "RESULT       FAIL (" + failures + ")");
            try
            {
                ModHelper.WriteModDataFileText(CoffeeCraftMod.ModId, ReportFile, sb.ToString());
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("could not write " + ReportFile + ": " + e.Message);
            }
        }
    }
}

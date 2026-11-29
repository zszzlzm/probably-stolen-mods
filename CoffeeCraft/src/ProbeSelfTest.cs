using System;
using System.Collections.Generic;
using System.Text;

namespace CoffeeCraft
{
    /// <summary>
    /// 技术验证机 `cc_probe` 的**游戏内自检**（F§3）。
    ///
    /// 为什么要有它：Windows 侧的合成鼠标拖拽在 Unity 里不生效（试过 drag 与「点一下拿起」两种），
    /// 所以「把瓶子拖进槽位」这一步没法用脚本复现。这个自检让**游戏自己的代码**去放物品，
    /// 于是 M0 那条「空壳机器能灌瓶出瓶」可以一键复跑，不用手拖。
    ///
    /// 它跑的是真流程：真物品、真槽位、真 <c>TransferLiquid</c>、真按钮回调，
    /// 唯一的区别是「谁把瓶子放进去」。
    ///
    /// 结果写进 ModData 文件夹的 <c>selftest.txt</c>（控制台也会打一遍 FAIL 行）。
    /// </summary>
    internal static class ProbeSelfTest
    {
        private const string ReportFile = "selftest.txt";

        /// <summary>右瓶用 250 ml 的小瓶：从 750 ml 的瓶子往里搬，正好被容量截断，movable 可验算。</summary>
        private const string LeftBottleId = "bottled_water";
        private const string RightBottleId = "mini_bottle";
        private const string BatteryId = "energy_credit";
        private const string ModuleId = "chem_module";

        private static readonly List<string> lines = new List<string>();
        private static int failures;

        internal static void Run()
        {
            lines.Clear();
            failures = 0;

            GameItem probe = null;
            try
            {
                probe = Setup();
            }
            catch (Exception e)
            {
                Fail("setup threw " + e.GetType().Name + ": " + e.Message);
                probe = null;
            }

            if (probe == null)
            {
                Flush();
                return;
            }

            ProbeMachine.ProbeRun run = ProbeMachine.RunFor(probe);
            if (run == null)
            {
                Fail("no run state for the spawned machine");
                Flush();
                return;
            }

            // 搬运要两秒。用一个倒计时 tick 收尾：跑完再看数字，别在开始的同一帧就读。
            float waited = 0f;
            Action<float> watch = null;
            watch = dt =>
            {
                waited += dt;
                if (run.IsRunning && waited < 10f)
                {
                    return;
                }
                Tick.Remove(watch);
                try
                {
                    Verify(probe, run, waited);
                }
                catch (Exception e)
                {
                    Fail("verify threw " + e.GetType().Name + ": " + e.Message);
                }
                Flush();
            };

            run.Start();
            if (run.IsRunning)
            {
                Ok("start", "running, slots locked=" + Locked(run));
            }
            else
            {
                Fail("start refused, see the status line");
            }
            Tick.Add(watch);
        }

        /// <summary>造物品、放进槽位。返回机器本体。</summary>
        private static GameItem Setup()
        {
            GameItem probe = ModHelper.SpawnItem(ProbeMachine.ItemId);
            if (probe == null)
            {
                Fail("SpawnItem(" + ProbeMachine.ItemId + ") returned null");
                return null;
            }
            ModHelper.SetItemOwnerShip(probe, true);
            Ok("spawn", ProbeMachine.ItemId);

            GameItem left = Owned(LeftBottleId);
            GameItem right = Owned(RightBottleId);
            GameItem cell = Owned(BatteryId);
            if (left == null || right == null || cell == null)
            {
                return null;
            }

            WaterHelper.FillWithPureWater(left);
            Ok("fill", "left=" + MlText(left) + " ml, right=" + MlText(right) + " ml (empty expected)");

            bool placedCell = Accept(probe, 0, cell);
            bool placedLeft = Accept(probe, 2, left);
            bool placedRight = Accept(probe, 3, right);
            Ok("place", "battery=" + Flag(placedCell) + " left=" + Flag(placedLeft)
                + " right=" + Flag(placedRight));
            if (!placedCell || !placedLeft || !placedRight)
            {
                Fail("a slot rejected its item");
            }

            CheckModuleBay(probe);

            int battery = cell.GetTagReadonly("power_source_item_energy").GetInt();
            if (battery > 0)
            {
                Ok("battery", "energy=" + battery);
            }
            else
            {
                Fail("battery energy=" + battery);
            }

            ModHelper.MoveItemToInventory(probe);
            return probe;
        }

        /// <summary>
        /// 模块仓：塞满 <c>ModuleSlots</c> 个化学模块，验计数、验「插进去就锁住」。
        /// 4×4 的仓正好放 4 个 2×2 的模块（A§2.3），所以这里就是满配的样子。
        /// </summary>
        private static void CheckModuleBay(GameItem probe)
        {
            int want = Balance.ModuleSlots;
            List<GameItem> modules = new List<GameItem>();
            for (int i = 0; i < want; i++)
            {
                GameItem module = Owned(ModuleId);
                if (module == null)
                {
                    return;
                }
                if (!Accept(probe, Modules.BayIndex, module))
                {
                    Fail("module " + (i + 1) + " rejected by the bay");
                    return;
                }
                modules.Add(module);
            }

            int count = Modules.Count(probe);
            int raw = Modules.RawCount(probe);
            string note = raw == count ? "" : ", raw=" + raw + " (capped)";
            if (count == want)
            {
                Ok("modules", "count=" + count + " (expected " + want + ")" + note);
            }
            else
            {
                Fail("modules count=" + count + " (expected " + want + ")" + note);
            }

            int stuck = 0;
            for (int i = 0; i < modules.Count; i++)
            {
                if (modules[i].IsTag("MODULE_STUCK_TAG"))
                {
                    stuck++;
                }
            }
            if (stuck == modules.Count)
            {
                Ok("module lock", "all " + stuck + " modules carry MODULE_STUCK_TAG");
            }
            else
            {
                Fail("only " + stuck + "/" + modules.Count + " modules are stuck");
            }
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

        /// <summary>跑完之后对答案：搬走的量、两侧余量、槽锁是否解开。</summary>
        private static void Verify(GameItem probe, ProbeMachine.ProbeRun run, float waited)
        {
            GameInventory leftSlot = MachineHelper.GetBodyStorage(probe, 2) as GameInventory;
            GameInventory rightSlot = MachineHelper.GetBodyStorage(probe, 3) as GameInventory;
            GameItem left = leftSlot?.childItems.Count > 0 ? leftSlot.childItems[0] : null;
            GameItem right = rightSlot?.childItems.Count > 0 ? rightSlot.childItems[0] : null;

            float leftMl = Ml(left);
            float rightMl = Ml(right);
            Ok("elapsed", Text.Decimal2(waited) + " s");
            Ok("after", "left=" + MlText(left) + " ml, right=" + MlText(right) + " ml");

            // 750 ml 的瓶子往 250 ml 的瓶子搬 → 右瓶满、左瓶剩 500 ml。
            if (Math.Abs(rightMl - 250f) > 0.5f)
            {
                Fail("right=" + rightMl + " ml, expected 250.0");
            }
            if (Math.Abs(leftMl - 500f) > 0.5f)
            {
                Fail("left=" + leftMl + " ml, expected 500.0");
            }

            string locked = Locked(run);
            if (locked == "none")
            {
                Ok("unlock", "both slots unlocked after the run");
            }
            else
            {
                Fail("still locked: " + locked);
            }

            if (run.IsRunning)
            {
                Fail("still running after " + Text.Decimal2(waited) + " s");
            }
        }

        private static string Locked(ProbeMachine.ProbeRun run)
        {
            string state = "";
            if (run.LeftLocked) { state += "left"; }
            if (run.RightLocked) { state += (state.Length > 0 ? "+" : "") + "right"; }
            return state.Length == 0 ? "none" : state;
        }

        private static float Ml(GameItem item)
        {
            return item == null ? 0f : Liquids.Ml(Liquids.TotalAmount(item));
        }

        /// <summary>报告里的毫升一律一位小数（「750.0」而不是「750」），和面板读数一个口径。</summary>
        private static string MlText(GameItem item)
        {
            return Text.Decimal1(Ml(item));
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

        /// <summary>写报告 + 打日志。</summary>
        private static void Flush()
        {
            StringBuilder sb = new StringBuilder();
            sb.AppendLine("cc_probe selftest @ " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            for (int i = 0; i < lines.Count; i++)
            {
                sb.AppendLine(lines[i]);
            }
            sb.AppendLine((failures == 0 ? "RESULT       PASS" : "RESULT       FAIL (" + failures + ")"));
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
            CoffeeCraftMod.Log.Log("selftest " + (failures == 0 ? "PASS" : "FAIL(" + failures + ")")
                + " -> " + folder + "\\" + ReportFile);
            for (int i = 0; i < lines.Count; i++)
            {
                CoffeeCraftMod.Log.Log("  " + lines[i]);
            }
        }
    }
}

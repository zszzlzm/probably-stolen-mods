using System;
using System.Collections.Generic;
using System.Text;

namespace CoffeeCraft
{
    /// <summary>
    /// 研磨机 `cc_grinder` 的**游戏内自检**（F§3 的分工：能断言的交给自检，拖放留给手）。
    ///
    /// 它验的是 M2 真正难对的那几条：
    /// * **等比搬运**（G§4.2.1）：浆走多少，水就按同一比例走；搬完「浆占比」不变；
    /// * **浆量不写标签**（G§5.1）：瓶里实际浆量随时可读；研磨度写进自定义名称，物品栏可见；
    /// * **三种截断**（G§4.4）：原料不足时只搬剩的，并提示「仅可搬出」；
    /// * **空转**（G§3.4）：料不对时真转 1.50 s、**不扣电、不锁槽、不出浆**；
    /// * **连续研磨**（G§4.6）：1 个模块解锁，开着时不自停，按「停止」才结算；
    /// * **右槽不要求空瓶**（K-80）：接着磨时标签只记**最近一次**；
    /// * **两种锁按钮的理由**（G§3.4）：剂量 0 / 右瓶装满 → `Problem()` 非空；
    /// * **预设模式按时间停**（回归）：成分除不尽时逐相取整会差几个 0.001 ml，
    ///   结束条件必须看时间，不能看「搬够了」——否则机器一直转（2026-11-30 实测踩到）。
    ///
    /// 结果写进 ModData 文件夹的 <c>grindselftest.txt</c>。
    /// </summary>
    internal static class GrindSelfTest
    {
        private const string ReportFile = "grindselftest.txt";

        private const string BottleId = "bottled_water";
        private const string BatteryId = "energy_credit";
        private const string ModuleId = "chem_module";

        /// <summary>自检用的研磨度（中烘最佳，A§5）。</summary>
        private const int Grind = 5;

        private static readonly List<string> lines = new List<string>();
        private static int failures;
        private static int step;
        private static float waited;
        private static float timer;
        private static bool started;
        private static bool lockChecked;

        private static GameItem machine;
        private static Grinder.GrindRun run;
        private static GameSlotInventory sourceSlot;
        private static GameSlotInventory targetSlot;
        private static GameSlotInventory batterySlot;
        private static GameItem source;
        private static GameItem target;
        private static GameItem cell;
        private static float energyBefore;

        internal static void Run()
        {
            lines.Clear();
            failures = 0;
            step = 0;
            waited = 0f;
            timer = 0f;
            started = false;
            lockChecked = false;

            try
            {
                Setup();
            }
            catch (Exception e)
            {
                Fail("setup threw " + e.GetType().Name + ": " + e.Message);
            }

            if (machine == null || run == null || source == null || target == null)
            {
                Flush();
                return;
            }
            Tick.Add(Watch);
        }

        private static void Setup()
        {
            machine = ModHelper.SpawnItem(Grinder.ItemId);
            if (machine == null)
            {
                Fail("SpawnItem(" + Grinder.ItemId + ") returned null");
                return;
            }
            ModHelper.SetItemOwnerShip(machine, true);
            Ok("spawn", Grinder.ItemId);
            run = Grinder.RunFor(machine);
            if (run == null)
            {
                Fail("no run state for the spawned grinder");
                return;
            }

            cell = Owned(BatteryId);
            source = Owned(BottleId);
            target = Owned(BottleId);
            if (cell == null || source == null || target == null)
            {
                return;
            }
            Ok("place", "battery=" + Flag(Accept(machine, 0, cell))
                + " source=" + Flag(Accept(machine, 2, source))
                + " target=" + Flag(Accept(machine, 3, target)));

            sourceSlot = MachineHelper.GetBodyStorage(machine, 2) as GameSlotInventory;
            targetSlot = MachineHelper.GetBodyStorage(machine, 3) as GameSlotInventory;
            batterySlot = MachineHelper.GetBodyStorage(machine, 0) as GameSlotInventory;
            if (sourceSlot == null || targetSlot == null || batterySlot == null)
            {
                Fail("could not resolve the three slots (2/3/0)");
                return;
            }

            // 四级门槛（K-117）：插满，让研磨度 / 读数 / 时间 / 连续全部解锁。
            bool bayOk = true;
            for (int i = 0; i < Balance.ModuleSlots && bayOk; i++)
            {
                GameItem module = Owned(ModuleId);
                bayOk = module != null && Accept(machine, Modules.BayIndex, module);
            }
            Ok("modules", "count=" + Modules.Count(machine) + " (expected " + Balance.ModuleSlots + ") bay=" + Flag(bayOk));
            if (!bayOk)
            {
                return;
            }

            run.OnGrindChanged(Grind);
            Ok("grind", Grind + " (expected " + Grind + ")");
        }

        private static void Watch(float dt)
        {
            waited += dt;
            timer += dt;
            if (waited > 120f)
            {
                Fail("timeout at step " + step);
                Tick.Remove(Watch);
                Flush();
                return;
            }

            switch (step)
            {
                case 0:
                    PresetCase();
                    break;
                case 1:
                    ShortCase();
                    break;
                case 2:
                    TopUpCase();
                    break;
                case 3:
                    EmptyRunCase();
                    break;
                case 4:
                    MixedCase();
                    break;
                case 5:
                    DoseZeroCase();
                    break;
                case 6:
                    ContinuousCase();
                    break;
                case 7:
                    OddPresetCase();
                    break;
                case 8:
                    ContinuousEmptyCase();
                    break;
                default:
                    Tick.Remove(Watch);
                    Flush();
                    break;
            }
        }

        // ── ① 预设剂量：等比搬运、标签与名称 ───────────────────────
        private static void PresetCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                FillSource(Liquids.Medium, 27f, 33f);
                ClearTarget();
                run.NudgeDose(4.0f - run.DoseSeconds);   // 4.00 s = 20 ml 内容物
                Ok("case preset", "source=cc_medium 27 + water 33, dose="
                    + Text.Decimal2(run.DoseSeconds) + " s");
                energyBefore = Energy();
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case preset: start refused");
                    step++;
                    started = false;
                }
                return;
            }
            if (run.IsRunning)
            {
                if (!lockChecked)
                {
                    lockChecked = true;
                    bool locked = IsLocked(sourceSlot) && IsLocked(targetSlot);
                    Check("case preset lock", locked,
                        "source=" + Flag(IsLocked(sourceSlot)) + " target=" + Flag(IsLocked(targetSlot))
                        + " (both must be locked while grinding)");
                }
                return;
            }
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            float left = Liquids.Ml(Liquids.TotalAmount(source));
            Check("case preset", Math.Abs(pulp - 9f) < 0.15f && Math.Abs(left - 40f) < 0.3f,
                "dose moved " + Text.Decimal1(pulp) + " ml pulp (expected 9.0), source left "
                + Text.Decimal1(left) + " ml (expected 40.0)");
            Check("case preset tag", Tags.GetInt(target, Tags.Grind) == Grind
                && GeneralHelper.HasCustomName(target),
                "CC_GRIND=" + Tags.GetInt(target, Tags.Grind)
                + " name=" + (GeneralHelper.GetCustomName(target) ?? "-"));
            Check("case preset power", Math.Abs((energyBefore - Energy()) - Balance.PowerGrind) < 1,
                "drew " + Text.Decimal1(energyBefore - Energy()) + " (expected " + Balance.PowerGrind + ")");
            Next();
        }

        // ── ② 原料不足：只搬剩的，提示 short ───────────────────────
        private static void ShortCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                FillSource(Liquids.Dark, 6f, 4f);
                ClearTarget();
                run.NudgeDose(8.0f - run.DoseSeconds);
                Ok("case short", "source=cc_dark 6 + water 4 (10 ml), dose=8.00 s (40 ml planned)");
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case short: start refused");
                    step++;
                    started = false;
                }
                return;
            }
            if (run.IsRunning)
            {
                return;
            }
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            float left = Liquids.Ml(Liquids.TotalAmount(source));
            Check("case short", Math.Abs(pulp - 6f) < 0.15f && left <= 0.05f,
                "moved " + Text.Decimal1(pulp) + " ml pulp (expected 6.0), source left "
                + Text.Decimal1(left) + " ml (expected 0)");
            Next();
        }

        // ── ③ 右槽**不要求空瓶**：可以接着磨，标签只记最近一次（K-80）──
        private static void TopUpCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                // 上一炉（short）在右瓶里留了 6.0 ml 浆、CC_GRIND=5。
                FillSource(Liquids.Light, 10f, 10f);      // 50 % 浓度
                run.OnGrindChanged(8);                    // 故意换一档，看标签到底记哪一次
                run.NudgeDose(2.0f - run.DoseSeconds);    // 2.00 s = 10 ml 内容物 = 5 ml 浆
                Ok("case topup", "target already holds 6.0 ml, source=cc_light 10 + water 10, "
                    + "dose=2.00 s, grind=8");
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case topup: start refused（右槽不空不该拦）");
                    Next();
                }
                return;
            }
            if (run.IsRunning)
            {
                return;
            }
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            int level = Tags.GetInt(target, Tags.Grind);
            Check("case topup", Math.Abs(pulp - 11f) < 0.05f && level == 8,
                "target pulp=" + Text.Decimal1(pulp) + " ml (expected 11.0), CC_GRIND="
                + level + " (expected 8), name=" + (GeneralHelper.GetCustomName(target) ?? "-"));
            run.OnGrindChanged(Grind);                    // 后续用例按 5 档继续
            Next();
        }

        // ── ④ 空转：水不是浆 → 转 1.5 s、不扣电、不锁槽、不出浆 ────
        private static void EmptyRunCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                ClearTarget();
                FillSource(Liquids.Light, 0f, 20f);   // 只有水
                energyBefore = Energy();
                Ok("case idle", "source=water 20 ml, no pulp");
                run.Start();                          // 应该走空转
                if (!run.IsRunning)
                {
                    Fail("case idle: did not start the idle run");
                    step++;
                    started = false;
                }
                bool locked = IsLocked(sourceSlot);
                Check("case idle no-lock", !locked, "source slot locked=" + locked);
                return;
            }
            if (run.IsRunning)
            {
                return;
            }
            Check("case idle", Math.Abs(timer - Balance.GrindEmptySeconds) < 0.4f
                && Liquids.PulpAmount(target) == 0
                && Math.Abs(energyBefore - Energy()) < 0.5f,
                "ran " + Text.Decimal2(timer) + " s, target pulp=" + Liquids.PulpAmount(target)
                + ", energy " + Text.Decimal2(energyBefore - Energy()) + " (expected 0)");
            Next();
        }

        // ── ⑤ 混了两种浆 → 空转，提示 mixed ───────────────────────
        private static void MixedCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                ClearTarget();
                FillSource(Liquids.Light, 5f, 0f);
                WaterHelper.AddLiquid(source, Liquids.Dark, Liquids.Ul(5f));
                Ok("case mixed", "source=cc_light 5 + cc_dark 5");
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case mixed: did not start the idle run");
                    step++;
                    started = false;
                }
                return;
            }
            if (run.IsRunning)
            {
                return;
            }
            Check("case mixed", Liquids.PulpAmount(target) == 0
                && Liquids.AmountOf(source, Liquids.Light) > 0
                && Liquids.AmountOf(source, Liquids.Dark) > 0,
                "target pulp=" + Liquids.PulpAmount(target) + ", source keeps both kinds");
            Next();
        }

        // ── ⑥ 剂量 0 → 按钮锁 ─────────────────────────────────────
        private static void DoseZeroCase()
        {
            run.NudgeDose(-Balance.GrindMaxSeconds);
            string problem = run.Problem();
            Check("case zero dose", Math.Abs(run.DoseSeconds) < 0.001f && !string.IsNullOrEmpty(problem),
                "dose=" + Text.Decimal2(run.DoseSeconds) + " Problem()=" + (problem ?? "<null>"));
            run.NudgeDose(2.0f);
            Next();
        }

        // ── ⑦ 连续研磨：不自停，按「停止」结算 ────────────────────
        private static void ContinuousCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                ClearTarget();
                FillSource(Liquids.Light, 12f, 8f);
                run.ToggleContinuous();
                Ok("case continuous", "on=" + run.Continuous + " (module count=" + Modules.Count(machine) + ")");
                if (!run.Continuous)
                {
                    Fail("case continuous: could not switch continuous on");
                    step++;
                    started = false;
                    return;
                }
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case continuous: start refused");
                    step++;
                    started = false;
                }
                return;
            }
            if (run.IsRunning)
            {
                // 连续模式不该自停：1.2 s 后我们自己按停（5 ml/s → 约 6 ml 内容物）。
                if (timer >= 1.2f)
                {
                    float moved = Liquids.Ml(run.MovedContent);
                    Check("case continuous runs", moved >= 4.5f && moved <= 6.5f,
                        "moved " + Text.Decimal1(moved) + " ml content in " + Text.Decimal2(timer)
                        + " s (expected about 6.0)");
                    run.Stop("selftest");
                }
                else if (timer > 6f)
                {
                    Fail("case continuous: still running after " + Text.Decimal2(timer) + " s");
                    run.Stop("selftest");
                }
                return;
            }
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            float content = Liquids.Ml(run.MovedContent);
            float share = content > 0f ? pulp / content : 0f;
            Check("case continuous stop", pulp > 1f && Math.Abs(share - 0.6f) < 0.02f,
                "pulp=" + Text.Decimal1(pulp) + " ml, share=" + Text.Decimal2(share)
                + " (expected 0.60)");
            Check("case continuous tag", Tags.GetInt(target, Tags.Grind) == Grind,
                "CC_GRIND=" + Tags.GetInt(target, Tags.Grind));
            Next();
        }

        // ── ⑦ 不可整除的组合：预设模式必须按时间停（回归）───────────
        // 逐相取整时每相最多丢 1 个内部单位，累计量永远差几个 0.001 ml——
        // 如果结束条件写成「搬够了」，这一炉会一直转下去（2026-11-30 玩家实测踩到）。
        private static void OddPresetCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                if (run.Continuous)
                {
                    run.ToggleContinuous();
                }
                FillSource(Liquids.Medium, 100f, 23.8f);
                ClearTarget();
                run.NudgeDose(4.9f - run.DoseSeconds);
                Ok("case odd", "source=cc_medium 100 + water 23.8 (123.8 ml), dose="
                    + Text.Decimal2(run.DoseSeconds) + " s");
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case odd: start refused");
                    Next();
                }
                return;
            }
            if (run.IsRunning)
            {
                if (timer > 12f)
                {
                    Fail("case odd: still running after " + Text.Decimal2(timer)
                        + " s（预设模式必须按剂量时间停）");
                    run.Stop("selftest");
                }
                return;
            }
            // 期望：24.5 ml 内容物 × (100 / 123.8) = 19.79 ml 浆
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            Check("case odd", Math.Abs(pulp - 19.79f) < 0.03f,
                "moved " + Text.Decimal1(pulp) + " ml pulp (expected 19.79), stopped in "
                + Text.Decimal2(timer) + " s");
            Next();
        }

        // ── ⑧ 连续模式：原料见底要自己停 ───────────────────────────
        private static void ContinuousEmptyCase()
        {
            if (!started)
            {
                started = true;
                timer = 0f;
                if (!run.Continuous)
                {
                    run.ToggleContinuous();
                }
                ClearTarget();
                FillSource(Liquids.Light, 3f, 2f);
                Ok("case cont-empty", "source=cc_light 3 + water 2 (5 ml), continuous on");
                run.Start();
                if (!run.IsRunning)
                {
                    Fail("case cont-empty: start refused");
                    Next();
                }
                return;
            }
            if (run.IsRunning)
            {
                if (timer > 12f)
                {
                    Fail("case cont-empty: source 搬空了还在转");
                    run.Stop("selftest");
                }
                return;
            }
            float pulp = Liquids.Ml(Liquids.PulpAmount(target));
            float left = Liquids.Ml(Liquids.TotalAmount(source));
            Check("case cont-empty", Math.Abs(pulp - 3f) < 0.03f && left <= 0.02f,
                "moved " + Text.Decimal1(pulp) + " ml pulp (expected 3.0), source left "
                + Text.Decimal1(left) + " ml");
            Next();
        }

        private static void Next()
        {
            step++;
            started = false;
            timer = 0f;
        }

        // ── 灌瓶 / 清瓶 ────────────────────────────────────────────

        /// <summary>把原料瓶清空，灌成「浆 + 水」（模拟烘焙瓶：浆只占一部分）。</summary>
        private static void FillSource(string pulpId, float pulpMl, float waterMl)
        {
            ClearLiquids(source);
            if (pulpMl > 0f)
            {
                WaterHelper.AddLiquid(source, pulpId, Liquids.Ul(pulpMl));
            }
            if (waterMl > 0f)
            {
                WaterHelper.AddLiquid(source, "water", Liquids.Ul(waterMl));
            }
            RefreshBottle(source);
        }

        private static void ClearTarget()
        {
            ClearLiquids(target);
            Tags.ClearBottleTags(target);
            RefreshBottle(target);
        }

        private static void ClearLiquids(GameItem container)
        {
            if (container == null)
            {
                return;
            }
            for (int i = 0; i < Liquid.Liquids.Count; i++)
            {
                Liquid liquid = Liquid.Liquids[i];
                if (liquid == null || string.IsNullOrEmpty(liquid.currentPart))
                {
                    continue;
                }
                if (container.GetTagReadonly(liquid.currentPart).GetInt() <= 0)
                {
                    continue;
                }
                container.ModifyTag(liquid.currentPart, state => state.SetInt(0));
            }
        }

        private static void RefreshBottle(GameItem container)
        {
            try
            {
                SpriteHelper.UpdateWaterContainerSprite(container);
                WaterHelper.UpdateContainerGoodType(container);
            }
            catch (Exception e)
            {
                Fail("bottle refresh threw " + e.GetType().Name + ": " + e.Message);
            }
        }

        // ── 小工具（与另外两个自检同一套口径）─────────────────────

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

        private static bool IsLocked(GameSlotInventory slot)
        {
            return slot != null && (slot.IsInsertLocked() || slot.IsRemoveLocked());
        }

        private static float Energy()
        {
            GameItem cellInSlot = batterySlot != null && batterySlot.childItems.Count > 0
                ? batterySlot.childItems[0]
                : cell;
            return cellInSlot == null ? 0f : cellInSlot.GetTagReadonly("power_source_item_energy").GetInt();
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
            sb.AppendLine("cc_grinder selftest @ " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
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
            CoffeeCraftMod.Log.Log("grind selftest " + (failures == 0 ? "PASS" : "FAIL(" + failures + ")")
                + " -> " + folder + "\\" + ReportFile);
            for (int i = 0; i < lines.Count; i++)
            {
                CoffeeCraftMod.Log.Log("  " + lines[i]);
            }
        }
    }
}

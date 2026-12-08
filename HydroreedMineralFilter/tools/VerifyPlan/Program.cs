using System;
using System.Collections.Generic;
using HydroreedMineralFilter;

// 离线核对「净化目标」的决策，不启动游戏。
// 编译的是模组里真正的 src/PurifyPlan.cs（不是另抄一份公式），所以这里过了，
// 游戏里那套判断就不会因为抄错一个字符串而失效。
//
//   dotnet run --project tools/VerifyPlan -c Release
internal static class Program
{
    private sealed class LiquidFacts
    {
        public string Id;
        public bool CanRemove;
        public int BaseRemove;
        public LiquidFacts(string id, bool canRemove = true, int baseRemove = 5000)
        {
            Id = id;
            CanRemove = canRemove;
            BaseRemove = baseRemove;
        }
    }

    private static int failures;

    private static void Check(bool condition, string what)
    {
        Console.WriteLine((condition ? "  ok   " : "  FAIL ") + what);
        if (!condition)
        {
            failures++;
        }
    }

    private static int Main()
    {
        // 原版 PlantWaterQuality 的判定：可去除 + 有去除量，且不是 mineral。
        static bool Vanilla(string id, bool canRemove, int baseRemove)
            => canRemove && baseRemove > 0 && id != "water" && id != "mineral";

        // 原版 Liquids 里这些是可被净化器去掉的（baseMaxPurityFromMachine 均 > 0）
        var liquids = new List<LiquidFacts>
        {
            new LiquidFacts("mineral", baseRemove: 5000),              // 原版放过
            new LiquidFacts("organic_waste", baseRemove: 5000),        // 本模块放过
            new LiquidFacts("heavy_metal", baseRemove: 4000),
            new LiquidFacts("chemical_contaminant", baseRemove: 3000),
            new LiquidFacts("microbe", baseRemove: 4000),
            new LiquidFacts("acid", baseRemove: 4000),
            new LiquidFacts("base", baseRemove: 4000),
            new LiquidFacts("water", canRemove: false, baseRemove: 0),
            new LiquidFacts("plant_matter", canRemove: false, baseRemove: 0),
        };

        Console.WriteLine("target swap (rank 4, share 28.3%)");
        Console.WriteLine("liquid                | vanilla | module  | expected");
        foreach (var l in liquids)
        {
            bool before = Vanilla(l.Id, l.CanRemove, l.BaseRemove);
            bool after = PurifyPlan.ShouldRemove(l.Id, l.CanRemove, l.BaseRemove);
            string expected = l.Id == "organic_waste" ? "keep" : l.Id == "mineral" ? "remove" : before ? "remove" : "keep";
            string got = after ? "remove" : "keep";
            Console.WriteLine($"{l.Id,-21} | {(before ? "remove" : "keep"),-7} | {got,-7} | {expected}");
            Check(got == expected, $"{l.Id} -> {expected}");
        }

        Console.WriteLine();
        Console.WriteLine("amount (share 0.283, floor 1000)");
        Check(PurifyPlan.VolumeToRemove(100000, 0.283f) == 28300, "100000 * 28.3% = 28300");
        Check(PurifyPlan.VolumeToRemove(100, 0.283f) == 1000, "100 * 28.3% -> floor 1000");
        Check(PurifyPlan.VolumeToRemove(0, 0.283f) == 1000, "0 -> floor 1000（原版同款 Mathf.Max）");
        Check(PurifyPlan.VolumeToRemove(100000, 1f) == 100000, "100% 时整份去掉");

        Console.WriteLine();
        Console.WriteLine("rank 4 real numbers (water 1,000,000 µL, 每种污染物 10,000 µL)");
        float share = Math.Min(0.95f, 0.1f * (float)Math.Pow(4, 0.75));
        Console.WriteLine($"  share = {share:P2}");
        // 4^0.75 = 2.828427 → share 0.2828427；10000 × 0.2828427 = 2828.427 → 2828
        Check(PurifyPlan.VolumeToRemove(10000, share) == 2828, "10000 × share = 2828");

        Console.WriteLine();
        Console.WriteLine(failures == 0 ? "OK: 决策与预期一致" : $"FAILED: {failures} 处不一致");
        return failures == 0 ? 0 : 1;
    }
}

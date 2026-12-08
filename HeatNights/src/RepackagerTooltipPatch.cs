using System;
using System.Globalization;
using HarmonyLib;

namespace HeatNights
{
    /// <summary>
    /// Repackager 自己的说明还写着「每面 8%，单件最多 32%」，而物品提示已经改成
    /// 「剩余 N 晚」。这里只替换 `mech_repackager_tooltip_rate` 这一行，把百分比
    /// 换算成自然衰减晚数：
    ///
    ///   每面 8 点 / 每晚 18 点 ≈ 0.4 晚；4 面 32 点 ≈ 1.8 晚。
    ///
    /// 不重写整个 `RepackagerHelper.CreateTooltip`，所以测试版以后加别的行也不会被
    /// 我们盖掉；0.46D 上根本不会有人调用这个 key，补丁等于不存在。
    /// </summary>
    [HarmonyPatch(typeof(LocHelper), "GetLocalizedMechanicOrDefault")]
    internal static class RepackagerTooltipPatch
    {
        private const string RateKey = "mech_repackager_tooltip_rate";

        // ReSharper disable once InconsistentNaming - Harmony 按参数名注入。
        private static void Postfix(string key, string englishFallback, object[] arguments, ref string __result)
        {
            if (key != RateKey || arguments == null || arguments.Length == 0)
            {
                return;
            }

            int heatPerSide;
            try
            {
                heatPerSide = Convert.ToInt32(arguments[0]);
            }
            catch
            {
                return;
            }
            if (heatPerSide <= 0)
            {
                return;
            }

            int lossPerNight = HeatMath.BaseLossPerNight();
            int maxSides = RepackagerHelper.MAX_SIDES_COUNTED;
            if (arguments.Length >= 2)
            {
                try
                {
                    int total = Convert.ToInt32(arguments[1]);
                    if (total > 0)
                    {
                        maxSides = Math.Max(1, (int)Math.Round(total / (double)heatPerSide));
                    }
                }
                catch
                {
                    // 参数不是数字就退回常量。
                }
            }
            double perCell = heatPerSide / (double)lossPerNight;
            double fourCells = perCell * maxSides;

            // {2} 给中文用（「四格」），{3} 给英文/回退用（数字 4）；两套文案各取所需。
            __result = Text.Get(
                "repackager.rate",
                perCell.ToString("0.0", CultureInfo.InvariantCulture),
                fourCells.ToString("0.0", CultureInfo.InvariantCulture),
                ChineseSides(maxSides),
                maxSides);
        }

        private static string ChineseSides(int sides)
        {
            switch (sides)
            {
                case 1: return "一";
                case 2: return "二";
                case 3: return "三";
                case 4: return "四";
                default: return sides.ToString(CultureInfo.InvariantCulture);
            }
        }
    }
}

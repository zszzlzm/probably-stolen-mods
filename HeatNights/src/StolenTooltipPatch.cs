using System.Diagnostics;
using System.Runtime.CompilerServices;
using HarmonyLib;

namespace HeatNights
{
    /// <summary>
    /// 替换原版 `StolenHelper.CreateStolenItemTooltip`：
    /// 「[赃物（25% 热度）]」→「[赃物（剩余 2 晚）]」。
    ///
    /// 原方法在 `GameItemElement` 拼悬停提示时调用，只对带 `STOLEN_TAG` 的物品加这一行；
    /// 非赃物直接放行给原版处理。颜色仍用原版的 `LightRed`，行位置也不变。
    ///
    /// 开放测试版里如果这件赃物和 Repackager 形状接触，剩余晚数不再只按 18/晚算，
    /// 而是按「18 + 相邻打包机每夜降热」合计；每件物品每秒最多重算一次。
    /// 0.46D 没有 Repackager，结果和 1.0.1 完全一样。
    /// </summary>
    [HarmonyPatch(typeof(StolenHelper), "CreateStolenItemTooltip")]
    internal static class StolenTooltipPatch
    {
        private sealed class CacheEntry
        {
            internal int Heat;
            internal int Loss;
            internal int Nights;
            internal bool Boosted;
            internal double Expires;
        }

        private const double RefreshSeconds = 1.0;

        private static readonly ConditionalWeakTable<GameItem, CacheEntry> Cache =
            new ConditionalWeakTable<GameItem, CacheEntry>();

        private static readonly Stopwatch Clock = Stopwatch.StartNew();

        // ReSharper disable once InconsistentNaming - Harmony 按参数类型注入，名字可以保留原样。
        private static bool Prefix(RichTextBuilder builder, GameItem item)
        {
            if (item == null || !item.IsTag(StolenHelper.STOLEN_TAG))
            {
                return true;
            }

            int heat = item.GetTagReadonly(StolenHelper.STOLEN_VALUE_INT).GetInt();
            if (heat <= 0)
            {
                // 标签还在但热度已归零：交给原版，保持和游戏其它地方一致。
                return true;
            }

            double now = Clock.Elapsed.TotalSeconds;
            CacheEntry entry;
            int loss;
            int nights;
            bool boosted;
            if (Cache.TryGetValue(item, out entry) && entry.Heat == heat && entry.Expires > now)
            {
                loss = entry.Loss;
                nights = entry.Nights;
                boosted = entry.Boosted;
            }
            else
            {
                int baseLoss = HeatMath.BaseLossPerNight();
                loss = baseLoss + RepackagerCompat.TotalReduction(item);
                nights = HeatMath.NightsLeft(heat, loss);
                boosted = loss > baseLoss;

                if (entry != null)
                {
                    Cache.Remove(item);
                }
                Cache.Add(item, new CacheEntry
                {
                    Heat = heat,
                    Loss = loss,
                    Nights = nights,
                    Boosted = boosted,
                    Expires = now + RefreshSeconds,
                });
            }

            if (nights <= 0)
            {
                return true;
            }

            string key;
            if (boosted)
            {
                key = (nights == 1) ? "heat.tooltip.one.boost" : "heat.tooltip.many.boost";
            }
            else
            {
                key = (nights == 1) ? "heat.tooltip.one" : "heat.tooltip.many";
            }

            builder.Add(Text.Get(key, nights), RenderHandler.ColorPalette.LightRed);
            return false;
        }
    }
}

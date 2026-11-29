using System.Globalization;

namespace CoffeeCraft
{
    /// <summary>
    /// 文案与数字进 UI 的唯一入口。
    ///
    /// 文字：ModHelper.GetLocalized 的薄封装。键名规则见附录 C §2，值在
    /// mod/Localization/{zh,en}.csv；当前语言查不到就回落到 en，再查不到返回键名本身
    /// （加载器会打一次警告，所以键名敲错在日志里看得见）。
    ///
    /// 数字：一律走 Decimal*，不用 ToString("0.0")——那个会跟随系统区域设置，
    /// 法语/德语环境下小数点会变成逗号，而游戏里所有读数都按点号排版。
    /// </summary>
    internal static class Text
    {
        internal static string Get(string key, params object[] args)
        {
            return ModHelper.GetLocalized(CoffeeCraftMod.ModId, key, args);
        }

        /// <summary>保留 1 位小数（「12.3 ml」）。</summary>
        internal static string Decimal1(float value)
        {
            return value.ToString("0.0", CultureInfo.InvariantCulture);
        }

        /// <summary>保留 2 位小数（「12.34 s」「8.00 s」）。</summary>
        internal static string Decimal2(float value)
        {
            return value.ToString("0.00", CultureInfo.InvariantCulture);
        }
    }
}

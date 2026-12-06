namespace HeatNights
{
    /// <summary>
    /// 文案入口：值在 `mod/Localization/{zh,en}.csv`，当前语言查不到就回落到 en，
    /// 再查不到返回键名本身（加载器会打一次警告，键名敲错在日志里看得见）。
    /// </summary>
    internal static class Text
    {
        internal static string Get(string key, params object[] args)
        {
            return ModHelper.GetLocalized(HeatNightsMod.ModId, key, args);
        }
    }
}

namespace HydroreedMineralFilter
{
    internal static class Text
    {
        internal static string Get(string key, params object[] args)
        {
            return ModHelper.GetLocalized(HydroreedMineralFilterMod.ModId, key, args);
        }
    }
}

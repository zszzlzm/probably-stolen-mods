namespace AutoFilterMod
{
    internal static class Text
    {
        internal static string Get(string key, params object[] args)
        {
            return ModHelper.GetLocalized(AutoFilterMod.ModId, key, args);
        }
    }
}

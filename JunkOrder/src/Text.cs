namespace JunkOrder
{
    internal static class Text
    {
        internal static string Get(string key, params object[] args)
        {
            return ModHelper.GetLocalized(JunkOrderMod.ModId, key, args);
        }
    }
}

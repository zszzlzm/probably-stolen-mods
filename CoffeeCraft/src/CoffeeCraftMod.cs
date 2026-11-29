namespace CoffeeCraft
{
    /// <summary>
    /// 入口。加载器会对本程序集跑 harmony.PatchAll，所以 BeanRecolorPatch 不用在这里注册。
    /// </summary>
    public sealed class CoffeeCraftMod : IMod
    {
        internal const string ModId = "harness.coffee-craft";

        internal static ModLog Log;

        public void Init(ModManifest manifest)
        {
            Log = new ModLog(manifest);
            Log.Log("Initialized");
        }

        public void OnEnable()
        {
            Log.Log("Enabled: vanilla coffee beans now use the green (unroasted) sprite");
        }

        public void OnDisable()
        {
        }
    }
}

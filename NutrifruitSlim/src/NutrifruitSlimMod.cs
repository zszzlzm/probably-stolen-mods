using System;

namespace NutrifruitSlim
{
    /// <summary>
    /// 营养果瘦身：把巨型营养果从 3×3 缩到 2×2。
    ///
    /// 为什么不能只改「尺寸」：物品占几格是 <c>GameItem.BuildShapeFromSprite</c> 按贴图像素
    /// （每格 16 px）逐格数出来的——48×48 的图就是 3×3，32×32 才是 2×2。而图标是按贴图原始
    /// 尺寸画的（<c>background.image.SetNativeSize()</c>，容器不裁剪），所以必须连贴图一起换成
    /// 32×32，只改形状会让果子盖到隔壁格子。贴图是原版 48×48 的确定性缩小（最近邻），不是另画的。
    ///
    /// 两个挂点见 <see cref="HugeNutrifruitPatch"/> 与 <see cref="NutrifruitLoadPatch"/>。
    /// </summary>
    public sealed class NutrifruitSlimMod : IMod
    {
        internal const string ModId = "harness.nutrifruit-slim";

        internal static ModLog Log;

        public void Init(ModManifest manifest)
        {
            Log = new ModLog(manifest);
            Log.Log("Initialized: huge nutrifruit -> 2x2");
        }

        public void OnEnable()
        {
            // 补丁由加载器统一 PatchAll（HarmonyPatch 类上），这里没有额外状态要挂。
            Log.Log("Enabled");
        }

        public void OnDisable()
        {
            Log.Log("Disabled");
        }
    }
}

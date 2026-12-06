using System;

namespace HeatNights
{
    /// <summary>
    /// 热度归一化：把赃物提示里的「25% 热度」换算成「剩余 N 晚」。
    ///
    /// 只改显示。`STOLEN_VALUE_INT` 仍然是 0–100 的百分比，每晚仍由
    /// `StolenHelper.UpdateStolenItem` 扣 18；检测率（`GetFoundChance`）、销赃犯罪额
    /// （`SecData.cs` 的 `value × heat / 100`）、买入折扣档和声望倍率都不受影响，
    /// 所以老存档不需要迁移，装上/卸下也只是提示文字不同。
    ///
    /// 挂点见 <see cref="StolenTooltipPatch"/>。
    /// </summary>
    public sealed class HeatNightsMod : IMod
    {
        internal const string ModId = "harness.heat-nights";

        internal static ModLog Log;

        public void Init(ModManifest manifest)
        {
            Log = new ModLog(manifest);
            Log.Log("Initialized: stolen heat shown as nights left");
        }

        public void OnEnable()
        {
            // 补丁由加载器统一 PatchAll（[HarmonyPatch] 类上），这里没有额外状态要挂。
            Log.Log("Enabled");
        }

        public void OnDisable()
        {
            Log.Log("Disabled");
        }
    }
}

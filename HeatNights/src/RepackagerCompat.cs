using System;

namespace HeatNights
{
    /// <summary>
    /// 开放测试版的 Repackager。这个模组从 1.0.2 起只面向 open_beta，
    /// 所以这里直接引用游戏类型，不再做任何运行时反射（模组加载器
    /// 从 11 月 8 日起拒绝引擎/系统代码反射）。
    ///
    /// 数值也直接调游戏的 `GetHeatReduction` / `GetPowerUse`：
    /// 测试版改基础降热或升级幅度时，这里自动跟着变，不需要我们改常量。
    /// </summary>
    internal static class RepackagerCompat
    {
        /// <summary>
        /// 这件赃物旁边所有「会真的运行」的打包机，一夜合计能降多少热度。
        /// 只算同一物品栏里形状接触的；没电池 / 电量不够的不算（RunNight 也会跳过）。
        /// </summary>
        internal static int TotalReduction(GameItem stolen)
        {
            if (stolen == null || stolen.parentInventory == null)
            {
                return 0;
            }
            if (!GeneralHelper.IsItemOwned(stolen))
            {
                return 0;
            }

            int total = 0;
            try
            {
                foreach (var pair in stolen.GetAdjacentGameItemsWithTouchingSides())
                {
                    GameItem other = pair.Item1;
                    int sides = pair.Item2;
                    if (other == null || sides <= 0 || other == stolen)
                    {
                        continue;
                    }
                    if (!GeneralHelper.IsItemOwned(other) || !RepackagerHelper.IsRepackager(other))
                    {
                        continue;
                    }
                    if (!CanRun(other))
                    {
                        continue;
                    }
                    total += RepackagerHelper.GetHeatReduction(other, sides);
                }
            }
            catch (Exception e)
            {
                HeatNightsMod.Log.Warning("Repackager heat lookup failed; falling back to natural decay: " + e.Message);
                return 0;
            }
            return total;
        }

        private static bool CanRun(GameItem tool)
        {
            try
            {
                GameSlotInventory batterySlot = MachineHelper.GetBatterySlot(tool);
                if (batterySlot == null || batterySlot.childItem == null)
                {
                    return false;
                }
                int powerUse = RepackagerHelper.GetPowerUse(tool);
                return powerUse <= 0 || PowerHelper.CanDrawPowerSource(batterySlot.childItem, powerUse);
            }
            catch
            {
                return false;
            }
        }
    }
}

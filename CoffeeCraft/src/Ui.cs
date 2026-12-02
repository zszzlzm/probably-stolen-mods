namespace CoffeeCraft
{
    /// <summary>
    /// 面板元素的显隐（K-121）。**「还没解锁」用藏，不用灰。**
    ///
    /// 依据是原版加热板（`MachineHeatingPlate.cs:69-78`）：化学模组少于 2 个时它对 ± 两个按钮调
    /// `Hide()`，不是 `SetDisabled`——控件**不存在**，只剩「目标温度 99°C」这个读数。
    /// 我们自己三台机器原来一律 `SetDisabled`，0 个模块时整块面板变灰，像坏了。
    ///
    /// 分界线（原版自己也这么分）：**控件不携带信息就藏**（加热板的 ±，数值在旁边），
    /// **携带信息就灰**（瓶印机 <3 / <9 次升级时的三个档位键，键名本身就是商品）。
    /// 我们的剂量 / 水量 / 研磨度 ± 都是前者：读数行已经把值写出来了。
    ///
    /// 为什么不用 `Hide()`：`MachinerySlider` / `MachineryText` / `MachineryStack` 都不是
    /// `SelectableElement`，没有这个方法。`MachineryContainerUtils.IsHidden` 的两条判定里，
    /// 第二条正是 `handler.gameObject.activeSelf`（`MachineryContainerUtils.cs:84-103`），
    /// `MachineryStack.Validate` 按它过滤子项（隐藏的连 gap 都不占），所以：
    /// 关掉 GameObject → 通知容器重排。末尾那句和 `MachineryText.SetText` 里的完全一样。
    /// </summary>
    internal static class Ui
    {
        /// <summary>显示 / 隐藏一个面板元素。重复调用同一个状态不做任何事（不抖布局）。</summary>
        internal static void Show(PixelElement element, bool shown)
        {
            if (element == null || element.handler == null)
            {
                return;
            }
            if (element.handler.gameObject.activeSelf == shown)
            {
                return;
            }
            element.handler.gameObject.SetActive(shown);
            // **必须清掉所在面板记住的尺寸**：`MachineryPanel.Validate` 用的是
            // `Mathf.Max(内容高, requestedHeight)`，而 `requestedHeight` 只由 `ResizePixels` 写、
            // 从不归零——面板只会长高不会变矮。不重置的话，藏掉两排按钮只会留一块空白，
            // 比灰着还难看。`(0, 0)` 让它按当前内容重算，下一句再把行列重排回来。
            MachineryPanel panel = element.handler.FindParentElement<MachineryPanel>();
            panel?.ResizePixels(0, 0);
            MachineryContainerUtils.NotifySizeChanged(element);
        }
    }
}

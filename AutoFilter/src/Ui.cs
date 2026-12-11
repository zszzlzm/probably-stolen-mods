namespace AutoFilterMod
{
    /// <summary>
    /// 面板元素的显隐。照 CoffeeCraft 的 `Ui.Show`（K-121：「还没解锁」用藏，不用灰；
    /// 依据是原版加热板对 ± 按钮调 `Hide()` 而不是 `SetDisabled`）。
    /// 上料模式按钮行在没装齐 6 个电子元件前整行藏掉，装齐那一刻才出现。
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
            // 从不归零——面板只会长高不会变矮。不重置的话，藏掉一行按钮只会留一块空白。
            // `(0, 0)` 让它按当前内容重算，下一句再把行列重排回来。
            MachineryPanel panel = element.handler.FindParentElement<MachineryPanel>();
            panel?.ResizePixels(0, 0);
            MachineryContainerUtils.NotifySizeChanged(element);
        }
    }
}
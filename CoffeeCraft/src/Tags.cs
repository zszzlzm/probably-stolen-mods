namespace CoffeeCraft
{
    /// <summary>
    /// 模组自己写在物品上的标签。
    ///
    /// 两个读写的坑：
    /// 1. <c>GetTagReadonly</c> 内部会往 modifiedState 里塞一个空标签，所以**不会返回 null**，
    ///    没写过的标签读出来是 0 / false / 空串——不用到处判空，但也不能靠 null 判断「有没有」。
    /// 2. 写用 <c>ModifyTag</c>（改 state），读用 <c>GetTagReadonly</c>（含继承修正）。
    /// </summary>
    internal static class Tags
    {
        /// <summary>研磨度 1–10（1 最细）。瓶子上的过程参数。</summary>
        internal const string Grind = "CC_GRIND";

        /// <summary>自动名称标记：瓶子上的名字是研磨机写的，不是玩家起的。倒浆时据此清名。</summary>
        internal const string AutoName = "CC_AUTO_NAME";

        /// <summary>烘焙档：0 浅 / 1 中 / 2 深 / 3 焦（K-57）。瓶子上的过程参数。</summary>
        internal const string Roast = "CC_ROAST";

        /// <summary>成品的品质 0–100，刻在 <c>cc_coffee</c> 上。</summary>
        internal const string Quality = "CC_QUALITY";

        /// <summary>烘焙机的火力档位 1–10，记在机器上（两台各记各的）。</summary>
        internal const string HeatSetting = "CC_HEAT_SETTING";

        /// <summary>研磨度 1–10，记在机器上（两台各记各的，G§4.1）。</summary>
        internal const string GrindSetting = "CC_GRIND_SETTING";

        /// <summary>剂量（秒），记在机器上（G§4.2）。</summary>
        internal const string DoseSetting = "CC_DOSE_SETTING";

        /// <summary>连续研磨开关（0/1），记在机器上（G§4.6）。</summary>
        internal const string ContinuousGrind = "CC_CONTINUOUS_GRIND";

        /// <summary>咖啡机的剂量（ml），记在机器上（B§4.2）。和磨豆机的秒数分开命名。</summary>
        internal const string PulpSetting = "CC_PULP_SETTING";

        /// <summary>咖啡机的水量（整数 ml），记在机器上（B§4.3.1）。</summary>
        internal const string WaterSetting = "CC_WATER_SETTING";

        /// <summary>连续萃取开关（0/1），记在机器上（B§3.8）。</summary>
        internal const string ContinuousBrew = "CC_CONTINUOUS_BREW";

        /// <summary>倒在瓶子上、倒进别的瓶 / 倒空时要清掉的那几个。</summary>
        internal static readonly string[] BottleTags = { Grind, Roast };

        internal static int GetInt(GameItem item, string tag)
        {
            return item == null ? 0 : item.GetTagReadonly(tag).GetInt();
        }

        internal static bool IsOn(GameItem item, string tag)
        {
            return item != null && item.GetTagReadonly(tag).IsEnabled();
        }

        internal static void SetInt(GameItem item, string tag, int value)
        {
            if (item == null)
            {
                return;
            }
            item.ModifyTag(tag, state => state.Enable().SetInt(value));
        }

        internal static float GetFloat(GameItem item, string tag)
        {
            return item == null ? 0f : item.GetTagReadonly(tag).GetFloat();
        }

        internal static void SetFloat(GameItem item, string tag, float value)
        {
            if (item == null)
            {
                return;
            }
            item.ModifyTag(tag, state => state.Enable().SetFloat(value));
        }

        /// <summary>
        /// 清掉 <see cref="BottleTags"/>。返回**真的清掉了东西**的标签名列表；
        /// 平时倒水是空列表，所以调用方可以只在非空时打日志，不会刷屏。
        ///
        /// <paramref name="skipValidate"/> 给 Harmony 里用：原版 <c>TransferLiquid</c> 正在搬运中，
        /// 这时候再触发一次形状/状态校验会重入库存逻辑，原版自己搬液体时也是传 true 的。
        /// </summary>
        internal static string ClearBottleTags(GameItem item, bool skipValidate = false)
        {
            if (item == null || !item.IsTag("LIQUID_CONTAINER_TAG"))
            {
                return null;
            }
            string cleared = null;
            for (int i = 0; i < BottleTags.Length; i++)
            {
                string tag = BottleTags[i];
                if (!item.GetTagReadonly(tag).IsEnabled())
                {
                    continue;
                }
                // G§5.4 的写法：值归零 + 关掉 Enable。只 Disable 不 Reset 的话，
                // 标签「关了」但旧值还留在 state 里，`GetFloat` 照样读得出来（K-80 踩过）。
                item.ModifyTag(tag, state =>
                {
                    state.Reset();
                    state.Disable();
                }, skipValidate);
                cleared = cleared == null ? tag : cleared + " " + tag;
            }
            // 研磨机起的名字跟着标签一起失效；玩家自己起的名字（没有 AutoName）不动。
            if (cleared != null && item.GetTagReadonly(AutoName).IsEnabled())
            {
                GeneralHelper.RemoveCustomName(item);
                item.ModifyTag(AutoName, state =>
                {
                    state.Reset();
                    state.Disable();
                }, skipValidate);
            }
            return cleared;
        }
    }
}

using System;
using HarmonyLib;

namespace CoffeeCraft
{
    /// <summary>
    /// 「倒浆就清标签」（A3 / G§5.5）。
    ///
    /// 研磨度和剂量是**倒进这个瓶子那次**的过程参数，浆一离开这个瓶子就失去意义，
    /// 所以只要发生「倒进别的容器」或「倒空」，两端都清掉 <see cref="Tags.BottleTags"/>。
    ///
    /// 为什么用 postfix 而不是改原版逻辑：这两个方法被原版到处调用（水槽、饮水机、拖拽倒水……），
    /// 我们没有理由改它们的搬运规则，只在搬完之后补一刀。
    ///
    /// 注意 <c>Remove</c> / <c>RemoveMl</c> **不清**：那是「用掉一点」，瓶子还是那只瓶子。
    /// </summary>
    internal static class PourTags
    {
        /// <summary>前几次无条件打日志，用来确认补丁真的挂上了（之后只在真清了标签时出声）。</summary>
        private const int Announce = 3;

        private static int transferSeen;
        private static int emptySeen;

        internal static void AfterTransfer(GameItem source, GameItem target)
        {
            string left = Tags.ClearBottleTags(source, skipValidate: true);
            string right = Tags.ClearBottleTags(target, skipValidate: true);

            if (transferSeen < Announce)
            {
                transferSeen++;
                CoffeeCraftMod.Log.Log("TransferLiquid postfix fired (" + transferSeen + "/" + Announce + ")"
                    + " source=" + Describe(source) + " target=" + Describe(target));
            }
            if (left != null || right != null)
            {
                CoffeeCraftMod.Log.Log("Pour cleared tags: out=" + (left ?? "-") + " (" + Describe(source)
                    + "), in=" + (right ?? "-") + " (" + Describe(target) + ")");
            }
        }

        internal static void AfterEmpty(GameItem container)
        {
            string cleared = Tags.ClearBottleTags(container, skipValidate: true);

            if (emptySeen < Announce)
            {
                emptySeen++;
                CoffeeCraftMod.Log.Log("EmptyContainer postfix fired (" + emptySeen + "/" + Announce + ")"
                    + " container=" + Describe(container));
            }
            if (cleared != null)
            {
                CoffeeCraftMod.Log.Log("Empty cleared tags: " + cleared + " (" + Describe(container) + ")");
            }
        }

        private static string Describe(GameItem item)
        {
            return item == null ? "null" : item.identifier;
        }
    }

    [HarmonyPatch(typeof(WaterHelper), nameof(WaterHelper.TransferLiquid))]
    internal static class TransferLiquidClearTagsPatch
    {
        // 参数名必须和原版一致，Harmony 靠名字注入。
        private static void Postfix(GameItem sourceContainer, GameItem targetContainer)
        {
            try
            {
                PourTags.AfterTransfer(sourceContainer, targetContainer);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("clearing tags after a pour threw: " + e.GetType().Name + ": " + e.Message);
            }
        }
    }

    [HarmonyPatch(typeof(WaterHelper), nameof(WaterHelper.EmptyContainer))]
    internal static class EmptyContainerClearTagsPatch
    {
        private static void Postfix(GameItem gameItem)
        {
            try
            {
                PourTags.AfterEmpty(gameItem);
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("clearing tags after emptying threw: " + e.GetType().Name + ": " + e.Message);
            }
        }
    }
}

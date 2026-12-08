using System;
using System.Collections.Generic;
using HarmonyLib;

namespace HydroreedMineralFilter
{
    /// <summary>
    /// 把「净化」这次调用和它所在的水培机对应起来。
    ///
    /// `PlantWaterQuality.Purify(GameItem container, int rank)` 只拿到水罐和档位，
    /// 不知道是哪台机器、种的什么；而它全游戏只有一个调用点：
    /// `PlantTraitList.cs:166`（purifying 特质的 onGrowTick 里），
    /// 那条链是 `HydroponicHelper.ContinueGrowing(seed, progress, hydroponic)` →
    /// `PlantGeneticsHelper.RunGrowTickHooks(seed, hydroponic)` → 特质回调 → Purify。
    /// 所以用 ContinueGrowing 的前后夹住一个「当前机器 / 当前种子」的上下文就够了，
    /// 不用反查 EmporiumEntry 全物品列表。
    /// </summary>
    internal static class GrowContext
    {
        internal const string HydroreedPlantId = "hydroreed_seed";

        internal static GameItem Hydroponic { get; private set; }
        internal static GameItem Seed { get; private set; }

        private static int depth;

        internal static void Enter(GameItem seed, GameItem hydroponic)
        {
            depth++;
            Seed = seed;
            Hydroponic = hydroponic;
        }

        internal static void Leave()
        {
            if (depth > 0)
            {
                depth--;
            }
            if (depth == 0)
            {
                Seed = null;
                Hydroponic = null;
            }
        }

        /// <summary>
        /// 这次净化是不是「装了本模块的水培机里的水培芦苇」发起的。
        /// 三个条件缺一不可：机器里有本模块、机器里种的是水培芦苇、被净化的就是这台机器的水槽。
        /// 「芦苇身上还有没有 purifying 基因」不用在这里判断——没有基因就不会调到 Purify。
        /// </summary>
        internal static bool AppliesTo(GameItem container)
        {
            if (container == null || Hydroponic == null || Seed == null)
            {
                return false;
            }
            if (!string.Equals(HydroponicHelper.GetPlantId(Seed), HydroreedPlantId, StringComparison.Ordinal))
            {
                return false;
            }
            GameItem waterSlot = MachineHydroponic.GetWaterSlotItem(Hydroponic);
            if (waterSlot == null || waterSlot.GetUniqueID() != container.GetUniqueID())
            {
                return false;
            }
            return HasModule(Hydroponic, MineralModule.ItemId);
        }

        private static bool HasModule(GameItem machine, string itemId)
        {
            try
            {
                List<GameItem> modules = MachineHelper.GetModules(machine);
                for (int i = 0; i < modules.Count; i++)
                {
                    GameItem module = modules[i];
                    if (module != null && string.Equals(module.identifier, itemId, StringComparison.Ordinal))
                    {
                        return true;
                    }
                }
            }
            catch (Exception e)
            {
                // 机器没有模块槽 / 存档里数据不全时不要炸掉整个生长 tick。
                HydroreedMineralFilterMod.LogWarning("module bay unreadable: " + e.GetType().Name + ": " + e.Message);
            }
            return false;
        }
    }

    /// <summary>
    /// 一份「换了保留对象」的净化。
    ///
    /// 原版 `PlantWaterQuality.Purify` 的白名单在 `IsPlantFilterable`：
    /// 可被净化器去除、且有去除量的液体，**除了 `mineral` 全都清**。
    /// 这里只改一处：跳过 `organic_waste` 而不是 `mineral`，其余（比例、下限、把去掉的量还给水）逐行照抄，
    /// 所以档位数值、净化上限、以及「去掉多少就补回多少水」的规则都不变。
    /// </summary>
    internal static class MineralPurify
    {
        internal static void Run(GameItem container, int rank)
        {
            if (container == null || rank <= 0 || !container.IsTag("LIQUID_CONTAINER_TAG"))
            {
                return;
            }
            int water = Part(container, "water");
            if (water <= 0)
            {
                return;
            }

            float share = PlantWaterQuality.PurifyingShare(rank);
            int removed = 0;
            List<Liquid> liquids = Liquid.Liquids;
            for (int i = 0; i < liquids.Count; i++)
            {
                Liquid liquid = liquids[i];
                if (liquid == null)
                {
                    continue;
                }
                string id = liquid.identifier;
                if (!PurifyPlan.ShouldRemove(id, liquid.canBeRemovedByPurifier, liquid.basePurifierRemoveAmount))
                {
                    continue;
                }
                int amount = Part(container, id);
                if (amount <= 0)
                {
                    continue;
                }
                int volumeToRemove = PurifyPlan.VolumeToRemove(amount, share);
                removed += WaterHelper.RemoveContaminantFromContainer(container, id, volumeToRemove, PlantWaterQuality.PurifyingFloor(liquid, rank));
            }

            if (removed <= 0)
            {
                return;
            }
            container.ModifyTag(Liquid.GetCurrentPartFromId("water"), (TagState state) =>
            {
                state.Enable().SetInt(water + removed);
            });
            WaterFeatureHelper.UpdateWaterFeature(container, isExpose: false);
        }

        private static int Part(GameItem container, string liquidId)
        {
            return container.GetTagReadonly(Liquid.GetCurrentPartFromId(liquidId)).GetInt();
        }
    }

    [HarmonyPatch(typeof(HydroponicHelper), nameof(HydroponicHelper.ContinueGrowing))]
    internal static class ContinueGrowingContextPatch
    {
        private static void Prefix(GameItem growingSeed, GameItem hydroponic)
        {
            GrowContext.Enter(growingSeed, hydroponic);
        }

        // Finalizer 在正常返回和异常两条路径上都会执行；不要再加 Postfix，
        // 否则同一次 ContinueGrowing 会把 depth 减两次。
        private static Exception Finalizer(Exception __exception)
        {
            // 原版方法抛异常时也要把上下文收干净，否则下一次净化会认错机器。
            GrowContext.Leave();
            return __exception;
        }
    }

    [HarmonyPatch(typeof(PlantWaterQuality), nameof(PlantWaterQuality.Purify))]
    internal static class PurifyRedirectPatch
    {
        private static bool Prefix(GameItem container, int rank)
        {
            if (!GrowContext.AppliesTo(container))
            {
                return true;
            }
            try
            {
                MineralPurify.Run(container, rank);
            }
            catch (Exception e)
            {
                // 自己这份没跑通就当这一 tick 没净化，不要让异常冒回生长流程。
                HydroreedMineralFilterMod.LogWarning("organic-waste purify failed: " + e.GetType().Name + ": " + e.Message);
            }
            return false;
        }
    }
}

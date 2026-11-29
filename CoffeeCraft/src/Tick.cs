using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 自建的每帧时钟（附录 R §3.5）。
    ///
    /// 为什么必须自己数：原版只有两个时间源——<c>onCycleEndSlotItemFunc</c>（一天一次）和
    /// <c>onOneSecondItemFunc</c>（一秒一次），**没有每帧回调**，<c>ModHook</c> 也只有关卡级事件。
    /// 一档烘焙 40 秒，按「天」算就是几十天，玩法直接消失。
    ///
    /// 为什么不是 patch <c>EmporiumEntry.Update</c>：效果一样，但那是动原版类；
    /// 自建 GameObject 一行不 patch，也不跟「可能是实时的」那种实时模组抢同一个方法。
    ///
    /// 只跑**主动注册进来**的委托（正在烘焙 / 搬运的机器），不遍历全场物品。
    /// </summary>
    internal static class Tick
    {
        private static readonly List<Action<float>> handlers = new List<Action<float>>();
        private static Driver driver;

        /// <summary>注册一个每帧回调（同一个委托重复注册只会有一份）。</summary>
        internal static void Add(Action<float> handler)
        {
            if (handler == null)
            {
                return;
            }
            if (!handlers.Contains(handler))
            {
                handlers.Add(handler);
            }
            Ensure();
        }

        /// <summary>注销。机器结束、卖掉、读档时都该调一次。</summary>
        internal static void Remove(Action<float> handler)
        {
            if (handler != null)
            {
                handlers.Remove(handler);
            }
        }

        /// <summary>
        /// 确保驱动对象活着。加载器重载场景时它可能被销毁，所以每次 Add 都问一遍；
        /// 已存在就直接返回，不会造第二个。
        /// </summary>
        internal static void Ensure()
        {
            if (driver != null)
            {
                return;
            }
            try
            {
                GameObject host = new GameObject("CoffeeCraftClock");
                UnityEngine.Object.DontDestroyOnLoad(host);
                driver = host.AddComponent<Driver>();
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("could not start the clock: " + e.GetType().Name + ": " + e.Message);
            }
        }

        /// <summary>
        /// 驱动本体。<c>Update</c> 在主线程，所以委托里可以放心碰 UI 控件。
        /// 一个委托抛异常不能连坐其它机器：逐个 try，把异常收进日志。
        /// </summary>
        private sealed class Driver : MonoBehaviour
        {
            private void Update()
            {
                if (handlers.Count == 0)
                {
                    return;
                }
                float dt = Time.deltaTime;

                // 反向遍历：委托在执行中可能把自己 Remove 掉。
                for (int i = handlers.Count - 1; i >= 0; i--)
                {
                    if (i >= handlers.Count)
                    {
                        continue;
                    }
                    Action<float> handler = handlers[i];
                    if (handler == null)
                    {
                        handlers.RemoveAt(i);
                        continue;
                    }
                    try
                    {
                        handler(dt);
                    }
                    catch (Exception e)
                    {
                        handlers.RemoveAt(i);
                        CoffeeCraftMod.Log.Error("tick handler removed after " + e.GetType().Name + ": " + e.Message);
                    }
                }
            }
        }
    }
}

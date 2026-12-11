using System;
using System.Collections.Generic;
using UnityEngine;

namespace AutoFilterMod
{
    /// <summary>
    /// 自建的每帧时钟。原版只有「一天一次」和「一秒一次」两个回调，没有每帧回调，
    /// 所以需要自己造一个 GameObject 来驱动（做法与 CoffeeCraft 的 `Tick` 相同）。
    ///
    /// 只跑**主动注册进来**的委托（正在运行的机器），不遍历全场物品。
    /// </summary>
    internal static class Tick
    {
        private static readonly List<Action<float>> handlers = new List<Action<float>>();
        private static Driver driver;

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

        internal static void Remove(Action<float> handler)
        {
            if (handler != null)
            {
                handlers.Remove(handler);
            }
        }

        /// <summary>禁用模组时清空；不要留旧机器的委托继续跑。</summary>
        internal static void Clear()
        {
            handlers.Clear();
        }

        /// <summary>加载器重载场景时驱动可能被销毁，所以每次 Add 都问一遍。</summary>
        internal static void Ensure()
        {
            if (driver != null)
            {
                return;
            }
            try
            {
                GameObject host = new GameObject("AutoFilterClock");
                UnityEngine.Object.DontDestroyOnLoad(host);
                driver = host.AddComponent<Driver>();
            }
            catch (Exception e)
            {
                AutoFilterMod.LogInfo("could not start the clock: " + e.GetType().Name + ": " + e.Message);
            }
        }

        /// <summary>Update 在主线程，委托里可以碰 UI。一个委托抛异常不能连坐其它机器。</summary>
        private sealed class Driver : MonoBehaviour
        {
            private void Update()
            {
                if (handlers.Count == 0)
                {
                    return;
                }
                float dt = Time.deltaTime;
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
                        AutoFilterMod.LogInfo("tick handler removed after " + e.GetType().Name + ": " + e.Message);
                    }
                }
            }
        }
    }
}

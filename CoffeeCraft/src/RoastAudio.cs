using System;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 烘焙机的三路声音（R§6.3 / D§6.5）。
    ///
    /// 为什么不直接用 <c>ModHelper.PlaySound</c>：原版那三个 <c>AudioSource</c> 是全局共享的，
    /// 一爆间隔最密时只有 0.25 s，而颗粒本身 0.1–0.3 s——会互相打断（R§6.3 就是为这个写的）。
    /// 所以这里自建四个源：**底噪一条（loop）+ 爆音三条轮转**。
    ///
    /// 底噪**全局只播一条**，跟着最近开始的那台机器，它结束时停（R§6.3）。
    /// </summary>
    internal static class RoastAudio
    {
        // D§6.5 的音量
        private const float VolumeCrack1 = 0.7f;
        private const float VolumeCrack2 = 0.5f;
        private const float VolumeDone = 0.6f;
        private const float VolumeBurnt = 0.4f;

        private const string LoopKey = "roaster_run";
        private const string DoneKey = "roast_done";

        private static readonly string[] Crack1Keys = { "crack1_a", "crack1_b", "crack1_c" };
        private static readonly string[] Crack2Keys = { "crack2_a", "crack2_b" };

        private static GameObject host;
        private static AudioSource loop;
        private static AudioSource[] bursts;
        private static int nextBurst;
        private static object loopOwner;
        private static readonly System.Random rng = new System.Random();

        /// <summary>爆音间隔的 ±20 % 抖动（A§7.1）。</summary>
        internal static float Jitter()
        {
            double r = rng.NextDouble() * 2.0 - 1.0;
            return 1f + (float)r * Balance.CrackJitter;
        }

        internal static void PlayCrack1()
        {
            Play(Pick(Crack1Keys), VolumeCrack1);
        }

        internal static void PlayCrack2()
        {
            Play(Pick(Crack2Keys), VolumeCrack2);
        }

        internal static void PlayDone(bool burnt)
        {
            Play(DoneKey, burnt ? VolumeBurnt : VolumeDone);
        }

        /// <summary>开始播底噪；只有第一条会被播出来（<paramref name="owner"/> 是最近开始的机器）。</summary>
        internal static void AcquireLoop(object owner)
        {
            try
            {
                if (!Ensure() || loop == null)
                {
                    return;
                }
                loopOwner = owner;
                AudioClip clip = Clip(LoopKey);
                if (clip == null)
                {
                    return;
                }
                if (loop.clip != clip)
                {
                    loop.clip = clip;
                }
                loop.loop = true;
                loop.volume = 1f; // D§6.5 没给底噪音量：素材本身已压到 RMS −28 dBFS
                if (!loop.isPlaying)
                {
                    loop.Play();
                }
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("roast loop could not start: " + e.Message);
            }
        }

        /// <summary>结束的机器如果是当前底噪的主人，就停掉底噪。</summary>
        internal static void ReleaseLoop(object owner)
        {
            try
            {
                if (loopOwner != owner)
                {
                    return;
                }
                loopOwner = null;
                if (loop != null && loop.isPlaying)
                {
                    loop.Stop();
                }
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("roast loop could not stop: " + e.Message);
            }
        }

        private static void Play(string key, float volume)
        {
            try
            {
                if (key == null || !Ensure() || bursts == null || bursts.Length == 0)
                {
                    return;
                }
                AudioClip clip = Clip(key);
                if (clip == null)
                {
                    return;
                }
                AudioSource source = bursts[nextBurst % bursts.Length];
                nextBurst++;
                if (source == null)
                {
                    return;
                }
                source.clip = clip;
                source.volume = volume;
                source.loop = false;
                source.Play();
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("roast sound '" + key + "' could not play: " + e.Message);
            }
        }

        private static string Pick(string[] keys)
        {
            return keys[rng.Next(keys.Length)];
        }

        /// <summary>按 <c>modId:soundKey</c> 从原版音频目录里取片段（加载器已经把它注册进去了）。</summary>
        private static AudioClip Clip(string key)
        {
            if (!AudioManager.Exists || AudioManager.Instance.audioDirectory == null)
            {
                return null;
            }
            return AudioManager.Instance.audioDirectory.GetAudioClip(
                ModHelper.GetSoundIdentifier(CoffeeCraftMod.ModId, key));
        }

        /// <summary>建一次就够：一个 GameObject，挂四条源。</summary>
        private static bool Ensure()
        {
            if (host != null)
            {
                return true;
            }
            try
            {
                host = new GameObject("CoffeeCraftRoastAudio");
                UnityEngine.Object.DontDestroyOnLoad(host);

                loop = host.AddComponent<AudioSource>();
                loop.playOnAwake = false;
                loop.spatialBlend = 0f;

                bursts = new AudioSource[3];
                for (int i = 0; i < bursts.Length; i++)
                {
                    AudioSource source = host.AddComponent<AudioSource>();
                    source.playOnAwake = false;
                    source.spatialBlend = 0f;
                    bursts[i] = source;
                }
                return true;
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("roast audio host could not be created: " + e.GetType().Name + ": " + e.Message);
                host = null;
                return false;
            }
        }
    }
}

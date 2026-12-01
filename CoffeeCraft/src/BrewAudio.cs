using System;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 一台咖啡机的三路声音（B§6 / D§5）：起转 + 循环 + 一次性。
    ///
    /// 与研磨机同构、不同文件：起转 / 循环 / 干泵用 `brewer_*`，「叮」复用研磨机的
    /// `grinder_done`（B§6：一杯做好的声音就是那个玻璃叮）。
    /// 咖啡机没有可映射的参数，所以不变调。
    /// </summary>
    internal sealed class BrewAudio
    {
        private const float VolumeStart = 0.65f;
        private const float VolumeLoop = 0.65f;
        private const float VolumeDone = 0.60f;
        private const float VolumeEmpty = 0.65f;

        private const string StartKey = "brewer_start";
        // 普通萃取：一杯一整圈；连续萃取：自检泵声的 1 s 短循环，一直转（K-101）。
        private const string LoopKey = "brewer_run";
        private const string ContinuousKey = "brewer_loop";
        private const string EmptyKey = "brewer_empty";
        private const string DoneKey = "grinder_done";

        private GameObject host;
        private AudioSource start;
        private AudioSource loop;
        private AudioSource burst;
        private string loopKey;

        internal void Begin()
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, StartKey, VolumeStart);
        }

        internal void StartLoop(bool continuous)
        {
            if (loop == null)
            {
                return;
            }
            string key = continuous ? ContinuousKey : LoopKey;
            AudioClip clip = Clip(key);
            if (clip == null)
            {
                return;
            }
            // 连续模式每杯都会再调一次：换了键就从头放，没换就别打断正在转的那一圈。
            if (loopKey != key || !loop.isPlaying)
            {
                bool changed = loopKey != key;
                loopKey = key;
                if (changed || loop.clip == null)
                {
                    loop.clip = clip;
                }
                loop.loop = true;
                loop.volume = VolumeLoop;
                loop.pitch = 1f;
                loop.Play();
            }
        }

        internal void Stop()
        {
            try
            {
                if (loop != null && loop.isPlaying)
                {
                    loop.Stop();
                }
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Warning("brewer loop could not stop: " + e.Message);
            }
        }

        /// <summary>干烧：没有浆 / 水不对时的那段空泵（B§3.4）。</summary>
        internal void Empty()
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, EmptyKey, VolumeEmpty);
        }

        /// <summary>「叮」。和起转音共用一条源，冲突时以叮为准（一杯做完了更要紧）。</summary>
        internal void PlayDone()
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, DoneKey, VolumeDone);
            PlayOnce(burst, DoneKey, 0.35f);
        }

        private static void PlayOnce(AudioSource source, string key, float volume)
        {
            if (source == null)
            {
                return;
            }
            AudioClip clip = Clip(key);
            if (clip == null)
            {
                return;
            }
            source.clip = clip;
            source.volume = volume;
            source.pitch = 1f;
            source.loop = false;
            source.Play();
        }

        private static AudioClip Clip(string key)
        {
            if (!AudioManager.Exists || AudioManager.Instance.audioDirectory == null)
            {
                return null;
            }
            return AudioManager.Instance.audioDirectory.GetAudioClip(
                ModHelper.GetSoundIdentifier(CoffeeCraftMod.ModId, key));
        }

        private bool Ensure()
        {
            if (host != null)
            {
                return true;
            }
            try
            {
                host = new GameObject("CoffeeCraftBrewAudio");
                UnityEngine.Object.DontDestroyOnLoad(host);
                start = AddSource();
                loop = AddSource();
                burst = AddSource();
                return true;
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("brew audio host could not be created: "
                    + e.GetType().Name + ": " + e.Message);
                host = null;
                return false;
            }
        }

        private AudioSource AddSource()
        {
            AudioSource source = host.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 0f;
            return source;
        }
    }
}

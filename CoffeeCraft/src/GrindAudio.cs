using System;
using UnityEngine;

namespace CoffeeCraft
{
    /// <summary>
    /// 一台研磨机的三路声音（G§6 / D§6.5）：**起转 + 循环 + 一次性**。
    ///
    /// 与烘焙机不同，这里**不做全局仲裁**（G§6.3）：研磨最长 5 s，天然短；
    /// 两台研磨机同时开就是两条循环叠着响，音量 0.65 也不吵。
    /// 所以每个 <see cref="Grinder.GrindRun"/> 自己有一个 GameObject、三条源。
    ///
    /// 三路分工：起转源播 0.40 s 的起转，`+0.37 s` 循环源接上（叠 30 ms，G§6.2）；
    /// 结束时循环停、起转源改播「叮」、一次性源播风箱。
    /// </summary>
    internal sealed class GrindAudio
    {
        // D§6.5 的音量
        private const float VolumeStart = 0.65f;
        private const float VolumeLoop = 0.65f;
        private const float VolumeDone = 0.60f;
        private const float VolumePuff = 0.50f;
        private const float VolumeEmpty = 0.65f;

        private const string StartKey = "grinder_start";
        // 预设与连续两个文件（K-100）：预设那 11.0 s 一次过、不循环；连续那 4.40 s 是
        // 不带起转的稳态，loop = true 磨多久都不重放"启动"。
        private const string RunKey = "grinder_run";
        private const string LoopKey = "grinder_loop";
        private const string DoneKey = "grinder_done";
        private const string PuffKey = "grinder_puff";
        private const string EmptyKey = "grinder_empty";

        private GameObject host;
        private AudioSource start;
        private AudioSource loop;
        private AudioSource burst;

        /// <summary>按下：播起转。循环由运行的 <c>Step</c> 在 0.37 s 后接上（G§6.2）。</summary>
        internal void Begin(float pitch)
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, StartKey, VolumeStart, pitch);
        }

        /// <summary>
        /// 接上底噪。<paramref name="continuous"/> = 连续研磨：用 4.40 s 的稳态循环；
        /// 预设研磨用 11.0 s 的一次过版本（= <c>GrindMaxSeconds</c>），所以永远不会有回绕。
        /// </summary>
        internal void StartLoop(bool continuous)
        {
            if (loop == null)
            {
                return;
            }
            AudioClip clip = Clip(continuous ? LoopKey : RunKey);
            if (clip == null)
            {
                return;
            }
            loop.clip = clip;
            loop.loop = continuous;
            loop.volume = VolumeLoop;
            loop.pitch = start == null ? 1f : start.pitch;
            if (!loop.isPlaying)
            {
                loop.Play();
            }
        }

        /// <summary>结束 / 空转结束 / 读档：把循环停掉。起转那段让它自己放完。</summary>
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
                CoffeeCraftMod.Log.Warning("grinder loop could not stop: " + e.Message);
            }
        }

        /// <summary>空转：1.50 s 的「里面没东西」，不套研磨度的变调（G§6.2）。</summary>
        internal void Empty()
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, EmptyKey, VolumeEmpty, 1f);
        }

        /// <summary>「叮」+ 风箱（G§6.2）；两条不同源，能同时响。</summary>
        internal void PlayDone()
        {
            if (!Ensure())
            {
                return;
            }
            PlayOnce(start, DoneKey, VolumeDone, 1f);
            PlayOnce(burst, PuffKey, VolumePuff, 1f);
        }

        private static void PlayOnce(AudioSource source, string key, float volume, float pitch)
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
            source.pitch = pitch;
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
                host = new GameObject("CoffeeCraftGrindAudio");
                UnityEngine.Object.DontDestroyOnLoad(host);
                start = AddSource();
                loop = AddSource();
                burst = AddSource();
                return true;
            }
            catch (Exception e)
            {
                CoffeeCraftMod.Log.Error("grind audio host could not be created: "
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

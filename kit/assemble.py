# -*- coding: utf-8 -*-
"""合成：把旁白按 beat_starts.json 的时间铺到音轨上，叠加背景音乐，和无声视频合成，并导出 SRT。

由 build.py 调用：    run(期数目录, 无声视频, 输出视频, 是否加音乐, 音乐相对电平 dB)
单独运行：           python kit/assemble.py <期数目录> <video.mp4> <out.mp4> [--no-music] [--music-db -24]
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

SR = 48000
SPEECH_RMS_DB = -20.0     # 旁白的有效电平
PEAK_DB = -1.0            # 成片峰值
_RENDER_TAG = re.compile(r"(\d{3,4}p\d{1,3})")


def starts_path(episode_dir, video=None):
    """时间轴文件（各句的起点、字幕切换时刻）。

    路径从 video 里认渲染规格，比如 build/media/videos/scene/480p10/X.mp4 或 output/X_480p10_nomusic.mp4。
    默认规格 1080p30 用 build/beat_starts.json，其它规格用 build/beat_starts_<规格>.json：
    帧率不同时各句起点会差几十毫秒，低清审片不能覆盖成片合成音轨用的那份。
    """
    m = _RENDER_TAG.search((video or "").replace("\\", "/"))
    tag = m.group(1) if m else "1080p30"
    name = "beat_starts.json" if tag == "1080p30" else f"beat_starts_{tag}.json"
    return os.path.join(os.path.abspath(episode_dir), "build", name)


def load_script(episode_dir):
    episode_dir = os.path.abspath(episode_dir)
    if episode_dir not in sys.path:
        sys.path.insert(0, episode_dir)
    import script
    return script


def read_wav(path):
    with wave.open(path, "rb") as w:
        ch, nf = w.getnchannels(), w.getnframes()
        raw = w.readframes(nf)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch)
    return x


def write_stereo(path, left, right):
    pcm = (np.clip(np.stack([left, right], axis=1), -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0.0


def fmt(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def run(episode_dir, video, out, use_music=True, music_db=-24.0):
    episode_dir = os.path.abspath(episode_dir)
    build = os.path.join(episode_dir, "build")
    info = json.load(open(starts_path(episode_dir, video), encoding="utf-8"))
    timings = json.load(open(os.path.join(build, "timings.json"), encoding="utf-8"))
    beats = {b["id"]: b for b in load_script(episode_dir).BEATS}
    total = info["total"]
    n = int(round(total * SR))

    # 旁白：每一句放到它的起始时刻
    nar = np.zeros(n, dtype=np.float32)
    for bid, t in info["starts"].items():
        x = read_wav(os.path.join(build, "audio", bid + ".wav"))
        i0 = int(round(t * SR))
        m = min(len(x), n - i0)
        nar[i0:i0 + m] += x[:m]
    speech = nar[np.abs(nar) > 0.01]
    g = 10 ** (SPEECH_RMS_DB / 20) / max(rms(speech), 1e-9)
    nar *= g
    left = right = nar

    # 背景音乐：比旁白低 music_db 分贝
    music_path = os.path.join(build, "music.wav")
    use_music = use_music and os.path.exists(music_path)
    if use_music:
        mus = read_wav(music_path)[:n]
        if len(mus) < n:
            mus = np.vstack([mus, np.zeros((n - len(mus), 2), dtype=np.float32)])
        mg = 10 ** (music_db / 20) * rms(speech) * g / max(rms(mus), 1e-9)
        left = nar + mus[:, 0] * mg
        right = nar + mus[:, 1] * mg

    peak = max(float(np.abs(left).max()), float(np.abs(right).max()), 1e-9)
    lim = 10 ** (PEAK_DB / 20)
    if peak > lim:
        left, right = left * lim / peak, right * lim / peak
    mix = os.path.join(build, "mix.wav")
    write_stereo(mix, left, right)

    # 字幕：按单行字幕单元导出（同一单元取最早的出现时刻）
    first = {}
    for t, bid, j in info.get("subs", []):
        if (bid, j) not in first or t < first[(bid, j)]:
            first[(bid, j)] = t
    cues = sorted((t, bid, j) for (bid, j), t in first.items())
    lines = []
    for k, (t0, bid, j) in enumerate(cues):
        t1 = cues[k + 1][0] - 0.02 if k + 1 < len(cues) else min(total, t0 + timings[bid]["dur"] + 1.0)
        if t1 <= t0:
            continue
        text = beats[bid]["units"][j].replace("`", "")
        lines.append(f"{len(lines) + 1}\n{fmt(t0)} --> {fmt(t1)}\n{text}\n")

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", mix, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(f"done: {out}  ({total:.1f}s, {len(info['starts'])} beats, music={'on' if use_music else 'off'})")
    return out


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], "--no-music" not in sys.argv,
        float(sys.argv[sys.argv.index("--music-db") + 1]) if "--music-db" in sys.argv else -24.0)

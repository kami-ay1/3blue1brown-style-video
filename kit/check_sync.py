# -*- coding: utf-8 -*-
"""成片校验：
  1) 每句旁白在成片音轨里的起始时刻 vs 时间轴；
  2) 每句语音结束时字幕是否切换（本章最后一句 → 收起；全片最后一句是片尾大标题，不显示字幕）；
  3) 视频时长与时间轴是否一致。

由 build.py 调用：run(期数目录, 成片, 抽查的 beat 列表) -> 是否全部通过
单独运行：       python kit/check_sync.py <期数目录> <video.mp4> [beat,beat,...]
"""
import io
import json
import os
import subprocess

import numpy as np
from PIL import Image

from assemble import starts_path

SR = 48000


def frame_at(video, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", video, "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], check=True, capture_output=True).stdout
    return np.asarray(Image.open(io.BytesIO(out)).convert("L"), dtype=np.float32)


def run(episode_dir, video, probe=None):
    episode_dir = os.path.abspath(episode_dir)
    info = json.load(open(starts_path(episode_dir, video), encoding="utf-8"))
    timings = json.load(open(os.path.join(episode_dir, "build", "timings.json"), encoding="utf-8"))
    starts = info["starts"]
    if not probe:
        probe = list(starts)[::5]

    # ── 1) 语音起点 ──
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-f", "f32le", "-ac", "1", "-ar",
                          str(SR), "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    env = np.convolve(np.abs(x), np.ones(int(0.02 * SR)) / int(0.02 * SR), mode="same")
    devs = []
    for bid, t in starts.items():
        a, b = max(0, int((t - 0.5) * SR)), int((t + 0.8) * SR)
        idx = np.flatnonzero(env[a:b] > 0.06)
        if len(idx):
            devs.append(((a + idx[0]) / SR - t, bid))
    devs.sort()
    print(f"audio {len(x) / SR:.2f}s | speech onset minus beat start: min {devs[0][0]:.3f}s ({devs[0][1]}) "
          f"max {devs[-1][0]:.3f}s ({devs[-1][1]}) | {len(devs)}/{len(starts)} beats detected")

    # ── 2) 语音结束时字幕切换 ──
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "csv=p=0", video], check=True, capture_output=True, text=True).stdout.strip())
    print(f"video {dur:.2f}s vs timeline {info['total']:.2f}s (diff {dur - info['total']:+.2f}s), "
          f"{info['fps']} fps")
    order = list(starts)
    ok = 0
    for bid in probe:
        t = starts[bid]
        speech_end = t + max(w[0] + w[1] for w in timings[bid]["words"])
        k = order.index(bid)
        is_last = k + 1 < len(order) and order[k + 1][0] != bid[0]
        f0, f1 = frame_at(video, speech_end - 0.15), frame_at(video, speech_end + 0.25)
        H = f0.shape[0]
        s0, s1 = f0[int(H * 0.80):, :], f1[int(H * 0.80):, :]
        before = float(s0.std()) > 4.0      # 有字幕
        after = float(s1.std()) > 4.0
        switched = float(np.abs(s1 - s0).mean()) > 3.0
        if k == len(order) - 1:
            good = not before and not after      # 片尾大标题，不显示字幕
        else:
            good = before and (not after if is_last else (after and switched))
        ok += good
        print(f"  {bid:7s} speech ends {speech_end:6.2f}s  before={'text' if before else 'blank'} "
              f"after={'text' if after else 'blank'} {'(last of section)' if is_last else ''} "
              f"-> {'OK' if good else 'CHECK'}")
    print(f"subtitle switching: {ok}/{len(probe)} probed beats OK")
    return ok == len(probe) and abs(dur - info["total"]) < 0.2


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)

# -*- coding: utf-8 -*-
"""旁白。

每一句保存为 audio/narration/<id>.mp3（TTS 原始输出）和同名 .json（逐词时间戳，以及生成它的
朗读文本 / 音色 / 语速）。文本、音色、语速都没变的句子直接复用已有 mp3，不会重新请求；
只有改动过的句子才会重新合成（需要联网）。

随后把每句裁掉首尾静音，转成 build/audio/<id>.wav，并写出 build/timings.json 供动画同步。

单独运行：python kit/narrate.py <期数目录>
"""
import asyncio
import json
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000
START_PAD = 0.10   # 句首保留的静音
END_PAD = 0.35     # 句尾保留的静音
THRESH = 0.012     # 低于此幅度视为静音


def load_script(episode_dir):
    """导入这一期的讲解稿 script.py。"""
    episode_dir = os.path.abspath(episode_dir)
    if episode_dir not in sys.path:
        sys.path.insert(0, episode_dir)
    import script
    return script


async def synth(text, mp3, voice, rate):
    """调用 edge-tts 合成一句，返回逐词时间戳 [(起始秒, 时长秒, 词)]。"""
    import edge_tts

    last = None
    for attempt in range(9):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
            audio = bytearray()
            words = []
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio += chunk["data"]
                elif chunk["type"] == "WordBoundary":
                    words.append([chunk["offset"] / 1e7, chunk["duration"] / 1e7, chunk["text"]])
            if len(audio) < 2000:
                raise RuntimeError("empty audio")
            with open(mp3, "wb") as f:
                f.write(audio)
            return words
        except Exception as e:  # 网络抖动就重试
            last = e
            await asyncio.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"TTS failed for: {text[:20]}… ({last!r})")


def decode(mp3):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    pcm = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


async def _prepare(script, episode_dir):
    """保证每一句都有 mp3 + json；返回 [(id, mp3 路径, words)] 和需要重新合成的句子。"""
    narr = os.path.join(episode_dir, "audio", "narration")
    os.makedirs(narr, exist_ok=True)
    results, changed = [], []
    for b in script.BEATS:  # 逐句串行：并发请求容易被服务端断连
        bid = b["id"]
        mp3 = os.path.join(narr, bid + ".mp3")
        meta_path = os.path.join(narr, bid + ".json")
        meta = None
        if os.path.exists(mp3) and os.path.exists(meta_path):
            try:
                meta = json.load(open(meta_path, encoding="utf-8"))
            except Exception:
                meta = None
        if (meta and meta.get("text") == b["say"] and meta.get("voice") == script.VOICE
                and meta.get("rate") == script.RATE):
            words = meta["words"]
        else:
            words = await synth(b["say"], mp3, script.VOICE, script.RATE)
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump({"id": bid, "text": b["say"], "voice": script.VOICE,
                           "rate": script.RATE, "words": words}, f, ensure_ascii=False, indent=1)
            changed.append(bid)
        results.append((bid, mp3, words))
    return results, changed


def run(episode_dir):
    """生成/更新这一期的旁白。返回 timings 字典。"""
    episode_dir = os.path.abspath(episode_dir)
    script = load_script(episode_dir)
    wavs = os.path.join(episode_dir, "build", "audio")
    os.makedirs(wavs, exist_ok=True)
    results, changed = asyncio.run(_prepare(script, episode_dir))
    timings, total = {}, 0.0
    print(f"{'beat':8s} {'dur':>6s} {'chars':>5s} {'c/s':>5s}")
    for bid, mp3, words in results:
        x = decode(mp3)
        loud = np.flatnonzero(np.abs(x) > THRESH)
        if len(loud) == 0:
            raise RuntimeError(f"silent audio for {bid}")
        a = max(0, loud[0] - int(START_PAD * SR))
        b = min(len(x), loud[-1] + int(END_PAD * SR))
        shift = a / SR
        write_wav(os.path.join(wavs, bid + ".wav"), x[a:b])
        words = [[max(0.0, t - shift), d, w] for (t, d, w) in words]
        dur = (b - a) / SR
        timings[bid] = {"dur": dur, "words": words}
        total += dur
        n = len(next(bb for bb in script.BEATS if bb["id"] == bid)["say"].replace(" ", ""))
        print(f"{bid:8s} {dur:6.2f} {n:5d} {n / dur:5.2f}")
    with open(os.path.join(episode_dir, "build", "timings.json"), "w", encoding="utf-8") as f:
        json.dump(timings, f, ensure_ascii=False, indent=1)
    print(f"\n{len(timings)} beats, speech total {total:.1f}s = {int(total // 60)}m{total % 60:04.1f}s"
          f" | re-synthesized: {', '.join(changed) if changed else 'none'}")
    return timings


if __name__ == "__main__":
    run(sys.argv[1])

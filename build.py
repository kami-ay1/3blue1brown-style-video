# -*- coding: utf-8 -*-
"""一键构建某一期视频：旁白 → 渲染动画 → 背景音乐 → 合成音轨 → 校验。

用法：
  python build.py                          构建默认那一期（episodes/ 下只有一个时就是它）
  python build.py episodes/java-static     指定期数目录
  python build.py --quality l              画质 l / m / h / k（默认 h = 1080p）
  python build.py --fps 60                 帧率（默认 30）
  python build.py --no-music               不要背景音乐
  python build.py --music-db -30           背景音乐相对电平，越小越轻（默认 -24 dB）
  python build.py --skip-render            复用已有的无声渲染，只重新合成音轨
  python build.py --preview 2 --stop s4    只渲染第 2 章在 s4 这句说完时的静帧（调版式用）
  python build.py --quality l --fps 10 --audit --no-music
                                          低清快速审片：每句结束时做版式自检，渲染完汇总有问题的句子

产物都在期数目录下：build/（中间文件，不入库）和 output/（成片 + 字幕）。
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(ROOT, "kit")
PY = sys.executable
RES = {"l": "480", "m": "720", "h": "1080", "k": "2160"}


def find_episode(name):
    """定位期数目录（里面要有 script.py 和 scene.py）。"""
    if name:
        for cand in (name, os.path.join(ROOT, name), os.path.join(ROOT, "episodes", name)):
            if os.path.exists(os.path.join(cand, "script.py")):
                return os.path.abspath(cand)
        sys.exit(f"找不到期数目录：{name}（里面需要有 script.py）")
    found = sorted(glob.glob(os.path.join(ROOT, "episodes", "*", "script.py")))
    if len(found) == 1:
        return os.path.dirname(os.path.abspath(found[0]))
    names = ", ".join(os.path.basename(os.path.dirname(f)) for f in found) or "（还没有）"
    sys.exit("请指定期数目录，可选：" + names)


def scene_class(episode_dir):
    """从 scene.py 里找到继承 Lesson 的那个场景类。"""
    with open(os.path.join(episode_dir, "scene.py"), encoding="utf-8") as f:
        m = re.search(r"^class\s+(\w+)\(Lesson\)", f.read(), re.M)
    if not m:
        sys.exit("scene.py 里没有找到 class Xxx(Lesson)")
    return m.group(1)


def silent_video_path(episode_dir, cls, quality, fps):
    return os.path.join(episode_dir, "build", "media", "videos", "scene", f"{RES[quality]}p{fps}", f"{cls}.mp4")


def _run_collect(cmd, cwd, env, mark):
    """跑子进程：输出照常转发，同时收集含 mark 的行。"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=cwd, env=env)
    hit = []
    for raw in p.stdout:
        line = raw.decode("utf-8", "ignore")
        print(line, end="")
        if mark in line:
            hit.append(line.strip())
    if p.wait() != 0:
        sys.exit(p.returncode)
    return hit


def render(episode_dir, quality, fps, preview=None, stop=None, audit=False):
    cls = scene_class(episode_dir)
    build = os.path.join(episode_dir, "build")
    os.makedirs(build, exist_ok=True)
    if preview is not None:
        os.environ["SECTIONS"] = str(preview)
    if stop:
        os.environ["STOP"] = stop
    if audit:
        os.environ["AUDIT"] = "1"
    cmd = [PY, "-W", "ignore", "-m", "manim", f"-q{quality}", "--fps", str(fps), "--disable_caching",
           "--media_dir", os.path.join(build, "media"), os.path.join(episode_dir, "scene.py"), cls]
    if preview is not None:
        cmd.append("-s")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if audit:
        # 子进程的 stdout 接了管道：不关缓冲的话，自检行要到渲染结束才会一次性吐出来
        env["PYTHONUNBUFFERED"] = "1"
        lines = _run_collect(cmd, episode_dir, env, "[audit]")
        bad = [ln for ln in lines if not ln.endswith(": ok")]
        print(f"\n版式自检：{len(lines) - len(bad)} 句通过，{len(bad)} 句有问题")
        for ln in bad:
            print("   ", ln)
    else:
        subprocess.run(cmd, check=True, env=env, cwd=episode_dir)
    if preview is not None:
        imgs = sorted(glob.glob(os.path.join(build, "media", "images", "*", f"{cls}_*.png")),
                      key=os.path.getmtime)
        if not imgs:
            sys.exit("没有生成静帧")
        os.makedirs(os.path.join(build, "preview"), exist_ok=True)
        out = os.path.join(build, "preview", f"{cls}_section{preview}_{stop or 'end'}.png")
        shutil.copyfile(imgs[-1], out)
        return out
    return silent_video_path(episode_dir, cls, quality, fps)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", nargs="?", help="期数目录（默认：episodes/ 下唯一的那一个）")
    ap.add_argument("--quality", default="h", choices=list(RES), help="画质（默认 h）")
    ap.add_argument("--fps", type=int, default=30, help="帧率（默认 30）")
    ap.add_argument("--no-music", action="store_true", help="不要背景音乐")
    ap.add_argument("--music-db", type=float, default=-24.0, help="背景音乐相对电平 dB（默认 -24）")
    ap.add_argument("--skip-render", action="store_true", help="复用已有的无声渲染，只重新合成音轨")
    ap.add_argument("--preview", help="只渲染某几章的静帧，例如 2 或 2,3")
    ap.add_argument("--stop", help="配合 --preview：在这一句（beat id）说完后停下")
    ap.add_argument("--audit", action="store_true",
                    help="每句结束时做版式自检（出界 / 侵入字幕区 / 重叠 / 箭头穿过文字），渲染完汇总")
    a = ap.parse_args()

    ep = find_episode(a.episode)
    cls = scene_class(ep)
    for p in (ep, KIT):
        if p not in sys.path:
            sys.path.insert(0, p)
    import assemble  # noqa: E402  (kit 里的模块)
    import check_sync  # noqa: E402
    import music  # noqa: E402
    import narrate  # noqa: E402

    print("== 1/5 旁白")
    narrate.run(ep)

    if a.preview is not None:
        print("== 预览静帧")
        print(render(ep, a.quality, a.fps, a.preview, a.stop, a.audit))
        return

    video = silent_video_path(ep, cls, a.quality, a.fps)
    print("== 2/5 渲染动画")
    if a.skip_render and os.path.exists(video):
        print("   复用", video)
    else:
        render(ep, a.quality, a.fps, audit=a.audit)

    print("== 3/5 背景音乐")
    if not a.no_music:
        music.run(ep)

    print("== 4/5 合成音轨")
    tag = f"{RES[a.quality]}p{a.fps}" + ("_nomusic" if a.no_music else "")
    out = os.path.join(ep, "output", f"{cls}_{tag}.mp4")
    assemble.run(ep, video, out, use_music=not a.no_music, music_db=a.music_db)

    print("== 5/5 校验")
    sys.exit(0 if check_sync.run(ep, out) else 1)


if __name__ == "__main__":
    main()

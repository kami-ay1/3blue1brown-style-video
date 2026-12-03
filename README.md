# 3Blue1Brown 风格讲解视频

用 [Manim](https://www.manim.community/) 逐帧程序化绘制的知识讲解视频合集。

画面里的代码、图示和文字都是精确绘制出来的（不是 AI 文生视频）；旁白由 TTS 生成，并按**逐词时间戳**与动画同步。

> 非官方项目，与 3Blue1Brown 本人无关。"3Blue1Brown 风格"指深色背景、Computer Modern 字体、平滑动画、用图示把原理讲清楚的做法。

**想自己做一期？** 这套制作流程已经整理成一个给 AI 助手用的 skill：
[3b1b-style-video-skill](https://github.com/kami-ay1/3b1b-style-video-skill)。它自带本仓库的流水线代码，一条命令新建项目，并配有风格指南、工具库 API、审片流程和踩坑记录。本仓库只放成片。

## 期数

| 期 | 主题 | 时长 | 目录 |
|---|---|---|---|
| 1 | Java 静态字段与静态方法 | 6:50 | [`episodes/java-static`](episodes/java-static/) |

每期的成片在它自己的 `output/` 目录里。

## 目录结构

通用工具放在 `kit/`，每一期放在 `episodes/<期名>/` 下，并按素材类型分文件夹：

```
.
├── build.py              一键构建：旁白 → 渲染 → 配乐 → 合成 → 校验
├── kit/                  通用工具（与具体视频无关）
│   ├── toolkit.py        Manim 动画工具库：代码块 / 对象图 / 面板 / 栈帧 / 单行字幕 / 旁白时间轴
│   ├── narrate.py        旁白：TTS → 每句 mp3 + 逐词时间戳
│   ├── music.py          背景音乐合成（纯 numpy，无版权问题）
│   ├── assemble.py       旁白铺轨 + 混音 + 合成 + 导出 SRT
│   └── check_sync.py     成片校验（音画同步、字幕切换、时长）
└── episodes/
    └── java-static/      第 1 期
        ├── README.md       本期简介、章节、知识点
        ├── script.py       讲解稿：字幕 / 朗读文本 / 停留时长
        ├── scene.py        动画场景
        ├── audio/
        │   └── narration/  每句旁白的 mp3 + 逐词时间戳（json）；入库后重建不需要联网
        ├── output/         成片：mp4 + srt 字幕
        └── build/          构建中间文件（自动生成，不入库）
```

## 快速开始

**环境要求**

- Python 3.9+（在 3.13 上开发）
- [ffmpeg](https://ffmpeg.org/) 在 PATH 里
- 字体：Noto Sans SC（中文正文和字幕）、华文中宋（标题和关键句）、Consolas（代码）。本项目在 Windows 上制作；其它系统请改 `kit/toolkit.py` 顶部的 `FONT_CN` / `FONT_SERIF` / `FONT_CODE`
- Computer Modern 字体（3b1b 的标志性数学字体）由 matplotlib 自带，装了 matplotlib 就有

**安装与构建**

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows；macOS / Linux 是 source .venv/bin/activate
pip install -r requirements.txt

python build.py                   # 构建默认那一期：1080p30，约半小时（渲染占大部分）
python build.py --quality l --fps 10 --audit --no-music    # 低清审片，约 5 分钟，带版式自检
```

产物：`episodes/<期名>/output/<场景类名>_<分辨率>p<帧率>.mp4` 和同名 `.srt`。克隆后第一次构建不需要联网：旁白缓存都在仓库里。

## 重新构建这一期

```bash
python build.py episodes/java-static --preview 2 --stop s4       # 第 2 章、s4 这句说完时的静帧，几秒出图
python build.py episodes/java-static --quality l --fps 10 --audit --no-music   # 低清全片 + 版式自检
python build.py episodes/java-static                              # 1080p30 成片
```

`--audit` 会在每句结束时检查出界、侵入字幕区、元素重叠和箭头穿字，渲染完给出汇总。当前成片是 48 句全部通过。

- **改讲解**：编辑 `script.py`。文本变了的句子会重新合成旁白（需要联网），没变的不动；之后整期重新渲染。
- **改动画**：编辑 `scene.py`，先用静帧确认，再跑低清审片。

## 制作新一期

推荐用 [3b1b-style-video-skill](https://github.com/kami-ay1/3b1b-style-video-skill)：它会把本仓库的 `build.py` 和 `kit/` 复制进一个新项目，生成可直接构建的一期模板，并带着完整的制作规范。对 AI 助手说“用 3b1b 风格做一期视频讲 X”即可。

手工做也可以，核心约定不变：

1. 新建 `episodes/<期名>/`，放 `script.py` 和 `scene.py`（照 `episodes/java-static/` 改）。
2. 写讲解稿 `script.py`。一句话一个 `B(id, sub, say=None, tail=None)`：
   - `id`：这句的标识。**首字母是章节**，同一章的句子首字母必须相同
   - `sub`：字幕。一行放不下会自动在标点处拆开，依次显示
   - `say`：实际朗读的文本，不写就读 `sub`（去掉代码标记）。`c1`、`total++` 这类容易读歪的写法在这里单独给
   - `tail`：这句说完后额外停留的秒数（可选）
3. 写动画 `scene.py`。每个 `self.begin("id")` 开始一句旁白，`self.cue("某个词")` 等到旁白读到那个词再继续，例如：
   ```python
   self.begin("p1")
   self.code_in(cb, run_time=1.4)
   self.cue("count")                       # 等旁白读到 count
   hl = cb.hl(1, *cb.find(1, "count = 0"))
   self.show_hl(hl)
   ```
4. `python build.py episodes/<期名>`。第一次会联网合成旁白（edge-tts），之后没改动的句子会直接复用。
5. 调版式时用静帧预览，不必渲染整期：
   ```bash
   python build.py episodes/<期名> --preview 2 --stop s4    # 第 2 章、s4 这句说完时的画面
   ```
   图片输出到 `episodes/<期名>/build/preview/`。`--preview` 的数字是章节方法在 `construct` 里的顺序（片头算 0，所以第 2 章就是 2）。

## 实现要点

- **音画同步**：edge-tts 会返回每个词的时间戳。场景记录每句旁白的起始时刻（`build/beat_starts.json`），合成时把每句音频放在对应时刻；动画用 `cue()` 等待具体的词。`check_sync.py` 会逐句核对成片里旁白的起点。
- **字幕**：单行、常亮，每行不超过 24 个汉字宽度；按逐词时间戳在旁白读到时切换，一句说完立即跳到下一句，章节标题期间不显示。
- **旁白可复用**：每句保存为 `audio/narration/<id>.mp3`，同名 json 记录生成它的文本、音色、语速。文本没变就直接复用，不会因为重新合成导致音画不同步。
- **代码块**：按等宽网格精确对齐，支持语法着色、行内高亮、逐行展开、插入关键字（其余代码让位、新关键字写出）。

## 常用调参

| 想改什么 | 改哪里 |
|---|---|
| 旁白的音色、语速 | `script.py` 的 `VOICE`、`RATE` |
| 每行字幕的字数上限 | `script.py` 的 `MAX_EM` |
| 字幕字号、位置 | `kit/toolkit.py` 里 `Lesson` 的 `SUB_SIZE`、`SUB_Y` |
| 背景音乐音量 | 构建时加 `--music-db -30`（越小越轻）；`--no-music` 不要音乐 |
| 代码配色、字体 | `kit/toolkit.py` 顶部 |
| 帧率、画质 | 构建时加 `--fps 60`、`--quality k` |

## 已知限制

- 依赖 Manim 0.19.0 的一些内部行为（例如 updater 的调用时机、`Scene.add` 对分组的处理），其它版本未测试。
- 合成旁白需要能访问 edge-tts 的服务；英文标识符的读音没有逐一人工校对。
- 代码语法着色只认 Java；讲别的语言时代码是单色的。
- 只在 Windows 上制作和验证过。

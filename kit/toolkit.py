# -*- coding: utf-8 -*-
"""动画工具库：字体、颜色、代码块、对象图、类信息框、面板、字幕（卡拉 OK）、旁白时间轴。"""
import difflib
import html
import json
import os
import re

import manimpango
import matplotlib
import numpy as np
from manim import *
from manim.scene.scene import EndSceneEarlyException

import script  # 当前这一期的讲解稿；scene.py / build.py 会把它所在的目录加入 sys.path

KIT = os.path.dirname(os.path.abspath(__file__))
EPISODE = os.path.dirname(os.path.abspath(script.__file__))
BUILD = os.path.join(EPISODE, "build")  # 运行时产物，不入库
TIMINGS = os.path.join(BUILD, "timings.json")
STOP = os.environ.get("STOP")  # 预览用：在这个 beat 结束后提前结束场景
AUDIT = os.environ.get("AUDIT")  # 调版式用：每句结束时检查元素重叠 / 出界 / 侵入字幕区 / 箭头穿过文字


def _starts_file():
    """各句起点的时间轴文件。按渲染规格分文件：帧率不同，各句起点会差几十毫秒，
    低清审片（比如 480p10）不能覆盖成片（默认 1080p30）合成音轨用的那份。"""
    tag = f"{config.pixel_height}p{int(round(config.frame_rate))}"
    suffix = "" if tag == "1080p30" else "_" + tag
    return os.path.join(BUILD, "beat_starts" + suffix + ".json")


STARTS_OUT = _starts_file()

# ───────────────────────── 字体 ─────────────────────────
FONT_CN = "Noto Sans SC"
FONT_SERIF = "STZhongsong"  # 学术衬线中文，呼应 3b1b Computer Modern 标题质感
FONT_CODE = "Consolas"
FONT_CM = "cmr10"           # Computer Modern Roman —— 3b1b 的标志性字体
FONT_CMB = "cmb10"          # 粗体（用于对象/类框里的关键数值）
FONT_CMI = "cmmi10"         # 数学斜体
_FONT_KEEP = []


def _register_cm_fonts():
    d = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    for fn in ("cmr10.ttf", "cmb10.ttf", "cmmi10.ttf", "cmti10.ttf"):
        p = os.path.join(d, fn)
        if os.path.exists(p):
            try:
                _FONT_KEEP.append(manimpango.register_font(p))
            except Exception:  # 注册失败就退回雅黑，不影响出片
                pass


_register_cm_fonts()

# ───────────────────────── 配色（3b1b/manim default_config.yml 官方色阶） ─────────────────────────
BG = "#080B10"           # 3b1b 深邃墨蓝黑画布
GRID_COL = "#26384D"     # 极细背景坐标系底纹
PANEL = "#0F141D"        # 克制深邃容器底板
PANEL_2 = "#151D2A"      # 次级高亮容器底板
EDGE = "#253244"         # 纤细沉静分隔线/边框
TXT = "#F2F5F9"          # 柔和象牙白主文字
DIM = "#96A0AD"          # 3b1b GREY_B 感辅助文字
DIM2 = "#5C6776"         # 暗灰编号/角标
SUB_REST = "#A9AFB8"
SUB_DONE = "#F2F5F9"
C_STATIC = "#F4D345"     # 3b1b YELLOW_D 温润暖金黄（替代刺眼纯荧光黄）
C_STATIC_HI = "#FFF1B6"  # 3b1b YELLOW_A 流光脉冲高亮色
C_KW = "#E1A158"         # 3b1b GOLD_D 关键字暖金橙
C_TYPE = "#5CD0B3"       # 3b1b TEAL_C 类/类型青绿
C_FUNC = "#58C4DD"       # 3b1b BLUE_C 方法湖蓝
C_STR = "#83C167"        # 3b1b GREEN_C 字符串柔绿
C_NUM = "#F0AC5F"        # 3b1b GOLD_C 数字暖金
C_COMMENT = "#7C8796"
C_PUNCT = "#C3CBD6"
C_ID = "#F2F5F9"
C_THIS = "#B189C6"       # 3b1b PURPLE_B 柔和紫
ERR = "#FC6255"          # 3b1b RED_C 珊瑚红
WARN = "#FF862F"         # 3b1b ORANGE 警示橙
OK = "#83C167"           # 3b1b GREEN_C 确认绿
OBJ_COLORS = {"c1": "#58C4DD", "c2": "#5CD0B3", "c3": "#83C167"}


def obj_color(name):
    return OBJ_COLORS.get(name, BLUE)


# ───────────────────────── 富文本 ─────────────────────────
# 迷你标记：<c>代码</c> <h>雅黑</h> <m>CM</m> <mb>CM粗</mb> <mi>CM斜</mi>
#           <y>黄</y> <r>红</r> <g>绿</g> <t>青</t> <b>蓝</b> <o>橙</o> <n>金</n> <p>紫</p> <w>白</w>
#           <k>灰</k> <d>暗灰</d>  <B>粗体</B>
TAG = {
    "c": f'font_family="{FONT_CODE}"',
    "h": f'font_family="{FONT_CN}"',
    "s": f'font_family="{FONT_SERIF}"',
    "m": f'font_family="{FONT_CM}"',
    "mb": f'font_family="{FONT_CMB}"',
    "mi": f'font_family="{FONT_CMI}"',
    "y": f'foreground="{C_STATIC}"',
    "r": f'foreground="{ERR}"',
    "g": f'foreground="{OK}"',
    "t": f'foreground="{C_TYPE}"',
    "b": f'foreground="{BLUE}"',
    "o": f'foreground="{WARN}"',
    "n": f'foreground="{C_NUM}"',
    "p": f'foreground="{C_THIS}"',
    "w": f'foreground="#FFFFFF"',
    "k": f'foreground="{DIM}"',
    "d": f'foreground="{DIM2}"',
    "B": 'weight="BOLD"',
}
_TAG_RE = re.compile(r"<(/?)([a-zA-Z]+)>")


def rich(text, size=28, color=TXT, font=FONT_CN, weight="NORMAL", line_spacing=-1):
    """返回 (MarkupText, 纯文本)。MarkupText 上挂了 .plain 属性。"""
    out, plain, stack = [], [], []
    pos = 0

    def emit(seg):
        if seg:
            out.append(html.escape(seg, quote=False))
            plain.append(seg)

    for mt in _TAG_RE.finditer(text):
        emit(text[pos:mt.start()])
        closing, name = mt.group(1), mt.group(2)
        if name not in TAG:
            emit(mt.group(0))
        else:
            if stack:
                out.append("</span>")
            if closing:
                if name in stack:
                    stack.remove(name)
            else:
                stack.append(name)
            if stack:
                out.append("<span " + " ".join(TAG[t] for t in stack) + ">")
        pos = mt.end()
    emit(text[pos:])
    if stack:
        out.append("</span>")
    mob = MarkupText("".join(out), font=font, font_size=size, color=color,
                     weight=weight, line_spacing=line_spacing)
    mob.plain = "".join(plain)
    return mob, mob.plain


def char_subs(mob):
    """纯文本里每个字符对应的字形子对象（空白字符为 None）。

    Manim 0.19 的 Text/MarkupText 为每个非空白字符生成一个子对象，顺序与文本一致。
    """
    subs = mob.submobjects
    mapping = []
    k = 0
    for ch in mob.plain:
        if ch.isspace():
            mapping.append(None)
            continue
        mapping.append(subs[k] if k < len(subs) else None)
        k += 1
    return mapping


def code_text(s, size=28, color=C_ID, weight="NORMAL"):
    """按 Java 语法着色的等宽代码片段。"""
    mob, _ = rich(java_markup(s), size=size, font=FONT_CODE, color=color, weight=weight)
    return mob


def cn_text(s, size=28, color=TXT, weight="NORMAL", line_spacing=-1):
    mob, _ = rich(s, size=size, font=FONT_CN, color=color, weight=weight, line_spacing=line_spacing)
    return mob


def serif_text(s, size=48, color=TXT, weight="NORMAL", line_spacing=-1):
    """学术衬线中文（华文中宋），用于片头、章节标题和关键洞察金句。"""
    mob, _ = rich(s, size=size, font=FONT_SERIF, color=color, weight=weight, line_spacing=line_spacing)
    return mob


def cm_text(s, size=48, color=TXT, font=FONT_CM):
    return Text(s, font=font, font_size=size, color=color)


# ───────────────────────── Java 语法着色 ─────────────────────────
_JAVA_TOKEN = re.compile(
    r"""(?P<comment>//.*$)
      | (?P<string>"(?:[^"\\]|\\.)*")
      | (?P<num>\b\d+(?:\.\d+)?[fFLdD]?\b)
      | (?P<word>[A-Za-z_]\w*)
      | (?P<ws>\s+)
      | (?P<op>.)""",
    re.X | re.S)
KEYWORDS = {"class", "interface", "enum", "extends", "implements", "public", "private",
            "protected", "final", "return", "new", "if", "else", "while", "for", "super",
            "null", "true", "false", "abstract"}
TYPES = {"int", "void", "double", "long", "float", "boolean", "char", "byte", "short", "String"}


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def java_markup(line):
    """把一行 Java 源码转成迷你标记。"""
    out = []
    prev_word = None
    tokens = [(mt.lastgroup, mt.group()) for mt in _JAVA_TOKEN.finditer(line)]
    for idx, (kind, tok) in enumerate(tokens):
        if kind == "comment":
            # 等宽字体没有中文字形：按 ASCII / 非 ASCII 分段换字体
            for run in re.findall(r"[\x00-\x7f]+|[^\x00-\x7f]+", tok):
                out.append(f"<k><c>{_esc(run)}</c></k>" if run.isascii() else f"<k><h>{_esc(run)}</h></k>")
        elif kind == "string":
            out.append(f"<g>{_esc(tok)}</g>")
        elif kind == "num":
            out.append(f"<n>{tok}</n>")
        elif kind == "word":
            nxt = next((t for k, t in tokens[idx + 1:] if k != "ws"), "")
            if tok == "static":
                out.append(f"<y>{tok}</y>")
            elif tok == "this":
                out.append(f"<p>{tok}</p>")
            elif tok in TYPES or tok[:1].isupper():
                out.append(f"<t>{tok}</t>")
            elif tok in KEYWORDS:
                out.append(f"<o>{tok}</o>")
            elif nxt.startswith("(") and prev_word != "new":
                out.append(f"<b>{tok}</b>")
            else:
                out.append(_esc(tok))
            prev_word = tok
        else:
            out.append(_esc(tok))
    return "".join(out)


# ───────────────────────── 代码块 ─────────────────────────
_ADV_CACHE = {}


def consolas_advance(fs):
    if fs not in _ADV_CACHE:
        m = MarkupText("00", font=FONT_CODE, font_size=fs)
        _ADV_CACHE[fs] = float(m.submobjects[1].get_center()[0] - m.submobjects[0].get_center()[0])
    return _ADV_CACHE[fs]


def _hide_rect(r):
    r.set_stroke(width=0)
    r.set_fill(opacity=0)


def _round_rect(w, h, stroke=EDGE, sw=1.35, fill=PANEL, fo=0.92, radius=0.12):
    return RoundedRectangle(corner_radius=radius, width=w, height=h, stroke_width=sw,
                            stroke_color=stroke, fill_color=fill, fill_opacity=fo)


class CodeBlock(VGroup):
    """等宽代码块。每一行是一个 MarkupText，按等宽网格精确对齐。

    坐标约定：列 c 的左边缘在 x = c * adv；第 i 行基线在 y = base[i]（块内局部坐标，
    加上 self.pos 得到场景坐标）。show 决定哪些行可见，不可见的行不占高度。
    """

    def __init__(self, code, font_size=26, pad_x=0.42, pad_y=0.28, blank_ratio=0.8,
                 bg=True, show=None, **kw):
        super().__init__(**kw)
        self.fs = font_size
        self.adv = consolas_advance(font_size)
        self.em = self.adv / 0.5498
        self.line_h = self.em * 1.30
        self.mid_y = 0.28 * self.em  # Consolas 字符相对基线的真实视觉中心（实测 ~0.26–0.30 em）
        self.pad_x, self.pad_y = pad_x, pad_y
        self.blank_ratio = blank_ratio
        self.bg_on = bg
        self.rect = _round_rect(1, 1, radius=0.14)
        self.holder = VGroup()  # 高亮层：在背景之上、文字之下
        # 背景框始终留在组里（不显示时只是透明）：整组被移动时 self.pos 才能跟着走
        self.add(self.rect)
        self.add(self.holder)
        if not bg:
            _hide_rect(self.rect)
        self.lines = []
        y = 0.0
        for line in code.split("\n"):
            if line.strip() == "":
                self.lines.append(None)
                y -= self.line_h * blank_ratio
                continue
            mob, _ = rich(java_markup(line) + "0", size=font_size, font=FONT_CODE, color=C_ID)
            ref = mob.submobjects[-1]
            mob.remove(ref)
            n = len(mob.plain) - 1  # 参考字符所在的列
            mob.shift(RIGHT * ((n + 0.5) * self.adv - ref.get_center()[0])
                      + UP * (y - ref.get_bottom()[1]))
            self.lines.append({"text": line, "mob": mob, "map": char_subs(mob), "base": y})
            y -= self.line_h
        self.show = []
        self.in_scene = set()
        self._local_center = np.zeros(3)
        self.set_show(show if show is not None else range(len(self.lines)))

    # ── 行的显示与布局 ──
    def set_show(self, show):
        self.show = list(show)
        self._apply_layout(anim=False)

    def relayout(self, show):
        """返回动画列表：新行淡入、旧行平移、背景框变形。"""
        self.show = list(show)
        return self._apply_layout(anim=True)

    def _apply_layout(self, anim):
        anims, new_lines = [], []
        origin = self.pos  # 块在场景中的位置：重新布局时必须保持
        y = 0.0
        for i in self.show:
            info = self.lines[i]
            if info is None:
                y -= self.line_h * self.blank_ratio
                continue
            dy = y - info["base"]
            if i not in self.in_scene:
                # 新行是在“块位于原点”的局部坐标下生成的，要补上块当前的位置
                info["mob"].shift(UP * dy + origin)
                info["base"] = y
                self.add(info["mob"])
                self.in_scene.add(i)
                new_lines.append(i)
            elif abs(dy) > 1e-6:
                info["base"] = y
                if anim:
                    anims.append(info["mob"].animate.shift(UP * dy))
                else:
                    info["mob"].shift(UP * dy)
            y -= self.line_h
        target = self._make_rect().move_to(origin + self._local_center)
        if not self.bg_on:
            _hide_rect(target)
        if anim and self.bg_on:
            anims.append(Transform(self.rect, target))
        else:
            # 不显示背景框时也要立刻把框摆到新位置：self.pos 是按框的位置算的
            self.rect.become(target)
        if anim:
            anims += [FadeIn(self.lines[i]["mob"]) for i in new_lines]
        return anims

    def _make_rect(self):
        vis = [i for i in self.show if self.lines[i]]
        cols = max([len(self.lines[i]["text"]) for i in vis] or [0])
        w = cols * self.adv + 2 * self.pad_x
        first = self.lines[vis[0]]["base"] if vis else 0.0
        last = self.lines[vis[-1]]["base"] if vis else 0.0
        top = first + self.mid_y + 0.5 * self.line_h + self.pad_y
        bot = last + self.mid_y - 0.5 * self.line_h - self.pad_y
        self._local_center = np.array([w / 2 - self.pad_x, (top + bot) / 2, 0.0])
        return _round_rect(max(w, 0.2), max(top - bot, 0.2), radius=0.14).move_to(self._local_center)

    @property
    def pos(self):
        """局部原点在场景中的位置（只支持平移）。"""
        return self.rect.get_center() - self._local_center

    def place_ur(self, x_right, y_top):
        """按“完整显示时”的尺寸，把代码块的右上角放到 (x_right, y_top)。

        还没显示任何行的空代码块也能用：行是从原点向右生长的，所以要先按完整宽度算出原点位置。
        """
        cols = max([len(l["text"]) for l in self.lines if l] or [0])
        o = np.array([x_right - (cols * self.adv + 2 * self.pad_x),
                      y_top - (self.mid_y + 0.5 * self.line_h + self.pad_y), 0.0])
        self.shift(o - self.pos)
        return self

    # ── 查询 ──
    def line(self, i):
        return self.lines[i]["mob"]

    def visible_lines(self):
        return [self.lines[i]["mob"] for i in self.show if self.lines[i] and i in self.in_scene]

    def find(self, i, needle, occ=1):
        """返回 needle 在第 i 行的列范围 [c0, c1)。"""
        text = self.lines[i]["text"]
        start = -1
        for _ in range(occ):
            start = text.find(needle, start + 1)
            if start < 0:
                raise ValueError(f"{needle!r} not found in line {i}: {text!r}")
        return start, start + len(needle)

    def cell_box(self, i, c0, c1):
        """第 i 行列 [c0, c1) 的场景坐标范围 (x0, x1, yc, h)。"""
        p = self.pos
        yc = p[1] + self.lines[i]["base"] + self.mid_y
        return (p[0] + c0 * self.adv, p[0] + c1 * self.adv, yc, self.line_h * 0.78)

    def line_center(self, i):
        return self.cell_box(i, 0, 0)[2]

    # ── 高亮 ──
    def hl(self, i, c0=None, c1=None, color=C_STATIC, opacity=0.2, radius=0.06):
        """行内底色高亮（放在文字下面），高度严格小于行距、绝不压到相邻代码行。"""
        text = self.lines[i]["text"]
        if c0 is None:
            c0, c1 = 0, len(text)
        x0, x1, yc, h = self.cell_box(i, c0, c1)
        r = RoundedRectangle(corner_radius=radius, width=x1 - x0 + 0.06, height=h,
                             stroke_width=0, fill_color=color, fill_opacity=opacity)
        r.move_to([(x0 + x1) / 2, yc, 0])
        self.holder.add(r)
        return r

    def outline(self, i, c0=None, c1=None, color=C_STATIC, buff=0.035, sw=2.3, fill=0.0):
        """描边框（放在最上层），贴合当前行字符高度，绝不碰触上下相邻代码行。"""
        text = self.lines[i]["text"]
        if c0 is None:
            c0, c1 = 0, len(text)
        x0, x1, yc, _ = self.cell_box(i, c0, c1)
        h = self.line_h * 0.72
        r = RoundedRectangle(corner_radius=0.07, width=x1 - x0 + 2 * buff, height=h + 2 * buff,
                             stroke_width=sw, stroke_color=color, fill_color=color,
                             fill_opacity=fill)
        r.move_to([(x0 + x1) / 2, yc + 0.02 * self.em, 0])
        return r

    def underline(self, i, c0, c1, color=ERR, sw=2.8):
        x0, x1, yc, h = self.cell_box(i, c0, c1)
        y = yc - h / 2 - 0.01
        return Line([x0 + 0.02, y, 0], [x1 - 0.02, y, 0], stroke_width=sw, stroke_color=color)

    def glyphs(self, i, c0, c1):
        return VGroup(*[g for g in self.lines[i]["map"][c0:c1] if g is not None])

    def clear_hl(self):
        for r in list(self.holder):
            self.holder.remove(r)

    # ── 改行 ──
    def new_line_mob(self, i, text):
        """为第 i 行生成一个新内容的行对象（位置已对齐），不改动自身。"""
        base = self.lines[i]["base"]
        mob, _ = rich(java_markup(text) + "0", size=self.fs, font=FONT_CODE, color=C_ID)
        ref = mob.submobjects[-1]
        mob.remove(ref)
        n = len(mob.plain) - 1
        p = self.pos
        mob.shift(RIGHT * (p[0] + (n + 0.5) * self.adv - ref.get_center()[0])
                  + UP * (p[1] + base - ref.get_bottom()[1]))
        return mob

    def commit_line(self, i, text, mob):
        self.remove(self.lines[i]["mob"])
        if mob not in self.submobjects:
            self.add(mob)
        self.lines[i] = {"text": text, "mob": mob, "map": char_subs(mob), "base": self.lines[i]["base"]}
        # 行变长或变短后背景框要跟着改宽度，否则新写出的字符会溢出底板；块的原点位置保持不变
        origin = self.pos
        target = self._make_rect().move_to(origin + self._local_center)
        if not self.bg_on:
            _hide_rect(target)
        self.rect.become(target)


# ───────────────────────── 值容器（对象 / 类信息框共用） ─────────────────────────
class _Valued(VGroup):
    def value_mob(self, key):
        return self.fields[key]["val"]

    def change_anim(self, key, new, color=TXT):
        """返回一个把字段值变成 new 的动画；播放完要调用 finish_change。"""
        old = self.value_mob(key)
        newm, _ = rich(str(new), size=self.fs + 7, font=FONT_CMB, color=color)
        newm.move_to(old)
        self._pending = (key, old, newm)
        return Transform(old, newm)

    def finish_change(self):
        key, old, newm = self._pending
        old.become(newm)
        old.plain = newm.plain  # become() 不会复制自定义属性


class Obj(_Valued):
    """一个 Java 对象：名字 + 若干「字段 = 值」行。"""

    def __init__(self, name, fields, color=None, w=3.4, fs=24, type_name="Counter",
                 compact=False, **kw):
        super().__init__(**kw)
        color = color or obj_color(name)
        self.name, self.color, self.fs, self.w = name, color, fs, w
        row_h, head_h, pad = (0.4, 0.46, 0.08) if compact else (0.48, 0.54, 0.14)
        h = head_h + len(fields) * row_h + pad
        self.rect = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_width=1.7,
                                     stroke_color=color, fill_color=PANEL, fill_opacity=0.92)
        top = self.rect.get_top()[1]
        y = top - head_h / 2
        self.title, _ = rich(f"<B>{name}</B>", size=fs + 2, font=FONT_CODE, color=color)
        self.title.move_to([-w / 2 + 0.24 + self.title.width / 2, y, 0])
        self.ttype = None
        if type_name:
            self.ttype, _ = rich(type_name, size=fs - 7, font=FONT_CODE, color=DIM)
            self.ttype.move_to([w / 2 - 0.22 - self.ttype.width / 2, y, 0])
        self.divider = Line([-w / 2 + 0.14, top - head_h, 0], [w / 2 - 0.14, top - head_h, 0],
                            stroke_width=1.3, stroke_color=EDGE)
        self.add(self.rect, self.divider, self.title)
        if self.ttype is not None:
            self.add(self.ttype)
        self.fields = {}
        y = top - head_h
        for key, val in fields.items():
            lab, _ = rich(key, size=fs, font=FONT_CODE, color=TXT)
            eq, _ = rich("=", size=fs, font=FONT_CODE, color=DIM)
            vm, _ = rich(str(val), size=fs + 7, font=FONT_CMB, color=TXT)
            lab.move_to([-w / 2 + 0.24 + lab.width / 2, y - row_h / 2, 0])
            eq.next_to(lab, RIGHT, buff=0.15).set_y(y - row_h / 2)
            vm.next_to(eq, RIGHT, buff=0.16).set_y(y - row_h / 2)
            self.add(lab, eq, vm)
            self.fields[key] = {"label": lab, "eq": eq, "val": vm}
            y -= row_h

    def row_group(self, key):
        f = self.fields[key]
        return VGroup(f["label"], f["eq"], f["val"])


class ClassBox(_Valued):
    """类信息框：类名 +「类」徽章，下面分块列出静态字段 / 实例方法 / 静态方法。"""

    def __init__(self, title="Counter", w=4.5, fields=None, inst_methods=(), static_methods=(),
                 fs=24, color=C_STATIC, **kw):
        super().__init__(**kw)
        fields = fields or {}
        self.fs = fs
        self.color = color
        head_h, sec_h, row_h, pad = 0.6, 0.38, 0.46, 0.16
        sections = []
        if fields:
            sections.append(("静态字段", [(k, "field") for k in fields]))
        if inst_methods:
            sections.append(("实例方法", [(m, "imethod") for m in inst_methods]))
        if static_methods:
            sections.append(("静态方法", [(m, "smethod") for m in static_methods]))
        h = head_h + sum(sec_h + row_h * len(rows) for _, rows in sections) + pad
        self.rect = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_width=1.8,
                                     stroke_color=color, fill_color=PANEL, fill_opacity=0.92)
        top = self.rect.get_top()[1]
        y = top - head_h / 2
        self.name, _ = rich(f"<B>{title}</B>", size=fs + 4, font=FONT_CODE, color=C_TYPE)
        self.name.move_to([-w / 2 + 0.26 + self.name.width / 2, y, 0])
        self.tag = badge("类", color, size=fs - 7)
        self.tag.move_to([-w / 2 + 0.26 + self.name.width + 0.24 + self.tag.width / 2, y, 0])
        self.divider = Line([-w / 2 + 0.14, top - head_h, 0], [w / 2 - 0.14, top - head_h, 0],
                            stroke_width=1.3, stroke_color=EDGE)
        self.add(self.rect, self.divider, self.name, self.tag)
        self.fields, self.meths, self.sec_labels = {}, {}, {}
        y = top - head_h
        for label, rows in sections:
            lab, _ = rich(label, size=fs - 8, font=FONT_CN, color=DIM)
            lab.move_to([-w / 2 + 0.26 + lab.width / 2, y - sec_h / 2, 0])
            self.add(lab)
            self.sec_labels[label] = lab
            y -= sec_h
            for key, kind in rows:
                if kind == "field":
                    f_, _ = rich(key, size=fs, font=FONT_CODE, color=TXT)
                    eq, _ = rich("=", size=fs, font=FONT_CODE, color=DIM)
                    val, _ = rich(str(fields[key]), size=fs + 7, font=FONT_CMB, color=color)
                    f_.move_to([-w / 2 + 0.5 + f_.width / 2, y - row_h / 2, 0])
                    eq.next_to(f_, RIGHT, buff=0.15).set_y(y - row_h / 2)
                    val.next_to(eq, RIGHT, buff=0.16).set_y(y - row_h / 2)
                    self.add(f_, eq, val)
                    self.fields[key] = {"label": f_, "eq": eq, "val": val}
                else:
                    if kind == "smethod":
                        m, _ = rich(f"<y>static</y> <b>{key}</b>", size=fs, font=FONT_CODE)
                    else:
                        m, _ = rich(f"<b>{key}</b>", size=fs, font=FONT_CODE)
                    m.move_to([-w / 2 + 0.5 + m.width / 2, y - row_h / 2, 0])
                    self.add(m)
                    self.meths[key] = m
                y -= row_h

    def field_row(self, key):
        f = self.fields[key]
        return VGroup(f["label"], f["eq"], f["val"])


class Frame(VGroup):
    """方法被调用时的“栈帧”示意：标题栏 + 若干行。行可以一开始隐藏，稍后再亮出来。

    rows: [(名字, 内容, 是否可见)], 内容可以是迷你标记字符串或已建好的 mobject。
    """

    def __init__(self, title, w=3.0, color=TXT, fs=22, rows=(), **kw):
        super().__init__(**kw)
        head_h, row_h, pad = 0.48, 0.5, 0.12
        h = head_h + row_h * len(rows) + pad
        self.rect = _round_rect(w, h, stroke=color, sw=1.7, fill=PANEL_2, fo=0.94)
        top = self.rect.get_top()[1]
        self.title, _ = rich(title, size=fs, font=FONT_CODE, color=color)
        self.title.move_to([-w / 2 + 0.24 + self.title.width / 2, top - head_h / 2, 0])
        self.divider = Line([-w / 2 + 0.12, top - head_h, 0], [w / 2 - 0.12, top - head_h, 0],
                            stroke_width=1.2, stroke_color=EDGE)
        self.add(self.rect, self.divider, self.title)
        self.rows, self.hidden, self.offsets = {}, set(), {}
        y = top - head_h
        for row in rows:
            name, mob = row[0], row[1]
            visible = row[2] if len(row) > 2 else True
            if isinstance(mob, str):
                mob, _ = rich(mob, size=fs, font=FONT_CODE)
            elif mob is None:  # 占位
                mob = Line(ORIGIN, RIGHT * 0.6, stroke_width=0, stroke_opacity=0)
            mob.move_to([-w / 2 + 0.24 + mob.width / 2, y - row_h / 2, 0])
            self.rows[name] = mob
            self.offsets[name] = mob.get_center() - self.rect.get_center()
            if visible:
                self.add(mob)
            else:
                self.hidden.add(name)
            y -= row_h

    def reveal_anim(self, name):
        """把一开始隐藏的行亮出来（位置按框当前所在位置重新对齐）。"""
        m = self.rows[name]
        m.move_to(self.rect.get_center() + self.offsets[name])
        self.add(m)
        self.hidden.discard(name)
        return FadeIn(m)


# ───────────────────────── 小部件 ─────────────────────────
def check(size=0.28, color=OK, sw=5.0):
    m = VMobject().set_points_as_corners([
        [-size * 0.55, size * 0.05, 0], [-size * 0.18, -size * 0.42, 0], [size * 0.6, size * 0.5, 0]])
    return m.set_stroke(color, sw).set_fill(opacity=0).move_to(ORIGIN)


def cross(size=0.22, color=ERR, sw=5.0):
    a = Line(UL * size, DR * size, stroke_width=sw, stroke_color=color)
    b = Line(UR * size, DL * size, stroke_width=sw, stroke_color=color)
    return VGroup(a, b)


def arrow(start, end, color=TXT, buff=0.06, sw=3.0, tip=0.22, arc=0.0):
    """直线箭头；arc≠0 时用 CurvedArrow 画弧线箭头（这个版本的 Arrow+path_arc 有 bug）。"""
    s, e = np.array(start, dtype=float), np.array(end, dtype=float)
    if arc:
        return CurvedArrow(s, e, angle=arc, color=color, stroke_width=sw, tip_length=tip)
    return Arrow(s, e, buff=buff, color=color, stroke_width=sw, tip_length=tip,
                 max_tip_length_to_length_ratio=0.6, max_stroke_width_to_length_ratio=40)


def edge_point(mob, towards, pad=0.06):
    """从 mob 中心朝 towards 方向的射线与 mob 外接矩形的交点（再往外偏移 pad）。"""
    c = mob.get_center()
    hw, hh = mob.width / 2 + pad, mob.height / 2 + pad
    d = np.array(towards, dtype=float) - c
    if abs(d[0]) * hh > abs(d[1]) * hw:
        sx = np.sign(d[0]) or 1.0
        return c + np.array([sx * hw, d[1] / d[0] * sx * hw, 0.0])
    sy = np.sign(d[1]) or 1.0
    return c + np.array([d[0] / d[1] * sy * hh, sy * hh, 0.0])


def pulse(mob, color=C_STATIC_HI, width=5.5, time_width=0.55, run_time=0.65):
    """3b1b 标志性的沿线流光脉冲（ShowPassingFlash），支持 Arrow/Line/CurvedArrow 或折线点列表。"""
    if isinstance(mob, (list, tuple)):
        trace = VMobject().set_points_as_corners([np.array(p, dtype=float) for p in mob])
    elif isinstance(mob, CurvedArrow):
        trace = mob.copy()
        if hasattr(trace, "tip") and trace.tip in trace.submobjects:
            trace.remove(trace.tip)
    else:
        trace = Line(mob.get_start(), mob.get_end())
    trace.set_stroke(color=color, width=width, opacity=0.95).set_fill(opacity=0)
    return ShowPassingFlash(trace, time_width=time_width, run_time=run_time)


def glow_rect(mob, color=C_STATIC, buff=0.28, radius=0.12, sw=2.2):
    """3b1b 深黑画布外发光描边框：柔和光晕层 + 清晰主边框。"""
    halo = SurroundingRectangle(mob, corner_radius=radius, buff=buff, color=color,
                                stroke_width=10.0, stroke_opacity=0.16, fill_opacity=0.0)
    core = SurroundingRectangle(mob, corner_radius=radius, buff=buff, color=color,
                                stroke_width=sw, fill_color=color, fill_opacity=0.06)
    return VGroup(halo, core)


def dashed_box(w, h, color=DIM, sw=2.0, dashes=40, fill=None, fo=0.0):
    r = RoundedRectangle(corner_radius=0.14, width=w, height=h, stroke_width=sw, stroke_color=color,
                         fill_color=fill or color, fill_opacity=fo)
    return DashedVMobject(r, num_dashes=dashes).set_stroke(color, sw)


def panel(x0, x1, y0, y1, title="", color=DIM, fill="#0C1118", fs=24, tag="", sw=1.4):
    r = _round_rect(x1 - x0, y1 - y0, stroke=color, sw=sw, fill=fill, fo=0.88, radius=0.14)
    r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    g = VGroup(r)
    if title:
        t, _ = rich(title, size=fs, color=color)
        t.move_to([x0 + 0.26 + t.width / 2, y1 - 0.27, 0])
        g.add(t)
    if tag:
        t2, _ = rich(tag, size=fs - 5, color=DIM)
        t2.move_to([x1 - 0.26 - t2.width / 2, y1 - 0.27, 0])
        g.add(t2)
    if title or tag:
        rule = Line([x0 + 0.18, y1 - 0.52, 0], [x1 - 0.18, y1 - 0.52, 0],
                    stroke_width=0.9, stroke_color=color, stroke_opacity=0.28)
        g.add(rule)
    return g


def badge(text, color, size=22, pad=(0.16, 0.07), fill=None, fo=None):
    """小圆角标签。"""
    t, _ = rich(text, size=size, color=color)
    r = _round_rect(t.width + 2 * pad[0], t.height + 2 * pad[1], stroke=color, sw=1.6,
                    fill=fill or color, fo=0.14 if fo is None else fo, radius=0.08)
    r.move_to(t)
    return VGroup(r, t)


def panel_text(p):
    """panel() 里除背景框以外的部分（标题、角标）。"""
    return VGroup(*[m for m in p[1:]])


def error_panel(lines, fs=24, color=ERR, cross_size=0.2, pad_x=0.45, pad_y=0.18,
                fill="#221316", fo=0.96):
    """红色错误提示框。lines 是迷你标记字符串列表（多行）。"""
    txt, _ = rich(chr(10).join(lines), size=fs, color=color, line_spacing=0.95)
    ex = cross(size=cross_size, color=color, sw=5.0)
    w = pad_x + ex.width + 0.24 + txt.width + 0.4
    h = max(txt.height, ex.height) + 2 * pad_y
    r = _round_rect(w, h, stroke=color, sw=2.0, fill=fill, fo=fo, radius=0.12)
    ex.move_to([r.get_left()[0] + pad_x + ex.width / 2, r.get_center()[1], 0])
    txt.move_to([ex.get_right()[0] + 0.24 + txt.width / 2, r.get_center()[1], 0])
    return VGroup(r, ex, txt)


def warn_icon(size=0.32, color=WARN):
    tri = Triangle().set_fill(color, 1).set_stroke(width=0)
    tri.scale(size / tri.height)
    ex, _ = rich("!", size=36, font=FONT_CODE, color=BG, weight="BOLD")
    ex.scale_to_fit_height(size * 0.52)
    ex.move_to([tri.get_center()[0], tri.get_bottom()[1] + size * 0.39, 0])
    return VGroup(tri, ex).move_to(ORIGIN)


def put_ul(mob, x, y):
    """把 mobject 的左上角放到 (x, y)。"""
    mob.move_to(np.array([x, y, 0.0]), aligned_edge=UL)
    return mob


def put_ur(mob, x, y):
    mob.move_to(np.array([x, y, 0.0]), aligned_edge=UR)
    return mob


# ───────────────────────── 字幕 ─────────────────────────
def _compact(s):
    idx = [i for i, ch in enumerate(s) if not ch.isspace()]
    return "".join(s[i] for i in idx), idx


def word_spans(plain, say, words):
    """把 TTS 的逐词时间戳对齐到字幕文本。

    返回 [(t_start, t_end, c0, c1)]：c0/c1 是该词在字幕“紧凑文本”（去掉空白）里的下标范围。
    朗读文本和字幕文本不完全一样（比如读“c 一”、显示 c1），用字符级序列对齐来映射。
    """
    sub_c, _ = _compact(plain.replace("`", ""))
    say_c, _ = _compact(say)
    end = [0] * (len(say_c) + 1)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, say_c, sub_c, autojunk=False).get_opcodes():
        if tag == "equal":
            for d in range(i2 - i1):
                end[i1 + d + 1] = j1 + d + 1
        elif tag == "delete":
            for i in range(i1, i2):
                end[i + 1] = j1
        elif tag == "insert":
            if i1 > 0:
                end[i1] = max(end[i1], j2)
        else:  # replace
            ni, nj = max(1, i2 - i1), max(1, j2 - j1)
            for d in range(ni):
                end[i1 + d + 1] = j1 + round((d + 1) * nj / ni)
    for i in range(1, len(end)):
        end[i] = max(end[i], end[i - 1])
    out, pos = [], 0
    for (t, d, w) in words:
        w = "".join(w.split())
        if not w:
            continue
        k = say_c.find(w, pos)
        if k < 0:
            k = say_c.lower().find(w.lower(), pos)
        if k < 0:
            continue
        a = end[k]
        out.append((t, t + d, a, max(a, end[k + len(w)])))
        pos = k + len(w)
    return out


# ───────────────────────── 课程场景基类 ─────────────────────────
class Lesson(Scene):
    SUB_SIZE = 27          # 单行字幕字号
    SUB_Y = -2.95          # 字幕中心高度（离底边约 120px，不被播放器控制条挡住）
    SUB_COLOR = "#EEF2F7"  # 柔和象牙白常亮
    SUB_GAP = 0.08         # 一句的语音结束后多久切到下一句

    def setup(self):
        self.camera.background_color = BG
        self._backdrop = NumberPlane(
            x_range=(-8, 8, 1), y_range=(-5, 5, 1),
            background_line_style={"stroke_color": GRID_COL, "stroke_width": 0.7,
                                   "stroke_opacity": 0.16},
            axis_config={"stroke_color": GRID_COL, "stroke_width": 0.9,
                         "stroke_opacity": 0.20, "include_ticks": False},
            faded_line_ratio=0,
        ).set_z_index(-10)
        self.add(self._backdrop)
        self.T = json.load(open(TIMINGS, encoding="utf-8"))
        self.starts = {}
        self.cur = None
        self.cur_tail = 0.45
        self.header = None
        self._cache = {}
        # 字幕：一个常驻的前景容器 + 一张按时间排好的切换表，由 updater 按播放时刻切换
        self.sub = None
        self._blank = Dot(radius=0.0001, fill_opacity=0, stroke_opacity=0)
        self._sched = []          # [(t, mobject 或 None)]
        self._sched_i = 0
        self._sub_target = None
        self._sub_shown = None
        self.sub_log = []         # [[t, beat, unit_index]]，导出 SRT 用

    def beat(self, bid):
        if "_beats" not in self._cache:
            from script import BEATS
            self._cache["_beats"] = {b["id"]: b for b in BEATS}
        return self._cache["_beats"][bid]

    # ── 时间轴 ──
    def now(self):
        return self.renderer.time

    def begin(self, bid, tail=0.45):
        """开始一句旁白：先把上一句等够时长，再记录这句的起点并排好这句的字幕。"""
        if self.cur is not None:
            self.settle()
            if AUDIT:
                self.audit(self.cur)
            if STOP == self.cur:
                raise EndSceneEarlyException
        self.cur = bid
        own_tail = self.beat(bid).get("tail")  # 讲解稿里单独设置的停留时长优先
        self.cur_tail = tail if own_tail is None else own_tail
        self.starts[bid] = self.now()
        self._schedule_subtitles(bid)
        self._sub_tick()

    def settle(self):
        if self.cur is None:
            return
        target = self.starts[self.cur] + self.T[self.cur]["dur"] + self.cur_tail
        if self.now() < target:
            self.wait(target - self.now())

    def word_time(self, word, n=1):
        """当前句中第 n 个 word 的绝对时刻（找不到返回 None）。"""
        k = 0
        for (t, d, w) in self.T[self.cur]["words"]:
            if w == word or word in w:
                k += 1
                if k == n:
                    return self.starts[self.cur] + t
        return None

    def cue(self, *words, lead=0.0):
        """等到旁白依次读到这些词。"""
        for word in words:
            n = 1
            if isinstance(word, tuple):
                word, n = word
            t = self.word_time(word, n)
            if t is not None and self.now() < t - lead:
                self.wait(t - lead - self.now())

    # ── 字幕：单行、常亮、跟着语音走 ──
    def _unit_mobs(self, bid):
        key = ("units", bid)
        if key not in self._cache:
            mobs = []
            for u in self.beat(bid)["units"]:
                mob, _ = rich(re.sub(r"`([^`]*)`", r"<c>\1</c>", u), size=self.SUB_SIZE,
                              color=self.SUB_COLOR)
                mobs.append(mob.move_to([0, self.SUB_Y, 0]))
            self._cache[key] = mobs
        return self._cache[key]

    def _unit_times(self, bid):
        """各字幕单元开始的相对时刻（语音读到该单元首个词时），以及语音结束的相对时刻。"""
        key = ("times", bid)
        if key not in self._cache:
            b = self.beat(bid)
            plain = "".join(u.replace("`", "") for u in b["units"])
            spans = word_spans(plain, b["say"], self.T[bid]["words"])
            speech_end = max([te for (_, te, _, _) in spans] or [self.T[bid]["dur"]])
            times, off = [], 0
            for u in b["units"]:
                t = next((ts for (ts, te, c0, c1) in spans if c1 > off), speech_end)
                times.append(t)
                off += len("".join(u.replace("`", "").split()))
            times[0] = 0.0
            for j in range(1, len(times)):
                times[j] = min(max(times[j], times[j - 1]), speech_end)
            self._cache[key] = (times, speech_end)
        return self._cache[key]

    def _schedule_subtitles(self, bid):
        from script import next_beat, group_of
        start = self.now()
        if self.sub is None:
            self.sub = VGroup(self._blank)
            self.sub.add_updater(self._sub_tick)
            self.add_foreground_mobject(self.sub)
        mobs = self._unit_mobs(bid)
        times, speech_end = self._unit_times(bid)
        for j, (t, m) in enumerate(zip(times, mobs)):
            self._sched.append((start + t, m))
            self.sub_log.append([round(start + t, 3), bid, j])
        nxt = next_beat(bid)
        if nxt is None:
            # 全片最后一句（片尾“感谢观看”）：画面上会写出大标题，不再重复显示字幕
            self._sched.append((start, None))
            return
        t_switch = start + speech_end + self.SUB_GAP
        if group_of(nxt) != group_of(bid):
            self._sched.append((t_switch, None))  # 本节最后一句：说完就收起，后面是章节卡片
        else:
            # 这句语音一结束，立刻跳到下一句
            self._sched.append((t_switch, self._unit_mobs(nxt)[0]))
            self.sub_log.append([round(t_switch, 3), nxt, 0])

    def audit(self, bid):
        """版式自检：列出这一句结束时所有出界、侵入字幕区、彼此重叠的顶层元素（调试用）。"""
        hw, hh = config.frame_width / 2, config.frame_height / 2
        margin = 0.08
        sub_top = self.SUB_Y + 0.25
        noise = {"Arrow", "CurvedArrow", "CurvedDoubleArrow", "ArrowTriangleFilledTip",
                 "ArrowTriangleTip", "Line", "Underline", "DashedLine", "DashedVMobject",
                 "Dot", "VMobject", "VMobjectFromSVGPath", "RoundedRectangle", "Rectangle",
                 "SurroundingRectangle", "Triangle", "Brace"}
        all_vis, items = [], []
        for m in self.mobjects:
            if m is self.sub or m is self._backdrop:
                continue
            fam = m.get_family()
            drawn = [x for x in fam if len(getattr(x, "points", []))]
            if not drawn:
                continue
            box = (float(m.get_left()[0]), float(m.get_right()[0]),
                   float(m.get_bottom()[1]), float(m.get_top()[1]))
            all_vis.append((type(m).__name__, box))
            if not all(type(x).__name__ in noise for x in drawn):
                items.append((type(m).__name__, box))
        issues = []
        for name, (x0, x1, y0, y1) in all_vis:
            if x0 < -hw + margin or x1 > hw - margin or y1 > hh - margin or y0 < -hh + margin:
                issues.append(f"出界 {name} x[{x0:.2f},{x1:.2f}] y[{y0:.2f},{y1:.2f}]")
            if y0 < sub_top - 0.10:
                issues.append(f"侵入字幕区 {name} 底边={y0:.2f}")
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i][1], items[j][1]
                w = min(a[1], b[1]) - max(a[0], b[0])
                h = min(a[3], b[3]) - max(a[2], b[2])
                if w > 0.06 and h > 0.06:
                    issues.append(f"重叠 {items[i][0]}×{items[j][0]}({w:.2f}x{h:.2f})")
        issues += self._audit_arrows(noise)
        print(f"[audit] {bid}: " + (" | ".join(issues) if issues else "ok"))

    def _audit_arrows(self, noise):
        """标注 × 图表：箭头的中段（首尾各 10% 以外）不许穿过文字或带框节点。

        面板/代码块的底板是“容器”，箭头跨过容器边线是正常的，所以只检查文字和带框的节点。
        """
        arrow_types = {"Arrow", "CurvedArrow", "CurvedDoubleArrow", "Vector"}
        protect = []
        for m in self.mobjects:
            name = type(m).__name__
            if m is self.sub or m is self._backdrop or name in arrow_types:
                continue
            fam = m.get_family()
            drawn = [x for x in fam if len(getattr(x, "points", []))]
            if not drawn or (name != "VMobjectFromSVGPath"
                             and all(type(x).__name__ in noise for x in drawn)):
                continue
            boxed = any(type(x).__name__ in {"RoundedRectangle", "Rectangle"} for x in fam)
            protect.append((name, (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]),
                            boxed))
        issues = []
        for m in self.mobjects:
            if type(m).__name__ not in arrow_types:
                continue
            try:
                pts = [m.point_from_proportion(t) for t in np.linspace(0.0, 1.0, 60)]
            except Exception:
                pts = [m.get_start(), m.get_end()]
            edge = max(1, len(pts) // 10)
            hit = None
            for i, p in enumerate(pts[edge:-edge]):
                for name, (x0, x1, y0, y1), boxed in protect:
                    inset = 0.03 if boxed else -0.03  # 带框节点向内收一点，文字向外放一点
                    if x0 + inset <= p[0] <= x1 - inset and y0 + inset <= p[1] <= y1 - inset:
                        hit = f"{name}({p[0]:.1f},{p[1]:.1f})"
                        break
                if hit:
                    break
            if hit:
                issues.append(f"箭头穿过 {hit}")
        return issues

    def frame_time(self):
        """当前正在渲染的这一帧在视频里的时刻。

        renderer.time 是“已写入帧数 / 帧率”，在某一帧的 updater 里读到的是上一帧结束时的值，
        所以要补上一帧。静帧模式（跳过动画）时直接用当前时间。
        """
        if self.renderer.skip_animations:
            return self.now()
        return self.now() + 1.0 / config.frame_rate

    def _sub_tick(self, m=None, dt=0.0):
        # 注意签名里必须有 dt：Manim 只把“带 dt 的 updater”当作随时间更新的，
        # 否则 wait 期间会被当成静止帧直接复制，updater 根本不运行，字幕就切不了。
        now = self.frame_time()
        while self._sched_i < len(self._sched) and self._sched[self._sched_i][0] <= now + 1e-6:
            self._sub_target = self._sched[self._sched_i][1]
            self._sched_i += 1
        if self._sub_target is self._sub_shown:
            return
        self._sub_shown = self._sub_target
        old = [c for c in self.sub.submobjects if c is not self._blank]
        if old:
            self.sub.remove(*old)
            for c in old:
                # 动画开始时 Manim 已经把当时的字幕记进“本轮要绘制的列表”，
                # 换下来后它还会被画到；直接设成透明，保证是瞬间替换而不是叠影。
                c.set_opacity(0.0)
        self.sub.add(self._blank if self._sub_target is None else self._sub_target)

    # ── 画面管理 ──
    def wipe(self, *keep, run_time=0.6, keep_header=False):
        """淡出并移除画面上的所有内容（字幕除外）。"""
        keep = set(keep)
        keep.add(self._backdrop)
        keep.update(self._backdrop.submobjects)
        if keep_header and self.header is not None:
            keep.add(self.header)
            keep.update(self.header.submobjects)
        doomed = [m for m in self.mobjects if m is not self.sub and m not in keep]
        if doomed:
            self.play(*[FadeOut(m) for m in doomed], run_time=run_time)
            self.remove(*doomed)
        if not keep_header:
            self.header = None

    def section(self, num, title, sub=None):
        """章节标题：3b1b 风格的 CM 编号 + 衬线中文标题 + 展开暖金细线。"""
        self.settle()                       # 等上一句说完
        self._sched.append((self.now(), None))
        self._sub_tick()                   # 章节卡片期间不显示字幕
        self.wipe()
        n = cm_text(str(num), size=118, color=C_STATIC).set_opacity(0.85)
        t = serif_text(title, size=56, color=TXT)
        row = VGroup(n, t).arrange(RIGHT, buff=0.52).move_to(UP * 0.65)
        w = max(row.width + 0.8, 5.2)
        rule = Line([-w / 2, 0, 0], [w / 2, 0, 0], stroke_width=1.8, stroke_color=C_STATIC,
                    stroke_opacity=0.65).next_to(row, DOWN, buff=0.28)
        g = VGroup(n, t, rule)
        s = None
        if sub:
            s = cn_text(sub, size=26, color=DIM).next_to(rule, DOWN, buff=0.28)
            g.add(s)
        self.play(Write(n), Write(t), GrowFromCenter(rule), run_time=1.1)
        if s is not None:
            self.play(FadeIn(s, shift=UP * 0.12), run_time=0.55)
        g.num, g.title = str(num), title
        g.num_mob, g.title_mob, g.rule_mob, g.sub_mob = n, t, rule, s
        return g

    def shrink_header(self, g, x_left=-6.78, y=3.60):
        """把章节标题缩小移到左上角，保留 3b1b 标志性的纤细金色下划线作页眉锚点。"""
        n = cm_text(g.num, size=42, color=C_STATIC).set_opacity(0.65)
        t = serif_text(g.title, size=26, color=DIM)
        small = VGroup(n, t).arrange(RIGHT, buff=0.24)
        small.move_to([x_left + small.width / 2, y, 0])
        h_rule = Line([x_left, y - 0.24, 0], [x_left + small.width + 0.22, y - 0.24, 0],
                      stroke_width=1.1, stroke_color=C_STATIC, stroke_opacity=0.38)
        anims = [Transform(g.num_mob, n), Transform(g.title_mob, t), Transform(g.rule_mob, h_rule)]
        if g.sub_mob is not None:
            anims.append(FadeOut(g.sub_mob))
        self.play(*anims, run_time=0.8)
        if g.sub_mob is not None:
            self.remove(g.sub_mob)
        self.header = VGroup(g.num_mob, g.title_mob, g.rule_mob)
        return self.header

    # ── 常用动画 ──
    def code_in(self, cb, run_time=1.2):
        self.play(FadeIn(cb.rect, run_time=run_time * 0.4))
        lines = cb.visible_lines()
        if lines:
            self.play(LaggedStart(*[FadeIn(l, shift=DOWN * 0.08) for l in lines], lag_ratio=0.12),
                      run_time=run_time)

    def reveal(self, cb, show, run_time=0.8):
        self.play(*cb.relayout(show), run_time=run_time)

    def show_hl(self, *rects, run_time=0.4):
        self.play(*[FadeIn(r) for r in rects], run_time=run_time)

    def hide_hl(self, cb, *rects, run_time=0.3):
        # 注意：子对象不能用 FadeOut（会从场景里被移除），用透明度动画再从组里摘掉
        self.play(*[r.animate.set_opacity(0.0) for r in rects], run_time=run_time)
        for r in rects:
            if r in cb.holder:
                cb.holder.remove(r)
        # 摘下来的高亮框还挂在场景顶层（透明）：一并清掉，免得留下看不见的“幽灵”参与版式自检
        self.mobjects = [m for m in self.mobjects if m not in rects]

    def insert_token(self, cb, i, text, c0, c1, move_time=0.6, write_time=0.6, color=C_STATIC):
        """把第 i 行改成 text；[c0, c1) 是新插入的列范围。

        插入点之后的字形先平滑右移让位，然后新片段像手写一样写出来。
        """
        old = cb.lines[i]
        new = cb.new_line_mob(i, text)
        new_map = char_subs(new)
        old_rest = [g for g in old["map"][c0:] if g is not None]
        new_rest = [g for g in new_map[c1:] if g is not None]
        if len(old_rest) != len(new_rest):  # 对不上就退回整体交叉淡化
            self.swap_line(cb, i, text, run_time=move_time)
            return VGroup()
        token = VGroup(*[g for g in new_map[c0:c1] if g is not None])
        token.set_opacity(0.0)
        rest_new = VGroup(*[g for g in new_map if g is not None and g not in token])
        rest_new.set_opacity(0.0)
        cb.add(new)
        self.play(*[og.animate.move_to(ng) for og, ng in zip(old_rest, new_rest)], run_time=move_time)
        rest_new.set_opacity(1.0)
        cb.commit_line(i, text, new)
        # .animate 会把旧字形挂到场景顶层；Manim 还可能把旧行拆成散件。
        # 旧内容已经被 new 取代：把它整体清出顶层，再把新行挂到最上层
        old_fam = set(old["mob"].get_family())
        self.mobjects = [m for m in self.mobjects if m not in old_fam and old_fam.isdisjoint(m.get_family())]
        self._append_on_top(new)
        # Write 以 mobject 当前状态为终点：必须先恢复不透明（下一帧才是 Write 的第 0 帧，不会闪现）
        token.set_opacity(1.0)
        self.play(Write(token), Flash(token, color=color, flash_radius=0.3, line_length=0.16),
                  run_time=write_time)
        self.reseat(new)
        return token

    def reseat(self, mob):
        """动画播完后，把 mob 整理成“一个组挂在场景最上层”。

        Manim 的 Scene.add / remove 遇到“子对象被涉及到的顶层组”，会把那个组拆成散件放进顶层。
        给某个组的部分子对象临时包一个 VGroup 去做动画（比如 insert_token 里的 token），
        动画一开始它的父组就被拆散了：父组自己不在场景里，被包住的那几个字形只挂在临时包装下。
        这时如果只把包装从顶层摘掉，那几个字形就没人绘制。所以要把散件和包装一起清出顶层，
        再把整组挂回去。不能走 self.add()：它又会把包含 mob 的组拆散。
        """
        fam = set(mob.get_family())
        self.mobjects = [m for m in self.mobjects if m not in fam and fam.isdisjoint(m.get_family())]
        self._append_on_top(mob)

    def _append_on_top(self, mob):
        """把 mob 直接放到场景顶层列表的末尾（绕过 Scene.add 的拆组逻辑），字幕仍在它上面。"""
        self.mobjects.append(mob)
        for fg in self.foreground_mobjects:
            if fg in self.mobjects:
                self.mobjects.remove(fg)
                self.mobjects.append(fg)

    def swap_line(self, cb, i, text, run_time=0.7, shift=LEFT * 0.12):
        """把代码块第 i 行换成新内容：旧行淡出，新行淡入。"""
        old = cb.line(i)
        new = cb.new_line_mob(i, text)
        cb.add(new)
        self.play(old.animate.set_opacity(0.0), FadeIn(new, shift=shift), run_time=run_time)
        cb.commit_line(i, text, new)
        # 旧行已经透明，但 .animate 把它挂到了场景顶层：摘掉，免得留一个看不见的“幽灵”参与版式自检
        self.mobjects = [m for m in self.mobjects if m is not old]

    def pop(self, m, run_time=0.5):
        self.play(GrowFromCenter(m), run_time=run_time)

    def val_change(self, obj, key, new, color=C_STATIC, run_time=0.35, reset=True):
        self.play(obj.change_anim(key, new, color=color), run_time=run_time)
        obj.finish_change()
        if reset:
            self.play(obj.value_mob(key).animate.set_color(TXT), run_time=run_time * 0.7)

    def dim(self, m, opacity=0.18, run_time=0.5):
        self.play(m.animate.set_opacity(opacity), run_time=run_time)

    def undim(self, m, run_time=0.4):
        self.play(m.animate.set_opacity(1.0), run_time=run_time)

    def finish(self):
        self.settle()
        if AUDIT and self.cur is not None:
            self.audit(self.cur)
        starts = {k: round(v, 5) for k, v in self.starts.items()}
        json.dump({"starts": starts, "total": round(self.now(), 5), "fps": config.frame_rate,
                   "subs": self.sub_log},
                  open(STARTS_OUT, "w", encoding="utf-8"), indent=1)


round_rect = _round_rect

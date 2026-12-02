# -*- coding: utf-8 -*-
"""第 1 期：Java 静态字段与静态方法 —— 3Blue1Brown 风格讲解视频。

构建整期：python build.py episodes/java-static
预览静帧：python build.py episodes/java-static --preview 2 --stop s4
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # 仓库根目录
for _p in (os.path.join(ROOT, "kit"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from toolkit import *  # noqa: E402

SECTIONS = os.environ.get("SECTIONS")  # 逗号分隔的章节号，只渲染这些章节（预览用）

RIGHT_MID = np.array([0.0, 0.0, 0.0])


class JavaStatic(Lesson):
    def construct(self):
        parts = [self.intro, self.part_problem, self.part_static_field, self.part_memory,
                 self.part_static_method, self.part_everywhere, self.part_pitfalls,
                 self.part_summary]
        want = set(int(x) for x in SECTIONS.split(",")) if SECTIONS else set(range(len(parts)))
        for i, part in enumerate(parts):
            if i in want:
                part()
        self.finish()

    # ═══════════════════════════ 片头 ═══════════════════════════
    def intro(self):
        self.wait(0.5)
        self.begin("intro_1", tail=1.0)
        big = code_text("static", size=120, color=C_STATIC, weight="BOLD")
        self.play(Write(big), run_time=1.3)
        self.cue("关键字")
        chip = code_text("static", size=54, color=C_STATIC, weight="BOLD").move_to([0, 2.45, 0])
        frame = glow_rect(chip, color=C_STATIC, buff=0.28, radius=0.12, sw=2.2)
        self.play(Transform(big, chip), run_time=0.9)
        big.become(chip)
        self.play(FadeIn(frame[0]), Create(frame[1]), run_time=0.5)
        self.cue("静态")
        title = serif_text("静态字段与静态方法", size=78).move_to([0, 0.55, 0])
        rule = Line([-4.6, -0.18, 0], [4.6, -0.18, 0], stroke_width=1.6,
                    stroke_color=C_STATIC, stroke_opacity=0.55)
        self.play(Write(title), run_time=1.25)
        self.play(GrowFromCenter(rule), run_time=0.45)
        self.cue("到底")
        q = serif_text("到底「静态」在哪里？", size=38, color=DIM).move_to([0, -0.92, 0])
        self.play(FadeIn(q, shift=UP * 0.18), pulse(rule, color=C_STATIC_HI, width=4.5, run_time=0.7),
                  run_time=0.7)

    # ═══════════════════════════ ① 从一个问题说起 ═══════════════════════════
    CODE1 = ("class Counter {\n"
             "    private int count = 0;\n"
             "\n"
             "    public void increment() {\n"
             "        count++;\n"
             "    }\n"
             "}")
    DRV = ("Counter c1 = new Counter();\n"
           "Counter c2 = new Counter();\n"
           "Counter c3 = new Counter();")

    def part_problem(self):
        g = self.section(1, "从一个问题说起")
        self.shrink_header(g)

        # 版式：左栏 = 类的代码；右栏 = 使用代码 + 三个对象。两栏在垂直方向上居中对齐，
        # 调用标签放在两栏中间的空档里，不压任何东西。
        x_left, x_right = -6.9, 6.55
        box_w = 3.9
        box_x = x_right - box_w / 2
        drv_top = 3.25
        ys = {"c1": 1.47, "c2": 0.23, "c3": -1.01}
        mid_y = (drv_top + (ys["c3"] - 0.58)) / 2
        cb = CodeBlock(self.CODE1, font_size=23)
        cb.move_to([x_left + cb.width / 2, mid_y, 0])

        # ── 一个普通的类 ──
        self.begin("p1")
        self.code_in(cb, run_time=1.4)
        o_class = cb.outline(0, *cb.find(0, "Counter"), color=C_TYPE)
        self.cue("Counter")
        self.play(Create(o_class), run_time=0.5)
        self.cue("count")
        hl_field = cb.hl(1, *cb.find(1, "count = 0"), color=C_TYPE, opacity=0.2)
        lab_field = cn_text("实例字段", size=24, color=C_TYPE)
        lab_field.move_to([cb.get_right()[0] + 0.3 + lab_field.width / 2, cb.line_center(1), 0])
        self.show_hl(hl_field)
        self.play(FadeIn(lab_field, shift=LEFT * 0.1), run_time=0.4)
        self.cue("零")
        self.play(Indicate(cb.glyphs(1, *cb.find(1, "0")), color=C_TYPE, scale_factor=1.7),
                  run_time=0.6)

        self.begin("p1b")
        o_inc = cb.outline(3, *cb.find(3, "increment"), color=C_FUNC)
        self.cue("increment")
        self.play(Create(o_inc), run_time=0.5)
        self.cue("count")
        o_body = cb.outline(4, *cb.find(4, "count++"), color=C_FUNC)
        self.play(Create(o_body), run_time=0.5)
        self.cue("加一")
        self.play(Flash(cb.glyphs(4, *cb.find(4, "++")), color=C_FUNC, flash_radius=0.22,
                        line_length=0.14), run_time=0.6)
        self.play(FadeOut(o_inc), FadeOut(o_body), run_time=0.4)

        # ── 三个对象（右栏：上面是使用代码，下面是对象） ──
        drv = CodeBlock(self.DRV, font_size=18, bg=False, pad_x=0.0, pad_y=0.0, show=[])
        drv.place_ur(x_right, drv_top)
        self.add(drv)
        objs = {}
        self.begin("p2")
        for k, name in enumerate(["c1", "c2", "c3"]):
            o = Obj(name, {"count": 0}, w=box_w).move_to([box_x, ys[name], 0])
            objs[name] = o
            self.cue(("c", k + 1))
            self.play(GrowFromCenter(o), *drv.relayout(list(range(k + 1))), run_time=0.6)
        self.cue("独立")
        circ = [Circumscribe(VGroup(o.value_mob("count"), o.fields["count"]["label"]),
                             color=o.color, buff=0.08, run_time=1.0) for o in objs.values()]
        self.play(*circ, Circumscribe(hl_field, color=C_TYPE, buff=0.05, run_time=1.0))

        # ── 各自调用 ──
        zone_l, zone_r = cb.get_right()[0] + 0.25, box_x - box_w / 2 - 0.6
        lab_x = (zone_l + zone_r) / 2

        def call_label(name):
            lab = code_text(f"{name}.increment()", size=23).move_to([lab_x, ys[name], 0])
            arr = arrow(lab.get_right() + RIGHT * 0.12, objs[name].get_left() + LEFT * 0.04,
                        color=obj_color(name))
            return lab, arr

        self.begin("p3")
        self.play(FadeOut(lab_field), run_time=0.3)  # 把中间的位置让给调用标签
        lab1, a1 = call_label("c1")
        self.play(Write(lab1), run_time=0.5)
        self.play(Create(a1), run_time=0.35)
        self.cue("调用")
        self.play(pulse(a1, color=obj_color("c1"), width=5.5, run_time=0.45),
                  objs["c1"].change_anim("count", 1, color=obj_color("c1")), run_time=0.45)
        objs["c1"].finish_change()
        self.play(objs["c1"].value_mob("count").animate.set_color(TXT), run_time=0.22)
        self.cue("次")
        self.play(pulse(a1, color=obj_color("c1"), width=5.5, run_time=0.45),
                  objs["c1"].change_anim("count", 2, color=obj_color("c1")), run_time=0.45)
        objs["c1"].finish_change()
        self.play(objs["c1"].value_mob("count").animate.set_color(TXT), run_time=0.22)
        self.cue("count")
        self.play(Circumscribe(objs["c1"].value_mob("count"), color=obj_color("c1"), buff=0.08,
                               run_time=0.8))
        self.cue("二")
        self.play(Indicate(objs["c1"].value_mob("count"), color=C_STATIC, scale_factor=1.6),
                  run_time=0.6)

        self.begin("p4")
        lab2, a2 = call_label("c2")
        self.play(Write(lab2), Create(a2), run_time=0.6)
        self.cue("用")
        self.play(pulse(a2, color=obj_color("c2"), width=5.5, run_time=0.45),
                  objs["c2"].change_anim("count", 1, color=obj_color("c2")), run_time=0.45)
        objs["c2"].finish_change()
        self.play(objs["c2"].value_mob("count").animate.set_color(TXT), run_time=0.22)
        self.cue("count")
        self.play(Circumscribe(objs["c2"].value_mob("count"), color=obj_color("c2"), buff=0.08,
                               run_time=0.7))

        self.begin("p5")
        lab3, a3 = call_label("c3")
        self.play(Write(lab3), Create(a3), run_time=0.6)
        self.cue("没")
        x3 = cross(size=0.22).move_to(a3.get_end() + LEFT * 0.27)
        self.play(FadeOut(a3), FadeIn(x3, scale=0.6), lab3.animate.set_color(DIM), run_time=0.5)
        self.cue("count")
        self.play(Circumscribe(objs["c3"].value_mob("count"), color=obj_color("c3"), buff=0.08,
                               run_time=0.8))
        self.cue("互不")
        self.play(LaggedStart(*[Indicate(o.value_mob("count"), color=o.color, scale_factor=1.5)
                                for o in objs.values()], lag_ratio=0.35), run_time=1.3)
        self.play(FadeOut(lab1), FadeOut(lab2), FadeOut(lab3), FadeOut(x3), FadeOut(a1),
                  FadeOut(a2), run_time=0.4)

        # ── 问题 ──
        self.begin("p6")
        q = serif_text("一共创建了\n多少个 <c><t>Counter</t></c> 对象？", size=42, line_spacing=0.98)
        q.move_to([x_left + cb.width / 2 - 0.35, mid_y, 0])
        self.cue("问题")
        self.play(FadeOut(cb), FadeOut(o_class), FadeIn(q, shift=UP * 0.2), run_time=0.8)
        qm = cm_text("?", size=240, color=C_STATIC).move_to([zone_l + 0.15, mid_y - 0.05, 0])
        self.cue("多少")
        self.pop(qm)
        qbadges = [badge("?", C_STATIC, size=28).move_to([box_x - box_w / 2 - 0.42, ys[n], 0])
                   for n in ys]
        self.cue("哪里")
        self.play(*[GrowFromCenter(b) for b in qbadges], run_time=0.6)

        # ── 放哪里？属于类 ──
        self.begin("p7")
        here = cn_text("放进这里？", size=24, color=C_STATIC).move_to([0.78, ys["c1"], 0])
        ha = arrow(here.get_right() + RIGHT * 0.08, qbadges[0].get_left() + LEFT * 0.08,
                   color=C_STATIC, tip=0.16)
        self.play(FadeIn(here, shift=RIGHT * 0.1), Create(ha), run_time=0.7)
        self.cue("不")
        xh = cross(size=0.22).move_to(qbadges[0])
        self.play(Create(xh), here.animate.set_color(ERR), run_time=0.5)
        self.cue("而是")
        self.play(FadeOut(here), FadeOut(ha), FadeOut(xh), FadeOut(drv),
                  *[FadeOut(b) for b in qbadges], run_time=0.5)

        ghost_y = drv_top - 0.42
        ghost_box = dashed_box(box_w, 0.9, color=C_STATIC).move_to([box_x, ghost_y, 0])
        gname, _ = rich("<B>Counter</B>", size=28, font=FONT_CODE, color=C_TYPE)
        gtag = badge("类", C_STATIC, size=19)
        gq = cm_text("?", size=54, color=C_STATIC)
        gname.move_to([box_x - box_w / 2 + 0.26 + gname.width / 2, ghost_y, 0])
        gtag.move_to([gname.get_right()[0] + 0.16 + gtag.width / 2, ghost_y, 0])
        gq.move_to([box_x + box_w / 2 - 0.26 - gq.width / 2, ghost_y + 0.03, 0])
        self.cue(("类", 1))
        self.play(Create(ghost_box), FadeIn(gname), FadeIn(gtag), run_time=0.8)
        self.cue("共享")
        brace = Brace(VGroup(*objs.values()), LEFT, buff=0.18, color=DIM, stroke_width=3)
        up = arrow(brace.get_left() + LEFT * 0.10, ghost_box.get_left() + LEFT * 0.12,
                   color=C_STATIC, arc=-0.85, tip=0.22)
        self.play(GrowFromCenter(brace), Create(up), FadeIn(gq, scale=0.6), run_time=1.0)
        self.play(Indicate(VGroup(gtag, gq), color=C_STATIC, scale_factor=1.15), run_time=0.7)

    # ═══════════════════════════ ② 静态字段 ═══════════════════════════
    CODE2 = ("class Counter {\n"
             "    int total = 0;\n"
             "    private int count = 0;\n"
             "\n"
             "    public Counter() {\n"
             "        total++;\n"
             "    }\n"
             "}")

    def part_static_field(self):
        g = self.section(2, "静态字段", "属于类，而不是对象")
        self.shrink_header(g)

        cb = CodeBlock(self.CODE2, font_size=26, show=[0, 1, 2, 7])
        put_ul(cb, -6.85, 3.05)
        box = ClassBox(fields={"total": 0}, w=4.5).move_to([4.6, 2.45, 0])

        self.begin("s1")
        self.code_in(cb, run_time=1.2)
        o_tot = cb.outline(1, color=C_STATIC)
        self.cue("用")
        self.play(Create(o_tot), run_time=0.5)
        self.cue("static")
        self.insert_token(cb, 1, "    static int total = 0;", 4, 10)
        o_new = cb.outline(1, 4, 25, color=C_STATIC)
        self.play(FadeOut(o_tot), Create(o_new), run_time=0.4)
        o_tot = o_new
        hl_static = cb.hl(1, *cb.find(1, "static"), color=C_STATIC, opacity=0.22)
        self.show_hl(hl_static, run_time=0.3)
        self.cue("修饰")
        self.play(Indicate(cb.glyphs(1, *cb.find(1, "static")), color=C_STATIC, scale_factor=1.25),
                  run_time=0.6)

        self.begin("s2")
        self.cue("total")
        self.play(Indicate(cb.glyphs(1, *cb.find(1, "total")), color=C_STATIC, scale_factor=1.5),
                  run_time=0.6)
        self.cue(("类", 1))
        tot_fly = cb.glyphs(1, *cb.find(1, "total")).copy().set_color(C_STATIC)
        self.play(FadeOut(o_tot), FadeIn(box, shift=LEFT * 0.2),
                  Transform(tot_fly, box.fields["total"]["label"].copy().set_color(C_STATIC)),
                  run_time=0.9)
        self.remove(tot_fly)
        self.cue("本身")
        belong = cn_text("属于类", size=26, color=C_STATIC).move_to([1.2, 2.45, 0])
        bar = arrow(belong.get_right() + RIGHT * 0.12, box.get_left() + LEFT * 0.05, color=C_STATIC)
        self.play(FadeIn(belong, shift=RIGHT * 0.1), Create(bar), run_time=0.6)

        self.begin("s3")
        objs = {}
        xs = {"c1": 0.48, "c2": 3.13, "c3": 5.78}
        for name, x in xs.items():
            objs[name] = Obj(name, {"count": 0}, w=2.35, fs=22).move_to([x, -1.35, 0])
        self.cue("对象")
        self.play(*[GrowFromCenter(o) for o in objs.values()], run_time=0.8)
        self.cue("只有")
        one = badge("只有一份", C_STATIC, size=22).move_to([1.2, 2.45, 0])
        self.play(FadeOut(belong), FadeOut(bar), FadeIn(one, scale=0.7), run_time=0.6)
        self.cue("所有")
        arrows = {}
        targets = {"c1": [2.95, 1.62, 0], "c2": [3.65, 1.62, 0], "c3": [4.35, 1.62, 0]}
        for name, o in objs.items():
            side = RIGHT if name != "c3" else LEFT
            arrows[name] = arrow(o.get_top() + side * 0.5 + UP * 0.05, np.array(targets[name]),
                                 color=obj_color(name))
        self.play(LaggedStart(*[Create(a) for a in arrows.values()], lag_ratio=0.3), run_time=1.3)
        self.cue("使用")
        self.play(LaggedStart(*[pulse(arrows[n], color=C_STATIC_HI, width=5.5, run_time=0.65)
                                for n in ("c1", "c2", "c3")], lag_ratio=0.12),
                  Indicate(box.value_mob("total"), color=C_STATIC, scale_factor=1.55), run_time=0.8)

        self.begin("s4")
        self.cue("构造")
        self.reveal(cb, [0, 1, 2, 3, 4, 5, 6, 7], run_time=0.9)
        self.cue("total")
        o_inc = cb.outline(5, *cb.find(5, "total++"), color=C_STATIC)
        self.play(Create(o_inc), run_time=0.5)
        self.cue("new")
        for name, o in objs.items():
            self.play(Indicate(o, color=o.color, scale_factor=1.06),
                      pulse(arrows[name], color=C_STATIC_HI, width=5.5, run_time=0.45), run_time=0.45)
            n = int(box.value_mob("total").plain)
            self.val_change(box, "total", n + 1, run_time=0.25)

        self.begin("s5")
        self.play(LaggedStart(*[Circumscribe(o, color=o.color, buff=0.06, run_time=0.8)
                                for o in objs.values()], lag_ratio=0.4), run_time=1.4)
        self.cue("等于")
        self.play(Circumscribe(box.value_mob("total"), color=C_STATIC, buff=0.12, run_time=0.9))

        # ── 怎么访问 ──
        self.begin("s6")
        self.hide_hl(cb, hl_static)
        self.play(FadeOut(o_inc), FadeOut(cb), run_time=0.5)
        e1 = code_text("Counter.total", size=28).move_to([-3.2, 1.92, 0])
        tgt = np.array([box.get_left()[0] - 0.08, box.field_row("total").get_center()[1], 0.0])
        a_e1 = arrow(e1.get_right() + RIGHT * 0.18, tgt + UP * 0.06, color=C_TYPE)
        self.cue("类名")
        self.play(Write(e1), run_time=0.8)
        self.cue("total")
        self.play(Create(a_e1), run_time=0.5)
        ok1 = badge("类名访问", OK, size=22).next_to(e1, DOWN, buff=0.22)
        self.cue("属于")
        self.play(FadeIn(ok1, shift=UP * 0.1),
                  Indicate(box.value_mob("total"), color=C_TYPE, scale_factor=1.5), run_time=0.7)

        self.begin("s7")
        e2 = code_text("c1.total", size=28).move_to([-3.2, 0.10, 0])
        a_e2 = arrow(e2.get_right() + RIGHT * 0.18, tgt + DOWN * 0.14, color=obj_color("c1"))
        self.play(Write(e2), run_time=0.6)
        self.cue("一个")
        self.play(Create(a_e2), run_time=0.5)
        self.cue("一块")
        self.play(pulse(a_e1, color=C_STATIC_HI, width=5.5, run_time=0.75),
                  pulse(a_e2, color=C_STATIC_HI, width=5.5, run_time=0.75),
                  Indicate(box.value_mob("total"), color=C_STATIC, scale_factor=1.6), run_time=0.9)
        self.cue("误")
        c1_glyphs = VGroup(*[x for x in char_subs(e2)[:2] if x is not None])
        self.play(c1_glyphs.animate.set_color(WARN), run_time=0.5)
        self.cue("编译器")
        wi = warn_icon(0.3)
        wk = badge("建议用类名访问", WARN, size=22)
        VGroup(wi, wk).arrange(RIGHT, buff=0.14).next_to(e2, DOWN, buff=0.22)
        self.play(FadeIn(wi, scale=0.7), FadeIn(wk, shift=LEFT * 0.1), run_time=0.7)
        self.cue("警告")
        self.play(Indicate(wk, color=WARN, scale_factor=1.08), run_time=0.7)

    # ═══════════════════════════ ③ 内存视角 ═══════════════════════════
    def part_memory(self):
        g = self.section(3, "换个角度看内存")
        self.shrink_header(g)

        top, bot = 3.15, -0.72
        st = panel(-6.95, -3.90, bot, top, "栈 Stack", color=BLUE, tag="局部变量", fs=22)
        hp = panel(-3.40, 1.15, bot, top, "堆 Heap", color=TEAL, tag="对象", fs=22)
        ma = panel(1.80, 6.95, bot, top, "方法区 Method Area", color=C_STATIC, tag="类信息", fs=22)
        ys = {"c1": 1.98, "c2": 0.96, "c3": -0.06}
        objs = {n: Obj(n, {"count": 0}, w=3.7, fs=22, compact=True).move_to([-1.125, y, 0])
                for n, y in ys.items()}
        refs = {}
        for n, y in ys.items():
            lab, _ = rich(f"<B>{n}</B>", size=24, font=FONT_CODE, color=obj_color(n))
            lab.move_to([-6.45, y, 0])
            ar = arrow(lab.get_right() + RIGHT * 0.14, objs[n].get_left() + LEFT * 0.08,
                       color=obj_color(n), tip=0.18)
            refs[n] = VGroup(lab, ar)

        # ── 对象住在堆里 ──
        self.begin("m1")
        self.cue("堆")
        self.play(Create(hp[0]), FadeIn(panel_text(hp), shift=DOWN * 0.1), run_time=0.8)
        self.cue("new")
        for o in objs.values():
            self.play(GrowFromCenter(o), run_time=0.5)
        self.cue("字段")
        outs = [SurroundingRectangle(o.row_group("count"), color=C_TYPE, buff=0.07,
                                     corner_radius=0.08, stroke_width=2.5) for o in objs.values()]
        self.play(*[Create(x) for x in outs], run_time=0.8)
        self.cue("count")
        self.play(LaggedStart(*[Indicate(o.value_mob("count"), color=C_TYPE, scale_factor=1.5)
                                for o in objs.values()], lag_ratio=0.3), run_time=1.0)
        self.play(*[FadeOut(x) for x in outs], run_time=0.4)

        # ── 方法代码只有一份 ──
        self.begin("m1b")
        self.play(Create(st[0]), FadeIn(panel_text(st), shift=DOWN * 0.1), run_time=0.6)
        self.play(*[a for r in refs.values() for a in (FadeIn(r[0]), Create(r[1]))], run_time=0.7)
        self.cue("方法")
        self.play(Create(ma[0]), FadeIn(panel_text(ma), shift=DOWN * 0.1), run_time=0.7)
        boxA = ClassBox(fields={}, inst_methods=["increment()"], w=4.2, fs=22).move_to([4.50, 1.68, 0])
        self.cue("类")
        self.play(FadeIn(boxA, shift=LEFT * 0.15), run_time=0.8)
        self.cue("只有")
        self.play(Indicate(boxA.meths["increment()"], color=C_FUNC, scale_factor=1.3), run_time=0.7)
        self.cue("对象")
        # 堆 → 方法区：三条水平支线在面板正中汇流为竖直主干，再由一根水平箭头指入类框（箭头完全落在内边距里，不挤成团也不压边框）
        x_bus = 1.475
        y_entry = boxA.get_center()[1]
        links = [Line([o.get_right()[0] + 0.08, o.get_center()[1], 0],
                      [x_bus, o.get_center()[1], 0], stroke_width=2.2, stroke_color=DIM)
                 for o in objs.values()]
        links.append(Line([x_bus, ys["c1"], 0], [x_bus, ys["c3"], 0],
                          stroke_width=2.2, stroke_color=DIM))
        links.append(arrow([x_bus, y_entry, 0], [boxA.get_left()[0] - 0.08, y_entry, 0],
                           color=DIM, sw=2.2, tip=0.18, buff=0.0))
        bus_paths = [[[o.get_right()[0] + 0.08, o.get_center()[1], 0],
                      [x_bus, o.get_center()[1], 0],
                      [x_bus, y_entry, 0],
                      [boxA.get_left()[0] - 0.08, y_entry, 0]] for o in objs.values()]
        self.play(*[Create(a) for a in links],
                  *[Indicate(o.row_group("count"), color=C_TYPE, scale_factor=1.15)
                    for o in objs.values()], run_time=0.8)
        self.play(LaggedStart(*[pulse(bp, color=C_FUNC, width=4.5, run_time=0.65)
                                for bp in bus_paths], lag_ratio=0.12), run_time=0.7)
        self.cue("不是")
        ghost = code_text("increment()", size=18, color=DIM).move_to(
            [objs["c1"].get_right()[0] - 0.92, objs["c1"].value_mob("count").get_center()[1], 0])
        gx = cross(size=0.24).move_to(ghost)
        self.play(FadeIn(ghost), run_time=0.4)
        self.play(Create(gx), run_time=0.5)
        self.cue("副本")
        self.play(FadeOut(ghost), FadeOut(gx), run_time=0.4)

        # ── 静态字段跟着类走 ──
        self.begin("m2")
        boxB = ClassBox(fields={"total": 3}, inst_methods=["increment()"], w=4.2, fs=22)
        boxB.move_to(boxA, UL)
        self.cue("走")
        self.play(ReplacementTransform(boxA, boxB), run_time=0.9)
        self.cue("方法区")
        self.play(Circumscribe(ma[0], color=C_STATIC, buff=0.05, run_time=1.2), run_time=1.2)
        self.cue("中")
        ol = SurroundingRectangle(boxB.field_row("total"), color=C_STATIC, buff=0.07,
                                  corner_radius=0.08, stroke_width=2.5)
        self.play(Create(ol), run_time=0.6)

        # ── 什么时候就位 ──
        self.begin("m2b")
        ty = -1.66
        tl = Line([-6.4, ty, 0], [6.35, ty, 0], stroke_width=3, stroke_color=DIM)
        tl.add_tip(tip_length=0.22)
        tlab, _ = rich("时间", size=20, color=DIM2)
        tlab.next_to(tl.get_tip(), UP, buff=0.14)
        d1 = Dot([-4.9, ty, 0], radius=0.11, color=C_STATIC)
        l1, _ = rich("① 类初始化", size=26, color=C_STATIC)
        l1.move_to([-4.9, ty + 0.38, 0])
        b1, _ = rich("静态字段就位：<c>total = 0</c>", size=22, color=TXT)
        b1.move_to([-4.75, ty - 0.42, 0])
        d2 = Dot([1.6, ty, 0], radius=0.11, color=TXT)
        l2, _ = rich("② new 对象", size=26, color=TXT)
        l2.move_to([1.6, ty + 0.38, 0])
        b2, _ = rich("每 new 一个：<c>total++</c> → 1, 2, 3", size=22, color=DIM)
        b2.move_to([1.6, ty - 0.42, 0])
        self.cue("初始化")
        self.play(Create(tl), FadeIn(tlab), GrowFromCenter(d1), FadeIn(l1, shift=DOWN * 0.1),
                  run_time=0.9)
        self.cue("就位")
        self.play(FadeIn(b1, shift=UP * 0.1),
                  Indicate(boxB.value_mob("total"), color=C_STATIC, scale_factor=1.6), run_time=0.7)
        self.cue("而且")
        self.play(GrowFromCenter(d2), FadeIn(l2, shift=DOWN * 0.1), FadeIn(b2, shift=UP * 0.1),
                  run_time=0.8)
        self.cue("只有")
        self.play(Circumscribe(boxB.field_row("total"), color=C_STATIC, buff=0.1, run_time=1.0),
                  run_time=1.0)

        # ── 对象出现之前，static 已经存在 ──
        self.begin("m3")
        self.cue("对象")
        self.play(FadeOut(st), FadeOut(hp), *[FadeOut(r) for r in refs.values()],
                  *[FadeOut(o) for o in objs.values()], *[FadeOut(a) for a in links],
                  FadeOut(d2), FadeOut(l2), FadeOut(b2), run_time=0.7)
        self.cue("已经")
        cap = serif_text("对象出现之前，\n<c><y>static</y></c> 就已经存在", size=42,
                         line_spacing=1.0)
        cap.move_to([-2.6, 0.8, 0])
        self.play(FadeIn(cap, shift=UP * 0.15),
                  Indicate(boxB.value_mob("total"), color=C_STATIC, scale_factor=1.6), run_time=0.8)
        self.cue("记住")
        self.play(Indicate(cap, color=C_STATIC, scale_factor=1.05), run_time=0.9)
        self.cue("关键")
        self.play(Circumscribe(boxB.field_row("total"), color=C_STATIC, buff=0.1, run_time=1.0),
                  run_time=1.0)

    # ═══════════════════════════ ④ 静态方法 ═══════════════════════════
    CODE3 = ("class Counter {\n"
             "    static int total = 0;\n"
             "    private int count = 0;\n"
             "\n"
             "    public static int getTotal() {\n"
             "        return total;\n"
             "    }\n"
             "\n"
             "    public static int bad() {\n"
             "        return count;\n"
             "    }\n"
             "}")
    MAIN = ("public class Main {\n"
            "    public static void main(String[] args) {\n"
            "        Counter c1 = new Counter();\n"
            "    }\n"
            "}")

    def part_static_method(self):
        g = self.section(4, "静态方法")
        self.shrink_header(g)

        cb = CodeBlock(self.CODE3, font_size=19, pad_y=0.18, blank_ratio=0.45,
                       show=[0, 1, 2, 3, 4, 5, 6, 11])
        put_ul(cb, -6.85, 3.16)
        boxA = ClassBox(fields={"total": 3}, inst_methods=["increment()"],
                        static_methods=["getTotal()"], w=3.4, fs=20)
        put_ur(boxA, 6.9, 3.05)
        xs = {"c1": 1.3, "c2": 3.55, "c3": 5.8}
        objs = {n: Obj(n, {"count": 0}, w=2.0, fs=18, type_name="", compact=True)
                .move_to([x, -1.95, 0]) for n, x in xs.items()}

        # ── 静态方法属于类 ──
        self.begin("n1")
        self.code_in(cb, run_time=1.3)
        o_get = cb.outline(4, *cb.find(4, "getTotal"), color=C_FUNC)
        self.cue("方法")
        self.play(Create(o_get), run_time=0.5)
        self.cue("静态")
        self.play(Indicate(cb.glyphs(1, *cb.find(1, "static")), color=C_STATIC, scale_factor=1.5),
                  run_time=0.6)
        self.cue(("static", 2))
        hl_s = cb.hl(4, *cb.find(4, "static"), color=C_STATIC, opacity=0.22)
        self.show_hl(hl_s)
        self.play(Flash(cb.glyphs(4, *cb.find(4, "static")), color=C_STATIC, flash_radius=0.28,
                        line_length=0.16), run_time=0.6)
        self.cue("属于类")
        self.play(FadeIn(boxA, shift=LEFT * 0.2), run_time=0.8)
        self.play(Indicate(boxA.meths["getTotal()"], color=C_STATIC, scale_factor=1.12), run_time=0.6)

        # ── 不需要 new，用类名调用 ──
        self.begin("n2")
        self.cue("调用")
        self.hide_hl(cb, hl_s, run_time=0.3)
        self.play(FadeOut(o_get), cb.animate.set_opacity(0.18), run_time=0.5)
        call1 = code_text("Counter.getTotal()", size=25).move_to([1.05, 2.4, 0])
        self.play(Write(call1), run_time=0.7)
        self.cue("new")
        ng = code_text("new Counter()", size=22, color=DIM).move_to([1.05, 1.15, 0])
        nx = cross(size=0.2).move_to(ng)
        self.play(FadeIn(ng), run_time=0.3)
        self.play(Create(nx), run_time=0.4)
        self.cue("Counter")
        a1 = arrow(call1.get_right() + RIGHT * 0.12,
                   [boxA.get_left()[0] - 0.07, boxA.meths["getTotal()"].get_center()[1], 0],
                   color=C_TYPE)
        o_row = SurroundingRectangle(boxA.meths["getTotal()"], color=C_TYPE, buff=0.06,
                                     corner_radius=0.08, stroke_width=2.2)
        self.play(Create(a1), run_time=0.5)
        self.play(pulse(a1, color=C_TYPE, width=5.5, run_time=0.5), Create(o_row), run_time=0.5)
        self.cue("getTotal")
        res, _ = rich("<c>= </c><y><m>3</m></y>", size=34)
        res.move_to([1.05, 1.78, 0])
        self.play(FadeIn(res, shift=UP * 0.1),
                  Indicate(boxA.value_mob("total"), color=C_TYPE, scale_factor=1.5), run_time=0.6)

        # ── 规则：不能访问实例字段，没有 this ──
        self.begin("n3")
        self.cue("规则")
        self.play(FadeOut(call1), FadeOut(ng), FadeOut(nx), FadeOut(a1), FadeOut(o_row),
                  FadeOut(res), cb.animate.set_opacity(1.0), run_time=0.5)
        self.reveal(cb, list(range(12)), run_time=0.9)
        boxB = ClassBox(fields={"total": 3}, inst_methods=["increment()"],
                        static_methods=["getTotal()", "bad()"], w=3.4, fs=20)
        put_ur(boxB, 6.9, 3.05)
        self.play(ReplacementTransform(boxA, boxB), run_time=0.7)
        self.cue("实例")
        self.play(*[GrowFromCenter(o) for o in objs.values()], run_time=0.7)
        self.cue("字段")
        h1 = cb.hl(9, *cb.find(9, "count"), color=ERR, opacity=0.22)
        u1 = cb.underline(9, *cb.find(9, "count"), color=ERR)
        self.show_hl(h1, run_time=0.3)
        self.play(Create(u1), run_time=0.5)
        self.cue("this")
        nt, _ = rich("没有 <c>this</c>", size=19, color=ERR)
        nothis = VGroup(cross(size=0.11, sw=4.0), nt).arrange(RIGHT, buff=0.12)
        nothis.move_to([2.20, boxB.meths["bad()"].get_center()[1], 0])
        nt_a = arrow(nothis.get_right() + RIGHT * 0.08,
                     [boxB.get_left()[0] - 0.07, boxB.meths["bad()"].get_center()[1], 0],
                     color=ERR, sw=2.0, tip=0.15)
        self.play(FadeIn(nothis), Create(nt_a), run_time=0.5)

        # ── 为什么：对象存在之前就能调用 ──
        self.begin("n4")
        self.cue("为什么")
        self.play(*[o.animate.set_opacity(0.12) for o in objs.values()], run_time=0.5)
        self.cue("之前")
        cap = serif_text("对象存在之前，\n<c><y>static</y></c> 方法\n就已经可以调用", size=31,
                         line_spacing=1.05)
        cap.move_to([1.75, 1.2, 0])
        self.play(FadeIn(cap, shift=UP * 0.15), run_time=0.7)
        self.cue("可以")
        self.play(Indicate(boxB.meths["getTotal()"], color=C_STATIC, scale_factor=1.12),
                  Indicate(boxB.meths["bad()"], color=C_STATIC, scale_factor=1.12), run_time=0.8)

        # ── bad() 里的 count 是谁的？ ──
        self.begin("n5")
        self.cue("调用")
        call2 = code_text("Counter.bad()", size=25).move_to([1.75, 1.55, 0])
        self.play(FadeOut(cap), Write(call2), run_time=0.7)
        self.cue("一个")
        none = cn_text("（此时一个对象都没有）", size=22, color=DIM).move_to([3.55, -1.2, 0])
        self.play(FadeIn(none, shift=UP * 0.1), run_time=0.5)
        self.cue("就算")
        self.play(FadeOut(none), *[o.animate.set_opacity(1.0) for o in objs.values()], run_time=0.5)
        self.cue("它")
        fr_bad = Frame("bad()", w=3.0, color=ERR, fs=22, rows=[("body", "return <r>count</r>;")])
        fr_bad.move_to([1.75, 0.25, 0])
        self.play(FadeIn(fr_bad, shift=UP * 0.1), FadeOut(nothis), FadeOut(nt_a), run_time=0.6)
        qarr, qmarks = [], []
        srcs = {
            "c1": fr_bad.get_bottom() + LEFT * 0.40 + DOWN * 0.05,
            "c2": fr_bad.get_bottom() + DOWN * 0.05,
            "c3": fr_bad.get_bottom() + RIGHT * 0.25 + DOWN * 0.05,
        }
        qpos = {"c1": [1.00, -0.88, 0], "c2": [2.25, -1.06, 0], "c3": [5.55, -1.04, 0]}
        for n, o in objs.items():
            end = o.get_top() + UP * 0.06 + (LEFT * 0.35 if n == "c3" else ORIGIN)
            qarr.append(arrow(srcs[n], end, color=ERR, sw=2.2, tip=0.16))
            qmarks.append(cm_text("?", size=30, color=ERR).move_to(qpos[n]))
        for k, (a, qm) in enumerate(zip(qarr, qmarks)):
            self.cue(("c", k + 1))
            self.play(Create(a), FadeIn(qm, scale=0.6), run_time=0.4)
        xq = [cross(size=0.11, sw=4.0).move_to(o.value_mob("count").get_right() + RIGHT * 0.25)
              for o in objs.values()]
        self.play(*[Create(x) for x in xq], run_time=0.4)

        # ── 关键在于 this ──
        self.begin("n6")
        self.cue("this")
        self.play(FadeOut(call2), FadeOut(fr_bad),
                  *[FadeOut(a) for a in qarr], *[FadeOut(q) for q in qmarks],
                  *[FadeOut(x) for x in xq], run_time=0.5)
        this_chip, _ = rich("<c><B>this</B></c>", size=46, color=C_THIS)
        this_chip.move_to([1.75, 2.55, 0])
        self.pop(this_chip)
        self.cue("比如")
        call3 = code_text("c1.increment()", size=25).move_to([1.75, 1.85, 0])
        self.play(Write(call3), run_time=0.6)
        self.cue("increment")
        fr_inc = Frame("increment()", w=3.0, color=BLUE, fs=22,
                       rows=[("this", "<p>this</p> ="), ("body", "count++;")])
        fr_inc.move_to([1.75, 0.45, 0])
        self.play(FadeIn(fr_inc, shift=UP * 0.1), run_time=0.6)
        self.cue("把")
        c1tok, _ = rich("<B>c1</B>", size=24, font=FONT_CODE, color=obj_color("c1"))
        c1tok.move_to([call3.get_left()[0] + c1tok.width / 2, call3.get_center()[1], 0])
        row = fr_inc.rows["this"]
        c1slot = np.array([row.get_right()[0] + 0.1 + c1tok.width / 2, row.get_center()[1], 0])
        self.play(FadeIn(c1tok), run_time=0.2)
        self.play(c1tok.animate.move_to(c1slot), run_time=0.9)
        fr_inc.add(c1tok)
        self.cue(("this", 2))
        self.play(Indicate(row, color=C_THIS, scale_factor=1.15),
                  Indicate(c1tok, color=C_THIS, scale_factor=1.25), run_time=0.8)
        self.cue("进去")
        a_this = arrow(fr_inc.get_bottom() + LEFT * 0.55 + DOWN * 0.04,
                       objs["c1"].get_top() + UP * 0.05, color=obj_color("c1"))
        self.play(Create(a_this), run_time=0.4)
        self.play(pulse(a_this, color=obj_color("c1"), width=5.5, run_time=0.45), run_time=0.45)

        # ── count 其实就是 this.count ──
        self.begin("n6b")
        self.cue("count")
        self.play(Indicate(fr_inc.rows["body"], color=C_FUNC, scale_factor=1.15), run_time=0.5)
        self.cue("this")
        oldrow = fr_inc.rows["body"]
        dx = consolas_advance(22) * 5  # "this." 占 5 列
        newrow, _ = rich("<p>this</p>.count++;", size=22, font=FONT_CODE)
        newrow.move_to(oldrow, LEFT)  # this. 顶头，count++; 自然落在右侧 5 列处
        nmap = char_subs(newrow)
        pre = VGroup(*[g for g in nmap[:5] if g is not None])
        pre.set_opacity(0.0)
        self.play(oldrow.animate.shift(RIGHT * dx), run_time=0.4)  # 旧行让位
        fr_inc.remove(oldrow)
        fr_inc.add(newrow)
        fr_inc.rows["body"] = newrow
        pre.set_opacity(1.0)
        self.play(Write(pre), run_time=0.5)
        self.play(Indicate(newrow, color=C_THIS, scale_factor=1.08), run_time=0.5)
        self.play(Indicate(objs["c1"].value_mob("count"), color=obj_color("c1"), scale_factor=1.6),
                  run_time=0.5)

        # ── 静态方法没有 this ──
        self.begin("n7")
        self.cue("没有")
        xthis = cross(size=0.46, sw=6.0).move_to(this_chip)
        self.play(Create(xthis), this_chip.animate.set_color(DIM), run_time=0.5)
        self.play(FadeOut(call3), FadeOut(fr_inc), FadeOut(a_this), run_time=0.5)
        this_txt, _ = rich("<p>this</p> =", size=22, font=FONT_CODE)
        fr_bad2 = Frame("bad()", w=3.0, color=ERR, fs=22,
                        rows=[("this", VGroup(this_txt, cross(size=0.11, sw=4.0)).arrange(RIGHT, buff=0.14)),
                              ("body", "return <r>count</r>;", False)])
        fr_bad2.move_to([1.75, 0.95, 0])
        self.play(FadeIn(fr_bad2, shift=UP * 0.1), FadeIn(nothis), Create(nt_a), run_time=0.6)
        self.cue("实例")
        self.play(fr_bad2.reveal_anim("body"),
                  Indicate(cb.glyphs(9, *cb.find(9, "count")), color=ERR, scale_factor=1.4),
                  run_time=0.6)
        self.cue("无从")
        self.play(LaggedStart(*[Indicate(o.value_mob("count"), color=ERR, scale_factor=1.5)
                                for o in objs.values()], lag_ratio=0.3), run_time=1.0)
        self.cue("编译器")
        err = error_panel(["错误：无法从静态上下文中", "引用非静态变量 <c>count</c>"], fs=21, pad_y=0.14)
        err.next_to(cb, DOWN, buff=0.22)
        self.play(cb.animate.set_opacity(0.65), u1.animate.set_opacity(0.65), run_time=0.4)
        self.play(FadeIn(err, shift=UP * 0.1), run_time=0.7)
        self.cue("报错")
        self.play(Indicate(err, color=ERR, scale_factor=1.04), run_time=0.8)
        self.cue("运行")
        note = cn_text("编译期就拦住了，不用等到运行", size=21, color=DIM)
        note.next_to(err, DOWN, buff=0.16)
        self.play(FadeIn(note, shift=UP * 0.08), run_time=0.5)

        # ── 反过来：实例方法可以访问静态字段 ──
        self.begin("n8")
        self.cue("实例")
        self.play(FadeOut(err), FadeOut(note), FadeOut(fr_bad2), FadeOut(xthis),
                  FadeOut(this_chip), FadeOut(nothis), FadeOut(nt_a), run_time=0.5)
        self.play(FadeIn(fr_inc, shift=UP * 0.1), FadeIn(a_this), run_time=0.6)
        self.cue("访问")
        a_tot = arrow(fr_inc.get_top() + RIGHT * 0.65 + UP * 0.06,
                      [boxB.get_left()[0] - 0.07, boxB.value_mob("total").get_center()[1], 0],
                      color=C_STATIC)
        self.play(Create(a_tot), run_time=0.6)
        self.cue(("static", 2))
        self.play(pulse(a_tot, color=C_STATIC_HI, width=5.5, run_time=0.6),
                  Indicate(boxB.value_mob("total"), color=C_STATIC, scale_factor=1.6), run_time=0.65)
        self.cue("类")
        self.play(Indicate(VGroup(boxB.name, boxB.tag), color=C_STATIC, scale_factor=1.12),
                  run_time=0.7)

        # ── main 为什么必须是 static ──
        self.begin("n9")
        self.cue("入口")
        self.play(FadeOut(fr_inc), FadeOut(a_this), FadeOut(a_tot), FadeOut(u1), FadeOut(boxB),
                  *[FadeOut(o) for o in objs.values()], FadeOut(cb), run_time=0.6)
        cb2 = CodeBlock(self.MAIN, font_size=20, pad_x=0.34)
        put_ul(cb2, -6.85, 2.9)
        self.code_in(cb2, run_time=1.2)
        o_st = cb2.hl(1, *cb2.find(1, "static"), color=C_STATIC, opacity=0.22)
        o_main = cb2.outline(1, *cb2.find(1, "main"), color=C_STATIC)
        self.show_hl(o_st, run_time=0.3)
        self.play(Create(o_main), run_time=0.5)
        self.cue("static")
        self.play(Indicate(cb2.glyphs(1, *cb2.find(1, "static")), color=C_STATIC, scale_factor=1.6),
                  run_time=0.6)
        self.cue("JVM")
        jvm = badge("JVM 启动", TXT, size=26).move_to([3.85, 0.75, 0])
        self.pop(jvm)
        self.cue("启动")
        a_jvm = arrow(jvm.get_top() + UP * 0.06 + LEFT * 0.6,
                      [cb2.get_right()[0] + 0.14, cb2.line_center(1), 0], color=TXT)
        alab = code_text("Main.main(args)", size=24).move_to([3.65, 2.42, 0])
        self.play(Write(alab), Create(a_jvm), run_time=0.7)
        self.play(pulse(a_jvm, color=C_STATIC_HI, width=5.0, run_time=0.5), run_time=0.5)
        self.cue("一个")
        note2 = cn_text("此时还没有任何对象", size=24, color=DIM).move_to([3.85, -0.75, 0])
        nbox = dashed_box(note2.width + 0.7, 0.75, color=DIM2, dashes=36).move_to(note2)
        self.play(Create(nbox), FadeIn(note2), run_time=0.6)
        self.cue("类名")
        self.play(Indicate(VGroup(*[x for x in char_subs(alab)[:4] if x is not None]),
                           color=C_TYPE, scale_factor=1.4), run_time=0.7)

    # ═══════════════════════════ ⑤ 你早就用过 static ═══════════════════════════
    def part_everywhere(self):
        g = self.section(5, "你早就用过 static")
        self.shrink_header(g)

        # ── 第一行程序 ──
        self.begin("e1")
        hello = code_text('System.out.println("Hello, World!");', size=32).move_to([0, 0.8, 0])
        self.cue("第一行")
        self.play(Write(hello), run_time=1.0)
        self.cue("用")
        sysg = VGroup(*[x for x in char_subs(hello)[:10] if x is not None])
        hul = Underline(sysg, color=C_TYPE, buff=0.06, stroke_width=3)
        self.play(Create(hul), run_time=0.6)

        # ── 四张卡片 ──
        spec = [("Math.max(3, 5)", "静态方法", OK, [-3.55, 1.4]),
                ('Integer.parseInt("42")', "静态方法", OK, [3.55, 1.4]),
                ("System.out", "静态字段", C_STATIC, [-3.55, -0.2]),
                ("Math.PI", "静态常量", C_STATIC, [3.55, -0.2])]

        def make_card(s, tag, color, pos):
            w, h = 6.75, 1.1
            r = round_rect(w, h, stroke=EDGE, sw=1.6, fill=PANEL)
            c = code_text(s, size=24)
            c.move_to([-w / 2 + 0.32 + c.width / 2, 0.0, 0])
            b = badge(tag, color, size=21)
            b.move_to([w / 2 - 0.24 - b.width / 2, 0.0, 0])
            card = VGroup(r, c)
            card.move_to([pos[0], pos[1], 0.0])
            b.shift(card[0].get_center())
            card.code, card.badge = c, b
            name = s.split(".")[0]
            card.name_glyphs = VGroup(*[x for x in char_subs(c)[:len(name)] if x is not None])
            return card

        cards = [make_card(*sp) for sp in spec]
        self.begin("e2")
        self.cue("Math")
        self.play(FadeOut(hello), FadeOut(hul), FadeIn(cards[0], shift=UP * 0.1), run_time=0.6)
        self.cue("Integer")
        self.play(FadeIn(cards[1], shift=UP * 0.1), run_time=0.6)
        self.cue("System")
        self.play(FadeIn(cards[2], shift=UP * 0.1), run_time=0.6)
        self.cue(("Math", 2))
        self.play(FadeIn(cards[3], shift=UP * 0.1), run_time=0.6)
        self.cue("类名")
        uls = [Underline(cd.name_glyphs, color=C_TYPE, buff=0.08, stroke_width=3) for cd in cards]
        self.play(*[Create(u) for u in uls], run_time=0.7)
        self.cue("静态")
        for cd in cards[:2]:
            cd.add(cd.badge)
        self.play(*[FadeIn(cd.badge, scale=0.7) for cd in cards[:2]], run_time=0.6)
        self.cue("字段")
        for cd in cards[2:]:
            cd.add(cd.badge)
        self.play(*[FadeIn(cd.badge, scale=0.7) for cd in cards[2:]], run_time=0.6)

        # ── 什么时候该用：一个判断 ──
        self.begin("e3")
        self.cue("static")
        self.play(*[FadeOut(cd) for cd in cards], *[FadeOut(u) for u in uls], run_time=0.5)
        self.cue("问")
        q = serif_text("这段逻辑，需要用到某个对象的状态吗？", size=33)
        qb = round_rect(q.width + 0.8, q.height + 0.4, stroke=TXT, sw=2.0, fill=PANEL_2, radius=0.14)
        q.move_to(qb)
        qbox = VGroup(qb, q).move_to([0, 1.75, 0])
        self.play(FadeIn(qbox, shift=DOWN * 0.1), run_time=0.7)
        self.cue("需要")
        self.play(Indicate(q, color=C_STATIC, scale_factor=1.05), run_time=0.6)

        def branch(x, color, title, chips):
            box = round_rect(5.2, 1.75, stroke=color, sw=2.0, fill=PANEL, radius=0.16)
            box.move_to([x, -0.75, 0])
            t = serif_text(title, size=32, color=color)
            t.move_to([x, -0.3, 0])
            ch = [badge(c, TXT, size=21) for c in chips]
            row = VGroup(*ch).arrange(RIGHT, buff=0.22).move_to([x, -1.12, 0])
            return VGroup(box, t), row

        self.begin("e3b")
        self.cue("不需要")
        no_box, no_chips = branch(3.55, C_STATIC, "静态方法", ["计算", "转换", "创建实例"])
        arr_no = arrow(qbox.get_bottom() + RIGHT * 1.1 + DOWN * 0.05, [3.55, 0.15, 0], color=C_STATIC)
        lab_no, _ = rich("不需要", size=24, color=C_STATIC)
        lab_no.move_to([2.95, 1.02, 0])
        self.play(Create(arr_no), FadeIn(lab_no), FadeIn(no_box, shift=UP * 0.1), run_time=0.8)
        for chip, word in zip(no_chips, ["计算", "转换", "实例"]):
            self.cue(word)
            self.play(FadeIn(chip, shift=UP * 0.1), run_time=0.4)
        self.cue(("静态", 2))
        self.play(Indicate(no_box, color=C_STATIC, scale_factor=1.05), run_time=0.7)

        self.begin("e4")
        self.cue("读写")
        yes_box, yes_chips = branch(-3.55, BLUE, "实例方法", ["increment()", "this.count++"])
        arr_yes = arrow(qbox.get_bottom() + LEFT * 1.1 + DOWN * 0.05, [-3.55, 0.15, 0], color=BLUE)
        lab_yes, _ = rich("需要", size=24, color=BLUE)
        lab_yes.move_to([-2.95, 1.02, 0])
        self.play(Create(arr_yes), FadeIn(lab_yes), FadeIn(yes_box, shift=UP * 0.1), run_time=0.8)
        self.play(*[FadeIn(c, shift=UP * 0.1) for c in yes_chips], run_time=0.5)
        self.cue("实例方法")
        self.play(Indicate(yes_box, color=BLUE, scale_factor=1.05), run_time=0.7)

    # ═══════════════════════════ ⑥ 三个坑 ═══════════════════════════
    HIDE = ("class Animal {\n"
            "    static void hello() { ... }\n"
            "}\n"
            "\n"
            "class Dog extends Animal {\n"
            "    static void hello() { ... }\n"
            "}")
    CALL = ("Animal a = new Dog();\n"
            "a.hello();")

    def part_pitfalls(self):
        g = self.section(6, "三个常见的坑")
        self.shrink_header(g)

        # ── 坑 ①：可变的 static = 全局变量 ──
        self.begin("t1")
        title1 = serif_text("<o>坑 ①</o>　<c>static</c> + 可变状态 = 全局变量", size=34)
        title1.move_to([0, 2.85, 0])
        self.cue("第一")
        self.play(FadeIn(title1, shift=DOWN * 0.1), run_time=0.6)
        hub, _ = rich("<c><y>static</y></c> <c>int total = 3;</c>", size=30)
        hubr = round_rect(hub.width + 0.7, hub.height + 0.4, stroke=C_STATIC, sw=2.2, fill=PANEL,
                           radius=0.14)
        hub.move_to(hubr)
        hubbox = VGroup(hubr, hub).move_to([0, 0.35, 0])
        self.cue("static")
        self.play(FadeIn(hubbox, scale=0.8), run_time=0.6)
        self.cue("可变")
        self.play(Indicate(VGroup(*[x for x in char_subs(hub)[-1:] if x is not None]),
                           color=WARN, scale_factor=1.8), run_time=0.6)
        self.cue("全局")
        self.play(Indicate(title1, color=WARN, scale_factor=1.05), run_time=0.7)

        pos = {"main()": (-5.3, 2.0), "OrderService": (-5.55, 0.45), "UserDao": (-5.0, -1.2),
               "TimerTask": (-0.9, -2.05), "TestOrder": (5.0, -1.2), "Listener": (5.55, 0.45),
               "PayJob": (5.3, 2.0)}
        rw = {"main()": "写", "OrderService": "写", "UserDao": "读", "TimerTask": "写",
              "TestOrder": "读", "Listener": "写", "PayJob": "读"}
        tags, arrs, rwlabs = {}, {}, {}
        hc = hubbox.get_center()
        for n, (x, y) in pos.items():
            tags[n] = badge(n, DIM, size=22).move_to([x, y, 0])
            tc = tags[n].get_center()
            d = hc - tc
            du = d / np.linalg.norm(d)
            start, end = edge_point(tags[n], hc, pad=0.08), edge_point(hubbox, tc, pad=0.08)
            arrs[n] = arrow(start, end, color=DIM, sw=2.2, tip=0.16, buff=0.02)
            perp = np.array([-du[1], du[0], 0.0])
            if perp[1] < 0:
                perp = -perp
            rl, _ = rich(rw[n], size=20, color=DIM)
            rl.move_to((start + end) / 2 + perp * 0.24)
            rwlabs[n] = rl

        self.begin("t1b")
        self.cue("任何地方")
        self.play(*[FadeIn(t) for t in tags.values()], run_time=0.5)
        self.cue("读写")
        pairs = [a for n in pos for a in (Create(arrs[n]), FadeIn(rwlabs[n]))]
        self.play(LaggedStart(*pairs, lag_ratio=0.1), run_time=1.6)
        self.cue("耦合")
        recolor = []
        for n in pos:
            recolor += [tags[n][0].animate.set_stroke(WARN), tags[n][1].animate.set_color(WARN),
                        arrs[n].animate.set_color(WARN)]
        self.play(*recolor,
                  LaggedStart(*[pulse(arrs[n], color=ERR, width=5.0, run_time=0.65) for n in pos],
                              lag_ratio=0.08),
                  run_time=0.95)
        self.cue("单元")
        iso, _ = rich("难以隔离", size=22, color=ERR)
        iso.move_to([5.0, -2.05, 0])
        xc = cross(size=0.2).move_to([3.55, -1.2, 0])
        self.play(Indicate(tags["TestOrder"], color=ERR, scale_factor=1.1), Create(xc), FadeIn(iso),
                  run_time=0.8)

        # ── 坑 ②：多线程下的 total++ ──
        self.begin("t2")
        self.cue("二")
        self.wipe(keep_header=True, run_time=0.5)
        title2 = serif_text("<o>坑 ②</o>　多线程下的 <c>total++</c>", size=34)
        title2.move_to([0, 2.85, 0])
        self.play(FadeIn(title2, shift=DOWN * 0.1), run_time=0.6)
        big, _ = rich("<c>total++</c>", size=60, weight="BOLD")
        big.move_to([-5.2, 1.5, 0])
        self.cue("total")
        self.play(Write(big), run_time=0.7)
        chips = []
        for x, txt in [(-1.4, "① 读取 <c>total</c>"), (1.9, "② 加 1"), (5.0, "③ 写回 <c>total</c>")]:
            t, _ = rich(txt, size=26)
            r = round_rect(t.width + 0.5, t.height + 0.32, stroke=DIM, sw=1.8, fill=PANEL, radius=0.12)
            chips.append(VGroup(r, t.move_to(r)).move_to([x, 1.5, 0]))
        self.cue("实际上")
        self.play(Create(arrow(big.get_right() + RIGHT * 0.15, chips[0].get_left() + LEFT * 0.05,
                               color=WARN)), run_time=0.4)
        for ch, w in zip(chips, ["读取", "加", "写回"]):
            self.cue(w)
            self.play(FadeIn(ch, shift=LEFT * 0.1), run_time=0.4)
        self.play(Create(arrow(chips[0].get_right() + RIGHT * 0.05, chips[1].get_left() + LEFT * 0.05,
                               color=DIM)),
                  Create(arrow(chips[1].get_right() + RIGHT * 0.05, chips[2].get_left() + LEFT * 0.05,
                               color=DIM)), run_time=0.4)

        lanes = {"A": (-0.25, BLUE), "B": (-1.15, WARN)}

        def cell(k, col, text):
            t, _ = rich(text, size=22)
            r = round_rect(1.5, 0.62, stroke=lanes[k][1], sw=1.8, fill=PANEL, radius=0.1)
            return VGroup(r, t.move_to(r)).move_to([-4.55 + col * 1.72, lanes[k][0], 0])

        self.begin("t3")
        self.cue("线程")
        labs = []
        for k, (y, col) in lanes.items():
            t, _ = rich(f"线程 <B>{k}</B>", size=24, color=col)
            labs.append(t.move_to([-6.0, y, 0]))
        tot, _ = rich("<c>total</c>", size=26)
        tot.move_to([6.3, -0.25, 0])
        totv = cm_text("3", size=64).move_to([6.3, -1.0, 0])
        self.play(*[FadeIn(t) for t in labs], FadeIn(tot), GrowFromCenter(totv), run_time=0.6)
        cs = [cell("A", 0, "① 读到 3"), cell("B", 1, "① 读到 3"), cell("A", 2, "② 加 1"),
              cell("A", 3, "③ 写回 4"), cell("B", 4, "② 加 1"), cell("B", 5, "③ 写回 4")]
        self.cue("读到")
        self.play(FadeIn(cs[0], shift=LEFT * 0.1), run_time=0.4)
        self.cue("同")
        self.play(FadeIn(cs[1], shift=LEFT * 0.1), run_time=0.4)
        self.play(Indicate(VGroup(cs[0][1], cs[1][1]), color=WARN, scale_factor=1.12), run_time=0.6)
        self.cue("互相")
        self.play(FadeIn(cs[2], shift=LEFT * 0.1), FadeIn(cs[3], shift=LEFT * 0.1), run_time=0.5)
        newv = cm_text("4", size=64, color=C_STATIC).move_to(totv)
        self.play(Transform(totv, newv), run_time=0.35)
        totv.become(newv)
        self.play(totv.animate.set_color(TXT), run_time=0.3)
        self.cue("覆盖")
        self.play(FadeIn(cs[4], shift=LEFT * 0.1), FadeIn(cs[5], shift=LEFT * 0.1), run_time=0.5)
        xv = cross(size=0.17, sw=4.5).move_to(totv.get_center() + np.array([0.36, 0.34, 0.0]))
        self.play(totv.animate.set_color(ERR), Create(xv), run_time=0.7)
        self.cue("结果")
        exp, _ = rich("期望 <m>5</m>，实际 <r>4</r>", size=30)
        exp.move_to([3.0, -2.0, 0])
        self.play(FadeIn(exp, shift=UP * 0.1), run_time=0.5)
        self.cue("只")
        self.play(Indicate(exp, color=ERR, scale_factor=1.08), run_time=0.6)

        # ── 怎么用才安全 ──
        self.begin("t4")
        self.cue("所以")
        self.wipe(keep_header=True, run_time=0.5)

        def rule(x, code, color, label, icon):
            cb = CodeBlock(code, font_size=26)
            put_ul(cb, x - cb.width / 2, 1.65)
            lab, _ = rich(label, size=26, color=color)
            lab.move_to([x, -1.10, 0])
            ic = icon.move_to([x, -0.35, 0])
            return VGroup(cb, ic, lab)

        good = rule(-3.5, "static final int MAX = 100;", OK, "不可变常量：放心用", check(size=0.6, sw=8))
        bad = rule(3.5, "static int count;", WARN, "可变静态字段：非常谨慎", warn_icon(0.6))
        hint, _ = rich("需要线程安全时：<c>AtomicInteger</c>、加锁", size=22, color=DIM)
        hint.move_to([3.5, -1.75, 0])
        self.cue("常量")
        self.play(FadeIn(good), run_time=0.6)
        self.cue("final")
        self.play(Indicate(good[0].glyphs(0, *good[0].find(0, "final")), color=OK, scale_factor=1.5),
                  run_time=0.6)
        self.cue("可变")
        self.play(FadeIn(bad, shift=LEFT * 0.1), FadeIn(hint), run_time=0.6)
        self.cue("谨慎")
        self.play(Indicate(VGroup(bad[1], bad[2]), color=WARN, scale_factor=1.08), run_time=0.7)

        # ── 坑 ③：静态方法不能被重写 ──
        self.begin("t5")
        self.cue("三")
        self.wipe(keep_header=True, run_time=0.5)
        title3 = serif_text("<o>坑 ③</o>　静态方法不能被子类重写", size=34)
        title3.move_to([0, 2.85, 0])
        cb = CodeBlock(self.HIDE, font_size=23)
        put_ul(cb, -6.85, 2.25)
        self.play(FadeIn(title3, shift=DOWN * 0.1), run_time=0.6)
        self.code_in(cb, run_time=1.2)
        self.cue(("子类", 2))
        o_dog = cb.outline(5, *cb.find(5, "hello"), color=WARN)
        self.play(Create(o_dog), run_time=0.5)
        self.cue("藏")
        hid, _ = rich("隐藏（hiding）\n≠ 重写（override）", size=24, color=WARN, line_spacing=1.0)
        hid.move_to([3.3, -1.0, 0])
        ha = arrow(hid.get_left() + LEFT * 0.1,
                   [cb.get_right()[0] + 0.07, cb.line_center(5), 0], color=WARN, sw=2.2, tip=0.15)
        self.play(FadeIn(hid, shift=LEFT * 0.1), Create(ha), run_time=0.7)

        self.begin("t5b")
        cc = CodeBlock(self.CALL, font_size=24)
        put_ul(cc, 1.10, 2.15)
        self.play(FadeOut(hid), FadeOut(ha), run_time=0.4)
        self.code_in(cc, run_time=0.9)
        self.cue("调用")
        o_ani = cb.outline(1, *cb.find(1, "hello"), color=C_TYPE)
        arr = arrow([cc.get_left()[0] - 0.10, cc.line_center(1), 0],
                    [cb.get_right()[0] + 0.10, cb.line_center(1), 0], color=C_TYPE)
        self.play(Create(arr), Create(o_ani), run_time=0.5)
        self.play(pulse(arr, color=C_TYPE, width=5.5, run_time=0.5), run_time=0.5)
        self.cue(("父类", 2))
        out, _ = rich("输出：Animal 的版本", size=26, color=WARN)
        outr = round_rect(out.width + 1.1, out.height + 0.36, stroke=WARN, sw=1.8, fill=WARN,
                           fo=0.12, radius=0.12)
        out.move_to(outr.get_right() + LEFT * (0.25 + out.width / 2))
        wi = warn_icon(0.3).move_to([outr.get_left()[0] + 0.45, outr.get_center()[1], 0])
        outb = VGroup(outr, out, wi).move_to([cc.get_center()[0], 0.15, 0])
        self.play(FadeIn(outb, shift=UP * 0.1),
                  Indicate(cb.glyphs(1, *cb.find(1, "hello")), color=C_TYPE, scale_factor=1.3),
                  run_time=0.7)
        self.cue("多态")
        pt, _ = rich("对静态方法，多态并不生效", size=24, color=ERR)
        poly = VGroup(cross(size=0.17, sw=4.5), pt).arrange(RIGHT, buff=0.14)
        poly.move_to([cc.get_center()[0], -0.90, 0])
        self.play(FadeIn(poly, shift=UP * 0.1), run_time=0.5)

    # ═══════════════════════════ ⑦ 总结 ═══════════════════════════
    def part_summary(self):
        g = self.section(7, "总结")
        self.shrink_header(g)

        XL, XI, XS, W = -6.1, -4.1, 0.8, 4.9
        XR = XS + W
        rows = [("属于谁", "每个对象", "类本身"),
                ("有几份", "每 <c>new</c> 一次一份", "整个类只有一份"),
                ("何时存在", "<c>new</c> 之后", "对象出现之前"),
                ("怎么访问", "通过对象\n<c>c1.increment()</c>", "通过类名\n<c>Counter.getTotal()</c>"),
                ("能访问什么", "实例成员 + 静态成员", "只能访问静态成员"),
                ("this", "有", "没有")]
        heights, top = [0.6, 0.6, 0.6, 1.0, 0.6, 0.6], 2.6
        bounds = [top - 0.7]
        for h in heights:
            bounds.append(bounds[-1] - h)
        bot = bounds[-1]
        frame = VGroup(
            Line([XL, top, 0], [XR, top, 0], stroke_width=2.2, stroke_color=DIM),
            Line([XL, bot, 0], [XR, bot, 0], stroke_width=2.2, stroke_color=DIM),
            Line([XI, top, 0], [XI, bot, 0], stroke_width=1.2, stroke_color=EDGE),
            Line([XS, top, 0], [XS, bot, 0], stroke_width=1.2, stroke_color=EDGE),
            *[Line([XL, bounds[i], 0], [XR, bounds[i], 0], stroke_width=0.8, stroke_color=EDGE)
              for i in range(1, len(rows))],
        )
        head_i, _ = rich("<b>实例成员</b>　<k>不加 static</k>", size=28)
        head_i.move_to([XI + W / 2, top - 0.35, 0])
        head_s, _ = rich("<y>静态成员</y>　<k>static</k>", size=28)
        head_s.move_to([XS + W / 2, top - 0.35, 0])
        labels, cells_i, cells_s = [], [], []
        for i, r in enumerate(rows):
            y = (bounds[i] + bounds[i + 1]) / 2
            lab, _ = rich(r[0], size=24, color=DIM)
            lab.move_to([XL + 0.15 + lab.width / 2, y, 0])
            labels.append(lab)
            ci, _ = rich(r[1], size=24, line_spacing=0.95)
            ci.move_to([XI + W / 2, y, 0])
            cells_i.append(ci)
            cs_, _ = rich(r[2], size=24, line_spacing=0.95)
            cs_.move_to([XS + W / 2, y, 0])
            cells_s.append(cs_)

        self.begin("z1")
        self.play(Create(frame), FadeIn(head_i, shift=DOWN * 0.1), FadeIn(head_s, shift=DOWN * 0.1),
                  run_time=0.8)
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in labels], lag_ratio=0.15),
                  run_time=0.8)

        def put(i, col, run_time=0.45):
            self.play(FadeIn(col[i], shift=UP * 0.1), run_time=run_time)

        self.begin("z2")
        self.cue("属于")
        put(0, cells_i)
        self.cue("一份")
        put(1, cells_i)
        put(2, cells_i)
        self.cue("通过")
        put(3, cells_i)
        self.cue("都")
        put(4, cells_i)
        put(5, cells_i)

        self.begin("z3")
        self.cue("属于")
        put(0, cells_s)
        self.cue("只有")
        put(1, cells_s)
        self.cue("之前")
        put(2, cells_s)
        put(3, cells_s)
        self.cue("只能")
        put(4, cells_s)
        self.cue("没有")
        put(5, cells_s)

        # ── 一句话判断 ──
        table = VGroup(frame, head_i, head_s, *labels, *cells_i, *cells_s)
        self.begin("z4")
        self.cue("问")
        small = table.copy().scale(0.7, about_point=table.get_top())
        small.shift(UP * 0.5)
        self.play(Transform(table, small), run_time=0.9)
        mantra = serif_text("它需要依附于某个具体的对象吗？", size=42)
        mantra.move_to([-0.2, -0.92, 0])
        self.play(FadeIn(mantra, shift=UP * 0.15), run_time=0.7)
        self.cue("依附")
        self.play(Indicate(mantra, color=C_STATIC, scale_factor=1.04), run_time=0.8)
        self.cue("不需要")
        def chip(x, color, cond, member):
            txt = VGroup(rich(cond, size=24, color=color)[0], rich(member, size=24)[0])
            txt.arrange(RIGHT, buff=0.22).move_to([x, -1.90, 0])
            r = round_rect(txt.width + 0.7, 0.74, stroke=color, sw=2.0, fill=color, fo=0.1,
                            radius=0.12).move_to(txt)
            return VGroup(r, txt)

        chip_i = chip(-3.3, BLUE, "需要", "<b>实例成员</b>")
        chip_s = chip(3.3, C_STATIC, "不需要", "<y>静态成员</y>")
        self.play(GrowFromCenter(chip_i), GrowFromCenter(chip_s), run_time=0.7)
        self.cue("属于")
        self.play(Indicate(chip_s, color=C_STATIC, scale_factor=1.05), run_time=0.7)

        # ── 片尾 ──
        self.begin("z5")
        self.wipe(run_time=0.7)
        thanks = serif_text("感谢观看", size=74).move_to([0, 0.78, 0])
        end_rule = Line([-3.8, -0.02, 0], [3.8, -0.02, 0], stroke_width=1.6,
                        stroke_color=C_STATIC, stroke_opacity=0.55)
        motto = serif_text("属于对象 → 实例成员　　·　　属于类 → <c><y>static</y></c>",
                           size=30, color=DIM).move_to([0, -0.72, 0])
        self.play(Write(thanks), run_time=1.05)
        self.play(GrowFromCenter(end_rule), run_time=0.4)
        self.play(FadeIn(motto, shift=UP * 0.15),
                  pulse(end_rule, color=C_STATIC_HI, width=4.5, run_time=0.8), run_time=0.8)

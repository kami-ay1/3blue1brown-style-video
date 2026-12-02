# -*- coding: utf-8 -*-
"""讲解稿：按“一句话 = 一个 beat”拆分。

sub  : 字幕文本（`` ` `` 包裹的是代码片段，字幕里用等宽字体显示）
say  : 实际朗读的文本；不写则默认去掉反引号后朗读 sub。
       代码里的 `.` `++` `c1` 等朗读时容易走样，所以这些地方单独给出 say。
"""


def B(bid, sub, say=None, tail=None):
    if say is None:
        say = sub.replace("`", "").replace("\n", " ")
    return {"id": bid, "sub": sub, "say": say, "tail": tail}


VOICE = "zh-CN-YunxiNeural"
RATE = "-10%"

BEATS = [
    # ───────────── 片头 ─────────────
    B("intro_1", "今天我们来聊聊 Java 里的 `static` 关键字：\n静态字段和静态方法，到底「静态」在哪里？"),

    # ───────────── ① 从一个问题说起 ─────────────
    B("p1", "先看一个普通的类 `Counter`：\n它有一个实例字段 `count`，初始值是 0。",
      "先看一个普通的类 Counter，它有一个实例字段 count，初始值是零。"),
    B("p1b", "每调用一次 `increment()`，`count` 就加一。",
      "每调用一次 increment，count 就加一。"),
    B("p2", "现在用 `new` 创建三个对象：`c1`、`c2`、`c3`。\n注意，每个对象都有自己独立的一份 `count`。",
      "现在用 new 创建三个对象：c 一、c 二、c 三。注意，每个对象都有自己独立的一份 count。"),
    B("p3", "`c1.increment()` 调用两次，`c1` 的 `count` 变成 2；",
      "c 一点 increment 调用两次，c 一的 count 变成二；"),
    B("p4", "`c2` 调用一次，`count` 是 1；",
      "c 二调用一次，count 是一；"),
    B("p5", "`c3` 一次也没调用，`count` 仍然是 0。\n它们互不干扰。",
      "c 三一次也没调用，count 仍然是零。它们互不干扰。"),
    B("p6", "问题来了：如果想统计「一共创建了多少个 `Counter` 对象」，\n这个数字该放在哪里？"),
    B("p7", "放进 `c1` 里？不合适。它不属于某一个对象，\n而是属于 `Counter` 这个类，由所有对象共享。",
      "放进 c 一里？不合适。它不属于某一个对象，而是属于 Counter 这个类，由所有对象共享。"),

    # ───────────── ② 静态字段 ─────────────
    B("s1", "答案就是：用 `static` 来修饰这个字段。"),
    B("s2", "加上 `static` 之后，`total` 就不再属于任何一个对象，\n而是属于 `Counter` 这个类本身。"),
    B("s3", "无论创建多少个对象，`total` 在内存里都只有一份，\n所有对象共同使用它。"),
    B("s4", "所以，在构造方法里写 `total++`：\n每 `new` 一个对象，`total` 就加一。",
      "所以，在构造方法里写 total 加加：每 new 一个对象，total 就加一。"),
    B("s5", "三个对象创建完，`total` 等于 3。"),
    B("s6", "访问它的时候，推荐用类名：`Counter.total`。\n因为它本来就属于类。",
      "访问它的时候，推荐用类名：Counter 点 total。因为它本来就属于类。"),
    B("s7", "写成 `c1.total` 也能拿到同一个值，因为它们指向的是同一块内存。\n但这会让人误以为 `total` 属于 `c1`，所以编译器和 IDE 都会给出警告。",
      "写成 c 一点 total 也能拿到同一个值，因为它们指向的是同一块内存。但这会让人误以为 total 属于 c 一，所以编译器和 IDE 都会给出警告。"),

    # ───────────── ③ 内存视角 ─────────────
    B("m1", "从内存的角度看，会更清楚。对象住在堆里：\n每 `new` 一次，堆里就多一小块内存，装着这个对象的实例字段。",
      "从内存的角度看，会更清楚。对象住在堆里：每 new 一次，堆里就多一小块内存，装着这个对象的实例字段，比如 count。"),
    B("m1b", "顺便一提：方法代码也只有一份，存在类信息里。\n对象里装的是数据，而不是方法的副本。"),
    B("m2", "而静态字段跟着类走，\n存放在方法区里 `Counter` 的类信息中。"),
    B("m2b", "类第一次被使用时会完成初始化，静态字段从那时起就已经就位。\n而且，每个类只有一份。"),
    B("m3", "换句话说：静态字段在任何一个对象出现之前，就已经存在了。\n请记住这句话，它是理解静态方法的关键。"),

    # ───────────── ④ 静态方法 ─────────────
    B("n1", "接下来是静态方法。和静态字段一样，\n用 `static` 修饰的方法属于类，不属于对象。"),
    B("n2", "所以调用它不需要先 `new` 对象，\n直接用类名调用：`Counter.getTotal()`。",
      "所以调用它不需要先 new 对象，直接用类名调用：Counter 点 getTotal。"),
    B("n3", "但有一条非常重要的规则：\n静态方法不能直接访问实例字段，也不能使用 `this`。"),
    B("n4", "为什么？回忆一下刚才的结论：\n静态方法在对象存在之前，就已经可以调用了。"),
    B("n5", "调用 `Counter.bad()` 的时候，可能一个对象都还没有。\n就算有三个对象，它也不知道你说的 `count` 是谁的。",
      "调用 Counter 点 bad 的时候，可能一个对象都还没有。就算有三个对象，它也不知道你说的 count，是 c 一的、c 二的，还是 c 三的。"),
    B("n6", "关键在于 `this`。每次调用实例方法，比如 `c1.increment()`，\nJava 都会悄悄把 `c1` 作为参数 `this` 传进去。",
      "关键在于 this。每次调用实例方法，比如 c 一点 increment，Java 都会悄悄把 c 一，作为参数 this 传进去。"),
    B("n6b", "方法里的 `count`，其实就是 `this.count`。",
      "方法里的 count，其实就是 this 点 count。"),
    B("n7", "而静态方法没有 `this`。没有「当前对象」，实例字段自然就无从谈起。\n所以编译器直接报错，而不是等到运行时才出问题。"),
    B("n8", "反过来则完全没问题：实例方法可以随意访问静态字段，\n因为每个对象都知道自己的类。"),
    B("n9", "而 Java 程序的入口 `main` 之所以必须是 `static`，也是同样的道理：\nJVM 启动时一个对象都没有，只能通过类名来调用它。"),

    # ───────────── ⑤ 你早就用过 static ─────────────
    B("e1", "其实，从写第一行 Java 程序开始，\n你就一直在用静态成员。"),
    B("e2", "`Math.max`、`Integer.parseInt`，是用类名直接调用的静态方法；\n而 `System.out` 和 `Math.PI`，则是静态字段。",
      "Math 点 max、Integer 点 parseInt，是用类名直接调用的静态方法；而 System 点 out 和 Math 点 PI，则是静态字段。"),
    B("e3", "什么时候该用 `static`？\n问自己：这段逻辑，需要用到某个对象的状态吗？"),
    B("e3b", "如果不需要：它只是单纯地做一件事，比如计算、转换、创建实例，\n那就放心地做成静态方法。"),
    B("e4", "反过来，如果一个方法需要读写对象自己的数据，\n它就应该是实例方法。"),

    # ───────────── ⑥ 三个坑 ─────────────
    B("t1", "最后，提醒三个常见的坑。\n第一：`static` 加上可变的状态，本质上就是全局变量。"),
    B("t1b", "程序里任何地方都能读写它，代码之间悄悄耦合在一起，\n单元测试也很难隔离。"),
    B("t2", "第二，多线程。`total++` 看起来是一步，\n实际上是「读取、加一、写回」三步。",
      "第二，多线程。total 加加，看起来是一步，实际上是读取、加一、写回三步。"),
    B("t3", "两个线程同时执行，就可能读到同一个旧值，互相覆盖。\n两次自增，结果却只加了一。"),
    B("t4", "所以：不可变的常量，放心用 `static final`；\n可变的静态字段，要非常谨慎。"),
    B("t5", "第三：静态方法不能被子类重写。\n子类里写一个同名的静态方法，只是把它「藏」了起来。"),
    B("t5b", "用父类引用去调用，执行的仍然是父类的版本，\n多态对它并不生效。"),

    # ───────────── ⑦ 总结 ─────────────
    B("z1", "总结一下。"),
    B("z2", "实例成员属于对象：每 `new` 一次就有一份，通过对象来访问；\n实例成员和静态成员，它都能访问。"),
    B("z3", "静态成员属于类：整个类只有一份，在对象创建之前就已经存在。\n所以它只能访问静态成员，也没有 `this`。"),
    B("z4", "下次拿不准要不要加 `static`，就问自己一句：\n它需要依附于某个具体的对象吗？不需要，它就属于类。"),
    B("z5", "感谢观看。", tail=5.8),   # 片尾：大标题写完后停留约 3 秒
]

BEAT_ORDER = [b["id"] for b in BEATS]

# ───────────────────────── 单行字幕 ─────────────────────────
MAX_EM = 24          # 每行最多 24 个汉字宽度（英文/数字算半个）
PUNCT = "，。；：、？！,;:"


def em_width(s):
    s = s.replace("`", "")
    return sum(1.0 if ord(ch) > 0x2E7F else 0.5 for ch in s if not ch.isspace())


def split_line(line, limit=MAX_EM):
    """一行太长就在最接近中点的标点处拆开（标点留在前半句末尾）。"""
    line = line.strip()
    if em_width(line) <= limit:
        return [line]
    n = len(line)
    cuts = [i + 1 for i, ch in enumerate(line) if ch in PUNCT and 0 < i < n - 1]
    if not cuts:
        cuts = [i + 1 for i, ch in enumerate(line) if ch == " " and 0 < i < n - 1]
    if not cuts:
        cuts = [n // 2]
    inside_code = lambda i: line.count("`", 0, i) % 2 == 1  # 不在代码片段中间切
    cuts = [i for i in cuts if not inside_code(i)] or cuts
    best = min(cuts, key=lambda i: abs(em_width(line[:i]) - em_width(line) / 2))
    return split_line(line[:best], limit) + split_line(line[best:], limit)


TRAIL_PUNCT = "，。；：、？！,.;:?!"  # 视频字幕去掉每行末尾标点，保留句中停顿标点

for _b in BEATS:
    _b["units"] = [u.rstrip(TRAIL_PUNCT) for line in _b["sub"].split("\n") for u in split_line(line)]


def group_of(bid):
    """章节归属：id 的首字母（i 片头 / p 问题 / s 静态字段 / m 内存 / n 静态方法 / e 用法 / t 坑 / z 总结）。"""
    return bid[0]


def next_beat(bid):
    i = BEAT_ORDER.index(bid)
    return BEAT_ORDER[i + 1] if i + 1 < len(BEAT_ORDER) else None

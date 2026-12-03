# 第 1 期：Java 静态字段与静态方法

- 成片：[`output/JavaStatic_1080p30.mp4`](output/JavaStatic_1080p30.mp4)（1920×1080、30fps、6 分 50 秒）
- 字幕：[`output/JavaStatic_1080p30.srt`](output/JavaStatic_1080p30.srt)

一句话总结：**实例成员属于对象，静态成员属于类；静态方法没有 `this`，所以访问不了实例字段。**

想照着做下一期？流程已经整理成 skill：[3b1b-style-video-skill](https://github.com/kami-ay1/3b1b-style-video-skill)。

## 章节

| 时间 | 内容 |
|---|---|
| 0:00 | 片头 |
| 0:11 | ① 从一个问题说起：实例字段，每个对象各有一份 |
| 1:07 | ② 静态字段：属于类、整个类只有一份；推荐用类名访问 |
| 2:01 | ③ 换个角度看内存：栈、堆、方法区；static 在对象出现之前就已经就位 |
| 2:53 | ④ 静态方法：为什么访问不了实例字段（栈帧里有没有 `this`）；`main` 为什么必须是 static |
| 4:24 | ⑤ 你早就用过 static：`Math.max`、`Integer.parseInt`、`System.out`、`Math.PI`；什么时候该用 |
| 5:09 | ⑥ 三个坑：可变的 static 等于全局变量；多线程下 `total++` 的竞态；静态方法不能被重写 |
| 6:11 | ⑦ 总结：实例成员 vs 静态成员对比表，以及一句判断口诀 |

## 知识点

- `static` 字段属于类，在类初始化时分配，所有对象共享同一份
- `Counter.total` 与 `c1.total` 指向同一块内存，但应使用类名访问
- 对象在堆里，每 `new` 一次多一块；方法代码只有一份，存在类信息里
- 静态方法不能直接访问实例字段、不能使用 `this`
- 实例方法调用时会悄悄传入 `this`，方法里的 `count` 其实是 `this.count`
- 静态方法在对象存在之前就可以调用，所以 `main` 必须是 static
- `total++` 是"读取、加一、写回"三步，多线程下可能丢失更新
- 静态方法不能被子类重写，只会被隐藏，多态对它不生效

> 内存模型做了入门级简化：视频里说静态字段"每个类只有一份"，严格来说是每个类加载器各一份。

## 文件

| 文件 | 说明 |
|---|---|
| `script.py` | 讲解稿：48 句，每句的字幕、朗读文本、停留时长 |
| `scene.py` | 动画场景（8 个章节对应 `intro` 和 `part_*` 方法） |
| `audio/narration/` | 每句旁白的 mp3，以及带逐词时间戳的 json。入库后重新构建不需要联网 |
| `output/` | 成片和字幕 |
| `build/` | 构建中间文件，自动生成，不入库（背景音乐由 `kit/music.py` 在这里合成） |

## 修改后重新构建

在仓库根目录运行 `python build.py episodes/java-static`。

- **改讲解**：编辑 `script.py`。文本变了的句子会重新合成旁白，没变的不动；之后整期重新渲染以保持同步。
- **改动画**：编辑 `scene.py`。先用 `python build.py episodes/java-static --preview 2 --stop s4` 看静帧，再用 `--quality l --fps 10 --audit --no-music` 跑一遍低清全片做版式自检。
- **只改音乐音量**：`python build.py episodes/java-static --skip-render --music-db -30`，不用重新渲染。

# GPT龙娘 · 启动动画

一颗星落在水面，映入龙娘的眼睛。她抬头追随流星，向你伸出手，说出 “Welcome back.”。

![第 310、512 和 702 帧，分别是星光入眸、侧颜望星和伸手问候](tests/frames.jpg)

[下载有配乐版](https://github.com/ZHANG-JUNHAO-1/GPT-Longniang/releases/download/animation-v1/GPT-Longniang-With-Music.mp4)　·　[下载无配乐版](https://github.com/ZHANG-JUNHAO-1/GPT-Longniang/releases/download/animation-v1/GPT-Longniang-No-Music.mp4)　·　[下载完整制作工程](https://github.com/ZHANG-JUNHAO-1/GPT-Longniang/archive/refs/heads/main.zip)

两版采用相同的 944 帧画面，分辨率 2560 × 1440，60 fps，时长约 15.73 秒。**有配乐版**包含原创配乐、英文问候和音效。**无配乐版**保留英文问候和音效。两版均有中英字幕。

本项目为独立制作的非官方动画。桌面和聊天界面均为动画图层，侧栏文字为虚构示例。

## 从素材导出

下载上方的完整制作工程并解压。源码包含四段动态分镜、图层、音轨和合成代码。渲染过程不会下载模型、读取聊天窗口或使用已发布的 MP4。

在 Windows 上准备 Python 3.12 和支持 OpenGL 4.3 的显卡驱动。在解压后的项目根目录打开 PowerShell，依次运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe render.py verify
.\.venv\Scripts\python.exe render.py both
```

完成后打开 `out` 文件夹。两版共用一次画面渲染，随后分别混音。音轨为 48 kHz 双声道，视频为 H.264，色彩空间为 Rec.709。首次安装依赖后可离线渲染。FFmpeg 由 `imageio-ffmpeg` 提供。

| 想做什么 | 替换最后一条命令 |
| --- | --- |
| 只导出有配乐版 | `.\.venv\Scripts\python.exe render.py music` |
| 只导出无配乐版 | `.\.venv\Scripts\python.exe render.py no-music` |
| 只试听两版 WAV，无需显卡渲染 | `.\.venv\Scripts\python.exe render.py both --audio-only` |
| 预览第 876 帧的慢眨眼 | `.\.venv\Scripts\python.exe render.py --frame 876` |
| 把片尾龙娘的不透明度从 0.60 调到 0.70 | `.\.venv\Scripts\python.exe render.py both --opacity 0.70` |
| 画面已渲染，只改混音 | `.\.venv\Scripts\python.exe render.py both --remix --music-db -3 --voice-db 1 --effects-db -2` |

`--remix` 复用 `build/picture.mp4`。修改画面或字幕后，请去掉此选项重新渲染。同名输出会更新，建议先另存自己想保留的版本。

## 每个镜头在哪里改

帧号从 0 开始，表中包含起止两帧。各镜头之间的时间映射在 [timeline.py](animation/timeline.py)。

| 帧号 | 内容 | 主要源文件 |
| --- | --- | --- |
| 0–95 | 模拟桌面，鼠标双击 | [桌面与启动窗口](luma/launch.frag) |
| 96–181 | 星海、水纹和倒影 | [湖面](luma/lake.frag)、[粒子](luma/flock.vert) |
| 182–360 | 星光落入眼睛 | [摄影机轨迹](animation/reflection.py)、[镜头采样](luma/dolly.frag) |
| 361–467 | 掌心捧星 | [光点与构图](animation/editing.py)、[成像](luma/film.frag) |
| 468–617 | 2.5 秒侧颜 | [侧颜镜头](animation/profile_shot.py)、[采样位置](assets/takes/go.txt) |
| 618–737 | 回眸、伸手和英文问候 | [口型时间点](animation/quiet_direct.py)、[嘴唇绘制](luma/articulation.glsl) |
| 738–943 | 透明背景下的呼吸、眨眼和微光 | [上身骨架](animation/breath_rig.py)、[近景手掌](animation/breath_surfaces.py)、[界面合成](luma/enter.frag) |

四段 [动态分镜](assets/takes) 为已调色的 MKV 视频素材，包含眼睛、捧星、侧颜和伸手。渲染器在这些画面上计算镜头运动、光效、口型、慢眨眼和肩臂关节运动。更换分镜时请保留其尺寸、帧数和构图，或同步调整对应的跟踪点。工程从这些分镜开始，不含生成分镜的模型权重。

## 声音与字幕

| 独立音轨 | 用途 |
| --- | --- |
| [score.wav](assets/audio/score.wav) | 配乐，仅在有配乐版中读入 |
| [motion.wav](assets/audio/motion.wav) | 风声、水声、星光和动作音效 |
| [clicks.wav](assets/audio/clicks.wav) | 桌面双击和输入框点击 |
| [greeting.wav](assets/audio/greeting.wav) | 英文合成问候 “Welcome back.” |

[混音代码](animation/soundtrack.py) 负责问候时的音量变化、桌面音效和侧颜镜头的衔接。修改问候时可同时调整 [人声处理](animation/voice.py) 与口型关键帧。仅提供合成后的台词音频，不含私人声线配置。

已附带可直接渲染的 [界面图层](assets/scene)。如要修改中英字幕、侧栏示例或控件文字，请编辑 [interface.cjs](tools/interface.cjs)，在已装有 Node.js 的电脑上执行 `npm install` 和 `npm run layers`。项目优先读取 `build/scene` 的自定义图层，移走该目录即可恢复默认图层。字体采用 Microsoft YaHei、Segoe UI 和 Noto Sans SC。普通渲染无需 Node.js。

## 校验和许可

`render.py verify` 校验 26 个原始素材文件。修改素材后校验值会变化，不影响正常导出。运行 `.\.venv\Scripts\python.exe tests/check.py --videos` 可检查音轨分离、时长、帧率、眨眼曲线和两版视频画面是否一致。不同显卡和编码器可能产生小幅压缩差异，发布页保留原始定稿。

本项目的原创代码、文档和自制动画素材按 [MIT 许可](LICENSE) 开放。图标许可见 [Lucide](notices/lucide.txt)。第三方名称、商标和标志归各自权利人所有。项目与 OpenAI 无官方隶属或背书关系。

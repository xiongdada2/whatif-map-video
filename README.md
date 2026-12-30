<h1 align="center">假如……地图推演短视频</h1>

<p align="center"><b>简体中文</b> · <a href="README.en.md">English</a></p>

给它一个“假如……”的话题和一首歌，做出一条画面卡着鼓点走的地图推演短视频。

![示例片《假如全球海底光缆突然同时断了》](docs/images/demo.gif)

这是一套**工作流 + 工具包**：提示词和手册教 AI 怎么写故事、怎么分镜，程序负责画地图、对拍子、检查和出片。你在四个地方点头，其余的交给 AI。

> *Turn a "what if…" topic and a song into a beat-synced map animation. Prompts, docs and captions are in Chinese; see the [English README](README.en.md).*

**做出来的是：** 1080p 横屏成片、只有音效的无音乐版、竖版封面。全程只有字幕、画面、音乐和音效，没有旁白和配音。

**适合：**

- 想做地图类短视频，会用能运行命令的 AI 编程助手（Claude Code、Codex、Cursor 这一类）
- 会一点命令行，想自己写剧本、改画法

只能聊天、不能运行程序的 AI 只能帮你写大纲和分镜，出不了片。

## 三步跑起来

先装好 [Python](https://www.python.org/downloads/) 3.10 以上、[Node.js](https://nodejs.org/) 18 以上和 [ffmpeg](https://ffmpeg.org/download.html)。Windows 上命令有几处不一样，见[安装说明](docs/setup.md)。

**1. 下载，装依赖**

```bash
git clone https://github.com/xiongdada2/whatif-map-video.git
cd whatif-map-video
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
npm ci --ignore-scripts
```

**2. 生成地图底图，检查环境**（要联网，只用跑一次）

```bash
python kit.py setup
python kit.py doctor
```

**3. 做出示例片**

```bash
python kit.py preview example_cable   # 几十秒，看 examples/example_cable/build/overview.jpg
python kit.py all example_cable       # 几分钟，成片在 examples/example_cable/out/
```

## 交给 AI 用

用你的 AI 编程助手打开这个文件夹，跟它说：

> 读 AGENTS.md，照 prompts/00-full.md 做一条片子。话题：假如……

仓库里的 [AGENTS.md](AGENTS.md) 写清了每一步做什么、哪里必须停下来等你。话题留空，它会先给你十个挑。

```mermaid
flowchart LR
  A[话题] -->|你选| B[三个故事]
  B -->|你选| C[大纲、结尾<br>画面清单]
  M[分析音乐] --> C
  C -->|你点头| D[试画、分镜<br>看图返工]
  D -->|你点头| E[渲染、混音<br>检查、封面]
  E --> F[你来发布]
```

想一步一步来，用 [prompts](prompts) 里的分步提示词。

## 换成自己的歌

把歌放进 `music/`，重新分析，镜头会自动排到新歌的拍子上：

```bash
python kit.py analyze 你的项目名 music/你的歌.m4a
```

- **适合：** 鼓点清楚、速度不变的歌，四拍子、三拍子都行。中途变速或没有鼓点的，程序会停下来说明原因。
- **段落不同：** 新歌的爆点位置不一样，程序会告诉你哪几段对不上，剧情要重新分配。
- **版权自己负责：** 仓库只带一段程序合成的示例音乐。用别人的歌，请先确认你有权用。发布时更稳妥的办法，是上传无音乐版，再在平台的曲库里加歌。

## 中国地图

- 台湾、南海诸岛、断续线、钓鱼岛、藏南默认按国家标准画法画好，对照过自然资源部监制的标准地图。归属记错，或者被字幕、卡片盖住，程序会停下。
- **画出来的地图没有审图号**，不等于经过审核的地图。公开发布前，请自己对照[标准地图服务网站](http://bzdt.ch.mnr.gov.cn/)再核对一遍，平台仍可能不通过。
- 请不要关掉或改掉这些检查，再把片子发到中国的平台。

## 已知的限制

- 只在 Ubuntu 24.04 上从头跑通过。Windows 和 macOS 没有试过。
- 程序听不到声音。卡点、爆音能量出来，音效好不好听要你自己听。
- 检查只能查出空镜头、互相压住、对不上拍子这类问题。故事好不好、画得像不像，要人看。
- 现成的画面不多，每条片子最关键的几下多半要让 AI 现画，画得怎么样看它的本事。

## 文件夹

| 位置 | 是什么 |
|---|---|
| [prompts](prompts) | 一条总提示词，八条分步提示词 |
| [docs](docs) | [工作流手册](docs/workflow.md)、[剧本写法](docs/script-guide.md)、[交付检查清单](docs/checklist.md)、[好坏对照](docs/good-vs-flat.md)、[安装说明](docs/setup.md) |
| [examples](examples) | 90 秒完整示例，和三个自己画的部件 |
| `engine`、`kit.py` | 程序 |
| [projects](projects) | 你的片子放这里，不会被提交 |

## 许可

代码、提示词、文档和示例音乐用 [MIT](LICENSE) 许可。**MIT 不覆盖第三方的数据、字体和程序库**，它们各按自己的许可，其中断续线和岛礁数据的上游来源不够清楚，商用前请自己核实，详见 [NOTICE.md](NOTICE.md)。

想参与请看 [CONTRIBUTING.md](CONTRIBUTING.md)，改过什么见 [CHANGELOG.md](CHANGELOG.md)。

交流社区：[LINUX DO](https://linux.do)

# 给 AI 编程助手的说明

This repo turns a "what if…" topic and a song into a beat-synced map animation for Chinese short-video platforms. Work step by step and **stop for the user's explicit approval at the four gates below**. All captions, prompts and docs are in Chinese; keep them in Chinese.

## 先做什么

1. 按 [README.md](README.md) 装好依赖，跑 `python kit.py setup`，再跑 `python kit.py doctor`，说“环境没问题”才往下。
2. 读 [docs/workflow.md](docs/workflow.md)、[docs/script-guide.md](docs/script-guide.md)、[docs/checklist.md](docs/checklist.md)、[docs/good-vs-flat.md](docs/good-vs-flat.md)。
3. 用户要做一条片子，就照 [prompts/00-full.md](prompts/00-full.md) 从头做到尾。只做其中一步，用 `prompts/` 里对应的那一条。

## 每一步，和必须停下的四个地方

| 步 | 做什么 | 命令 | 停下等用户 |
|---|---|---|---|
| 1 | 给话题 | | **停：用户选定话题** |
| 2 | 写三个故事 | `python kit.py story 项目` | **停：用户选定故事** |
| 3 | 分析音乐 | `python kit.py analyze 项目 music/歌.m4a` | |
| 4 | 大纲、结尾、画面清单 | `python kit.py look 项目` | **停：用户同意大纲和结尾** |
| 5 | 自己画的先试画，再写剧本，看图返工至少三遍 | `try`、`script`、`preview`、`board` | **停：用户同意分镜** |
| 6 | 渲染、混音、检查、封面 | `python kit.py all 项目` | |

- 用户明确说“可以”“就这个”“开做”才算同意。没回复、只说“不错”、只提意见，都不算。
- `story.js` 里的 `chosen` 和 `said` 只能在用户说了以后填，`said` 抄用户的原话。**不许替用户填。**
- 分镜没同意，不许跑 `render` 和 `all`。跑示例 `example_cable` 不受这条限制。

## 不许做的

- 不改 `engine/data`，不改 `engine/js/geocheck.js` 和 `engine/js/build-geo.js` 来绕过检查，不写 `chinaLine:'off'`。显示“中国地图数据：不合格”就停下告诉用户。
- 不为了过检查乱写 `thin`、`over`、`draws`、`does`、`black` 的理由。
- 不替中国官方编台词，不出现真实在世的政治人物。细则在 [docs/workflow.md](docs/workflow.md) 的“涉及中国时”。
- 不把用户的歌、成片、`build/`、`out/` 提交到 git。
- 不替用户发布，不登录账号，不花钱。

## 东西在哪

| 位置 | 是什么 |
|---|---|
| `kit.py` | 总入口，`python kit.py` 列出所有命令 |
| `engine/js` | 地图、部件、排版、渲染、封面 |
| `engine/py` | 音乐分析、混音、检查、下载底图、合成示例音乐 |
| `prompts/` | 一条总提示词，八条分步提示词 |
| `docs/` | 手册、剧本写法、检查清单、好坏对照、安装说明 |
| `examples/example_cable` | 完整示例，90 秒 |
| `examples/example_parts` | 三个自己画的部件，每一步有注释 |
| `projects/` | 用户的片子放这里，不进 git |

改了程序，跑 `python kit.py script example_cable` 和 `python tests/smoke.py`，都要通过。

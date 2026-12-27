# 安装说明

三步命令在 [README](../README.md)，这里是细节。

## 要装什么

| 项目 | 要求 | 实际测试用的版本 |
|---|---|---|
| Python | 3.10 以上 | 3.13 |
| Node.js | 18 以上，建议 22 | 22.24 |
| ffmpeg 和 ffprobe | 带 libx264 | 6.1.1 |
| 系统 | Windows / macOS / Linux | 只在 Ubuntu 24.04（64 位）上测过 |
| 显卡 | 不需要 | 没用 |

占用：依赖约 540 MB；3 分钟的片子，中间文件请留 1.5 GB。4 核电脑上，90 秒示例片从头做到尾约 4 到 8 分钟。

## 会访问的网址

- `registry.npmjs.org`：装 Node 依赖，`setup` 下载地图数据
- `pypi.org`、`files.pythonhosted.org`：装 Python 依赖
- `s3.amazonaws.com/elevation-tiles-prod`：只有运行 `region` 下载近景地形时才用

装好、跑过 `setup` 以后，除了 `region`，其他步骤都不用联网。

**网络慢可以换镜像：**

```
npm ci --ignore-scripts --registry=https://registry.npmmirror.com
NPM_REGISTRY=https://registry.npmmirror.com python kit.py setup
```

`setup` 会核对每个文件的校验码，换镜像也一样查。

## Windows 上不一样的地方

下面这些是按程序写法整理的，**没有在 Windows 上实际跑过**。第一次用请先跑 `doctor` 和示例片，出错了欢迎提 issue。

- 安装 Python 时勾选加入 PATH。ffmpeg 解压后，要把它的 `bin` 文件夹加进 PATH，重新打开命令行才生效。
- 命令写 `python` 或 `py`，不写 `python3`。启用虚拟环境用 `.venv\Scripts\activate`。PowerShell 不让运行脚本时，改用“命令提示符”窗口。
- 换镜像时，先单独运行 `set NPM_REGISTRY=https://registry.npmmirror.com`，再跑 `python kit.py setup`。
- 不需要 bash，也不需要 WSL。
- 文件夹放在短一点的路径下，例如 `D:\mapvideo`。
- 命令行里中文显示成乱码时，先运行 `chcp 65001`。

## 做一条新片子的命令

项目名用英文或拼音。每一步讲什么、哪里要停下来，见[工作流手册](workflow.md)。

```
python kit.py story   项目名                 写三个故事
python kit.py analyze 项目名 music/歌.m4a     分析音乐
python kit.py look    项目名                 画面清单
python kit.py try     项目名                 自己画的部件单独试画
python kit.py script  项目名                 检查剧本
python kit.py preview 项目名                 出图，放大看，改
python kit.py board   项目名                 合成要交的分镜，在 build/handoff
python kit.py all     项目名                 渲染、混音、编码、检查、封面，结果在 out
```

<h1 align="center">What-if Map Video</h1>

<p align="center"><a href="README.md">简体中文</a> · <b>English</b></p>

Give it a "what if…" topic and a song, and get a short map animation whose cuts and events land on the beat.

![Sample film: what if every undersea cable were cut at once](docs/images/demo.gif)

This is a **workflow plus a toolkit**. The prompts and docs teach an AI assistant how to write the story and the storyboard. The code draws the maps, finds the beat, checks the result and renders the film. You approve at four points, and the AI does the rest.

**You get:** a 1080p landscape film, a version with sound effects only, and a vertical cover. There are captions, pictures, music and sound effects, and no narration.

**Language:** it was made for Chinese short-video platforms. The prompts, docs, captions and program messages are all in Chinese, and the fonts and checks assume Chinese captions. An AI assistant that reads Chinese can still run it for you.

**It suits you if:**

- you want to make map-style short videos with an AI coding assistant that can run commands (Claude Code, Codex, Cursor and the like), or
- you know a little command line and want to write scripts or draw your own animated parts.

A chat-only AI can help with the outline and storyboard, but it can't render the film.

## Get it running

Install [Python](https://www.python.org/downloads/) 3.10+, [Node.js](https://nodejs.org/) 18+ and [ffmpeg](https://ffmpeg.org/download.html) with libx264 first. On Windows, use `python` or `py` instead of `python3`, and activate with `.venv\Scripts\activate`.

**1. Download it and install the dependencies**

```bash
git clone https://github.com/xiongdada2/whatif-map-video.git
cd whatif-map-video
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
npm ci --ignore-scripts
```

**2. Build the base map and check your setup** (needs a connection, only once)

```bash
python kit.py setup
python kit.py doctor
```

**3. Make the sample film**

```bash
python kit.py preview example_cable   # under a minute; see examples/example_cable/build/overview.jpg
python kit.py all example_cable       # a few minutes; the film is in examples/example_cable/out/
```

## Hand it to an AI

Open this folder in your AI coding assistant and tell it:

> Read AGENTS.md and make a film by following prompts/00-full.md. Topic: 假如…… (what if…)

[AGENTS.md](AGENTS.md) spells out each step and where the assistant must stop and wait for you. Leave the topic empty and it offers ten to pick from.

```mermaid
flowchart LR
  A[Topic] -->|you pick| B[Three stories]
  B -->|you pick| C[Outline, ending,<br>picture list]
  M[Music analysis] --> C
  C -->|you approve| D[Test drawings,<br>storyboard, revisions]
  D -->|you approve| E[Render, mix,<br>checks, cover]
  E --> F[You publish]
```

The step-by-step prompts are in [prompts](prompts).

## Use your own song

Put the song in `music/` and analyze it again. The shots move to the new beat by themselves:

```bash
python kit.py analyze your_project music/your_song.m4a
```

- **What works:** songs with clear drums and a steady tempo, in 4/4 or 3/4. If the tempo drifts or there are no drums, the program stops and says why.
- **Different structure:** when the new song's sections don't match the script, the program lists them, and the story has to be laid out again.
- **Rights are yours to clear:** the repo ships only a synthesized demo track. Make sure you may use any other song. A safer way to publish is to upload the version without music and add the song from the platform's own library.

## Maps of China

- The maps follow the official Chinese standard, because the films are meant for platforms in mainland China. They were compared with the standard map issued under China's Ministry of Natural Resources. The program stops if a listed area is assigned to another country, or if captions or cards cover it.
- **The generated maps carry no official map approval number (审图号).** Check them against the [official standard maps](http://bzdt.ch.mnr.gov.cn/) before you publish in China. A platform may still reject them.
- Please don't switch these checks off and then publish to platforms in China.
- Some areas outside China are drawn in a neutral color or left unlabeled where the Chinese rules ask for it.

## Known limits

- It has been run from scratch only on Ubuntu 24.04. Windows and macOS are untested.
- The program can't hear. It measures sync and clipping, but you have to judge how the sound effects feel.
- The checks catch empty shots, overlaps and missed beats. Whether the story is good or a drawing is clear takes a person.
- There are only so many ready-made parts. The key moments of each film usually have to be drawn by the AI, and the quality depends on it.

## Folders

| Where | What |
|---|---|
| [prompts](prompts) | One full prompt and eight step-by-step ones |
| [docs](docs) | [Workflow](docs/workflow.md), [script guide](docs/script-guide.md), [delivery checklist](docs/checklist.md), [good vs. flat storyboards](docs/good-vs-flat.md), [setup](docs/setup.md) |
| [examples](examples) | A complete 90-second sample, and three hand-drawn animated parts |
| `engine`, `kit.py` | The code |
| [projects](projects) | Your films go here and are never committed |

## License

The code, prompts, docs and demo track are under the [MIT license](LICENSE). **MIT does not cover the third-party data, fonts and libraries**, which keep their own licenses. The upstream source of the South China Sea line and reef data is not fully clear, so check it yourself before commercial use. Details are in [NOTICE.md](NOTICE.md) (Chinese).

To take part, see [CONTRIBUTING.md](CONTRIBUTING.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md). Both are in Chinese, and issues in English are welcome.

Community: [LINUX DO](https://linux.do)

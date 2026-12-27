#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总入口。每一步一条命令，Windows / macOS / Linux 相同（Windows 上 python3 写成 python 或 py）：
  python kit.py setup                       生成地图底图，装好以后跑一次（要联网）
  python kit.py doctor                      检查环境
  python kit.py story   项目                 故事卡：三个故事、打分，给用户挑（没有就先写一份空表）
  python kit.py look    项目                 画面清单：每镜要看到什么、怎么动、包里有还是自己画（没有就先写一份空表）
  python kit.py try     项目 [部件名]         单独试画自己画的部件，前、中、后三张大图，存在项目的 tryout/
  python kit.py analyze 项目 歌曲文件 [选项]   音乐分析 -> music.json（选项见 engine/py/analyze.py）
  python kit.py layout  项目                 剧本排到音乐上，打印每一镜的秒数
  python kit.py script  项目                 渲染前检查：字幕、画面、地图占比、叠压、常识、地名
  python kit.py preview 项目                 看图返工用：全片缩略图 build/overview.jpg，每镜前中后三张的大图 build/review/
  python kit.py board   项目                 交分镜：重新检查、出图，合成 build/handoff/，有不合格就不出
  python kit.py still   项目 镜号 拍          单张大图 build/still.jpg
  python kit.py china   项目                 有中国、南海的镜头各导出头、中、尾三张大图和总览，供逐镜核对
  python kit.py region  项目 西 南 东 北 [级别] 近景高清地形和 1:1000 万国界（要联网；剧本没写也能先跑）
  python kit.py render  项目 [--from 秒 --to 秒] [--shots 3,7] [--jobs 4]
  python kit.py mix     项目                 混音
  python kit.py encode  项目                 两遍编码，成片和无音乐版都小于 30 MB
  python kit.py check   项目                 成片检查
  python kit.py cover   项目                 竖版封面
  python kit.py all     项目                 从 layout 一直跑到 cover（要先 analyze）"""
import sys, os, re, subprocess, json, shutil, time, glob
ROOT = os.path.dirname(os.path.abspath(__file__)); JS = os.path.join(ROOT, 'engine', 'js'); PY = os.path.join(ROOT, 'engine', 'py'); W = os.name == 'nt'
os.environ['PYTHONIOENCODING'] = 'utf-8'
try: sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
except Exception: pass

def run(cmd, soft=False):
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode and not soft: sys.exit(r.returncode)
    return r.returncode
node = lambda f, *a: ['node', '--max-old-space-size=4096', os.path.join(JS, f), *map(str, a)]
py = lambda f, *a: [sys.executable, os.path.join(PY, f), *map(str, a)]
def proj(n, new=False):
    if new and re.fullmatch(r'[\w\-]+', n) and not os.path.isdir(os.path.join(ROOT, 'examples', n)): os.makedirs(os.path.join(ROOT, 'projects', n), exist_ok=True)
    for d in (n, os.path.join('projects', n), os.path.join(ROOT, 'projects', n), os.path.join(ROOT, 'examples', n)):
        if os.path.isdir(d): return os.path.abspath(d)
    sys.exit('找不到项目：%s（projects/ 或 examples/ 下面要有这个文件夹，里面有 script.js）' % n)
B = lambda p, *a: os.path.join(p, 'build', *a)
def tl(p): return json.load(open(B(p, 'timeline.json'), encoding='utf-8'))
def cfg(p): return json.load(open(os.path.join(p, 'music.json'), encoding='utf-8'))
def song(p):
    f = cfg(p).get('path', ''); f = f if os.path.isabs(f) else os.path.join(ROOT, f)
    return f if os.path.exists(f) else sys.exit('找不到歌曲文件：%s，请重新 analyze' % f)

def map_state():
    sys.path.insert(0, PY); import fetch_map; return fetch_map.state()

def doctor():
    good = True
    def t(name, cmd, need=None):
        nonlocal good
        try: v = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, encoding='utf-8', errors='replace'); o = (v.stdout or v.stderr).strip().splitlines()[0] if v.returncode == 0 else None
        except Exception: o = None
        if o is None: good = False
        print(('  有   ' if o else '  缺少 ') + name + ('：' + o[:70] if o else ''))
    t('node（要 18 以上）', ['node', '-v']); t('ffmpeg', ['ffmpeg', '-version']); t('ffprobe', ['ffprobe', '-version'])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True, encoding='utf-8', errors='replace') if shutil.which('ffmpeg') else None; x = bool(r and 'libx264' in r.stdout); good &= x; print(('  有   ' if x else '  缺少 ') + 'ffmpeg 的 libx264 编码器')
    for m in ('numpy', 'scipy', 'PIL'):
        try: v = __import__(m); print('  有   python 库 %s %s' % (m, v.__version__))
        except Exception: good = False; print('  缺少 python 库 %s（python -m pip install -r requirements.txt）' % m)
    t('node 依赖（npm install --ignore-scripts）', ['node', '-e', "require('./engine/js/lib.js');console.log('字体、画图、国旗都能读')"])
    m = map_state(); good &= m == 'ok'; print({'ok': '  有   地图底图，校验码对得上', 'none': '  缺少 地图底图（python kit.py setup）', 'bad': '  不对 地图底图和核对过的那一份不一样，删掉 engine/data/world.json 再跑 python kit.py setup'}[m])
    free = shutil.disk_usage(ROOT).free / 1e9; print('  磁盘剩余 %.1f GB（一条 3 分钟的片子中间文件约 1.5 GB）' % free); print('环境%s' % ('没问题' if good else '还不完整，请按上面“缺少”的几项补齐')); return 0 if good else 1

def render(p, a):
    T = tl(p); fps, N = T['fps'], T['frames']; R = []
    get = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if '--shots' in a:
        for n in get('--shots').split(','): s = T['shots'][int(n) - 1]; R.append((max(0, int(s['start'] * fps) - 1), min(N, int(s['end'] * fps) + 2)))
    else: R.append((int(float(get('--from', 0)) * fps), min(N, int(float(get('--to', 1e9)) * fps))))
    d = B(p, 'fr'); os.makedirs(d, exist_ok=True)
    if len(R) == 1 and R[0] == (0, N): [os.remove(f) for f in glob.glob(os.path.join(glob.escape(d), '*.jpg'))]
    j = int(get('--jobs', max(1, min(8, (os.cpu_count() or 2))))); t0 = time.time()
    for A, Z in R:
        P = [subprocess.Popen(node('render.js', p, 'seq', i, j, A, Z, d), cwd=ROOT) for i in range(j)]
        if any([q.wait() for q in P]): sys.exit('渲染出错，见上面的提示')
    n = sum(z - a for a, z in R); dt = time.time() - t0; print('渲染 %d 帧，%.0f 秒，每秒 %.1f 帧（%d 个进程）' % (n, dt, n / dt, j))

def decode(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', song(p), '-ac', '2', '-ar', '48000', '-c:a', 'pcm_f32le', B(p, 'song.wav')])
    if r.returncode: sys.exit('歌曲解码失败')

def encode(p, limit=29.0):
    T = tl(p); d = B(p, 'fr'); have = len(glob.glob(os.path.join(glob.escape(d), '*.jpg'))); 
    if have < T['frames']: sys.exit('帧不全：有 %d，应有 %d，请先 render' % (have, T['frames']))
    out = os.path.join(p, 'out'); os.makedirs(out, exist_ok=True); D = T['end']; ab = 192; vb = min(6000, int((limit * 8000 / D - ab) * .955)); inp = ['-framerate', str(T['fps']), '-i', os.path.join(d, '%06d.jpg'), '-frames:v', str(T['frames'])]; null = 'NUL' if W else '/dev/null'
    for t in range(4):
        V = ['-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-b:v', '%dk' % vb, '-maxrate', '%dk' % (vb * 3), '-bufsize', '%dk' % (vb * 6), '-aq-mode', '3', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', str(T['fps'] * 2), '-passlogfile', B(p, 'x264')]
        run(['ffmpeg', '-v', 'error', '-y', *inp, *V, '-pass', '1', '-an', '-f', 'null', null]); run(['ffmpeg', '-v', 'error', '-y', *inp, *V, '-pass', '2', '-an', B(p, 'v.mp4')]); mb = os.path.getsize(B(p, 'v.mp4')) / 1e6
        if mb + ab * D / 8000 < limit + .8: break
        vb = int(vb * .93)
    import numpy as np
    for wav, name, br in (('mix.wav', 'final.mp4', ab), ('sfx.wav', 'no-music.mp4', 160)):
        for vol in (1, .93, .87, .8, .72, .65):         # AAC 编码后峰值会变高，超过满刻度就降一点再来
            run(['ffmpeg', '-v', 'error', '-y', '-i', B(p, wav), '-af', 'volume=%g' % vol, '-c:a', 'aac', '-b:a', '%dk' % br, '-cutoff', '18000', B(p, 'a.m4a')]); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', B(p, 'a.m4a'), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
            if abs(x).max() < .985: break
        f = os.path.join(out, name); run(['ffmpeg', '-v', 'error', '-y', '-i', B(p, 'v.mp4'), '-i', B(p, 'a.m4a'), '-c', 'copy', '-movflags', '+faststart', f]); print('out/%s  %.1f MB（视频码率 %dk，音量系数 %g）' % (name, os.path.getsize(f) / 1e6, vb, vol))

def sheet(p):
    """preview：记下这是第几遍，图上印检查结果。同一版重复跑不算新的一遍"""
    T = tl(p); f = os.path.join(p, 'review-log.json'); G = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    if not G or G[-1]['sha'] != T['sha']: G.append({'n': len(G) + 1, 'sha': T['sha'], 'time': time.strftime('%Y-%m-%d %H:%M')}); json.dump(G, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    c = {}; x = B(p, 'check.json')
    if os.path.exists(x): c = json.load(open(x, encoding='utf-8'))
    s = '检查：没有对这一版跑过 script' if c.get('sha') != T['sha'] else '检查：合格，注意 %d 项' % c['warn'] if not c['bad'] else '检查：不合格 %d 项，不能交' % len(c['bad'])
    d = B(p, 'review'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); run(node('render.js', p, 'overview', B(p, 'overview.jpg'), '第 %d 版　%s' % (G[-1]['n'], s), 'bad' if '不合格' in s or '没有' in s else 'ok')); run(node('render.js', p, 'pages', d))
    print('第 %d 版。build/overview.jpg 是总览；放大看 build/review/ 里每一张，每镜前、中、后三个时刻。看到的问题写进剧本 rounds' % G[-1]['n'])

def tryout(p, names):
    """单独试画 parts.js 里的部件，记下画的是哪一版、三张图差多少"""
    r = subprocess.run(['node', '-e', "const Y=require(process.argv[1]);const p=process.argv[2],f=require('path').join(p,'script.js');let S={};try{S=require(f)}catch{}process.stdout.write(Object.keys(Y.parts(p,S)).join(' '))", os.path.join(JS, 'layout.js'), p], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: sys.exit('【停止】parts.js 读不了：\n' + r.stderr.strip()[:600])
    A = r.stdout.split(); d = os.path.join(p, 'tryout'); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'log.json'); G = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; bad = 0
    if not A: sys.exit('还没有自己画的部件。先在项目文件夹里写 parts.js，写法照 examples/example_parts/parts.js')
    for n in names or A:
        if n not in A: sys.exit('parts.js 里没有“%s”，现在有：%s' % (n, '、'.join(A)))
        q = subprocess.run(node('render.js', p, 'try', d), cwd=ROOT, capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'KIT_TRY': n})
        if q.returncode: sys.exit('%s 画不出来：%s' % (n, q.stderr.strip()[:800]))
        g = json.loads(q.stdout.strip().splitlines()[-1]); G[n] = g; w = (['三张图几乎一样，没有动起来'] if g['ch'] < .04 else []) + (['只占屏幕 %.1f%%，太小了' % (g['cover'] * 100)] if g['cover'] < .02 else []) + ([] if g['does'] else ['没写 does，说不清它做了什么动作']); bad += bool(w)
        print('  %s  %s：和开头比，变了 %.0f%%%s' % ('不合格' if w else '通过', n, g['ch'] * 100, '。' + '；'.join(w) if w else ''))
    json.dump(G, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('图在 %s。放大看每一张，先问：没有字幕，没听过故事的人能看懂吗？看不懂就重画。看懂了，把看见的写进 look.js 的 blind' % os.path.relpath(d, ROOT)); return 1 if bad else 0

def board(p):
    """交分镜：检查全过才合成一个文件夹"""
    og = os.path.join(p, 'outline.md')
    if not os.path.exists(og): sys.exit('还缺 outline.md：把用户同意过的大纲存进项目文件夹，和分镜一起交')
    if run([*py('check.py', 'script', p), 'hand'], soft=True): sheet(p); sys.exit('还有不合格，不能交分镜。改完重新 preview、看图、写记录，再跑 board')
    sheet(p); T = tl(p); d = B(p, 'handoff'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); shutil.copy(B(p, 'overview.jpg'), os.path.join(d, 'overview.jpg'))
    for f in sorted(glob.glob(os.path.join(glob.escape(B(p, 'review')), '*.jpg'))): shutil.copy(f, d)
    for f in sorted(glob.glob(os.path.join(glob.escape(p), 'tryout', '*.jpg'))): shutil.copy(f, os.path.join(d, 'tryout_' + os.path.basename(f)))
    lk = subprocess.run(py('look.py', p), cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout
    st = subprocess.run(node('story.js', p), cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout; ck = subprocess.run([*py('check.py', 'script', p), 'hand'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout; o = ['# 分镜：%s' % T['title'], '', '## 故事卡', '', '```', st.strip(), '```', '', '## 大纲', '', open(og, encoding='utf-8').read().strip(), '', '## 画面清单', '', lk.strip(), '', '## 分镜表', '', '| 镜 | 秒 | 段落 | 故事时间 | 字幕 |', '|---|---|---|---|---|']
    o += ['| %d | %.1f | %s | %s | %s |' % (s['no'], s['start'], s['sec'], s['time'], s['show'].replace('|', '') or '（画面大字）' + ' '.join(s['texts'][:2])) for s in T['shots']]; P = T['peak']; o += ['', '音乐最响那一拍：第 %d 镜，%s' % (P['shot'], P['what']), '', '## 看图返工记录', '']
    for i, r in enumerate(T['rounds'], 1):
        o += ['**第 %d 遍**' % i, ''] + (['- 第 %s 镜：%s。改成：%s' % tuple(q[:3]) for q in r.get('fix') or []] or ['- 第 %s 镜：%s' % q for q in (r.get('saw') or {}).items()] or ['- 没有新问题']) + ['']
    o += ['## 检查结果', '', '```', ck.strip(), '```', '']; open(os.path.join(d, 'storyboard.md'), 'w', encoding='utf-8').write('\n'.join(o)); print('已合成 build/handoff/：storyboard.md、预览图和试画图。整个给用户看，停下来等')

def region(p, a):
    run(py('relief.py', 'region', B(p), *a)); run(node('build-region.js', p)); run(node('geocheck.js', p)); print('已生效，直接 preview 看效果')

def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return
    c = a[0]
    if c == 'setup': sys.exit(run(py('fetch_map.py'), soft=True))
    if c == 'doctor': sys.exit(doctor())
    if c not in ('story', 'look', 'analyze', 'layout') and map_state() == 'none': sys.exit('还没有地图底图。先跑一次：python kit.py setup')
    if len(a) < 2: sys.exit('缺少项目名，例如：python kit.py %s example_cable' % c)
    p = proj(a[1], c in ('story', 'look')); r = a[2:]; os.makedirs(B(p), exist_ok=True)
    if c == 'analyze':
        if not r: sys.exit('缺少歌曲文件，例如：python kit.py analyze %s music/demo.m4a' % a[1])
        f = os.path.abspath(r[0]) if os.path.exists(r[0]) else os.path.join(ROOT, r[0]); o = os.path.join(p, 'music.json'); tmp = B(p, 'music.new.json'); run(py('analyze.py', f, '-o', tmp, *r[1:])); d = json.load(open(tmp, encoding='utf-8')); rel = os.path.relpath(f, ROOT) if os.path.splitdrive(f)[0] == os.path.splitdrive(ROOT)[0] else f; d['path'] = f if rel.startswith('..') else rel.replace('\\', '/'); json.dump(d, open(o, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.remove(tmp); print('已写 %s' % os.path.relpath(o, ROOT)); return
    if c == 'look': sys.exit(run(py('look.py', p), soft=True))
    if c == 'try': sys.exit(tryout(p, r))
    if c == 'story': sys.exit(run(node('story.js', p), soft=True))
    if c == 'layout': run(node('layout.js', p)); return
    if c == 'region': region(p, r); return
    run([*node('layout.js', p)] ) if c == 'all' else subprocess.run(node('layout.js', p), cwd=ROOT, stdout=subprocess.DEVNULL).returncode and sys.exit(2)
    if c in ('script', 'preview', 'still', 'china', 'render', 'cover', 'all', 'board'): run(node('geocheck.js', p))          # 钓鱼岛、台湾、藏南等归属有错就停在这里
    if c in ('script', 'all', 'board', 'render') : run(node('story.js', p, 'quiet'))          # 故事卡没有用户点头就停在这里
    if c in ('script', 'all', 'board'): run(node('geonames.js', p)); run(node('render.js', p, 'overlap', B(p, 'overlap.json')))
    if c in ('script', 'all'): run([*py('check.py', 'script', p), *(['hand'] if c == 'all' else [])])
    if c == 'preview': sheet(p)
    if c == 'still': run(node('render.js', p, 'still', B(p, 'still.jpg'), *r)); print('build/still.jpg')
    if c in ('china', 'all', 'board'):
        d = B(p, 'china'); shutil.rmtree(d, ignore_errors=True); run(node('render.js', p, 'china', d)); L = json.load(open(os.path.join(d, 'list.json'), encoding='utf-8')); print('有中国或南海的镜头 %d 个，每镜头、中、尾三张，在 build/china，先看总览再对照检查清单逐张看：%s' % (len(L), '、'.join(str(q['no']) for q in L))); [print('  注意：第 %d 镜 %s' % (q['no'], w)) for q in L for w in q['warn']]; [print('  不合格：第 %d 镜关掉了断续线，但画面里有%s' % (q['no'], '南海' if q['nanhai'] else '中国')) for q in L if q['off']]
        for q in L:
            for w in q['bad']: print('  不合格：第 %d 镜 %s。把镜头挪开或放大，让它整个出画面或清楚露出来；卡片和清单放黑底或别处的地图' % (q['no'], re.sub(r'断续线第(\d+)段', r'断续线\1', w)))
        n = sum(len(q['bad']) + bool(q['off']) for q in L); print('南海、海南岛、台湾有没有被盖住：%s' % ('不合格 %d 处' % n if n else '合格'))
        if n: sys.exit(1)
    if c in ('render', 'all'): render(p, r)
    if c in ('mix', 'all'): run(py('mix.py', p, song(p)))
    if c in ('encode', 'all'): encode(p)
    if c in ('check', 'all'): decode(p); x = run(py('check.py', 'video', p, os.path.join(p, 'out', 'final.mp4')), soft=True); y = run(py('check.py', 'video', p, os.path.join(p, 'out', 'no-music.mp4'), 'nomusic'), soft=True); 
    if c == 'check': sys.exit(x or y)
    if c in ('cover', 'all'): run(node('cover.js', p))
    if c == 'all': sys.exit(x or y)
    if c == 'board': board(p)
    if c not in ('board', 'script', 'preview', 'still', 'china', 'region', 'render', 'mix', 'encode', 'check', 'cover', 'all'): sys.exit('没有这个命令：%s\n%s' % (c, __doc__))
main()

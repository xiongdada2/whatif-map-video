# -*- coding: utf-8 -*-
"""检查器。
  python check.py script 项目       渲染前：字幕阅读时间、画面空不空、字幕说到的画没画、制作用语、地名、表态地点、虚构声明、人声
  python check.py video  项目 final.mp4 [无音乐版]   渲染后：卡点、黑帧、音乐对齐、爆音、首尾衔接、闪烁、大小
有不合格时以退出码 1 结束。"""
import json, math, os, re, subprocess, sys
import numpy as np
SR = 48000; bad = []; warn = []
def ok(c, name, detail='', soft=False):
    print(('  通过  ' if c else '  注意  ' if soft else '  不合格 ') + name + (('：' + detail) if detail else ''))
    if not c: (warn if soft else bad).append(name)
def load(p): return json.load(open(os.path.join(p, 'build', 'timeline.json'), encoding='utf-8'))
def nchar(s): s = re.sub(r'\{[\w?-]+\}', '', s); s = re.sub(r'\d[\d,.]*%?', '数字', s); s = re.sub(r'[A-Za-z]+', '词', s); return len(re.sub(r'[^\u4e00-\u9fff]', '', s))

def script(p, hand=False, max_cps=5.0, max_last=6.0):
    T = load(p); print('字幕和剧本'); worst = []; n = 0
    for s in T['shots']:
        if not s['show']: continue
        n += 1; L = s['end'] - s['start']; end = min(L, s['cut'] if s['cut'] is not None else L); g = s['show'].split('|'); c = s['caps']
        if any(x >= end - .25 for x in c): ok(False, '第 %d 镜有字幕出不来' % s['no'], '最后一段在 %.2f 秒才出，本镜 %.2f 秒就没了' % (max(c), end)); continue
        tot = sum(map(nchar, g)); r = tot / (end - max(0, c[0])); last = nchar(g[-1]) / (end - c[-1]); worst.append((max(r / max_cps, last / max_last), s['no'], r, last))
        if r > max_cps or last > max_last: ok(False, '第 %d 镜字幕太赶' % s['no'], '全句 %.1f 字/秒，最后一段 %.1f 字/秒（上限 %.0f / %.0f）' % (r, last, max_cps, max_last))
        if tot > 20: ok(False, '第 %d 镜字幕太长' % s['no'], '%d 字，上限 20' % tot, True)
    if worst: w = max(worst); ok(True, '%d 条字幕，最快的是第 %d 镜 %.1f 字/秒，末段 %.1f 字/秒' % (n, w[1], w[2], w[3]))
    ok(len([s for s in T['shots'] if s['end'] - s['start'] < .9]) == 0, '没有短于 0.9 秒的镜头', soft=True)
    miss = [s['no'] for s in T['shots'] if not s['show'] and not s['texts']]; ok(not miss, '每镜都有字幕或画面大字', '没有文字的镜头 %s' % miss if miss else '', True)
    al = ' '.join([s['show'] + ' ' + ' '.join(s['texts']) for s in T['shots']]); ok(not re.search('旁白|配音|画外音', al), '没有写旁白、配音')
    his = re.compile('侵华|九一八|七七事变|卢沟桥|珍珠港|大屠杀|死难|遇难|殉难|伤亡|阵亡|慰安妇|731|原子弹爆炸'); w = [s['no'] for s in T['shots'] if '虚构' in s.get('tag', '') and his.search(' '.join([s['show'], s['title'], *s['texts']]))]; ok(not w, '历史事实没有标成虚构', '第 %s 镜说的是真实历史或伤亡，角标却是“纯属虚构”，改成 hist:true 或 tag' % w if w else '')
    cn = [s for s in T['shots'] if s.get('whoFlag') == 'cn' and s['show']]; w = [s['no'] for s in cn if '虚构' in s.get('tag', '')]; cn and ok(not w, '没有替中国编台词', '第 %s 镜是中国在说话，角标却是“纯属虚构”。只能用外交部网站的逐字原话，写 tag:\'原话出自外交部网站\' 并注明日期；编的就删掉' % w if w else '')
    w = [s['no'] for s in cn if not w and '外交部' not in s.get('tag', '') + ' '.join(s['texts'])]; cn and ok(not w, '中国的原话都有出处', '第 %s 镜画面上没写出处' % w if w else '')
    if cn: ok(False, '中国的原话请打开原网页逐字核对', '第 %s 镜' % [s['no'] for s in cn], True)
    w = [s['no'] for s in T['shots'] if not s.get('tag') and not s['black'] and not any(l['type'] == 'title' for l in s['scene']['layers'])]; ok(not w, '每镜都有角标', '第 %s 镜没有角标' % w if w else '', True); w = ['%d（%s）' % (s['no'], s['tag']) for s in T['shots'] if s.get('tag') and '虚构' not in s['tag']]
    if w: ok(False, '不标“虚构”的镜头，内容必须全部真实、有来源', '、'.join(w), True)
    off = [e for e in T['events'] if abs(((e['t'] + T['musicStart'] - T['offset']) / T['beat'] * 2) % 1 - .5) < .3]; ok(not off, '重音都落在拍或半拍上', '%d 个不在：%s' % (len(off), [e['name'] for e in off[:5]]) if off else '%d 个' % len(T['events']), True)
    for w in T['warnings']: ok(False, '音乐或排版提醒', w, True)
    import scene; W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'world.json'), encoding='utf-8')); CN = {}
    for c in W['countries']: CN.setdefault(c['a2'], c['name'])
    scene.scene(T, ok, CN, p, hand)
    print('地名'); PL = T['places']; geo = None; f = os.path.join(p, 'build', 'geonames.json')
    if os.path.exists(f): geo = json.load(open(f, encoding='utf-8'))
    for k, v in PL.items():
        if not v.get('src'): ok(False, '“%s”没有写来源' % k)
        if not v.get('en') and not v.get('near'): ok(False, '“%s”没有英文名，没法自动核对坐标；不是城市的地点写 near（最近的城市英文名）' % k, soft=True); continue
        q = (geo or {}).get(k)
        if not q or isinstance(q, dict): ok(False, '“%s”在 GeoNames 里没查到' % k, ('“%s”查不到，附近查得到的有：%s。换成 near:其中一个' % (v.get('near') or v.get('en'), '、'.join('%s（%.0f 公里）' % (a, b) for a, b in q['try'])) if q else '') + ' 请人工核对坐标和来源', True); continue
        d = 111.2 * math.hypot(q[1] - v['ll'][1], (q[0] - v['ll'][0]) * math.cos(math.radians(q[1]))); km = v.get('km', 30); ok(d < km, '“%s”坐标' % k, ('离 %s %.0f 公里，上限 %g' % (q[3], d, km)) if v.get('near') else '和 GeoNames 的 %s 差 %.0f 公里' % (q[3], d))
    need = {'符拉迪沃斯托克': '海参崴', '哈巴罗夫斯克': '伯力', '布拉戈维申斯克': '海兰泡', '乌苏里斯克': '双城子', '涅尔琴斯克': '尼布楚', '尼古拉耶夫斯克': '庙街', '萨哈林': '库页岛', '斯塔诺夫山脉': '外兴安岭'}
    for k, v in need.items():
        if k in al and v not in al: ok(False, '“%s”要括注“%s”' % (k, v), '《公开地图内容表示规范》第十四条')
    if '天池' in al and '长白山天池' not in al: ok(False, '天池要写“长白山天池”', '《公开地图内容表示规范》第十五条')
    for a, b in (('南海九段线', '南海断续线'), ('台湾国', '台湾省/中国台湾'), ('中华民国', '不得出现'), ('藏南.{0,4}印度', '人工核对'), ('西方菲律宾海|东海（越', '南海')):
        if re.search(a, al): ok(False, '用词要改：%s' % a, b)
    for a in ('台湾', '香港', '澳门', '克什米尔', '北方四岛', '独岛', '竹岛', '南海', '钓鱼岛', '黄岩岛'):
        if a in al: ok(False, '出现“%s”，请人工核对叫法和画面' % a, soft=True)

def ffraw(*a): return subprocess.run(['ffmpeg', '-v', 'error', *a], capture_output=True)
def video(p, f, nomusic=False):
    from scipy.signal import fftconvolve
    from concurrent.futures import ThreadPoolExecutor
    T = load(p); print('成片 ' + os.path.basename(f)); fps = T['fps']
    with ThreadPoolExecutor(3) as ex:
        ja = ex.submit(ffraw, '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'); jv = ex.submit(ffraw, '-i', f, '-vf', 'scale=96:54:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'); jn = ex.submit(ffraw, '-xerror', '-i', f, '-f', 'null', '-')
        A = np.frombuffer(ja.result().stdout, np.float32).reshape(-1, 2); V = np.frombuffer(jv.result().stdout, np.uint8).reshape(-1, 54, 96, 3); err = jn.result().stderr.decode()[-200:]
    ok(not err, '能完整解码', err); mb = os.path.getsize(f) / 1e6; ok(mb < 30, '小于 30 MB', '%.1f MB' % mb); D = len(V) / fps; ok(abs(D - T['end']) < .1, '时长', '%.2f 秒，应为 %.2f 秒' % (D, T['end'])); r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,pix_fmt,codec_name,r_frame_rate', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip(); ok('1920,1080' in r and 'yuv420p' in r, '画面规格', r)
    clip = int((abs(A) >= 1).sum()); ok(clip == 0, '没有爆音', '解码峰值 %.3f，满刻度采样 %d 个' % (abs(A).max(), clip))
    g = V.astype(np.float32).mean(3); d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    def peak(t, w=.1):
        i = max(1, int((t - w) * fps)); s = d[i:int((t + w) * fps) + 2]; j = i + int(s.argmax()); return j / fps, d[j] / (np.median(d[max(1, j - 15):j + 15]) + .02)
    cut = [];
    for a, b in zip(T['shots'], T['shots'][1:]):
        t, k = peak(b['start'])
        if k > 1.8: cut.append((round((t - b['start']) * 1000), b['no']))
    if cut: m = max(cut, key=lambda c: abs(c[0])); ok(abs(m[0]) <= 45, '切镜对拍', '%d 处能测到，中位差 %.0f 毫秒，最大 %d 毫秒（第 %d 镜）' % (len(cut), np.median([abs(c[0]) for c in cut]), m[0], m[1]))
    ev = [];
    for e in T['events']:
        if e['power'] < .45: continue
        t, k = peak(e['t'], .08)
        if k > 1.8: ev.append((round((t - e['t']) * 1000), e['name']))
    if ev: m = max(ev, key=lambda c: abs(c[0])); ok(abs(m[0]) <= 45, '画面重音对拍', '%d 处能测到，中位差 %.0f 毫秒，最大 %d 毫秒（%s）' % (len(ev), np.median([abs(c[0]) for c in ev]), m[0], m[1]))
    song = os.path.join(p, 'build', 'song.wav')
    if not nomusic and os.path.exists(song):
        from scipy.io import wavfile
        M = wavfile.read(song)[1].astype(np.float32); M = (M.mean(1) if M.ndim > 1 else M); x = A.mean(1); o = []; ts = np.linspace(D * .1, D * .9 - 2.5, 5)
        for t in ts:
            t0 = t + T['musicStart']; a = x[int(t * SR):int((t + 2) * SR)]; b = M[int((t0 - .15) * SR):int((t0 + 2.15) * SR)]
            if len(b) < 2.2 * SR: continue
            c = fftconvolve(b, a[::-1], 'valid'); q = c.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9); 
            if q > .3: o.append((c.argmax() / SR - .15) * 1000)
        if o: ok(max(map(abs, o)) < 5, '音乐没有错位', '各段偏移 %s 毫秒' % ', '.join('%.1f' % v for v in o))
        # 爆点：画面和音乐实际起音差多少
        import scipy.signal as ss
        y = ss.sosfiltfilt(ss.butter(3, 2000, 'high', fs=SR, output='sos'), M); e = np.sqrt((y[:len(y) // 48 * 48].reshape(-1, 48) ** 2).mean(1)); Lg = np.log(e + 2e-3); q = np.maximum(0, np.r_[np.zeros(4), Lg[4:] - Lg[:-4]]); out = []
        for s in T['sections']:
            if s['kind'] != '响' or s['t0'] < .3: continue
            i = int((s['t0'] + T['musicStart'] - .06) * 1000); w = q[i:i + 120]
            if w.max() > .5: out.append((s['name'], round((peak(s['t0'])[0] + T['musicStart'] - (i + w.argmax()) / 1000) * 1000)))
        if out: ok(all(abs(v) <= 50 for _, v in out), '爆点画面和音乐起音', '，'.join('%s 差 %d 毫秒' % z for z in out))
    # 非计划黑帧
    br = g.mean((1, 2)); plan = np.zeros(len(V), bool)
    for s in T['shots']:
        a, b = int(s['start'] * fps), int(math.ceil(s['end'] * fps)) + 1
        if s['black']: plan[a:b] = 1
        if s['cut'] is not None: plan[int((s['start'] + s['cut']) * fps) - 1:b] = 1
    plan[:int(.5 * fps)] = 1; x = np.where((br < 1.5) & ~plan)[0]; ok(len(x) == 0, '没有意外黑帧', '%d 帧，从 %.2f 秒起' % (len(x), x[0] / fps) if len(x) else '计划内的黑场 %d 帧' % int(((br < 1.5) & plan).sum()))
    # 首尾衔接
    dd = np.abs(V[0].astype(int) - V[-1].astype(int)).mean()
    if T['loop']: ok(dd < 2, '首尾能循环', '首帧末帧平均差 %.2f（共 255 级）' % dd)
    e0, e1 = abs(A[:2400]).max(), abs(A[-2400:]).max(); ok(e1 < .06, '结尾没有咔哒声', '最后 50 毫秒峰值 %.3f' % e1, True)
    # 闪烁：任意一秒内大面积明暗往返不超过 3 次
    s = V.astype(np.float32) / 255; lin = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); Y = lin @ np.array([.2126, .7152, .0722], np.float32); ref = Y[0].copy(); dr = np.zeros(ref.shape, int); O = np.zeros(Y.shape, bool)
    for k in range(1, len(Y)):
        x = Y[k]; ext = np.where(dr > 0, np.maximum(ref, x), np.where(dr < 0, np.minimum(ref, x), ref)); ch = ((dr >= 0) & (x - ext <= -.1)) | ((dr <= 0) & (x - ext >= .1)); nd = np.where(ch, np.sign(x - ext), dr).astype(int); O[k] = ch & (nd != dr); ref = np.where(ch, x, ext); dr = nd
    c = np.cumsum(np.r_[np.zeros((1,) + O.shape[1:], int), O.astype(int)], 0); w = c[fps:] - c[:-fps]; ar = (w > 6).mean((1, 2)); ok(ar.max() < .25, '闪烁不过快', '每秒闪超过 3 次的面积最多 %.0f%%' % (ar.max() * 100))

if __name__ == '__main__':
    if sys.argv[1] == 'script':
        script(sys.argv[2], 'hand' in sys.argv[3:])
        json.dump({'sha': load(sys.argv[2])['sha'], 'bad': bad, 'warn': len(warn)}, open(os.path.join(sys.argv[2], 'build', 'check.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    else: video(sys.argv[2], sys.argv[3], len(sys.argv) > 4)
    print('结果：%s（不合格 %d 项，注意 %d 项）' % ('不合格' if bad else '合格', len(bad), len(warn))); sys.exit(1 if bad else 0)

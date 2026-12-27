# -*- coding: utf-8 -*-
"""音乐分析：任意一首歌 -> music.json（速度、第一拍、小节网格、段落、重音、抽空拍、可信度）
用法（一般通过 kit.py 调用）：
  python analyze.py 歌.m4a -o music.json
  python analyze.py 歌.m4a -o music.json --bpm 100 --first 0.10 --meter 4 --hits 9.70,50.50 [--quiet 38.5-50.5,...]
自动分析不可靠时以退出码 2 结束，并说明原因和手工输入的办法，不会给出一份假的网格。"""
import argparse, json, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
SR, HOP = 48000, 48                      # 1 毫秒一帧
FR = SR / HOP

def load(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    if len(x) < SR * 15: sys.exit('音频读不出来或短于 15 秒：' + r.stderr.decode('utf-8', 'replace')[-300:])
    return x

def rms(x, h=HOP):
    n = len(x) // h; return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))

def envelopes(x):
    bands = {'low': (30, 150), 'mid': (150, 2500), 'high': (2500, 16000)}; O = 0; E = {}
    for k, (a, b) in bands.items():
        e = rms(sosfiltfilt(butter(3, [a, b], 'band', fs=SR, output='sos'), x)); E[k] = e
        s = uniform_filter1d(e, 12 if k == 'low' else 4); L = np.log(s + .02 * np.percentile(e, 95) + 1e-5)
        lag = 16 if k == 'low' else 5; d = np.maximum(0, np.r_[np.zeros(lag), L[lag:] - L[:-lag]]); O = O + d / (np.percentile(d, 99) + 1e-9)
    E['full'] = rms(x); return O, E

def tempo_candidates(O, top=8):
    """谐波求和谱：整首歌一起看，频率分辨率很高"""
    y = O - uniform_filter1d(O, 400); y = uniform_filter1d(y, 5); y = np.maximum(y, 0); y = y - y.mean(); n = 1 << 21; X = np.abs(np.fft.rfft(y * np.hanning(len(y)), n)); df = FR / n
    bpm = np.arange(55, 200, .02); f = bpm / 60; S = 0
    for h, w in ((1, 1), (2, 1), (3, .35), (4, .9), (6, .3), (8, .6)): S = S + w * maximum_filter1d(X, 3)[np.round(f * h / df).astype(int)]
    S = S * np.exp(-.5 * (np.log2(bpm / 112) / .75) ** 2); out = []; S2 = S.copy()
    for _ in range(top):
        i = int(S2.argmax()); out.append((float(bpm[i]), float(S[i]))); S2[abs(bpm / bpm[i] - 1) < .02] = 0
    return out

def fit_grid(O, bpm, rng=None):
    """给定大概速度，求精确拍长和第一拍。返回 (beat, offset, 统计)"""
    b = 60 / bpm; T = len(O) / FR; W = maximum_filter1d(uniform_filter1d(O, 5), 9); best = None
    for bb in b * np.linspace(.996, 1.004, 81 if rng is None else 41):
        k = np.arange(int(T / bb) - 1); t0 = np.arange(0, bb, .004); idx = ((k[None] * bb + t0[:, None]) * FR).astype(int); s = W[idx].mean(1); j = int(s.argmax())
        if best is None or s[j] > best[0]: best = (s[j], bb, t0[j])
    _, bb, off = best; th = np.percentile(O, 90); P = uniform_filter1d(O, 3)
    for it in range(4):                 # 找每拍附近的真实起音，稳健直线拟合
        win = .045 if it < 2 else .03; K = []; X = []
        for k in range(int((T - off) / bb)):
            c = off + k * bb; i = int((c - win) * FR)
            if i < 0: continue
            s = P[i:int((c + win) * FR)]
            if len(s) and s.max() > max(.6, th): K.append(k); X.append((i + int(s.argmax())) / FR)
        K = np.array(K); X = np.array(X)
        if len(K) < 24: return bb, off, dict(n=len(K), used=0, sd=.05, K=K, r=np.zeros(len(K)), nb=int((T - off) / bb))
        ok = np.ones(len(K), bool)
        for _ in range(8):
            A = np.polyfit(K[ok], X[ok], 1); r = X - np.polyval(A, K); m = np.median(abs(r[ok])); ok = abs(r) < max(.006, 2.5 * m)
        if abs(A[0] / bb - 1) > .01: break
        bb, off = float(A[0]), float(A[1])
    while off - bb >= -.02: off -= bb
    if off < -.02: off += bb
    K = K + round((float(A[1]) - off) / bb); r = X - (off + K * bb)
    return bb, off, dict(n=len(K), used=int((abs(r) < .012).sum()), sd=float(np.std(r[ok])), K=K, r=r, nb=int((T - off) / bb))

def local_tempo(O, bb):
    """分段看速度有没有变：每 14 秒一窗，在全曲速度附近和别处各找最佳拍长"""
    out = []; w = int(14 * FR); y = uniform_filter1d(O, 9)
    for i in range(0, len(y) - w, int(5 * FR)):
        s = y[i:i + w]; s = s - s.mean(); n = 1 << 17; F = np.fft.rfft(s, n); ac = np.fft.irfft(abs(F) ** 2)[:w // 2]; ac /= ac[0] + 1e-9
        L = np.arange(300, 1100); sc = sum(ac[np.minimum(L * h, len(ac) - 1)] for h in (1, 2, 4)) ; j = int(sc.argmax()); T = L[j] / FR; g = max(sum(ac[np.minimum((bb * q * FR * np.array([.992, .996, 1, 1.004, 1.008])).astype(int) * h, len(ac) - 1)] for h in (1, 2, 4)).max() for q in (.5, 1, 2) if 280 < bb * q * FR < 1400)
        out.append((i / FR, 60 / T, float(sc[j]), float(g)))
    return out

def analyze(path, a):
    x = load(path); T = len(x) / SR; O, E = envelopes(x); warn = []; manual = a.bpm is not None and a.first is not None     # 只给 --bpm：速度定在它附近，第一拍仍然自动找
    if a.first is not None and a.bpm is None: sys.exit('写了 --first 就要同时写 --bpm')
    if manual:
        bb = 60 / a.bpm; off = a.first; conf = 1.0; st = None; notes = ['速度和第一拍为手工输入，没有自动校验；渲染后请用 check 看误差']
    else:
        C = []
        for bpm, s in ([(a.bpm, 1.)] if a.bpm else tempo_candidates(O)):
            b, o, st = fit_grid(O, bpm, 1); C.append((s, st['used'] / max(1, st['nb']), b, o, st))
        smax = max(c[0] for c in C)
        # 谱峰高且实际落点多的优先
        s, cov, bb, off, st = max(C, key=lambda c: c[0] / smax * (.35 + c[1]))
        bb, off, st = fit_grid(O, 60 / bb); cov = st['used'] / max(1, st['nb'])
        # 双倍速误判：隔一拍就只剩很轻的声音，说明真正的速度是一半
        if 60 / bb > 118 and not a.bpm:
            tt = off + np.arange(int((T - off) / bb) - 1) * bb; en = np.array([20 * np.log10(np.sqrt((E['full'][int(max(0, q - .01) * FR):int((q + .09) * FR)] ** 2).mean()) + 1e-6) for q in tt]); ok = en > np.percentile(en, 95) - 14; ev, od = en[0::2][ok[0::2]], en[1::2][ok[1::2]]
            if len(ev) > 8 and (len(od) < .35 * len(ev) or len(od) > 8 and abs(np.median(ev) - np.median(od)) > 7 or len(ev) < .35 * len(od)):
                if len(od) > len(ev) or (len(od) > 8 and np.median(od) > np.median(ev)): off += bb
                bb, off, st = fit_grid(O, 30 / bb); cov = st['used'] / max(1, st['nb'])
        # 随机网格能碰上多少，作为对照
        rnd = np.random.default_rng(1); P = uniform_filter1d(O, 3); th = max(.6, np.percentile(O, 90)); ch = []
        for c in rnd.uniform(1, T - 1, 1500):
            i = int((c - .03) * FR); q = P[i:i + 60]; ch.append(q.max() > th and abs(q.argmax() - 30) <= 12)
        chance = float(np.mean(ch)); lift = (cov - chance) / max(.05, 1 - chance)
        lt = local_tempo(O, bb); act = [q for q in lt if q[2] > .25]; bad = [q for q in act if q[3] < .72 * q[2]]
        drift = 0.
        for k0 in range(0, st['nb'], 32):
            m = (st['K'] >= k0) & (st['K'] < k0 + 32)
            if m.sum() >= 12: drift = max(drift, abs(float(np.median(st['r'][m]))))
        frac_bad = len(bad) / max(1, len(act)); tight = float(np.clip(1.25 - st['sd'] / .012, 0, 1))
        conf = float(np.clip(lift / .45, 0, 1) * (.5 + .5 * tight) * np.clip(1 - 1.6 * frac_bad, 0, 1) * (1 if drift < .02 else .5)); notes = []
        info = dict(bpm=round(60 / bb, 2), matched=round(cov, 2), chance=round(chance, 2), residual_ms=round(st['sd'] * 1000, 1), drift_ms=round(drift * 1000, 1), windows_off=round(frac_bad, 2))
        if conf < a.min_conf:
            why = []
            if frac_bad > .18: why.append('中途像是变了速度：%s 秒附近，局部约 %s BPM' % ('、'.join('%d' % q[0] for q in bad[:4]), '、'.join('%.0f' % q[1] for q in bad[:4])))
            if lift < .25: why.append('鼓点太弱或太自由，只有 %d%% 的拍子能对上（随便放一个网格也能碰上 %d%%）' % (cov * 100, chance * 100))
            if drift >= .02: why.append('拍子有漂移，最多偏 %d 毫秒' % (drift * 1000))
            if not why: why.append('拍点不够集中')
            print('【停止】找不到可靠的拍子网格，可信度 %.2f，低于 %.2f。' % (conf, a.min_conf)); print('原因：' + '；'.join(why)); print('测量：' + json.dumps(info, ensure_ascii=False))
            print('怎么办：1）换一首鼓点清楚、速度不变的歌；2）用剪辑软件看波形，手工输入：\n  python kit.py analyze 歌.m4a --bpm 速度 --first 第一拍秒数 --meter 每小节拍数 --hits 重音秒数,重音秒数')
            print('  变速的歌：只截取速度不变的一段来用，或分成两个项目各做各的。'); sys.exit(2)
    nb = int((T - off) / bb); t = off + np.arange(nb + 1) * bb
    seg = lambda e, t0, t1: float(np.sqrt((e[max(0, int(t0 * FR)):max(1, int(t1 * FR))] ** 2).mean() + 1e-12))
    BL = np.array([seg(E['low'], t[i], t[i + 1]) for i in range(nb)]); BF = np.array([seg(E['full'], t[i], t[i + 1]) for i in range(nb)]); BO = np.array([O[max(0, int((q - .03) * FR)):int((q + .03) * FR)].max() if q > .03 else 0 for q in t[:nb]])
    dB = lambda v: 20 * np.log10(v / (np.percentile(v, 95) + 1e-9) + 1e-4)
    Ld, Fd = dB(BL), dB(BF)
    # 每小节几拍、哪一拍是小节头
    if a.meter or manual: M = [a.meter or 4]          # 手工输入时不写 --meter 就按四拍子
    else: M = [4, 3]
    def nov(L, w):                       # 前后 w 拍的响度变化
        o = np.zeros(nb)
        for i in range(w, nb - w): o[i] = abs(np.mean(L[i:i + w]) - np.mean(L[i - w:i]))
        return o
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9); act = Fd > -26; best = []
    acc = z(Ld) + z(BO) + .5 * z(Fd); acc = np.where(act, acc, 0)
    for m in M:
        N = nov(np.maximum(Ld, -40), m) + .7 * nov(np.maximum(Fd, -40), m); pk = N * (N >= maximum_filter1d(N, 2 * m + 1)) * (N > np.percentile(N, 85))
        ph = [acc[p::m][act[p::m]].mean() if act[p::m].any() else 0 for p in range(m)]; se = [(pk[p::m] ** 2).sum() / ((pk ** 2).sum() + 1e-9) for p in range(m)]
        d = acc - acc.mean(); r = np.mean([np.dot(d[:-m * h], d[m * h:]) / (np.dot(d, d) + 1e-9) for h in (1, 2, 3)]); sc = np.array(ph) / (np.std(ph) + .15) * .45 + np.array(se) * m * .8; p = int(sc.argmax()); so = np.sort(sc)[::-1]
        best.append((r, m, p, float(so[0] - so[1]), se[p]))
    best.sort(reverse=True)
    if len(best) == 2 and best[0][1] == 3 and best[0][0] < best[1][0] + .06: best.reverse()     # 三拍子要有明显证据
    r, m, p, dm, _ = best[0]
    if manual: p = 0
    pick = off + p * bb; bar0 = pick
    down_conf = float(np.clip(dm / 1.2, 0, 1)) if not manual else 1.
    if a.downbeat is not None: p = a.downbeat % m; bar0 = off + p * bb; down_conf = 1.
    if not manual and down_conf < .35: warn.append('哪一拍是小节头不太确定（把握 %.2f）。请听一遍，不对就加 --downbeat 1/2/3 把小节头往后挪几拍' % down_conf)
    nbar = int((T - bar0) / (m * bb)); BAR = m * bb
    # 段落：按小节的低频和总响度分“响/静”
    bl = np.array([20 * np.log10(np.median(BL[p + i * m:p + i * m + m]) + 1e-6) for i in range(nbar)]); bf = np.array([20 * np.log10(seg(E['full'], bar0 + i * BAR, bar0 + (i + 1) * BAR) + 1e-6) for i in range(nbar)])
    bl -= np.percentile(bl, 90); bf -= np.percentile(bf, 90); lev = .55 * np.maximum(bl, -30) + .45 * np.maximum(bf, -30); cand = np.linspace(np.percentile(lev, 5), np.percentile(lev, 95), 60)[1:-1]
    def otsu(c): A, B = lev[lev < c], lev[lev >= c]; return 0 if not len(A) or not len(B) else len(A) * len(B) * (A.mean() - B.mean()) ** 2
    cut = max(cand, key=otsu) if len(cand) else -3; spread = (lev[lev >= cut].mean() - lev[lev < cut].mean()) if (lev < cut).any() and (lev >= cut).any() else 0; loud = lev >= cut
    def runs(v):
        o = []; s = 0
        for i in range(1, len(v) + 1):
            if i == len(v) or v[i] != v[s]: o.append([bool(v[s]), s, i]); s = i
        return o
    for L in (1, 2):                                   # 去掉太碎的段
        while True:
            R = runs(loud); k = next((k for k in R if k[2] - k[1] <= L and len(R) > 1 and k[1] > 0 and k[2] < len(loud)), None)
            if k is None or (L == 2 and k[0]): break
            loud[k[1]:k[2]] = not k[0]
    even = False
    tbar = lambda s: (s - bar0) / BAR
    if a.hits:
        hb = sorted(round(tbar(float(h)) * 2) / 2 for h in a.hits.split(',')); qs = sorted([round(tbar(float(q)) * 2) / 2 for q in s.split('-')] for s in a.quiet.split(',')) if a.quiet else []
        off_ms = [abs((tbar(float(h)) * 2) - round(tbar(float(h)) * 2)) / 2 * BAR * 1000 for h in a.hits.split(',')]
        if max(off_ms) > 80: warn.append('手工输入的重音有的不在半小节上，最多差 %d 毫秒，已挪到最近的半小节。速度或第一拍可能不准' % max(off_ms))
        S = []; cur = 0.
        for i, h in enumerate(hb):
            if h > cur: S.append([False, cur, h])
            e = hb[i + 1] if i + 1 < len(hb) else float(nbar); q = next((q for q in qs if h < q[0] < e), None)
            if q is None and i + 1 < len(hb): q = [e, e]
            if q is None: q = [min(e, h + 8), e]
            S.append([True, h, q[0]]); cur = q[0]
            if q[0] < e and i + 1 == len(hb): S.append([False, q[0], e]); cur = e
        R = S
    elif spread < 3.2 or not loud.any() or loud.all():
        even = True; warn.append('全曲响度变化很小（只差 %.1f 分贝），没有明显的爆点。段落是按每 8 小节平均切的，只能当网格用；请自己听一遍，用 --hits 指定想用的重音' % spread); n = max(3, round(nbar / 8)); ed = [round(nbar * i / n / 4) * 4 for i in range(n)] + [nbar]; R = [[i % 2 == 1, ed[i], ed[i + 1]] for i in range(n) if ed[i + 1] > ed[i]]
    else:
        R = []
        for r0 in runs(loud):                          # 长的响段里再找“降档”：至少 4 小节、明显矮一截
            L, s0, e0 = r0
            if L and e0 - s0 >= 16:
                v = lev[s0:e0]; hi = np.percentile(v, 70); sm = np.array([np.mean(v[max(0, i - 1):i + 3]) for i in range(len(v))]); low = sm < hi - max(2., .13 * spread); q = [x for x in runs(low) if x[0] and x[2] - x[1] >= 4 and x[1] >= 4 and len(v) - x[2] >= 4]
                cur = s0
                for x in q:
                    sn = lambda i, w: max(range(max(1, i - w), min(len(v) - 1, i + w + 1)), key=lambda j: abs(np.mean(v[j:j + 2]) - np.mean(v[max(0, j - 2):j])) + (.8 if (s0 + j - r0[1]) % 4 == 0 else 0))
                    b0, b1 = s0 + sn(x[1], 2), s0 + sn(x[2], 2); R.append([True, cur, b0]); R.append(['降', b0, b1]); cur = b1
                R.append([True, cur, e0])
            else: R.append(r0)
    sec = []; nd = nq = nj = 0
    for i, (L, s, e) in enumerate(R):
        if L == '降': nj += 1; nm = '降档%d' % nj
        elif L: nd += 1; nm = '爆点%d' % nd
        elif i == 0: nm = '前奏'
        elif i == len(R) - 1: nm = '尾声'
        else: nq += 1; nm = '安静%d' % nq
        lv = lev[int(s):max(int(s) + 1, int(np.ceil(e)))]; sec.append(dict(name=nm, kind='降' if L == '降' else '响' if L else '静', start=float(s), end=float(e), level_db=round(float(lv.mean()), 1), t0=round(bar0 + s * BAR, 3), t1=round(bar0 + e * BAR, 3)))
    if nd and not any(s['name'] == '前奏' for s in sec): warn.append('歌一开头就是响的，没有前奏段，剧本里“前奏”的镜头要并进爆点1')
    # 抽空拍：响段里突然没了低频的拍
    gaps = []; hits = []
    for s in sec:
        if s['kind'] != '响' or even: continue
        i0, i1 = p + int(s['start'] * m), min(nb, p + int(s['end'] * m)); v = Ld[i0:i1]; w = Fd[i0:i1]
        if len(v) < 8: continue
        mL, mF = np.median(v), np.median(w)
        for j in range(len(v)):
            if v[j] < mL - 9 and w[j] < mF - 4: gaps.append(dict(bar=s['start'] + j // m, beat=j % m))
    J = np.array([0 if i < 2 else np.mean(lev[i:i + 2]) - np.mean(lev[i - 2:i]) for i in range(nbar)])
    for s in sec:
        if s['kind'] == '响':
            i = int(s['start']); hits.append(dict(bar=s['start'], t=round(bar0 + s['start'] * BAR, 3), name=s['name'], jump_db=round(float(J[i]) if i < nbar else 0, 1)))
    g2 = []
    for q in gaps:
        if g2 and (q['bar'] * m + q['beat']) - (g2[-1]['bar'] * m + g2[-1]['beat'] + g2[-1]['beats']) == 0: g2[-1]['beats'] += 1
        else: g2.append({**q, 'beats': 1})
    g2 = [q for q in g2 if q['beats'] <= m]
    out = dict(file=path.replace('\\', '/').split('/')[-1], duration=round(T, 3), bpm=round(60 / bb, 3), beat=bb, offset=bar0, beatsPerBar=m, bars=round((T - bar0) / BAR, 2), manual=manual, confidence=round(conf, 2), downbeatConfidence=round(down_conf, 2), sectionsReliable=not even, sections=sec, hits=hits, gaps=g2, warnings=warn)
    if not manual: out['measure'] = info
    return out

if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('file'); q.add_argument('-o', '--out', default='music.json'); q.add_argument('--bpm', type=float); q.add_argument('--first', type=float); q.add_argument('--meter', type=int); q.add_argument('--downbeat', type=int); q.add_argument('--hits'); q.add_argument('--quiet'); q.add_argument('--min-conf', type=float, default=.45); a = q.parse_args()
    r = analyze(a.file, a); json.dump(r, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%s：%.2f BPM，%d/4 拍，第 1 小节从 %.3f 秒开始，一小节 %.4f 秒，共 %.1f 小节；可信度 %.2f，小节头把握 %.2f' % (r['file'], r['bpm'], r['beatsPerBar'], r['offset'], r['beat'] * r['beatsPerBar'], r['bars'], r['confidence'], r['downbeatConfidence']))
    for s in r['sections']: print('  %-5s 小节 %5.1f–%5.1f  %6.2f–%6.2f 秒  %s %.1f dB' % (s['name'], s['start'], s['end'], s['t0'], s['t1'], s['kind'], s['level_db']))
    print('  抽空拍：' + ('、'.join('小节 %g 第 %d 拍起 %d 拍' % (g['bar'], g['beat'] + 1, g['beats']) for g in r['gaps']) or '无'))
    for w in r['warnings']: print('  注意：' + w)

# -*- coding: utf-8 -*-
"""混音：音乐 + 自动合成的音效，没有任何人声。python mix.py 项目目录 歌曲文件
产出 build/mix.wav（音乐+音效）和 build/sfx.wav（只有音效，给“无音乐版”用，从 0 秒和歌对齐）。
音效全部用公式合成，没有采样，可以随便发布。要加新音效：在下面写一个返回波形的函数，登记进 LIB。"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000; rng = np.random.default_rng(7)
tt = lambda d: np.arange(int(d * SR)) / SR
bp = lambda w, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), w)
lp = lambda w, a, o=2: sosfilt(butter(o, a, 'low', fs=SR, output='sos'), w)
nz = lambda t: rng.normal(size=len(t))
sn = lambda f, t: np.sin(2 * np.pi * f * t)
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
def boom(a=1.2): t = tt(2.0); return np.tanh(1.8 * sweep(35 + 98 * np.exp(-t / .05)) * np.exp(-t / (.38 * a))) * .8 + bp(nz(t), 900, 7000) * np.exp(-t / .032) * .45 + bp(nz(t), 60, 400) * np.exp(-t / .32) * .5
def thud(a=1): t = tt(.38); return sweep(57 + 90 * np.exp(-t / .03)) * np.exp(-t / .10) * .85 + bp(nz(t), 1300, 7500) * np.exp(-t / .011) * .45
def tick(a=2600): t = tt(.05); return bp(nz(t), a * .7, a * 1.6) * np.exp(-t / .006)
def whoosh(a=.42): t = tt(a); return bp(nz(t), 500, 3500) * np.sin(np.pi * t / a) ** 2 * .6
def riser(a=1.6):
    t = tt(a); k = t / a; w = (bp(nz(t), 300, 1200) * (1 - k) + bp(nz(t), 1500, 8000) * k * .8 + sweep(110 * 2 ** (k * 2)) * .18) * k ** 2.2; m = int(.012 * SR); w[-m:] *= np.linspace(1, 0, m); return w * .7
def ring(a=.9): t = tt(a); return (sn(440, t) + sn(480, t)) * .18 * np.minimum(1, t / .01) * np.minimum(1, (a - t) / .02) * (.6 + .4 * np.sign(sn(20, t)))
def blip(a=1100): t = tt(.16); return sn(a, t) * np.exp(-t / .045) * np.minimum(1, t / .002) * .4
def ping(a=1400): t = tt(1.4); return (sn(a, t) + .4 * sn(a * 2.01, t)) * np.exp(-t / .32) * np.minimum(1, t / .002) * .28
def snap(a=1):
    t = tt(.5); w = bp(nz(t), 2500, 11000) * np.exp(-t / .02)
    for f in (1870, 2730, 4110): w = w + sn(f, t * (1 - .06 * t)) * np.exp(-t / .10) * .16
    return w * .8
def off(a=1): t = tt(.14); return bp(nz(t), 900, 5000) * np.exp(-t / .006) * .7 + sn(100, t) * np.exp(-t / .03) * .3
def metal(a=1.2): t = tt(a); return sum(sn(f, t) * np.exp(-t / k) * g for f, k, g in ((523, .5, .22), (1187, .35, .16), (2210, .22, .12), (3470, .14, .09))) + bp(nz(t), 2000, 9000) * np.exp(-t / .01) * .4
def heart(a=1): t = tt(.7); return sum(np.where(t >= o, sn(52, np.maximum(0, t - o)) * np.exp(-np.maximum(0, t - o) / .075), 0) * g for o, g in ((0, 1), (.26, .7)))
def buzz(a=.3): t = tt(a); return np.sign(sn(110, t)) * np.minimum(1, (a - t) / .03) * np.minimum(1, t / .005) * .16
def hum(a=2.4): t = tt(a); return (.5 * sn(50, t) + .35 * sn(100, t) + .12 * sn(150, t)) * np.minimum(1, t / .4) * np.minimum(1, (a - t) / .4) * .25
def siren(a=1.7): t = tt(a); return lp(np.sign(sweep(190 + 110 * np.sin(np.pi * t / a))), 900) * np.sin(np.pi * t / a) * .3
def glass(a=1):
    t = tt(1.5); w = bp(nz(t), 1800, 12000) * np.exp(-t / .05)
    for _ in range(40):
        i = int(rng.exponential(.2) * SR)
        if i < len(t) - 2000: u = np.arange(len(t) - i) / SR; w[i:] += sn(rng.uniform(2200, 9500), u) * np.exp(-u / rng.uniform(.02, .09)) * rng.uniform(.05, .2)
    return w
def power(a=1.8): t = tt(a); return lp(np.sign(sweep(25 + 140 * np.exp(-t / .5))), 700) * np.exp(-t / .6) * .5
LIB = {f.__name__: f for f in (boom, thud, tick, whoosh, riser, ring, blip, ping, snap, off, metal, heart, buzz, hum, siren, glass, power)}

def ff(*a): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], capture_output=True)
def main(proj, song, music_gain=.78, sfx_loud=.25, sfx_quiet=.36):
    B = os.path.join(proj, 'build'); T = json.load(open(os.path.join(B, 'timeline.json'), encoding='utf-8')); END = T['end']; N = int(round(END * SR)); fx = np.zeros((N, 2)); q = np.full(N, sfx_quiet); n = 0
    def put(w, t, g=1., pan=0.):
        i = int(round(t * SR)); w = np.asarray(w)[:max(0, N - i)]
        if i < 0: w = w[-i:]; i = 0
        fx[i:i + len(w), 0] += w * g * (1 - max(0, pan)); fx[i:i + len(w), 1] += w * g * (1 + min(0, pan))
    for s in T['shots']:
        for e in s['sfx']:
            t, name, g = e[0], e[1], e[2]; pan = e[3] if len(e) > 3 and e[3] else 0; f = LIB.get(name)
            if f is None: sys.exit('没有这种音效：%s。可用：%s' % (name, '、'.join(LIB)))
            put(f(e[4]) if len(e) > 4 and e[4] else f(), t, g, pan); n += 1
        if s['cut'] is not None:                        # 黑场时音效一起收住
            i = int((s['start'] + s['cut']) * SR); j = min(N, int(s['end'] * SR)); m = min(int(.03 * SR), max(1, j - i)); fx[i:i + m] *= np.linspace(1, 0, m)[:, None]; fx[i + m:j] = 0
    for a in T['sections']:
        i, j = int(max(0, a['t0']) * SR), int(a['t1'] * SR)
        if a['kind'] == '响':
            q[i:j] = sfx_loud
            if a['t0'] > 1.2: d = min(2., a['t0'] * .8); put(riser(d), a['t0'] - d, .5)
    k = 960; q = np.convolve(np.pad(q, k // 2, 'edge'), np.ones(k) / k, 'same')[k // 2:-(k // 2)][:N]
    r = ff('-i', song, '-ss', '%.6f' % T['musicStart'], '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_f32le', os.path.join(B, 'music.wav'))
    if r.returncode: sys.exit(r.stderr.decode('utf-8', 'replace'))
    m = wavfile.read(os.path.join(B, 'music.wav'))[1].astype(float); m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]
    whole = T['musicStart'] + END > T.get('songEnd', 1e9) - .5; fo = int((.02 if whole else 1.2) * SR); m[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; pk = abs(m).max(); m = m / max(1, pk / 1.05)     # 很多压制过的歌解码后会超过满刻度
    def fin(x, out):
        f = int(.02 * SR); x = x.copy(); x[-f:] *= np.linspace(1, 0, f)[:, None]; tmp = os.path.join(B, 'tmp.wav'); wavfile.write(tmp, SR, x.astype(np.float32))
        r = ff('-i', tmp, '-af', 'aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=false,aresample=48000', '-c:a', 'pcm_f32le', os.path.join(B, out)); os.remove(tmp)
        if r.returncode: sys.exit(r.stderr.decode('utf-8', 'replace'))
        y = wavfile.read(os.path.join(B, out))[1]; print('  %s 混音前峰值 %.2f，限幅后 %.3f，%.2f 秒' % (out, abs(x).max(), abs(y).max(), len(y) / SR))
    fin(m * music_gain + fx * q[:, None], 'mix.wav'); fin(fx * min(1, 1.25 / (abs(fx).max() + 1e-9)) * .75, 'sfx.wav'); os.remove(os.path.join(B, 'music.wav')); print('  音效 %d 个' % n)

if __name__ == '__main__': main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:]))

# -*- coding: utf-8 -*-
"""示例音乐：全部用公式合成，没有采样，也没有照着哪首歌写。和本仓库的代码一样是 MIT，可以随便用。
  python engine/py/demo_music.py [输出文件]      默认写 music/demo.m4a，每次生成的声音都一样
100 BPM，四拍子，75 小节，3 分钟。段落：前奏 4、爆点 12、安静 5、爆点 16、降档 8、爆点 12、安静 4、爆点 8、尾声 6 小节。
想改速度、和弦、段落，改下面几行就行，改完要重新 analyze。"""
import os, subprocess, sys, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000; BPM = 100; BEAT = 60 / BPM; START = .1                       # START：第一拍前留的一点空
PLAN = [('intro', 4), ('drop', 12), ('quiet', 5), ('peak', 16), ('mid', 8), ('drop', 12), ('quiet', 4), ('peak', 8), ('outro', 6)]
CHORDS = [(38, (62, 65, 69)), (34, (58, 62, 65)), (31, (55, 58, 62)), (33, (57, 61, 64))]     # 低音和三个和弦音（MIDI 音高），一小节换一个
RIFF = [0, 3, 6, 8, 11, 14]                                              # 低音在哪几个十六分音符上响
ARP = [0, 2, 1, 2, 0, 1, 2, 1]                                           # 琶音顺序，一个八分音符一个
rng = np.random.default_rng(20)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
filt = lambda w, f, kind, o=2: sosfilt(butter(o, f, kind, fs=SR, output='sos'), w)
saw = lambda f, t: 2 * ((f * t) % 1) - 1

def kick():
    t = tt(.42); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-t / .028)) / SR) * np.exp(-t / .13)) + filt(rng.normal(size=len(t)), 3000, 'high') * np.exp(-t / .004) * .25
def clap():
    t = tt(.3); n = filt(rng.normal(size=len(t)), [900, 6500], 'band'); return n * (np.exp(-t / .07) + .8 * np.exp(-abs(t - .012) / .004)) * .7 + np.sin(2 * np.pi * 185 * t) * np.exp(-t / .05) * .35
def hat(d):
    t = tt(d * 4); return filt(rng.normal(size=len(t)), 7500, 'high') * np.exp(-t / d) * .3
def bass(n, d):
    t = tt(d); w = saw(hz(n), t) + saw(hz(n) * 1.006, t) + 1.2 * np.sin(2 * np.pi * hz(n) * t); return filt(w, 420, 'low') * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02) * .42
def pluck(n):
    t = tt(.5); return filt(saw(hz(n), t) + saw(hz(n) * 1.004, t), 2600, 'low') * np.exp(-t / .12) * np.minimum(1, t / .003) * .22
def pad(notes, d):
    t = tt(d); w = sum(saw(hz(n) * k, t + n * .01) for n in notes for k in (.997, 1.003)); return filt(w, 900, 'low') * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .3) * .07

def build():
    bars = sum(n for _, n in PLAN); N = int((START + bars * 4 * BEAT + 2) * SR); dry = np.zeros((N, 2)); wet = np.zeros(N)
    K, C, H, O = kick(), clap(), hat(.018), hat(.07)
    def put(w, beat, g=1., pan=0., send=0.):
        i = int(round((START + beat * BEAT) * SR)); w = w[:max(0, N - i)] * g; dry[i:i + len(w), 0] += w * (1 - max(0, pan)); dry[i:i + len(w), 1] += w * (1 + min(0, pan)); wet[i:i + len(w)] += w * send
    b = 0
    for name, n in PLAN:
        for k in range(n):
            at = (b + k) * 4; low, ch = CHORDS[k % 4]; last = k == n - 1; loud = name in ('drop', 'peak'); full = name == 'peak'
            hole = loud and k % 8 == 7                                    # 每 8 小节最后一拍抽空，画面可以在这里停一下
            put(pad(ch, 4 * BEAT), at, {'intro': .5 + .12 * k, 'quiet': .8, 'outro': 1.1 - .13 * k}.get(name, .7), send=.5)
            for i, a in enumerate(ARP):
                if hole and i >= 6: continue
                put(pluck(ch[a] + (12 if full else 0)), at + i / 2, {'intro': .35 + .1 * k, 'quiet': .45, 'mid': .8, 'outro': .6 - .08 * k}.get(name, .8), (-.4, .4)[i % 2], .35)
            if loud or name == 'mid':
                for s in RIFF:
                    if not (hole and s >= 12): put(bass(low, .2 if name == 'mid' else .24), at + s / 4, .55 if name == 'mid' else 1.)
                for q in range(4):
                    if hole and q == 3: continue
                    if loud or q in (0, 2): put(K, at + q, 1. if loud else .55)
                    if q in (1, 3) and loud: put(C, at + q, .8, send=.15)
                for i in range(16 if full else 8):
                    x = i / (4 if full else 2)
                    if not (hole and x >= 3): put(O if x % 1 == .5 else H, at + x, .8 if loud else .4, .2)
            elif name == 'quiet':
                if not last: put(K, at, .3)
                put(H, at + 2, .3)
            elif name == 'intro' and k >= 2 and not last: put(K, at, .25)
        if name in ('drop', 'peak'):                                      # 爆点第一拍：一声低音加一把噪声
            t = tt(2.4); put(np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t / .08)) / SR) * np.exp(-t / .6) * .9 + filt(rng.normal(size=len(t)), 2500, 'high') * np.exp(-t / .35) * .25, b * 4, 1.1 if name == 'peak' else .9, send=.3)
        b += n
    t = tt(1.6); ir = rng.normal(size=(len(t), 2)) * np.exp(-t / .35)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); x = dry + np.stack([fftconvolve(wet, ir[:, c])[:N] for c in (0, 1)], 1) * .5
    x = np.tanh(x / np.percentile(abs(x), 99.7) * .95) * .86; f = int(1.5 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; return x

if __name__ == '__main__':
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'music', 'demo.m4a'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, 'a.wav'); wavfile.write(w, SR, build().astype(np.float32)); r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'aac', '-b:a', '128k', '-map_metadata', '-1', out])
        if r.returncode: sys.exit('编码失败')
    print('%s  %.1f MB' % (os.path.relpath(out), os.path.getsize(out) / 1e6))

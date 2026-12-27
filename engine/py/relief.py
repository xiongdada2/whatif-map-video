# -*- coding: utf-8 -*-
"""地形浮雕。base：全球底图（仓库里已带 relief.jpg，不用跑）；region：某个地区的高清浮雕，镜头推得很近（倍数 z>2）时用。
  python relief.py region 输出目录 西经度 南纬度 东经度 北纬度 [级别=8]
数据：AWS Terrain Tiles（公开数据，免登录），地址 s3.amazonaws.com/elevation-tiles-prod"""
import sys, os, math, io, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'

def tile(z, x, y, cache):
    p = os.path.join(cache, '%d_%d_%d.png' % (z, x, y))
    for i in range(4):
        try:
            if not os.path.exists(p):
                d = urllib.request.urlopen(URL % (z, x % (1 << z), y), timeout=25).read(); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p)
            a = np.asarray(Image.open(p).convert('RGB'), np.float32); return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        except Exception as e:
            err = e
            if os.path.exists(p): os.remove(p)
    print('瓦片缺失', z, x, y, err); return None

def bake(z, x0, x1, y0, y1, cache, k):
    os.makedirs(cache, exist_ok=True); H = np.zeros(((y1 - y0) * 256, (x1 - x0) * 256), np.float32); miss = 0
    with ThreadPoolExecutor(12) as ex:
        for (x, y), a in ex.map(lambda t: (t, tile(z, *t, cache)), [(x, y) for x in range(x0, x1) for y in range(y0, y1)]):
            if a is None: miss += 1
            else: H[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
    H = np.maximum(H, 0); gy, gx = np.gradient(H); nx, ny = -gx * k, -gy * k; s = (nx * -.6 + ny * -.6 + .53) / np.sqrt(nx * nx + ny * ny + 1); s = np.clip((s - .53) * .92 + .5, 0, 1); rng = np.random.default_rng(1)
    n = 40; r = Image.fromarray((rng.random((s.shape[0] // n, s.shape[1] // n)) * 255).astype('uint8')).resize((s.shape[1], s.shape[0]), Image.BICUBIC); s = np.clip(s + (np.asarray(r, np.float32) / 255 - .5) * .11, 0, 1)
    return Image.fromarray((s * 255).astype('uint8')), miss

if __name__ == '__main__':
    cache = os.environ.get('MVK_TILES', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'tiles'))
    if sys.argv[1] == 'base':
        im, miss = bake(5, 0, 32, 4, 24, cache, 1 / 260.); im.save(sys.argv[2], quality=int(sys.argv[3]) if len(sys.argv) > 3 else 80); print('base', im.size, '缺', miss)
    else:
        out = sys.argv[2]; w, s, e, n = map(float, sys.argv[3:7]); z = int(sys.argv[7]) if len(sys.argv) > 7 else 8; N = 1 << z
        X = lambda lo: (lo + 180) / 360 * N; Y = lambda la: (1 - math.log(math.tan(math.pi / 4 + math.radians(la) / 2)) / math.pi) / 2 * N
        x0, x1, y0, y1 = int(X(w)), int(X(e)) + 1, int(Y(n)), int(Y(s)) + 1; cnt = (x1 - x0) * (y1 - y0)
        if cnt > 1200: sys.exit('范围太大：%d 张瓦片，超过 1200。缩小范围或把级别降到 %d' % (cnt, z - 1))
        im, miss = bake(z, x0, x1, y0, y1, cache, 1 / (260. / 2 ** ((z - 5) * .55))); os.makedirs(out, exist_ok=True); im.save(os.path.join(out, 'region.jpg'), quality=86); f = 8192 / N
        json.dump(dict(box=[x0 * f, y0 * f, x1 * f, y1 * f], lonlat=[w, s, e, n], countries=[]), open(os.path.join(out, 'region.json'), 'w')); print('地区浮雕', im.size, '瓦片', cnt, '缺', miss)
        if miss > cnt * .02: sys.exit('缺的瓦片太多，请检查网络后重跑')

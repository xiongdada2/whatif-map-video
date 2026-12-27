# -*- coding: utf-8 -*-
"""生成地图底图 engine/data/world.json。由 python kit.py setup 调用，装好以后跑一次就行。
中国轮廓、断续线、钓鱼岛、岛礁点来自三个公开的 npm 包。它们各有各的许可，所以不放进仓库，第一次用时从 npm 官方仓库下载。
只取里面的 JSON 数据，不安装、不运行包里的任何程序；下载的文件和生成的底图都按写死的校验码核对，对不上就停。
网络慢可以换镜像：先设环境变量 NPM_REGISTRY=https://registry.npmmirror.com（校验码一样会查）。"""
import base64, hashlib, io, os, subprocess, sys, tarfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data'); CACHE = os.path.join(HERE, '..', 'cache', 'npm')
REG = os.environ.get('NPM_REGISTRY', 'https://registry.npmjs.org').rstrip('/')
# 包，地址，sha512，要取的文件 -> 存成什么
SRC = [('echarts 4.9.0', 'echarts/-/echarts-4.9.0.tgz', '+ugizgtJ+KmsJyyDPxaw2Br5FqzuBnyOWwcxPKO6y0gc5caYcfnEUIlNStx02necw8jmKmTafmpHhGo4XDtEIA==', 'package/map/json/china-contour.json', 'china-contour.json'),
       ('@surbowl/world-geo-json-zh 2.1.5', '@surbowl/world-geo-json-zh/-/world-geo-json-zh-2.1.5.tgz', 'w9Cf4uE+1RkD9gaFzHrlxL4zlTXnFaGJ9fZYsee8jr0lp2++yIBc1PMRJEvrALKFxk2LARNDssoYQdso2aEFIA==', 'package/world.zh.json', 'world.zh.json'),
       ('cn-atlas 0.1.2', 'cn-atlas/-/cn-atlas-0.1.2.tgz', 'boViEllOaFIANaZ4ujemMIR6ryDm1619qcdp20yEd5sAR/SF2uUAZLcV9IY7PlseaTCw4muSLSOPo1valLpOxw==', 'package/provinces.json', 'provinces.json')]
WORLD = 'fe6efe7af2b82f5a3b0c91d95ce2ac6b65eb91332c3c6979df9f81c6ec7c37ea'          # 和标准地图核对过的那一份底图
def sha(f): return hashlib.sha256(open(f, 'rb').read()).hexdigest()
def state():
    f = os.path.join(DATA, 'world.json'); return 'none' if not os.path.exists(f) else 'ok' if sha(f) == WORLD else 'bad'
def china():          # 台湾、藏南、钓鱼岛、断续线、南海诸岛等逐项查，有错就停
    if subprocess.run(['node', os.path.join(HERE, '..', 'js', 'geocheck.js')]).returncode: sys.exit('【停止】中国地图检查没有通过，请不要用这份底图')
def main():
    if state() == 'ok': print('地图底图：已经有了，校验码对得上'); china(); return
    os.makedirs(CACHE, exist_ok=True)
    for name, url, want, member, out in SRC:
        for i in range(3):
            try: d = urllib.request.urlopen(REG + '/' + url, timeout=60).read(); break
            except Exception as e: err = e; d = None
        if d is None: sys.exit('【停止】下载不了 %s：%s\n网络慢可以换镜像：设环境变量 NPM_REGISTRY=https://registry.npmmirror.com 再跑' % (name, err))
        if base64.b64encode(hashlib.sha512(d).digest()).decode() != want: sys.exit('【停止】%s 的校验码对不上，没有使用。换个网络或去掉镜像再试' % name)
        with tarfile.open(fileobj=io.BytesIO(d)) as t: open(os.path.join(CACHE, out), 'wb').write(t.extractfile(member).read())
        print('  下载 %s，校验码对得上' % name)
    if subprocess.run(['node', os.path.join(HERE, '..', 'js', 'build-geo.js'), CACHE]).returncode: sys.exit('【停止】底图没有生成')
    if state() != 'ok': os.remove(os.path.join(DATA, 'world.json')); sys.exit('【停止】生成的底图和核对过的那一份不一样，已经删掉。请确认 npm install 用的是仓库里的 package-lock.json')
    print('地图底图：生成好了，和核对过的那一份一模一样'); china()
if __name__ == '__main__': main()

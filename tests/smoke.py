# -*- coding: utf-8 -*-
"""短测试：拿示例片的前 4 小节（约 10 秒）从音乐分析一直做到成片和封面，约 1 分钟。
  python tests/smoke.py        要先装好依赖，跑过 python kit.py setup"""
import json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(ROOT, 'projects', 'smoke')
def kit(*a):
    print('\n$ python kit.py ' + ' '.join(a), flush=True); r = subprocess.run([sys.executable, 'kit.py', *a], cwd=ROOT)
    if r.returncode: sys.exit('没通过：' + ' '.join(a))
shutil.rmtree(P, ignore_errors=True); os.makedirs(P); EX = '../../examples/example_cable/'
for f, s in {'parts.js': "module.exports=require('%sparts.js');" % EX, 'story.js': "module.exports=require('%sstory.js');" % EX,
             'script.js': "const S=require('%sscript.js');module.exports={...S,use:['前奏'],sections:{'前奏':S.sections['前奏']},cover:{shot:2,beat:4}};" % EX}.items():
    open(os.path.join(P, f), 'w', encoding='utf-8').write(s + '\n')
kit('analyze', 'smoke', 'music/demo.m4a'); m = json.load(open(os.path.join(P, 'music.json'), encoding='utf-8'))
assert abs(m['bpm'] - 100) < .1 and m['beatsPerBar'] == 4 and m['sections'][0]['name'] == '前奏' and m['sections'][0]['end'] == 4, m['sections'][:2]
for c in ('china', 'render', 'mix', 'encode', 'check', 'cover'): kit(c, 'smoke')
for f in ('final.mp4', 'no-music.mp4', 'cover.jpg'): assert os.path.getsize(os.path.join(P, 'out', f)) > 20000, f
print('\n短测试：全部通过')

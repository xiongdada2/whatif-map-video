# -*- coding: utf-8 -*-
"""画面清单：写剧本之前，先写每一镜要看到什么、它怎么动、包里有还是要自己画。
python kit.py look 项目    没有就先写一份空表；填好再跑一次，合格了打印成表，和大纲一起给用户看。
写剧本以后，script 会拿这张清单对账：清单说要自己画的，剧本里没有、没试画、画出来不动，都不合格。"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import ACTIONS, THINGS, said, STOCK
TPL = """// 画面清单。先想观众要看到什么，再去包里找；包里没有就自己画，不要倒过来看包里有什么就用什么。
// no    第几镜
// see   观众看到什么：写东西的样子，不写意思。“一座长桥横在江面上”可以，“局势很危险”不行
// move  它怎么动：前面什么样，中间哪一下发生什么，最后变成什么样
// by    '包里有'、'自己画'、'只有字'
// part  包里有：写部件名，例如 'routes'，几个就写 ['routes','gauge']；自己画：给它起个英文名，画法写进 parts.js
// blind 只有自己画的才写。试画以后，假装没看过故事，只看那三张图，写你看见了什么
module.exports=[
  {no:1,see:'',move:'',by:'',part:''},
];
"""
def load(p):
    f = os.path.join(p, 'look.js')
    if not os.path.exists(f): return None
    r = subprocess.run(['node', '-e', "process.stdout.write(JSON.stringify(require(process.argv[1])))", os.path.abspath(f)], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: sys.exit('【停止】look.js 有语法错误：' + (r.stderr.strip().splitlines() or [''])[-1])
    return json.loads(r.stdout)
parts = lambda q: [x for x in (q.get('part') if isinstance(q.get('part'), list) else [q.get('part')]) if x]
def verify(Q):
    """清单本身写得行不行"""
    bad = []; s = lambda v: str(v or '').strip()
    if not isinstance(Q, list) or len(Q) < 2: return ['清单至少要写两镜']
    for i, q in enumerate(Q, 1):
        n = '第 %s 镜' % q.get('no', '？')
        if q.get('no') != i: bad.append('第 %d 行的 no 写成了 %s，要从 1 起一镜一行，不能跳' % (i, q.get('no')))
        by = q.get('by')
        if by not in ('包里有', '自己画', '只有字'): bad.append(n + '：by 只能写 包里有、自己画、只有字'); continue
        if len(s(q.get('see'))) < 6: bad.append(n + '：没写清观众看到什么东西')
        if by != '只有字' and (len(s(q.get('move'))) < 8 or re.match('(没有|无|不动|静止)', s(q.get('move')))): bad.append(n + '：没写清它怎么动，前面什么样，最后变成什么样')
        if by != '只有字' and not parts(q): bad.append(n + '：没写 part')
        t = s(q.get('see')) + '，' + s(q.get('move'))
        if by == '包里有':
            w = [x for x in parts(q) if x not in STOCK]; w and bad.append('%s：包里没有“%s”这种部件，改成 自己画' % (n, '、'.join(w)))
            for name, pat, ev, how in ACTIONS:
                if said(pat, t) and not any(x in ev for x in parts(q)): bad.append('%s：要看见“%s”，%s 演不出来。%s' % (n, name, '、'.join(parts(q)), '用 ' + how + '，或自己画' if how else '包里没有，要自己画'))
        if by == '自己画': [bad.append('%s：自己画的部件名“%s”要用英文字母，而且不能和包里的重名' % (n, x)) for x in parts(q) if not re.fullmatch(r'[A-Za-z]\w*', str(x)) or x in STOCK and x == parts(q)[0]]
    k = [q for q in Q if q.get('by') == '只有字']
    if len(k) > max(2, len(Q) * .1): bad.append('“只有字”的有 %d 镜，太多了，上限 %d 镜' % (len(k), max(2, int(len(Q) * .1))))
    return bad
def table(Q):
    return ['| 镜 | 观众看到什么 | 它怎么动 | 谁来画 |', '|---|---|---|---|'] + ['| %s | %s | %s | %s |' % (q.get('no'), q.get('see', ''), q.get('move', ''), '**自己画** ' + '、'.join(parts(q)) if q.get('by') == '自己画' else q.get('by', '') + ' ' + '、'.join(parts(q))) for q in Q]
if __name__ == '__main__':
    p = sys.argv[1]; f = os.path.join(p, 'look.js')
    if not os.path.exists(f): open(f, 'w', encoding='utf-8').write(TPL); print('已写空的画面清单：look.js。一镜一行填好，再跑一次这条命令。'); sys.exit(0)
    Q = load(p); bad = verify(Q); print('\n'.join(table(Q))); me = [q for q in Q if q.get('by') == '自己画']
    print('\n一共 %d 镜，自己画的 %d 镜。' % (len(Q), len(me)))
    if not me: print('注意：没有一样是自己画的。回头看故事最关键的那两三下，现成的部件真的演得出来吗？演不出来就自己画。')
    if bad: print('画面清单：不合格\n  ' + '\n  '.join(bad)); sys.exit(1)
    g = os.path.join(p, 'look-log.json'); old = json.load(open(g, encoding='utf-8')) if os.path.exists(g) else {}      # 记住曾经打算自己画的，后来悄悄换成现成的会被提醒
    for q in me: old[str(q['no'])] = q['see']
    json.dump(old, open(g, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('画面清单：合格。和大纲一起给用户看，用户点头再写剧本。自己画的先写进 parts.js，用 python kit.py try 项目 试画。')

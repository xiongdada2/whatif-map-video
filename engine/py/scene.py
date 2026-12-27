# -*- coding: utf-8 -*-
"""画面检查：渲染之前，从剧本里查画面空不空、字幕说到的东西画没画、画面文字有没有漏进制作用语、
外国表态的地点对不对、有没有替中国编台词。由 check.py script 调用。"""
import json, math, os, re

# 单独出现时等于“只有地图加光点”
WEAK = {'lights', 'city', 'pulse', 'halo', 'ring', 'label', 'sparks', 'radar', 'rect', 'plate', 'wave', 'dots'}
# 主要靠字的画面
TEXTY = {'text', 'title', 'card', 'rows', 'grid', 'bignum', 'countdown', 'screen', 'stamp', 'paper', 'callcard', 'checklist'}
END = lambda s, sh: min(s['len'], sh['cut'] / sh['_beat'] if sh.get('cut') is not None else s['len'])
num = lambda v, d=0.0: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else d

def fillmove(s):
    """国家变色、边界亮起也算画面在讲事"""
    return [num(v.get('at'), num((v.get('grow') or {}).get('at'))) for v in list(s['fill'].values()) + s['lit'] if isinstance(v, dict) and (v.get('at') is not None or v.get('grow') or v.get('out') is not None)]
def strong(l): return l.get('custom') or l['type'] not in WEAK or (l['type'] == 'lights' and l.get('offAt') is not None)
def units(s):
    """画面里有几样互相有关的东西。1 样以下就是“孤零零一个实物”：没有后果，也没有第二个相关的东西"""
    k = {}
    for l in s['layers']:
        t = l['type']; n = len(l.get('items') or l.get('rows') or [])
        if not strong(l) or t in ('text', 'title', 'stamp', 'wave', 'plate'): continue
        if l.get('custom'): k[t] = max(1, len(l['draws']) if isinstance(l.get('draws'), list) else 1); continue          # 自己写的部件：draws:['船','工厂'] 列几样算几样
        if t in ('harbor', 'assembly', 'shelf', 'queue', 'chat'): k[t] = 2                                    # 本身就是一个场景，里面有人、有物、有变化
        elif t in ('links', 'routes', 'chain', 'gauge', 'grid', 'tags', 'rows', 'checklist', 'bill'): k[t] = 2 if n >= 2 else 1
        elif t == 'icons': k['icons:' + str(l.get('icon'))] = 2 if (n or num(l.get('n'))) >= 3 else 1
        elif t == 'fleet': k['fleet:' + str(l.get('kind'))] = 2 if num(l.get('n'), 6) >= 3 and (l.get('stopAt') is not None or l.get('turnAt') is not None) else 1
        elif t in ('arc', 'line'): k['arc'] = k.get('arc', 0) + 1 / 3
        else: k[t + ':' + str(l.get('icon') or l.get('label') or '')] = 1
    if 'arc' in k: k['arc'] = 2 if k['arc'] > .99 else 1                                                      # 三条以上的线，看得出网
    return sum(k.values()) + (1 if fillmove(s) else 0)
def anim(v, o):
    if isinstance(v, dict) and 'from' in v and 'to' in v: a = num(v.get('at')); o += [a + .5, a + num(v.get('dur'), 1)]
def events(s):
    """本镜里画面发生变化的拍数（不算镜头推拉、字幕、震动）"""
    e = fillmove(s)
    for l in s['layers']:
        a = num(l.get('at')); t = l['type']; n = len(l.get('items') or []); ev = l.get('every')
        for k in ('at', 'out', 'breakAt', 'offAt', 'stopAt', 'turnAt', 'cutAt', 'signAt', 'shutAt', 'stampAt', 'flip', 'at2', 'go', 'emptyAt'):
            if isinstance(l.get(k), (int, float)): e.append(l[k])
        if t in ('rows', 'grid', 'icons', 'links', 'chain', 'tags', 'checklist', 'bill') and (ev != 0) and (n or l.get('rows')):
            st = num(l.get('cutAt'), a); e += [st + i * num(ev, 1 if t != 'icons' else 0) for i in range(n or len(l['rows']))]
        if t == 'icons' and l.get('offAt') is not None and num(l.get('offEvery')): e += [num(l['offAt']) + i * num(l['offEvery']) for i in range(n or int(num(l.get('n'))))]
        if t in ('gauge', 'shelf', 'queue'): g = num(l.get('go'), a); d = num(l.get('dur'), 4); e += [g + d * i / 4 for i in range(5)]
        if t in ('arc', 'line'): e.append(a + num(l.get('dur'), 1.2))
        if t == 'countdown' and ev: e += [a + i * ev for i in range(12)]
        if t == 'chat': e += [num(q[2]) for q in l['items'] if isinstance(q, list) and len(q) > 2]
        if t in ('bignum', 'donut') or (t == 'bill' and l.get('big')): e.append(a + num(l.get('dur') or l.get('roll') or l.get('rollBeats'), 2))
        if t == 'fleet': e += [a + 1, a + 2, a + 3]            # 一直在走
        if t in ('assembly', 'harbor') and l.get('stopAt') is None: e += [1, 2, 3]
        for v in l.values(): anim(v, e)
        if l.get('custom'): e += [1, 2]                        # 自己写的部件看不出时间，靠人看
    return sorted(e)
def bare(s, end):
    """只剩地图和光点的最长一段：（几拍，从第几拍起）"""
    S = [(num(l.get('at')), num(l.get('out'), 1e9)) for l in s['layers'] if strong(l)] + [(a, 1e9) for a in fillmove(s)]
    if not S: return end, 0
    t, m = 0, (0, 0)
    for a, b in sorted(S):
        if a - t > m[0]: m = (a - t, t)
        t = max(t, b)
    return max(m, (end - t, t))
my = lambda la: 4096 - 8192 / (2 * math.pi) * math.log(math.tan(math.pi / 4 + la * math.pi / 360))
def view(s):
    c = s['cam'] or [[0, [20, 25, .23]]]; A = c[0][1]; q = c[-1]; Z = q[2] if len(q) > 2 and isinstance(q[2], list) else q[1]
    return ((A[0] + Z[0]) / 2, (my(A[1]) + my(Z[1])) / 2, math.sqrt(A[2] * Z[2]), tuple(sorted((k, str(v.get('color') or v.get('flag')) if isinstance(v, dict) else str(v)) for k, v in s['fill'].items())))
def same(a, b):
    z = math.sqrt(a[2] * b[2]); dx = abs((a[0] - b[0] + 180) % 360 - 180) / 360 * 8192 * z
    return a[3] == b[3] and dx < 480 and abs(a[1] - b[1]) * z < 300 and max(a[2], b[2]) / min(a[2], b[2]) < 1.4

# 字幕说到的东西 -> 哪些部件或图标算画出来了
THINGS = [
    ('船', r'船|舰|货轮|航运', 'ship tanker cableship warship harbor'), ('油轮', r'油轮', 'tanker'), ('飞机', r'飞机|航班|客机|战机', 'plane'),
    ('港口', r'港口|码头|[^香\s]港(?!元|币|股)', 'port harbor'), ('卡车', r'卡车|货车', 'truck'), ('工厂', r'工厂|厂房|车间|生产线|流水线|停工|排产', 'factory assembly'),
    ('超市货架', r'超市|货架|限购|零食', 'shelf shop'), ('医院', r'医院|病房', 'hospital'), ('学校', r'学校|教室|课堂', 'school'), ('银行', r'银行|取款', 'bank'),
    ('人', r'孩子|老人|工人|司机|医生|护士|人群|排队|企业家|所有人', 'person queue crowd chat assembly podium'), ('芯片', r'芯片', 'chip'), ('石油', r'石油|原油|油价|汽油|加油', 'oil tanker'),
    ('粮食', r'粮食|粮仓|大米|小麦', 'grain'), ('手机', r'手机|短信|微信', 'phone chat screen'), ('电话', r'电话|来电', 'phone callcard wave'), ('卫星', r'卫星', 'satellite'),
    ('实验室', r'实验室', 'lab'), ('电', r'停电|断电|电厂|供电', 'power lights plug'), ('价格', r'涨价|翻倍|降价|物价|运费', 'tags bill gauge donut'), ('库存', r'库存|储备|存货', 'gauge shelf countdown'),
    ('零件', r'零件|包裹|货物', 'box assembly truck'),
    # 下面这些包里没有现成的，第三项空着，字幕说到就要自己画
    ('汽车', r'汽车|轿车|车流|车辆|堵车|出租车|公交|大巴|刹车', ''), ('公路', r'公路|高速(?!发展|增长)|马路|车道|隧道', ''), ('桥', r'大桥|长桥|跨海桥|断桥|桥面|桥(塌|断)', ''), ('跑道', r'跑道|停机坪|塔台', ''),
    ('火车', r'火车|高铁|列车|地铁|铁轨', ''), ('水坝', r'水坝|大坝|闸门|开闸', ''), ('塔吊', r'塔吊|吊车|起重机', ''), ('楼', r'大楼|高楼|楼房|楼塌', ''), ('油井', r'油井|油田|输油管', '')]
# 动作：字幕（或画面清单）说到，画面上就要真的发生。第三项是包里能演这个动作的部件，空的就要自己画
ACTIONS = [
    ('落地', r'迫降|落地|着陆|降落(?!费|伞|许可|权|引导|系统)|先落|落了(?!后|空|伍)|坠(毁|落|海|机)', set(), ''), ('起飞', r'起飞|升空', set(), ''), ('绕圈', r'绕圈|盘旋|打转|兜圈', set(), ''), ('撞', r'撞(?!见)', set(), ''), ('倒塌', r'塌|倒下|坍|砸(中|向|进|穿|烂|毁|塌)', set(), ''),
    ('断', r'(剪|切|炸|砍|扯|撞|折)断|断(开|成)|(线|缆|桥|路|索|管)[^，。]{0,3}断了', {'arc', 'links', 'routes'}, 'arc 的 breakAt，links、routes 的 cutAt'), ('爆炸', r'爆炸|炸(开|毁|掉|沉|飞|了)', set(), ''), ('着火', r'着火|起火|燃烧|烧(着|毁|起来)', set(), ''),
    ('沉', r'沉没|沉了|沉入', set(), ''), ('放水', r'开闸|放水|决堤|溃坝|淹', set(), ''), ('掉头', r'[掉调]头|返航', {'fleet'}, 'fleet 的 turnAt'), ('刹停', r'刹(车|停|住)|急停|追尾', set(), ''),
    ('涨价', r'涨价|涨到|抬价|加价|价[^，。]{0,3}涨', {'tags', 'bill', 'rows', 'gauge', 'grid'}, 'tags（要写旧价和新价）')]
KEY = {'arc': 'breakAt', 'links': 'cutAt', 'routes': 'cutAt', 'fleet': 'turnAt'}
STOCK = set('text label title city arc ring pulse halo sparks card rows stamp plate phone callcard wave countdown bignum screen grid envelope paper door key dots lights line radar rect prop icons fleet routes gauge shelf queue assembly harbor links chain donut bill tags chat podium checklist'.split())
def said(p, t):
    """句子里说没说到这个动作。“不能降落”“没断”不算"""
    return re.search(p, re.sub(r'(不能|无法|没法|不许|不准|禁止|没有|没|未|别|不)(同时|再|敢|肯|想|会|用)?(%s)' % p, '', t))
real = lambda s: s.get('fn') or any(l.get('custom') for l in s['layers'])
def drawn(s):
    o = set(str(x) for x in s['draws']) if real(s) else set()          # 只有自己画了东西，draws 才算数
    for l in s['layers']:
        o.add(l['type']); d = l.get('draws') if l.get('custom') else None; o |= set(d if isinstance(d, list) else [d] if d else [])
        for q in [l] + [q for q in (l.get('items') or []) if isinstance(q, dict)]: o |= {q[k] for k in ('icon', 'kind', 'product') if isinstance(q.get(k), str)}
        if l['type'] == 'fleet': o.add(l.get('kind', 'ship'))
        if l['type'] == 'routes': o.add(l.get('icon', 'ship'))
    return o

CAP = {'us': '华盛顿', 'gb': '伦敦', 'jp': '东京', 'fr': '巴黎', 'de': '柏林', 'ru': '莫斯科', 'in': '新德里', 'kr': '首尔', 'kp': '平壤', 'it': '罗马', 'es': '马德里', 'ca': '渥太华', 'au': '堪培拉', 'br': '巴西利亚', 'mx': '墨西哥城', 'ar': '布宜诺斯艾利斯',
       'za': '比勒陀利亚', 'eg': '开罗', 'sa': '利雅得', 'ir': '德黑兰', 'iq': '巴格达', 'tr': '安卡拉', 'id': '雅加达', 'my': '吉隆坡', 'th': '曼谷', 'vn': '河内', 'ph': '马尼拉', 'sg': '新加坡', 'pk': '伊斯兰堡', 'nl': '阿姆斯特丹', 'be': '布鲁塞尔', 'se': '斯德哥尔摩',
       'no': '奥斯陆', 'fi': '赫尔辛基', 'dk': '哥本哈根', 'pl': '华沙', 'ua': '基辅', 'gr': '雅典', 'pt': '里斯本', 'ch': '伯尔尼', 'at': '维也纳', 'ng': '阿布贾', 'ke': '内罗毕', 'et': '亚的斯亚贝巴', 'kz': '阿斯塔纳', 'mn': '乌兰巴托', 'nz': '惠灵顿', 'cl': '圣地亚哥',
       'co': '波哥大', 'pe': '利马', 'cu': '哈瓦那', 've': '加拉加斯', 'ae': '阿布扎比', 'qa': '多哈', 'cn': '北京'}
NOTCAP = {'悉尼': 'au', '墨尔本': 'au', '纽约': 'us', '洛杉矶': 'us', '芝加哥': 'us', '里约热内卢': 'br', '圣保罗': 'br', '孟买': 'in', '伊斯坦布尔': 'tr', '多伦多': 'ca', '温哥华': 'ca', '约翰内斯堡': 'za', '开普敦': 'za', '胡志明市': 'vn', '仰光': 'mm', '拉各斯': 'ng', '卡拉奇': 'pk',
          '迪拜': 'ae', '日内瓦': 'ch', '苏黎世': 'ch', '大阪': 'jp', '釜山': 'kr', '圣彼得堡': 'ru', '阿拉木图': 'kz', '奥克兰': 'nz', '上海': 'cn', '法兰克福': 'de', '慕尼黑': 'de', '米兰': 'it', '巴塞罗那': 'es'}
JARGON = r'一拍(?!即合|两散)|两拍|半拍|每拍|逐拍|小节|重音|卡点|切镜|分镜|转场|第.{1,3}镜'
MOTION = r'(一\w)(接)?一\w(?<!一旦)|一(\w)\3|依次|逐个|逐一'
SAY = r'回答|答复|回应|表态|声明|宣布|下令|喊话|警告|承诺|回了|答应|拒绝'

# 出分镜时必须逐条回答、和分镜一起给用户看的问题。写在剧本的 answers 里
ASK = {'发起方': '这件事是谁、为什么发起的？第几镜用哪几个字说清楚？', '成因': '题目说的事凭什么真的会发生？第几镜、画面上哪样东西让人看懂？', '名字': '编出来的公司、组织、人名搜过什么词？有没有同名、或前两个字相同的真公司？', '顶替': '有没有该看见的动作，却用清单、红叉、小人、文字代替了？哪几样是自己画的？', '常识': '哪几条后果最容易被评论区挑错？依据是什么？', '数字': '片里的数字各从哪里来？和字幕、画面对得上吗？', '先后': '按故事里的时间排一遍，有没有结果早于原因、一天里做完不可能的事？',
       '勾叉': '每个勾、叉、变红、变灰是什么意思？观众会不会看反？', '官方': '空讲台、没人回应、没人接电话这类画面，观众会以为是谁？会不会当成中国官方？', '离图': '哪几镜离开了地图？为什么放在地图上讲不清？', '结尾': '最后的问题观众真的能选吗？和当时的画面矛盾吗？'}
SCENES = {'harbor': '港口', 'assembly': '流水线', 'shelf': '货架', 'queue': '排队', 'gauge': '库存条', 'links': '四周物资断开', 'chain': '后果链', 'donut': '圆环', 'bill': '账单', 'tags': '价签', 'chat': '聊天', 'podium': '讲台', 'screen': '屏幕'}
MAP_MIN, MAP_SOFT, DARK_MAX = .30, .40, 26        # 拿四条做完的 3 分钟片子量过，地图时间是 33%、约 41%、56%、约 95%；连着离开地图最长 25.6 秒
PART = [(r'一半|半数|过半', .4, .6), (r'四分之一', .17, .33), (r'三分之一', .25, .42), (r'四分之三', .67, .83), (r'三分之二', .58, .75), (r'归零|空了(?!一)|用光|用完|一点不剩|全没', 0, .04), (r'见底|告急|所剩无几', 0, .3)]
BADTICK = r'^(无|没有|缺|停|断|空|取消|作废|关门|拒绝|失败|暂无|零|0)'; GOODX = r'通宵|重启|恢复|下线|开工|接通|完成|成功|复产|造出|修好|增产|开门'
def story(T, ok, S, N):
    """地图占比、离开地图的理由、同一画面重复、库存条、勾叉、先后、发起方、必答题"""
    show = lambda q: '、'.join(str(x) for x in q); dur = lambda x: x['end'] - x['start']; tot = sum(dur(x) for x, s, e in S)
    r = sum(dur(x) for x, s, e in S if not x['black']) / tot; ok(r >= MAP_MIN, '地图占的时间', '%.0f%%，最少 %.0f%%。先想能不能把船、工厂、货架用 pin、routes、icons 放到地图的真实位置上' % (r * 100, MAP_MIN * 100) if r < MAP_MIN else '%.0f%%' % (r * 100)); r < MAP_MIN or ok(r >= MAP_SOFT, '地图时间偏少', '%.0f%%。做完的几条片子从 33%% 到 95%%，多数在四成以上' % (r * 100) if r < MAP_SOFT else '', True)
    run = best = 0; a = b = 0
    for x, s, e in S:
        run = run + dur(x) if x['black'] else 0; a = (x['no'] if run and run == dur(x) else a)
        if run > best: best, b = run, (a, x['no'])
    ok(best <= DARK_MAX, '没有长时间离开地图', '第 %d 到 %d 镜连着 %.0f 秒没有地图，上限 %d 秒。中间插回地图：这件事发生在哪，下一个受影响的在哪' % (*b, best, DARK_MAX) if best > DARK_MAX else '最长 %.0f 秒' % best)
    w = [x['no'] for x, s, e in S if x['black'] and not s.get('offmap') and not s['thin']]; ok(not w, '离开地图都写了理由', '第 %s 镜是黑底，没写为什么不能放在地图上。先试 pin:{to:\'地名\'}；真放不了就写 black:\'理由\'' % show(w) if w else '')
    from collections import Counter
    q = Counter(s['offmap'] for x, s, e in S if s.get('offmap')); w = [k for k, v in q.items() if v > 3]; ok(not w, '离开地图的理由不是套话', '“%s”用了 %d 次，每镜写自己的理由' % (w[0], q[w[0]]) if w else '')
    # 同一种画面
    c = {}
    for x, s, e in S:
        for t in {(l['type'] if l['type'] in SCENES else 'card' if l['type'] in TEXTY and l['type'] not in ('text', 'title', 'stamp', 'bignum', 'countdown') else l['type'] + ':' + str(l.get('icon') or l.get('kind') or '')) for l in s['layers'] if strong(l) and l['type'] not in ('arc', 'line', 'text', 'title', 'stamp', 'label')}: c.setdefault(t, []).append(x['no'])
    w = []
    for t, v in c.items():
        lim = max(3, round(N * .1)) if t in SCENES else max(4, int(N * .2)) if t == 'card' else max(4, int(N * .25))
        if len(v) > lim: w.append('%s用了 %d 次（第 %s 镜），上限 %d 次' % (SCENES.get(t, '卡片清单' if t == 'card' else t.rstrip(':')), len(v), show(v), lim))
    ok(not w, '同一种画面不重复用', '；'.join(w) + '。合并讲同一件事的镜头，或换一种画法' if w else '')
    # 库存条
    G = [(x, q) for x, s, e in S for l in s['layers'] if l['type'] == 'gauge' for q in l.get('items') or []]; mx = {}; w = []
    for x, q in G:
        if q.get('max') is not None: mx.setdefault(q['name'], set()).add(q['max'])
        if q['full'] < max(q['from'], q['to']): w.append('第 %d 镜“%s”有 %g，比满格 %g 还多' % (x['no'], q['name'], max(q['from'], q['to']), q['full']))
    w += ['“%s”的满格写了好几种：%s' % (k, show(sorted(v))) for k, v in mx.items() if len(v) > 1]
    for x, s, e in S:
        it = [q for y, q in G if y is x]; t = x['show'].replace('|', '')
        for p, a0, b0 in PART:
            if it and re.search(p, t):
                v = [q for q in it if q['name'] in t] or it; o = ['%s剩 %.0f%%' % (q['name'], 100 * q['to'] / q['full']) for q in v if not a0 - 1e-6 <= q['to'] / q['full'] <= b0 + 1e-6]
                if o: w.append('第 %d 镜字幕说“%s”，画面上%s' % (x['no'], re.search(p, t).group(), '、'.join(o)))
                break
        for l in s['layers']:
            if l['type'] == 'shelf' and re.search('一半', t) and not .35 <= num(l.get('keep')) <= .65: w.append('第 %d 镜字幕说货架空了一半，keep 却是 %g' % (x['no'], num(l.get('keep'))))
    ok(not w, '库存条、货架和字幕对得上', '；'.join(w) if w else '')
    last = {}; w = []
    for x, q in G:
        if q['name'] in last and q['from'] > last[q['name']][1] + 1e-6: w.append('“%s”第 %d 镜已经掉到 %g，第 %d 镜又从 %g 开始' % (q['name'], last[q['name']][0], last[q['name']][1], x['no'], q['from']))
        last[q['name']] = (x['no'], q['to'])
    ok(not w, '库存前后接得上', '；'.join(w) + '。除非剧情里补了货' if w else '', True)
    w = ['第 %d 镜“%s %s”' % (x['no'], q[0], q[-1]) for x, s, e in S for l in s['layers'] if l['type'] == 'tags' for q in l.get('items') or [] if isinstance(q, list) and len(q) > 1 and re.fullmatch(r'[\d.,]+', str(q[-1]))]; ok(not w, '价签上的数字有单位', '；'.join(w) + '。写成“11 元”，名字写“汽油每升”' if w else '')
    # 勾和叉
    w = []
    for x, s, e in S:
        for l in s['layers']:
            if l['type'] == 'checklist' and l.get('mark') == 'tick': w += ['第 %d 镜“%s：%s”打了勾' % (x['no'], q[0], q[1]) for q in l.get('items') or [] if isinstance(q, list) and len(q) > 1 and re.search(BADTICK, str(q[1]))]
            if l['type'] == 'prop' and l.get('offAt') is not None and l.get('cross') is not False and re.search(GOODX, str(l.get('offText') or '') + x['show']) and not re.search('没|未|停|不', x['show']): w.append('第 %d 镜说的是好消息，图标却打了红叉' % x['no'])
    ok(not w, '勾和叉没有用反', '；'.join(w) if w else '')
    # 故事时间不倒退
    p = None; w = []
    for x, s, e in S:
        m = re.search(r'第\s*(\d+)\s*(秒|分钟|小时|天|周|个月|年)', x['time'] or '')
        if not m or ('虚构' not in x['tag'] and x['tag']): continue
        t = int(m[1]) * {'秒': 1, '分钟': 60, '小时': 3600, '天': 86400, '周': 604800, '个月': 2.6e6, '年': 3.15e7}[m[2]]
        if p and t < p[0]: w.append('第 %d 镜“%s”比第 %d 镜“%s”还早' % (x['no'], x['time'], p[1], p[2]))
        p = (t, x['no'], x['time'])
    ok(not w, '故事时间没有倒退', '；'.join(w) if w else '')
    # 空讲台、没人回应
    w = []; h = []
    for x, s, e in S:
        for l in s['layers']:
            if l['type'] == 'podium' and (not l.get('of') or re.search('中国|北京|中方|外交部', str(l['of']))): w.append('第 %d 镜的空讲台没写是谁的，会被看成中国官方没人回应。写 of:\'某某方发布会\'，或删掉' % x['no'])
        if re.search('没人(回答|回应|上台|说话|接(?!盘)|出面|负责)|无人(回应|接听|出面)', x['show']) and not any(l['type'] == 'podium' and l.get('of') for l in s['layers']): h.append('第 %d 镜“%s”' % (x['no'], x['show'].replace('|', '')))
    ok(not w, '空讲台写明是谁的', '；'.join(w) if w else ''); h and ok(False, '说清楚是谁没有回应，不要让人以为是中国官方', '；'.join(h), True)
    # 发起方
    P = T.get('premise') or {}; no = P.get('shot'); X = {x['no']: x for x, s, e in S}; z = lambda t: re.sub(r'[\W_]', '', str(t))
    if not (P.get('who') and P.get('why') and P.get('say') and no in X): ok(False, '开头交代了谁发起、为什么', '剧本里写 premise:{who:\'谁\',why:\'为什么\',shot:第几镜,say:\'画面上交代这件事的原字\'}。天灾或查不清也要告诉观众')
    else: x = X[no]; ok(z(P['say']) in z(x['show'] + ' '.join(x['texts'])) and x['start'] <= 25, '开头交代了谁发起、为什么', '第 %d 镜的画面上没有“%s”这几个字' % (no, P['say']) if z(P['say']) not in z(x['show'] + ' '.join(x['texts'])) else '第 %d 镜 %.0f 秒才说，要在 25 秒以内' % (no, x['start']) if x['start'] > 25 else '第 %d 镜，%.0f 秒' % (no, x['start']))
    m = re.search(VAGUE, str(P.get('why') or '')) or re.search(r'没有?人(承认|认领)|无人(承认|认领)', str(P.get('who') or '')); ok(not m and len(str(P.get('why') or '')) >= 4, '动机写清楚了', '“%s”不算动机。写清他想要什么：要钱、要地、要人、报复、保住什么。天灾就写谁趁机想要什么' % m.group() if m else '' if P.get('why') else 'premise 里没写 why')
    want = P.get('sayWant'); E = z(' '.join(x['show'] + ' '.join(x['texts']) for x, s, e in S if x['start'] <= 25)); ok(bool(want) and z(want) in E, '开头 25 秒内画面上说出了他想要什么', '写 sayWant:\'画面上的原字\'，25 秒内要出现' if not want else '前 25 秒的画面上没有“%s”' % want if z(want) not in E else '“%s”' % want)
    A = T.get('answers') or {}; w = [k for k in ASK if len(str(A.get(k) or '')) < 8]; ok(not w, '常识问题都回答了', '剧本的 answers 里缺：' + '；'.join('%s（%s）' % (k, ASK[k]) for k in w) if w else '')
    # 回答和画面对账
    v = []; al = z(' '.join(x['title'] + x['show'] + ' '.join(x['texts']) for x, s, e in S)); t = str(A.get('离图') or ''); n = {int(i) for i in re.findall(r'\d+', t)}; dk = [x['no'] for x, s, e in S if x['black']]
    for i, j in re.findall(r'(\d+)\s*(?:到|至|-|~)\s*(\d+)', t): n |= set(range(int(i), int(j) + 1))
    if re.search('片头|标题', t): n.add(1)
    m = [i for i in dk if i not in n]; t and m and v.append('“离图”没说到第 %s 镜，这几镜也离开了地图' % show(m))
    for k in ('发起方', '成因'):
        t = str(A.get(k) or '')
        if t and not re.search(r'第\s*\d+', t): v.append('“%s”没写在第几镜' % k)
        v += ['“%s”引的“%s”画面上找不到' % (k, q) for q in re.findall(r'“([^”]{2,})”', t) if z(q) not in al]
    ok(not v, '回答和画面对得上', '；'.join(v) if v else '')
    if not w: print('  —— 下面这张表和分镜一起给用户看'); [print('     %s：%s\n       答：%s' % (k, ASK[k], A[k])) for k in ASK]
    return r
# ---------- 动机、最响那一下、连着远景、看图记录 ----------
VAGUE = r'没有?人(承认|认领|知道)|无人(承认|认领)|查不(到|清|出)|不明(?!的)|未知|不清楚|不知道|说不清|成谜|是个谜'
WEAKPEAK = r'排队|排起|长队|观望|紧张|升级|关注|讨论|开会|表态|震惊|恐慌|气氛|蔓延|开始(变|受)|受到影响|陷入'
def peak(T, ok, S):
    """全片最响的一下（或最响的几下之一）必须写明发生什么大事，并且画面真的在那一拍变"""
    L = [s for s in T['sections'] if s['kind'] == '响' and s.get('level') is not None] or [s for s in T['sections'] if s['kind'] == '响']; bt = T['beat']; X = {x['no']: (x, s) for x, s, e in S}
    if not L: ok(False, '这段音乐没有爆点', '最大的事放在音乐变化最明显的地方，自己看着定', True); return
    top = max(s.get('level') or 0 for s in L); C = [s for s in L if (s.get('level') or 0) >= top - 1]; at = lambda t: next((x['no'] for x, s, e in S if x['start'] - .05 <= t < x['end'] - .05), 0)
    where = '；'.join('%s第 1 拍，%.2f 秒，第 %d 镜' % (s['name'], s['t0'], at(s['t0'])) for s in C); P = T.get('peak') or {}; print('  最响的一下：%s' % where)
    if P.get('shot') not in X or len(str(P.get('what') or '')) < 6: ok(False, '写明了最响那一下发生什么大事', "剧本里写 peak:{shot:第几镜,beat:第几拍,what:'谁怎么了，一眼看得见'}。最响的在：" + where); return
    x, s = X[P['shot']]; b = num(P.get('beat')); t = x['start'] + b * bt + (T['offset'] - T['musicStart'] if x['no'] == 1 else 0); near = min(abs(t - s0['t0']) for s0 in C)
    ok(near <= bt * 1.01, '大事放在最响的那一下', '写的是第 %d 镜第 %g 拍，%.2f 秒；最响的在 %s' % (x['no'], b, t, where) if near > bt * 1.01 else '第 %d 镜“%s”' % (x['no'], P['what']))
    m = re.search(WEAKPEAK, P['what']); ok(not m, '最响那一下是一件大事，不是一种状态', '“%s”里的“%s”是慢慢形成的状态。换成一瞬间发生、回不了头的事：撞上、炸断、倒下、被抢走、被撤掉' % (P['what'], m.group()) if m else '')
    ev = [q for l in s['layers'] if strong(l) and l['type'] not in ('label',) for q in ([num(l['at'])] if l.get('at') is not None else []) + [num(l[k]) for k in ('breakAt', 'offAt', 'stopAt', 'turnAt', 'cutAt', 'signAt', 'shutAt', 'stampAt', 'flip', 'emptyAt') if isinstance(l.get(k), (int, float))]] + fillmove(s)
    ok(any(abs(q - b) <= .75 for q in ev), '最响那一拍画面真的变了', '第 %d 镜第 %g 拍没有东西出现、断开、停下或熄灭。让那件大事就在这一拍发生' % (x['no'], b) if not any(abs(q - b) <= .75 for q in ev) else '')
    H = [(e['power'], e['shot'], e['t']) for e in T['events']]; mx = max([h[0] for h in H] or [0]); h = max([q[0] for q in H if abs(q[2] - t) < .3] or [0]); ok(h >= 1 and h >= mx - .1, '最重的一下给了这件大事', '这里的力度是 %g，全片最重的是 %g。最响那一下写 1.2 左右，别处都要轻一些' % (h, mx) if h < 1 or h < mx - .1 else '')
def far(ok, S):
    """连着几镜都是差不多大小的远景：看不清事情发生在哪"""
    run = []; w = []
    def end():
        if len(run) >= (5 if all(v < .4 for _, v in run) else 4): w.append('第 %d 到 %d 镜' % (run[0][0], run[-1][0]))
    for x, s, e in S:
        z = None if x['black'] else view(s)[2]; q = [v for _, v in run]
        if z is None or z >= 1.3: end(); run = []; continue
        if q and max(q + [z]) / min(q + [z]) >= 1.5: end(); run = run[-1:] if max(run[-1][1], z) / min(run[-1][1], z) < 1.5 else []
        run.append((x['no'], z))
    end(); ok(not w, '没有连着几镜都是远景', '%s都是差不多大小的远景，事情小得看不清。至少一镜拉近到发生的地方（倍数 2 以上），或换到下一个受影响的地方' % '、'.join(w) if w else '')
    Z = [view(s)[2] for x, s, e in S if not x['black']]; len(Z) >= 5 and ok(max(Z) >= 1.3, '有近景', '全片地图最近的一镜倍数只有 %.2f' % max(Z) if max(Z) < 1.3 else '', True)
EMPTY = r'^(没问题|没有问题|无|ok|好|很好|正常|不错|可以|已改|改了|已修改|已修复|优化|调整|改进|完善|同上|略|检查过|看过)+[。，,.！!]*$'
def rounds(T, ok, p, hand):
    """看图返工记录：够不够三遍、是不是空话、最后一遍有没有看现在这一版。查不出是不是真的看了"""
    soft = not hand; R = T.get('rounds') or []; N = len(T['shots']); f = os.path.join(p, 'review-log.json'); G = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    if not R: ok(False, '看图返工记录', "还没有。每次 preview 后放大看图，写进剧本 rounds:[{ok:[没问题的镜号],fix:[[镜号,'看到什么','改了什么']]}]，至少三遍，最后一遍没有新问题", soft); return
    ok(len(R) >= 3, '看图返工至少三遍', '只写了 %d 遍' % len(R) if len(R) < 3 else '%d 遍' % len(R), soft); w = []; seen = []
    for i, r in enumerate(R, 1):
        if not isinstance(r, dict): w.append('第 %d 遍的写法不对' % i); continue
        F = [q if isinstance(q, list) else [q] for q in r.get('fix') or []]; last = i == len(R); W = {int(a): str(b).strip() for a, b in (r.get('saw') or {}).items() if str(a).isdigit()} if isinstance(r.get('saw'), dict) else {}; k = (set(W) if last else {q for q in r.get('ok') or [] if isinstance(q, int)}) | {q[0] for q in F if q and isinstance(q[0], int)}
        if last and F: w.append('最后一遍还有 %d 处新问题，改完要再看一遍' % len(F))
        if not last and not F: w.append('第 %d 遍一处问题都没写，后面却又看了一遍' % i)
        if last and set(range(1, N + 1)) - k: w.append('最后一遍要逐镜写看到了什么：saw:{1:\'…\',2:\'…\'}。还缺第 %s 镜' % '、'.join(map(str, sorted(set(range(1, N + 1)) - k))))
        if last:
            cap = {x['no']: re.sub(r'\W', '', x['show']) for x in T['shots']}; b = [n for n, t in W.items() if len(t) < 10 or re.match(EMPTY, t) or cap.get(n) and cap[n] in re.sub(r'\W', '', t) and len(re.sub(r'\W', '', t)) < len(cap[n]) + 8]
            if b: w.append('最后一遍第 %s 镜没写画面上看到的东西，只抄了字幕或写得太空' % '、'.join(map(str, b)))
            if len(set(W.values())) < len(W): w.append('最后一遍有几镜写得一字不差')
        if not last and len(k) < N * .7: w.append('第 %d 遍只写了 %d 镜，全片 %d 镜，每一镜都要写到' % (i, len(k), N))
        for q in F:
            a, b = (str(q[1]).strip() if len(q) > 1 else ''), (str(q[2]).strip() if len(q) > 2 else '')
            if len(a) < 6 or len(b) < 4 or re.match(EMPTY, a, re.I) or re.match(EMPTY, b, re.I): w.append('第 %d 遍第 %s 镜写得太空：“%s”“%s”。写清看到什么、改成什么' % (i, q[0] if q else '？', a, b))
            elif a in seen: w.append('第 %d 遍第 %s 镜和前面写的一字不差' % (i, q[0]))
            seen.append(a)
    ok(not w, '看图记录写得具体', '；'.join(w) if w else '', soft)
    ok(len(G) >= len(R), '每一遍都出过新的预览图', '记录写了 %d 遍，preview 只留下 %d 个不同的版本。改完要重新 preview 再看' % (len(R), len(G)) if len(G) < len(R) else '%d 个版本' % len(G), soft)
    ok(bool(G) and G[-1]['sha'] == T['sha'], '最后看的是现在这一版', '最后一次 preview 之后剧本又改过，重新 preview，再看一遍' if not G or G[-1]['sha'] != T['sha'] else '', soft)
def overlap(p, ok, N):
    f = os.path.join(p, 'build', 'overlap.json')
    if not os.path.exists(f): ok(False, '叠压检查没有跑', '用 python kit.py script 项目，不要单独跑 check.py'); return 0
    D = json.load(open(f, encoding='utf-8')); w = ['第 %d 镜 %s（%g 拍）' % (q['no'], q['what'], q['beats']) for q in D['overlap']]; n = len({q['no'] for q in D['overlap']})
    ok(not w, '图标、文字、卡片没有互相压住', '；'.join(w) + '。挪开、缩小或拉近镜头；地图上挨得近的用 dx、dy 错开，会自动拉线连回原位。故意叠的写 over:\'理由\'' if w else '')
    ok(not D['land'], '船和航线都在海上', '；'.join('第 %d 镜' % q['no'] + '、'.join(([' %d 艘里有 %d 艘在陆地上' % (q['of'], q['ships'])] if q['ships'] else []) + ([' 航线有 %d%% 穿过陆地' % q['line']] if q['line'] > 12 else [])) for q in D['land']) + '。用 via:[[经,纬],…] 沿海绕开；真是运河、江河里的船写 ashore:\'理由\'' if D['land'] else '')
    D.get('dot') and ok(False, '字幕贴着引线指的地点，看不清是哪里', '、'.join(D['dot']) + '。把镜头往下挪一点，让那个地方露出来', True)
    B = D.get('brief') or []; B and ok(False, '有一下子压住的地方，请看图', '；'.join('第 %d 镜 %s' % (q['no'], q['what']) for q in B), True)
    D['small'] and ok(False, '钉在地图上的小画面里字太小', '；'.join('第 %d 镜 %s' % (q['no'], '、'.join(q['t'][:4])) for q in D['small']) + '。pin 的 w 调大，或删掉这些字', True)
    o = D['over']; lim = max(2, round(N * .1)); ok(len({q['no'] for q in o}) <= lim, '故意叠压的镜头不多', '%d 镜写了 over，上限 %d 镜' % (len({q['no'] for q in o}), lim)); w = [q for q in o if len(q['why']) < 4 or q['why'] in ('true', '1')]; ok(not w, '故意叠压都写了理由', '第 %s 镜的 over 没写理由' % show2(w) if w else '')
    o and ok(False, '这些是故意叠的，请看图确认', '；'.join('第 %d 镜 %s：%s' % (q['no'], q['name'], q['why']) for q in o), True); return n
show2 = lambda q: '、'.join(str(x['no']) for x in q)

# ---------- 动作要真的发生，不许拿现成的顶替；画面清单对账 ----------
def acting(ok, S, T, p):
    f = os.path.join(p, 'build', 'overlap.json') if p else ''; D = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; mo = {(q['no'], q['type']): q for q in D.get('motion') or []}
    w = []; f2 = []
    for x, s, e in S:
        t = re.sub(r'\{[\w?-]+\}|\|', '', x['show'])
        for name, pat, ev, how in ACTIONS:
            m = said(pat, t)
            if not m: continue
            good = any(l['type'] in ev and (l['type'] not in KEY or l.get(KEY[l['type']]) is not None) and (l['type'] != 'gauge' or l.get('rise')) and (l['type'] != 'tags' or all(isinstance(q, list) and len(q) > 2 for q in l.get('items') or [''])) for l in s['layers'])
            good = good or any(l.get('custom') and any(name in d or re.search(pat, d) or d in t for d in l.get('does') or []) for l in s['layers'])
            if not good: w.append('第 %d 镜说“%s”，画面上没有真的发生。%s' % (x['no'], m.group(), ('用 ' + how + '，或自己画') if how else '包里演不出来，自己画一个会动的部件，写 does:[\'%s\']' % name))
        for l in s['layers']:
            q = mo.get((x['no'], l['type']))
            if l.get('custom') and l.get('does') and q and q['ch'] < .04: f2.append('第 %d 镜的 %s 说会“%s”，从头到尾却几乎没动' % (x['no'], l['type'], '、'.join(l['does'])))
            if l['type'] == 'queue' and re.search('车|船|飞机|航班|货', str(l.get('head') or '') + str(l.get('sub') or '')): f2.append('第 %d 镜的 queue 画的是排队的小人，不能当“%s”' % (x['no'], l.get('head') or l.get('sub')))
            if l.get('draws') and not l.get('custom'): f2.append('第 %d 镜在包里的 %s 上写了 draws。draws 只能写在自己画的部件上' % (x['no'], l['type']))
            if l['type'] == 'tags' and any(isinstance(q, list) and len(q) > 2 for q in l.get('items') or []):
                a = num(l.get('at')); fl = num(l.get('flipAt'), a)
                if fl - a < 1.5: f2.append('第 %d 镜的旧价只停了 %g 拍，看不出涨了。至少停 1.5 拍' % (x['no'], fl - a))
                elif e - fl < 1: f2.append('第 %d 镜刚翻出新价就切走了，新价至少停 1 拍' % x['no'])
        if s['draws'] and not real(s): f2.append('第 %d 镜写了 draws，却没有自己画的部件' % x['no'])
    ok(not w, '说到的动作都真的发生了', '；'.join(w) + '。清单打勾、红叉、小人、文字都不能代替动作' if w else ''); ok(not f2, '没有拿别的东西顶替', '；'.join(f2) if f2 else '')
    if p: looklist(ok, S, T, p)
    U = json.dumps([[s['layers'], s['cam'], s['fill'], s['lit'], x['show']] for x, s, e in S], ensure_ascii=False); u = [k for k in T['places'] if k not in U]; u and ok(False, '登记了却没用上的地名', '、'.join(u) + '。删掉，免得和分镜对不上', True)
def looklist(ok, S, T, p):
    """剧本和画面清单对账"""
    import look
    Q = look.load(p)
    if Q is None: ok(False, '画面清单', '还没有。先跑 python kit.py look 项目，写清每镜要看到什么、怎么动、谁来画'); return
    b = look.verify(Q); ok(not b, '画面清单写得完整', '；'.join(b) if b else '%d 镜，自己画的 %d 镜' % (len(Q), sum(q.get('by') == '自己画' for q in Q))); X = {x['no']: (x, s) for x, s, e in S}; w = []; tr = []
    f = os.path.join(p, 'tryout', 'log.json'); G = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    if len(Q) != len(X): w.append('清单有 %d 镜，剧本有 %d 镜，改成一样' % (len(Q), len(X)))
    for q in Q:
        if q.get('no') not in X: continue
        n = q['no']; x, s = X[n]; has = {l['type'] for l in s['layers']}; mine = {l['type'] for l in s['layers'] if l.get('custom')}; miss = [k for k in look.parts(q) if k not in has]
        if q.get('by') == '自己画' and not mine: w.append('第 %d 镜清单写的是自己画（%s），剧本里却没有自己画的部件' % (n, q.get('see')))
        elif miss: w.append('第 %d 镜清单里的 %s，剧本没有用上' % (n, '、'.join(miss)))
        if q.get('by') != '自己画': continue
        for k in [k for k in look.parts(q) if k in mine]:
            g = G.get(k)
            if not g: tr.append('%s 没有单独试画过' % k)
            elif g['sha'] != T['parts'].get(k): tr.append('%s 试画以后又改过，重新 try 一次' % k)
            elif g['ch'] < .04: tr.append('%s 前、中、后三张几乎一样' % k)
        t = re.sub(r'\W', '', str(q.get('blind') or ''))
        if len(t) < 12: tr.append('第 %d 镜没写 blind：遮住字幕、假装没看过故事，只看三张图看见了什么' % n)
        elif t in re.sub(r'\W', '', str(q.get('see')) + str(q.get('move'))): tr.append('第 %d 镜的 blind 是从清单里抄的，要写真的看见的' % n)
    ok(not w, '剧本和画面清单对得上', '；'.join(w) if w else ''); ok(not tr, '自己画的都试画过，遮住字幕也看得懂', '；'.join(tr) if tr else '')
    g = os.path.join(p, 'look-log.json'); old = json.load(open(g, encoding='utf-8')) if os.path.exists(g) else {}; now = {str(q.get('no')) for q in Q if q.get('by') == '自己画'}; c = ['第 %s 镜（%s）' % (k, v) for k, v in old.items() if k not in now]
    c and ok(False, '原来说要自己画，后来换成了现成的，要告诉用户', '；'.join(c), True)
    if not now and len(Q) >= 6: ok(False, '全片没有一样是自己画的', '回头看最关键的那两三下，现成的部件真的演得出来吗', True)

def scene(T, ok, countries, p=None, hand=False):
    """T=timeline.json，ok=check.py 的报告函数，countries={两位代码:中文国名}"""
    P0 = p; print('画面'); sh = T['shots']; N = len(sh); S = []
    for x in sh: x['_beat'] = T['beat']; S.append((x, x['scene'], END(x['scene'], x)))
    show = lambda q: '、'.join(str(x) for x in q)
    # 1 只有地图加光点（黑底只有字幕也算）
    th = [x['no'] for x, s, e in S if not any(strong(l) for l in s['layers']) and not fillmove(s)]
    bad = [x['no'] for x, s, e in S if x['no'] in th and not s['thin']]
    ok(not bad, '没有“只有地图加光点”的镜头', '第 %s 镜只有地图或黑底，加光点、光圈、灯光、地名。把字幕说到的东西画出来；真是故意留白，就在这一镜写 thin:\'理由\'' % show(bad) if bad else '%d 镜里 %d 镜，都写了留白的理由' % (N, len(th)) if th else '%d 镜里 0 镜' % N)
    # 1b 孤零零一个实物：黑底一个图标、海上一条船，看不出后果
    al = [x['no'] for x, s, e in S if x['no'] not in th and units(s) < 2]; bad = [x['no'] for x, s, e in S if x['no'] in al and not s['thin']]
    ok(not bad, '没有“孤零零一个实物”的镜头', '第 %s 镜只有一样东西，看不出谁受影响。加上后果：连着它的东西停了、数字掉了、另一方在争。故意留白才写 thin' % show(bad) if bad else '%d 镜里 %d 镜%s' % (N, len(al), '（第 %s 镜），写了留白的理由' % show(al) if al else ''))
    lim = max(2, int(N * .1)); ok(len(th) + len(al) <= lim, '留白的镜头不多', '光点 %d 镜，孤立实物 %d 镜，合起来上限 %d 镜' % (len(th), len(al), lim))
    # 2 空地图太久
    b = [(x['no'],) + bare(s, e) for x, s, e in S if x['no'] not in th]; w = ['第 %d 镜从第 %g 拍起空了 %g 拍' % (n, t, d) for n, d, t in b if d > 2 + 1e-6]
    ok(not w, '没有空着的地图', '；'.join(w) + '。主体要在 2 拍以内出现' if w else '最长空 %g 拍' % max([q[1] for q in b] or [0]))
    # 3 镜头里要有变化
    w = [x['no'] for x, s, e in S if x['no'] not in th and e > 4 and not any(.4 <= t < e - .2 for t in events(s))]
    ok(not w, '每镜画面里都有变化', '第 %s 镜从头到尾一个样。让主体在镜头里变：停下、掉头、变空、掉下去、熄灭' % show(w) if w else '')
    # 4 实物画面的比例
    ob = [x['no'] for x, s, e in S if any((l.get('custom') or l['type'] not in TEXTY and strong(l)) for l in s['layers']) or fillmove(s)]; r = len(ob) / N
    ok(r >= .4, '有实物的镜头够多', '%d/%d 镜（%.0f%%）' % (len(ob), N, r * 100) + ('' if r >= .4 else '，至少 40%。其余只有字、卡片、清单')); r < .4 or ok(r >= .6, '实物画面占大头', '只有 %.0f%%，最好 60%% 以上' % (r * 100) if r < .6 else '', True)
    # 5 取景重复
    M = [(x['no'], view(s)) for x, s, e in S if not x['black']]; g = max(([n for n, v in M if same(u, v)] for _, u in M), key=len, default=[])
    ok(len(g) < 4 or len(g) / N <= .3, '取景不重复', ('第 %s 镜几乎是同一个画面，占 %.0f%%，上限 30%%。换远近、换地方' % (show(g), len(g) / N * 100)) if len(g) >= 4 and len(g) / N > .3 else '最像的一组 %d 镜' % len(g))
    row = [a[0] for a, b, c in zip(M, M[1:], M[2:]) if c[0] - a[0] == 2 and same(a[1], b[1]) and same(b[1], c[1])]; ok(not row, '没有连着三镜同一个取景', '从第 %s 镜起' % show(row) if row else '', True)
    share = story(T, ok, S, N); peak(T, ok, S); far(ok, S); nov = overlap(p, ok, N) if p else 0
    # 6 字幕说到的东西要画出来
    w = []
    for x, s, e in S:
        d = drawn(s); q = re.sub(r'\{[\w?-]+\}|\|', '', x['show'])
        for n, p, k in THINGS:
            if re.search(p, q) and n not in d and not d & set(k.split()) and not any(re.search(p, y) for y in d): w.append('第 %d 镜说到%s，%s' % (x['no'], n, '可以用 ' + k.split()[0] if k else '包里没有，要自己画'))
    ok(not w, '字幕说到的东西都画出来了', '；'.join(w) + '。自己画的部件写 draws，说明画了什么' if w else '')
    acting(ok, S, T, P0)
    w = [x['no'] for x, s, e in S for l in s['layers'] if l['type'] == 'text' and l.get('text') and x['show'] and re.sub(r'\W', '', l['text']) in re.sub(r'\W', '', x['show'])]; ok(not w, '大字没有重复字幕', '第 %s 镜的大字和字幕是同一句，留一个' % show(w) if w else '')
    # 7 画面文字里不出现制作用语，也不复述动画
    alltxt = lambda x: [x['show'].replace('|', ''), x['title'], x['time']] + x['texts']
    w = ['第 %d 镜“%s”' % (x['no'], t) for x in sh for t in alltxt(x) if re.search(JARGON, t)]; ok(not w, '画面文字没有制作用语', '；'.join(w) + '。拍子、小节、重音、卡点只写在制作说明里。字幕写发生了什么、后果是什么' if w else '')
    w = ['第 %d 镜“%s”' % (x['no'], x['show'].replace('|', '')) for x in sh if re.search(MOTION, x['show'])]; ok(not w, '这些字幕是不是只在复述动画', '；'.join(w) + '。观众已经看见的动作不用再说一遍，换成后果或数字' if w else '', True)
    # 8 外国表态的地点：写国名或首都
    w = []; h = []
    def who(no, f, n):
        if not f or f == '?' or not n: return
        n = re.sub(r'\s', '', n); C = countries.get(f, '')
        if n in (C, CAP.get(f)) or (C and n.startswith(C)): return
        if n in NOTCAP or n in T['places']: w.append('第 %s 镜“%s”不是%s的首都，写“%s”' % (no, n, C, CAP.get(f, C)))
        elif n in CAP.values() or n in countries.values(): w.append('第 %s 镜“%s”配的是%s的国旗' % (no, n, C))
        else: h.append('第 %s 镜“%s”（%s）' % (no, n, C))
    for x, s, e in S:
        c = T.get('cast', {}).get(x['who']);
        if c: who(x['no'], c.get('flag'), c.get('name'))
        for l in s['layers']:
            if l['type'] in ('grid', 'plate'):
                for q in (l.get('items') or [l]):
                    if isinstance(q, dict): who(x['no'], q.get('flag'), q.get('name') or (q.get('text') if l['type'] == 'plate' else None))
    ok(not w, '各国表态的地点', '；'.join(w) if w else ''); h and ok(False, '这些说话的人和国旗请人工核对', '；'.join(dict.fromkeys(h)), True)
    # 9 不替中国编台词：普通字幕也查，不只查 who
    w = []; h = []; others = [v for k, v in list(countries.items()) + list(CAP.items()) if k != 'cn']
    for x, s, e in S:
        t = x['title'] + ' ' + x['show'].replace('|', '') + ' ' + ' '.join(x['texts']); cn = any(k in ('中国', 'cn', 'China') for k in s['fill']) or re.search('中国|北京|中方|外交部|国务院', t) or any('北京' in str(l.get(k)) for l in s['layers'] for k in ('pos', 'name', 'from', 'to'))
        if not cn or '外交部' in x['tag'] or any(o in x['show'] for o in others) or re.search('各国|六国|多国|对方', x['show']): continue
        if x['who'] and x['whoFlag'] not in ('', 'cn'): continue
        if re.search(SAY, t) or re.search(r'(中国|北京|中方|外交部)[^，。]{0,4}(说|讲|问|：|:)', t): w.append('第 %d 镜“%s”' % (x['no'], x['show'].replace('|', '')))
        elif re.search(r'说|问|喊|[“”]', x['show']): h.append('第 %d 镜“%s”' % (x['no'], x['show'].replace('|', '')))
    ok(not w, '字幕没有替中国说话', '；'.join(w) + '。画面里是中国，字幕在替中国回答或表态。只能用外交部网站的逐字原话，写 tag:\'原话出自外交部网站\'；没有原话就删掉，用画面表现' if w else '')
    h and ok(False, '画面里是中国、字幕里有人说话，请核对不会被当成官方表态', '；'.join(h), True)
    if P0: rounds(T, ok, P0, hand)
    print('  数字   %d 镜：地图占 %.0f%% 的时间，互相压住 %d 镜，只有光点 %d 镜，只有一个孤立实物 %d 镜，有实物 %d 镜，用了 %d 种部件' % (N, share * 100, nov, len(th), len(al), len(ob), len({l['type'] for x, s, e in S for l in s['layers']})))

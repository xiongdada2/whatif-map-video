# 剧本写法（script.js）

剧本是一个 JavaScript 文件，只有数据。最快的办法是把 `examples/example_cable/script.js` 复制到 `projects/你的项目名/` 再改。

## 整体结构

```js
module.exports={
  title:'假如全球海底光缆突然同时断了', // 话题，也是片名和封面大字，18 字以内
  series:'CABLE',          // 左上角编号前的英文，自己起，不用别人的栏目名
  fps:30,
  loop:false,              // 首尾要能循环就写 true，检查器会比对首帧末帧
  use:['前奏',['爆点1',8]], // 只用歌的前几段；['爆点1',8] 是这一段只用前 8 小节，只能写在最后一项。做整首歌就删掉这一行
  places:{ '上海':{ll:[121.46,31.22],en:'Shanghai',cc:'CN',src:'GeoNames；民政部行政区划名称'} },
  premise:{ who:'谁干的', why:'他想要什么', shot:3, say:'一家修缆公司，亲手剪断 8 处', sayWant:'它要各国抢着付钱修' },   // 25 秒内交代，say 和 sayWant 都是画面上的原字
  peak:{ shot:15, beat:0, what:'刚接通的第一根线被人剪断' },   // 音乐最响那一拍发生什么大事
  rounds:[ {ok:[1,3],fix:[[2,'看到什么','改了什么']]}, …, {saw:{1:'…',2:'…'}} ],   // 看图返工记录，至少三遍，最后一遍写 saw
  answers:{ 发起方:'…', 成因:'…', 名字:'…', 顶替:'…', 常识:'…', 数字:'…', 先后:'…', 勾叉:'…', 官方:'…', 离图:'…', 结尾:'…' },   // 十一个问题
  cast:{ us:{flag:'us',name:'华盛顿',color:'blue'}, q:{flag:'?',name:'未知信号',color:'white'} },
  sections:{ '前奏':[ 镜头, 镜头 ], '爆点1':[ … ] },
  cover:{shot:4,beat:.2},  // 封面用第 4 镜的画面；大字自动用 title，不用写
};
```

- `sections` 的名字必须和 `music.json` 里的段落名一样，每一段都要有镜头。
- `places`：片里用到的每个真实地名都要登记。`ll` 是 [经度,纬度]，`en` 和 `cc` 用来和 GeoNames 自动核对坐标，`src` 写在哪里查到的。
  - 同名城市取人口最多的一座。`en` 写 `'Washington, D.C.'`，写 `'Washington'` 也能认出来。
  - 桥、港口、遗址、山这类不是城市的地点，写 `near` 代替 `en`：`'卢沟桥':{ll:[116.213,39.849],near:'Beijing',cc:'CN',src:'…'}`。检查器看它离这座城市多远，默认上限 30 公里，要改就加 `km:60`。海峡、小地方写 `near` 时，有的小城市数据里没有，程序会列出附近查得到的，换成其中一个。这只能查出大错，精确位置仍要在来源里核对。
  - 台湾的城市在 GeoNames 里代码是 TW，这只是数据库代码，画面上按中国官方叫法写。
- 故事卡另写在同一个文件夹的 `story.js`，见[手册](workflow.md)第 1.5 步。用户没点头，`script` 不会往下跑。
- 画面清单写在 `look.js`，自己画的部件写在 `parts.js`，大纲写在 `outline.md`，都放在同一个文件夹。
- `premise`：观众从哪几个字知道谁干的、想要什么。`shot` 和 `say` 是交代谁干的那一镜和原字；`sayWant` 是他想要什么的原字，25 秒内哪一镜都行。两样可以是同一句。“没人承认”“查不清”不算动机。
- `peak`：音乐最响那一拍的大事。`script` 会打印最响的是第几镜第几拍；几个爆点差不多响时，任选一个。那一拍要有部件出现、断开、停下或熄灭，`hits` 写 1.2 左右，而且是全片最重的。
- `rounds`：每次 `preview` 之后看图写一遍。`ok` 是看过没问题的镜号，`fix` 是 `[镜号,'看到什么','改了什么']`，每一镜都要写到。最后一遍不写 `fix`，写 `saw:{1:'…',2:'…'}`：每一镜实际看见了什么，不抄字幕。写法见示例项目。`preview` 会在项目文件夹里留一份 `review-log.json`，记着出过几个版本，不要删、不要改。
- `answers`：出分镜时逐条回答的十一个问题，`script` 会打印出来，和分镜一起给用户看。问题原文见[提示词 03](../prompts/03-storyboard.md)，答法见示例项目。
- `cast`：会说话的各方。`flag` 是两位国家代码，`'?'` 是未知。
  - 中国开口的镜头只能用外交部网站的逐字原话，写 `tag:'原话出自外交部网站'`，再用 `label` 写上日期。角标还是“纯属虚构”的，检查器会判不合格。
- `cover`：`shot` 用第几镜的画面，`beat` 第几拍。大字就是 `title`，程序自动断行。
  - 断得不好就手工断：`lines:['假如中国和美国','互换国际地位']`。拼起来必须和 `title` 一样，不一样程序会停下。
  - 小注释、别的大字、盖章、数据卡默认不画，免得和话题抢。要改写 `hide:[…]`，都留就写 `hide:[]`。
  - `x` `scale` 调画面的位置和大小。

## 时间怎么写

剧本里没有秒数。镜头长短用小节，镜头里面的时间用拍，从本镜开头的 0 数起。

| 写法 | 意思 |
|---|---|
| `bars:1.5` | 这一镜 1 小节半 |
| `4` | 第 4 拍（四拍子里就是第 2 小节的第 1 拍） |
| `2.5` | 第 2 拍后面的半拍 |
| `'end-1'` | 本镜结束前 1 拍 |
| `'50%'` | 本镜的一半，自动取整到半拍 |

一段里各镜的 `bars` 加起来最好等于这一段的小节数。不相等时程序按比例缩放再取整到半小节，差得太多会提醒你加减镜头。

## 一个镜头

```js
{bars:2,title:'断线',time:'第 1 秒',color:'red',
 cam:[[0,[130,6,.26],[130,6,.245],'out']],
 map:{dim:.05},
 show:'不到 5 秒，|跨海的线全断了',caps:[0,4],
 layers:[{type:'city',name:'上海',at:1}],
 hits:[[0,1.1],[4,.7]],
 sfx:[[2,'snap',.8]]}
```

| 参数 | 意思 |
|---|---|
| `bars` `minBars` `lock` | 几小节；换歌时最短几小节；缩放时尽量不动这一镜 |
| `title` `time` `color` | 左上小标题；右上故事时间；本镜主色 |
| `cam` | 镜头运动，见下 |
| `map` | 地图上色和明暗，见下 |
| `show` `caps` | 字幕，用 <code>&#124;</code> 分段；每段第几拍出来。`{us}` 会变成小国旗 |
| `who` | 这句是谁说的，写 `cast` 里的名字，会显示名牌和声波（没有声音） |
| `mute` | 有名牌但不说话 |
| `layers` | 画面部件，后写的在上面 |
| `hits` | 重音 `[第几拍,力度,闪光颜色]`，画面会震、拉近、闪一下，并自动配音效 |
| `sfx` | 另外加的音效 `[第几拍,名字,音量,左右,参数]` |
| `thin` | 故意留白的理由。没写理由，又只有光点或只有一个孤零零的实物，判不合格 |
| `draws` | 这一镜自己画了什么，例如 `draws:['船']`。只有这一镜有自己画的部件才算数；最好直接写在 parts.js 里 |
| `black` | 离开地图，黑底。写成理由 `black:'比三样东西的长短，没有地点'`，不写理由判不合格。先试 `pin` |
| `cut` | 第几拍切到全黑，直到本镜结束，音效一起收住 |
| `nohud` `nobar` | 不显示角标；不显示进度线 |
| `hist` | 角标改成“历史回放”。讲真实历史、真实伤亡的镜头必须写 |
| `tag` `tagColor` | 角标换成别的字和颜色，例如真实新闻写 `tag:'本镜为真实背景'` |
| `still` `nogap` | 不跟着拍子呼吸；音乐抽空时不停住 |
| `fade` | 开头淡入几秒 |
| `y` `size` `capColor` | 字幕位置、字号、颜色，一般不用改 |

**重音力度：** 全片最大的一下 1.2，段落重音 0.8 到 1，普通动作 0.3 到 0.5。0.8 以上配低音炸响，0.45 以上配鼓声，0.25 以上配轻点。闪光颜色写 `'255,120,90'` 这样的三个数。

**镜头 `cam`：** `[[第几拍,[经度,纬度,倍数],[终点经度,纬度,倍数],缓动]]`。可以写几段。

| 倍数 | 看到多大 |
|---|---|
| 0.23 到 0.27 | 全世界 |
| 0.5 到 0.8 | 一个大洲 |
| 1.5 到 2.5 | 一个中等国家 |
| 4 以上 | 近景，先跑 `region` |

事情发生的那一刻用 2 以上。连着四镜都在 1.3 以下、大小又差不多，判不合格。

缓动有 `lin` 匀速、`io` 先慢后快再慢、`out` `out5` 猛冲后停住、`in3` 越来越快。

## 地图 `map`

```js
map:{dim:.2, fill:{'美国':{color:'#2a5f98',a:.8,rim:'#bfe0ff'},'法国':{flag:true}}, lit:[{name:'日本',color:'red',at:2}]}
```

| 参数 | 意思 |
|---|---|
| `dim` | 压暗，0 到 1 |
| `fill` | 国家上色。`flag:true` 贴国旗，`color` 单色，`a` 不透明度，`rim` 发光边，`at` 第几拍亮，`grow:{from:'东京',at:0,dur:4}` 从一点扩散，`r` 是最后铺到多大（屏幕像素），铺不满就调大 |
| `lit` | 只让国界发光 |
| `land` `border` `tint` `old` | 陆地颜色、国界颜色、整体染色、做旧 |

**中国地图：** 南海断续线、南海诸岛、钓鱼岛、赤尾屿默认画出来，台湾、藏南、阿克赛钦在中国轮廓里，上色时一起上色。不要写 `chinaLine:'off'`，检查器会判不合格。钓鱼岛一带不会跟着日本上色，独岛/竹岛不画也不标，南千岛群岛（北方四岛）永远是中性色。给中国上色只用整面国旗或单色，不分块。

## 部件 `layers`

通用参数：`at` 第几拍出现，`out` 第几拍消失，`pos` 位置，`color` 颜色。

`pos` 可以是登记过的地名 `'上海'`、屏幕坐标 `[960,430]`、经纬度 `{ll:[92,-36]}`，都能加 `dx` `dy` 偏移。屏幕是 1920×1080，字幕占 820 到 930，主要内容放在 150 到 750。

`over`：故意叠在别的东西上，写理由 `over:'盖章要盖在文件上'`。不写理由又压住了，判不合格。

数值可以写成动画：`{from:0,to:1,at:0,dur:4,ease:'io'}`。

| type | 用来做什么 | 主要参数 |
|---|---|---|
| `title` | 片头两行标题 | `line1` `line2` `at2` |
| `text` | 砸下来的大字 | `text` `size` `glow` |
| `label` | 小注释、数据来源 | `text` `size` `align` |
| `city` | 城市光点和名牌 | `name` `flag` `dx` `dy` |
| `arc` | 两地之间的弧线 | `from` `to` `h` 弯度 `dur` `breakAt` 第几拍断开 |
| `line` | 地图上的折线 | `pts` `w` `dur` `dash` |
| `ring` `sparks` | 冲击圈、火花 | `pos` `n` |
| `pulse` `halo` | 心跳光点、大片光晕 | `pos` `r` |
| `lights` | 真实人口画的夜晚灯光 | `a` `offAt` 断电 `center` 从哪灭起 `offDur` |
| `dots` | 在某国铺满光点 | `country` `n` `spread` |
| `card` | 数据卡 | `label` `big` `unit` `text` `source` `w` |
| `rows` | 一行行弹出的清单 | `items:[[名称,状态,颜色]]` `every` |
| `grid` | 各国逐个回应 | `items:[{flag,name,text,offAt}]` `cols` `every` |
| `bignum` | 滚动的大数字 | `value` `label` `source` |
| `countdown` | 倒计时 | `value`（文字用 `plain:1`）`every` `step` `stop` |
| `screen` | 一块大屏幕 | `text` `value` `scale` |
| `phone` `callcard` | 电话、来电卡 | `text` `stop`；`from` `to` |
| `wave` | 声波 | `w` `h` `mute` |
| `plate` | 国旗名牌 | `who` 或 `flag` `text` |
| `stamp` | 盖章 | `text` `size` |
| `paper` `envelope` | 文件、信封 | `lines:[[文字,字号,颜色,第几拍]]` `head` 抬头 `note` 底下小字 `stamp` `stampAt`；`from` `text` |
| `door` `key` | 门、钥匙 | `open` 0 到 1；`dir` |
| `radar` `rect` | 雷达扫描、遮罩 | `r` `speed`；`box` `a` |

### 把东西放在地图上（先看这一节）

样子见[钉在地图上](images/pinned-on-map.jpg)。

**场景钉在城市旁边：`pin`。** `harbor` `assembly` `shelf` `queue` `gauge` `links` `chain` `donut` `bill` `tags` `chat` `checklist` `podium` 都能加，信件、文件、数据卡、清单 `paper` `envelope` `card` `rows` 也能加。场景缩成一块小画面，用线连到真实位置，城市名自动写在角上。

```js
{type:'harbor',pin:{to:'上海',w:760},at:0,stopAt:4,sign:'停航'}
{type:'assembly',pin:{to:'深圳',w:720,pos:[110,340]},at:0,product:'chip',stopAt:4}
{type:'paper',pin:{to:'东京',w:640},at:0,head:'通知',note:'剧情设定',lines:[['从今晚起，限电。',52],['每户三度。',50,'#8a1f12',2]]}   // 每行：字、字号、颜色、第几拍出来
```

`to` 是地名或 `[经,纬]`；`w` 是宽度，建议 640 到 800，太小字看不清；`pos` 是左上角的屏幕坐标，不写就自动找一个不挡城市、台湾、海南岛的位置；`label` 换掉角上的字，`label:''` 不写。

**航线：`routes`。** 几条线，每条上面有一条船或一架飞机，`cutAt` 起一条条断。

```js
{type:'routes',at:0,cutAt:4,every:.4,items:[
  {from:{ll:[122.6,31]},to:{ll:[150,38]},via:[[125,30.6],[130.2,30.2],[139,32.5]]},
  {from:{ll:[122.4,29.7]},to:{ll:[150,29]},via:[[128,28.4],[138,28]],u0:.3,at:.7}]}
```

`via` 是中途经过的点，船要沿海走。有一艘船在陆地上，或航线有一成多穿过陆地，都判不合格；真是运河、江河里的船写 `ashore:'理由'`；`u0` 船的起点（0 到 1），`at` 在哪里断；`icon:'plane'` 换成飞机；`keep:1` 这条不断。

**船队掉头：`fleet` 加 `via`。**

```js
{type:'fleet',kind:'tanker',n:4,size:1.35,span:.6,speed:.03,at:0,turnAt:4,
 from:{ll:[56.6,26.4]},via:[[59.5,24.6],[63,20],[72,10],[79.5,5.2],[88,5.5],[94.5,6]],to:{ll:[97.5,5.6]}}
```

**几个地方挨得近：** `icons` 每一项写 `pos:{place:'宁波',dx:-190,dy:80}`，图标挪开，细线自动连回原位。`prop` 也一样。

**试过不会压住中国重点地区的取景**（字幕在正常位置、`show` 不超过 14 个字时）：

| 看哪里 | `cam` | 小画面放哪 |
|---|---|---|
| 全国和整个南海 | `[132,18,.8]` | 右边太平洋上 |
| 上海、长三角、东海 | `[139,30,1.6]` | 右边，自动 |
| 深圳、华南、南海 | `[104,14,1.1]` | 左边 `pos:[110,340]` |
| 印度洋航线 | `[84,14,.62]` | 不放 |

改了取景、字幕长度或小画面大小，都要重新跑 `china`，再看一遍图。

### 实物部件

字幕说到什么，就用这些把它画出来，样子见[实物部件一览](images/parts.jpg)。每一个都能在镜头里变，时间单位是拍。

| type | 画面 | 主要参数 |
|---|---|---|
| `prop` | 一个大图标 | `icon` `size` `text` `offAt` 第几拍熄灭打叉 `offText` |
| `routes` | 几条航线，船或飞机在走，一条条断 | `items:[{from,to,via,icon,name,u0,at,keep}]` `cutAt` `every` |
| `icons` | 地图上一批图标，陆续亮、陆续灭 | `icon`，`items:['东京',{ll:[…],name}]` 或 `country` `n` 随机撒；`every` `offAt` `offEvery` |
| `fleet` | 船队、机队沿航线走 | `kind` `from` `to` `n` `speed`；`via` 沿海走；`stopAt` 停住，`turnAt` 掉头 |
| `harbor` | 港口：吊机、货轮、堆场 | `stopAt` 停摆 `sign` 盖章 |
| `assembly` | 流水线和工人 | `product` 图标；`stopAt` 停机，椅子空出来 |
| `shelf` | 超市货架被拿空 | `dur` `keep` 剩几成 `sign` `signAt` 限购牌 |
| `queue` | 窗口前排队的人越来越多，只能当人，不能当车和船 | `head` `icon` `n` `dur` `sub`；`shutAt` 关窗 |
| `gauge` | 几条库存一起往下掉 | `items:[{name,icon,from,to,max,unit}]`，`max` 是满格，同一样东西全片用同一个；`dur` `stepped`；`rise:1` 越满越红 |
| `links` | 中间一个主体，四周的物资断开 | `icon` `center` `items:[{name,icon,flag,keep}]` `cutAt` `every`；`inEvery` 陆续连上 |
| `chain` | 后果链：甲，所以乙，所以丙 | `items:[{name,icon,text,off}]` `every` |
| `donut` | 占比圆环，可以换主人 | `value` `digits` `label` `word`；`flip` `word2` |
| `bill` | 越拉越长的账单 | `head`，`rows:[[项目,金额]]` 或 `big` `unit` `sub` |
| `tags` | 价签翻过来涨价 | `items:[['汽油每升','8元','16元']]`，数字要带单位；写了旧价，会先停 2 拍再翻，`flipAt` 可以自己定第几拍翻；`every` `down` |
| `chat` | 手机聊天 | `head` `items:[['我','到了吗',0,'发送失败']]`，第三项是第几拍 |
| `checklist` | 名单，划掉或打勾 | `items:[[名称,说明]]` `every` `mark:'tick'` |
| `podium` | 一束光、五支话筒、没有人 | `of` 必须写明是谁的发布会，不能是中国；`text` `offAt` |

**图标：** 船 `ship`、油轮 `tanker`、缆船 `cableship`、军舰 `warship`、飞机 `plane`、卡车 `truck`、工厂 `factory`、医院 `hospital`、商店 `shop`、港口 `port`、学校 `school`、房子 `house`、银行 `bank`、石油 `oil`、芯片 `chip`、粮食 `grain`、箱子 `box`、人 `person`、卫星 `satellite`、信号塔 `tower`、电 `power`、实验室 `lab`、手机 `phone`、插头 `plug`。

`fleet` 的航线和 `icons` 随机撒的位置只是示意，容易被当真时加一行 `label` 写明。`harbor` `assembly` `shelf` `queue` `chat` 这类场景先用 `pin` 钉在地图上，要占满整个画面时才离开地图。

`gauge` 没写 `max` 时，程序取这样东西在全片出现过的最大值当满格，百分比的满格是 100。

部件出现时会自动配音效，不想要就写 `sfx:false`，想换就写 `sfx:'metal'`，音量用 `gain`。

## 音效

`boom` 低音炸响、`thud` 鼓、`tick` 轻点、`whoosh` 掠过、`riser` 升起、`ring` 电话铃、`blip` 提示音、`ping` 清脆一响、`snap` 断裂、`off` 关灯、`metal` 金属、`heart` 心跳、`buzz` 震动、`hum` 电流、`siren` 警报、`glass` 碎玻璃、`power` 断电。

爆点段前的升起声自动加，不用写。

## 颜色

可以写名字 `cream` `gold` `red` `nuke`（更深的红）`blue` `teal` `white` `mute` `grey`，也可以写 `'#58b7ff'`。

## 自己画部件

包里没有的，或者有但演不出那个动作的，都自己画。这是常事，不是例外。写在项目文件夹的 `parts.js` 里，剧本把它当普通部件用。

完整例子：`examples/example_parts/parts.js`（桥断、开闸、塔吊倒，每一步都有注释），`examples/example_cable/parts.js`（剪断光缆、接通光缆，示例片第 3、14、15 镜用的就是它）。

```js
module.exports={
  chimney:{                                       // 部件名，用英文，不能和包里的重名
    draws:['烟囱'], does:['倒塌'],                // 画了什么；真的做了什么动作
    box:[600,150,720,600],                        // 画在屏幕哪一块。写了就能用 pin 钉在地图上，画出界的会被裁掉
    demo:{beats:6,layer:{fallAt:2},look:[1,3.5,5.5]},   // 试画用：几拍，这一层的参数，前中后各看第几拍
    draw(g,l,c){
      const k=c.prog({at:l.fallAt??2,dur:2,ease:'in3'});       // 进度：0 立着，1 倒下
      g.fillStyle='#0d1622';g.fillRect(600,150,720,600);       // 背景，不动
      g.save();g.translate(800,702);g.rotate(1.5*k);           // 转轴在烟囱脚下
      g.fillStyle='#b8543c';g.fillRect(-35,-420,70,420);       // 主体
      g.fillStyle='#f2f2f2';g.fillRect(-35,-360,70,40);        // 白圈，认得出是烟囱
      g.restore();
      const t=(c.b-c.T(l.fallAt??2)-2)*c.beat;                 // 砸到地上以后过了几秒
      if(t>0)c.kit.sparks(g,1150,700,t,3,50,'gold',500,.8);    // 那一下要有反应
    },
  },
};
```

剧本里这样用：`{type:'chimney',at:0,fallAt:2}`，钉在地图上就加 `pin:{to:'地名',w:760}`。

**手里有什么**

| 写法 | 意思 |
|---|---|
| `g` | Canvas 2D 画笔，屏幕 1920×1080，画在 y 从 150 到 750 之间 |
| `l` | 这一层在剧本里写的参数 |
| `c.b` `c.t` `c.beat` | 现在第几拍；本镜第几秒；一拍几秒 |
| `c.T(v)` | 把 `'end-1'`、`'50%'` 这类写法换成拍数 |
| `c.prog({at,dur,ease})` | 从 0 到 1 的进度，动作全靠它 |
| `c.V(v)` | 读 `{from,to,at,dur}` 这种动画值 |
| `c.xy(pos)` | 地名、经纬度换成屏幕坐标 |
| `c.pulse` | 拍子的跳动，1 到 0 |
| `c.kit` | 小工具：`lerp` `cl` `rng` `out3` `out5` `in3` `io` `col` `txt` `tw` `icon` `flag` `stamp` `glow` `halo` `ring` `sparks` |

随机数用 `c.kit.rng(种子)`，不能用 `Math.random()`，不然每帧都不一样。自己画的船用 `c.kit.icon(g,'ship',x,y,大小,颜色)`，检查器就能看出它有没有上岸。

**`draws` 和 `does` 写什么**

- `draws` 写画面上真有的东西，写几样算几样。字幕说到这些东西，检查器就去 `draws` 里找：船、飞机、港口、卡车、工厂、超市货架、医院、学校、银行、人、芯片、石油、粮食、手机、电话、卫星、实验室、电、价格、库存、零件、汽车、公路、桥、跑道、火车、水坝、塔吊、楼、油井。写同类的说法也认，例如“货船”算“船”。
- `does` 写真的发生了的动作。字幕说到这些动作，检查器就去 `does` 里找：落地、起飞、绕圈、撞、倒塌、断、爆炸、着火、沉、放水、掉头、刹停、涨价。
- 写了却没动，或者动得几乎看不见，判不合格。包里现成的部件不能写 `draws`。
- 检查器只比较画面变没变，看不出画得像不像。写假的能骗过程序，骗不过看试画图的人。

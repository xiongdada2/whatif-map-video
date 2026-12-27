// 示例剧本：《假如全球海底光缆突然同时断了》（90 秒，只用歌曲的前四段，用来演示写法，不是成片）
// 规矩：1）全片没有旁白和配音，只有字幕；2）只写“第几段、几小节、第几拍”，不写秒数，换歌会自动重排；
//       3）不埋伏笔，每一镜都是上一镜的后果；4）字幕说到什么，画面里就有什么，而且在镜头里会变；
//       5）拍子、重音这些话只写在注释里，不上画面；6）每个会动的大事件都写进 hits，时间单位是拍，从本镜开头数；
//       7）先把东西放到地图的真实位置上：场景用 pin 钉在城市旁边，船沿航线走。真放不了，才写 black:'理由'；
//       8）先列画面清单（look.js），包里没有的自己画（parts.js 里的 cutter 剪断光缆、splice 接通光缆）。
const WORLD=[130,6,.235],PACIFIC=[185,34,.6];       // 以太平洋为中心的全世界；北太平洋：[经度,纬度,倍数]
// 八条示意连线（只表示“跨海”，不是真实光缆走向，所以画成弧线）。弯度选过，不从台湾、南海断续线旁边穿过去
const CABLES=[['东京','洛杉矶',-.16],['悉尼','洛杉矶',.16],['新加坡','孟买',.2],['孟买','马赛',.22],['新加坡','东京',-.2],['悉尼','新加坡',.18],['东京','悉尼',-.12],['伦敦','马赛',.3]];
const arcs=(f,o={})=>CABLES.map(([from,to,h],i)=>({type:'arc',from,to,h,w:3.5,color:'teal',seed:i,...o,...f(i)}));
const FIRST=o=>({type:'arc',from:'东京',to:'洛杉矶',h:-.16,w:9,color:'gold',sfx:false,...o});     // 抢修时先接通的那一根

// 海底的画面钉在北太平洋上；四样靠这根线活着的东西排在上面，接通就亮，剪断就灭
const SEA=(type,o)=>({type,pin:{to:[186,35],w:880,pos:[520,345],label:'北太平洋海底 · 剧情设定'},sfx:false,...o});
const FOUR=o=>({type:'icons',size:1.8,items:[['视频','phone'],['付款','bank'],['急救','hospital'],['航班','plane']].map(([name,icon],i)=>({name,icon,pos:[480+i*320,215]})),...o});

module.exports={
  title:'假如全球海底光缆突然同时断了',series:'CABLE',fps:30,loop:false,
  use:['前奏','爆点1','安静1','爆点2'],          // 只用这几段；要做整首歌就删掉这一行，给每一段都写镜头
  // 开头就让观众知道这件事是谁、为什么。say 是画面上交代它的原字，检查器会去那一镜里找
  premise:{who:'一家虚构的修缆公司',why:'它有唯一的修缆船，要各国抢着付高价来修',shot:3,say:'一家修缆公司，亲手剪断 8 处',sayWant:'它要各国抢着付钱修'},
  // 音乐最响的那一拍（爆点2 第 1 拍）发生什么大事。shot 是第几镜，beat 是第几拍
  peak:{shot:15,beat:0,what:'刚接通的第一根线被人剪断，四样东西当场停掉'},
  // 出分镜时逐条回答，和分镜一起给用户看。这里是示例的答法
  answers:{
    发起方:'第 3 镜字幕“一家修缆公司，亲手剪断 8 处”，第 4 镜小字“它要各国抢着付钱修”。公司是虚构的。',
    常识:'最容易被挑的是“海外全断”。同一大陆的陆地光缆还通，所以字幕只说“跨海的线”和“海外”，不说全球断网。',
    数字:'150 万公里和 0.37% 有来源，写在画面上。8 处、14 处、几倍报价、100 人、第几天都是剧情设定，角标写明虚构。',
    先后:'第 1 秒断，第 3 小时抢船，第 3 天接通又被剪断，第 5 天重新接好并派军舰守，第 9 天修好第 2 根。没有结果早于原因。',
    勾叉:'红叉表示断开或停摆，灰色表示停用。没有打勾的地方。',
    官方:'没有空讲台。没回音的是在伦敦的女儿，不是任何政府。剪线的是虚构公司，动手的第二批人没有指向任何国家。画面里没有中国官方的反应。',
    离图:'第 3、10、20、22、23、24 镜。第 3 镜在海底，地图上看不见；其余讲的是关系、分配和选择，没有一个地点能代表，理由写在各镜的 black 里。',
    成因:'第 3 镜画出海底的机械剪把光缆剪成两截，光当场灭掉；第 4 镜地图上的线跟着一条条断。观众看得见是有人剪的，不是故障。',
    名字:'片里没有给公司起名字，只叫“一家修缆公司”，所以没有重名的问题。要起名字，全名搜一次，前两个字单独再搜一次。',
    顶替:'“剪断”和“接通”是自己画的（cutter、splice），没有用打叉的插头代替。第 16 镜的断点用打叉的插头标位置，字幕说的是“弄出 6 个断点”，不是正在剪。',
    结尾:'医院、银行、你家三个都还断着，只能先通一个，观众真的能选。',
  },
  // 每个真实地名都要登记：坐标 + 英文名 + 国家代码（检查器拿去和 GeoNames 核对）+ 来源
  places:{
    '东京':{ll:[139.69,35.69],en:'Tokyo',cc:'JP',src:'GeoNames'},
    '洛杉矶':{ll:[-118.24,34.05],en:'Los Angeles',cc:'US',src:'GeoNames'},
    '纽约':{ll:[-74.01,40.71],en:'New York City',cc:'US',src:'GeoNames'},
    '新加坡':{ll:[103.85,1.29],en:'Singapore',cc:'SG',src:'GeoNames'},
    '孟买':{ll:[72.88,19.07],en:'Mumbai',cc:'IN',src:'GeoNames'},
    '悉尼':{ll:[151.21,-33.87],en:'Sydney',cc:'AU',src:'GeoNames'},
    '马赛':{ll:[5.38,43.30],en:'Marseille',cc:'FR',src:'GeoNames'},
    '伦敦':{ll:[-.13,51.51],en:'London',cc:'GB',src:'GeoNames'},
  },
  cast:{us:{flag:'us',name:'华盛顿',color:'blue'},gb:{flag:'gb',name:'伦敦',color:'teal'}},   // 代表国家说话，写首都或国名
  sections:{
  '前奏':[
    {bars:1,nohud:1,fade:.35,color:'gold',cam:[[0,[-78,20,.31],[-74,22,.29],'lin']],map:{dim:.38},hits:[[1.5,.25]],
      layers:[{type:'lights',a:.8},{type:'arc',from:'纽约',to:'伦敦',h:.2,color:'teal',at:0,dur:2,sfx:false},{type:'arc',from:'洛杉矶',to:'纽约',h:.16,color:'teal',at:.5,dur:2,sfx:false},{type:'arc',from:'伦敦',to:'马赛',h:.3,color:'teal',at:1,dur:2,sfx:false},{type:'title',line1:'假如全球海底光缆',line2:'突然同时断了',at2:1.5}]},
    {bars:1.5,title:'海底光缆',time:'凌晨 02:00',color:'teal',cam:[[0,WORLD,[130,6,.25],'lin']],map:{dim:.12},show:'凌晨 2 点，|150 万公里的线都亮着',caps:[0,2],
      layers:[{type:'lights',a:.6},...arcs(i=>({at:i*.5,dur:1.5,sfx:false})),{type:'label',text:'在用海底光缆总长超过 150 万公里（TeleGeography，2026 年）',pos:[560,742],size:26,color:'mute',at:2}],sfx:[[0,'hum',.4]]},
    {bars:1.5,title:'海底光缆',time:'凌晨 02:00',color:'white',black:'剪断发生在海底，从地图上往下看是看不见的',show:'一家修缆公司，|亲手剪断 8 处',caps:[0,2],cut:5.5,layers:[{type:'cutter',at:0,cutAt:2,sfx:false}],hits:[[2,.45]],sfx:[[1.2,'metal',.5],[2,'snap',.8]]},
  ],
  '爆点1':[
    // 八根线从第 0 拍到第 7 拍依次断开。这是给制作看的，字幕只写后果
    {bars:2,title:'断线',time:'第 1 秒',color:'red',cam:[[0,[130,6,.26],[130,6,.245],'out']],map:{dim:.05},show:'不到 5 秒，|跨海的线全断了',caps:[0,4],
      layers:[...arcs(i=>({dur:.01,breakAt:i,sfx:false})),{type:'label',text:'它要各国抢着付钱修',pos:[960,690],size:58,at:2},{type:'label',text:'虚构的公司 · 剧情设定',pos:[960,742],size:28,color:'mute',at:2}],hits:[[0,1.1],[1,.4],[2,.4],[3,.4],[4,.7],[5,.4],[6,.4],[7,.4]],sfx:[0,1,2,3,4,5,6,7].map(i=>[i,'snap',.8,(i%4-1.5)/3])},
    {bars:1.5,title:'断线',time:'第 1 分钟',color:'gold',cam:[[0,[-26,46,.95],[-24,47,1.02],'lin']],map:{dim:.2,fill:{'英国':{color:'#1f7f72',a:.8,rim:'#a8fff0'}}},show:'电没停，|海外没了回音',caps:[0,3],
      layers:[{type:'chat',pin:{to:'伦敦',w:760},head:'在国外的女儿',items:[['我','到宿舍了吗？',0,'发送失败'],['我','听得到吗？',1.5,'发送失败'],['我','给妈回个话',3,'发送失败']]}],hits:[[0,.5],[3,.6]]},
    {bars:2,title:'洛杉矶港',time:'第 5 分钟',color:'gold',cam:[[0,[-126,36.5,1.15],[-125,36,1.25],'lin']],map:{dim:.1,fill:{'美国':{color:'#2a5f98',a:.7,rim:'#bfe0ff'}}},show:'报关系统断了，|货船卸不了货',caps:[0,4],
      layers:[{type:'fleet',kind:'ship',n:4,size:1.25,from:{ll:[-143,28.5]},to:{ll:[-119,33.2]},h:.05,speed:.03,span:.95,at:0,stopAt:4},{type:'harbor',pin:{to:'洛杉矶',w:700,pos:[110,175],label:'洛杉矶'},at:0,stopAt:4,sign:'无法报关'}],hits:[[0,.45],[4,.7,'255,120,90']]},
    {bars:1.5,title:'新加坡',time:'第 12 分钟',color:'teal',cam:[[0,[112,5,2],[111,4,2.3],'io']],map:{},show:'{sg}新加坡，|对外的网先没了',caps:[0,3],
      layers:[{type:'lights',a:1},{type:'city',name:'新加坡',flag:'sg',at:0,dx:60,dy:40},{type:'prop',icon:'tower',pos:{place:'新加坡',dy:-110},size:2.6,color:'teal',at:0,offAt:3},{type:'rows',pos:[1370,230],w:450,at:3,every:.6,gap:116,items:[['港口调度','离线','red'],['外汇交易','离线','red'],['机场值机','离线','red']]}],hits:[[0,.5],[3,.8,'255,120,90']]},
    {bars:1.5,title:'卫星',time:'第 1 小时',color:'blue',cam:[[0,[-76,31,.8],[-75,31,.85],'lin']],map:{dim:.25,fill:{'美国':{color:'#2a5f98',a:.8,rim:'#bfe0ff'}}},show:'卫星顶上？|只扛得住零头',caps:[0,3],
      layers:[{type:'line',pts:['纽约',[-44,38]],color:'blue',w:3,dash:[8,12],at:0,dur:1},{type:'prop',icon:'satellite',size:3.6,pos:{ll:[-44,38]},color:'blue',at:0},{type:'donut',pin:{to:'纽约',w:720,pos:[110,390]},x:830,value:.37,digits:2,dur:2,at:1,color:'blue',label:'卫星占美国国际带宽',word:'零头'},{type:'label',text:'美国联邦通信委员会统计，TeleGeography 引用',pos:[1500,742],size:26,color:'mute',at:1}],hits:[[0,.4],[1,.5],[3,.4]]},
    {bars:2,title:'各方回应',time:'第 2 小时',color:'red',cam:[[0,[-70,20,.3],[-66,20,.32],'lin']],map:{dim:.72},show:'六个国家，|抢着说同一句话',caps:[0,4],
      layers:[{type:'grid',every:1,h:190,items:[['us','美国'],['gb','英国'],['jp','日本'],['fr','法国'],['sg','新加坡'],['au','澳大利亚']].map(([flag,name])=>({flag,name,text:'“先修我们”'}))}],hits:[[0,.45],[1,.3],[2,.3],[3,.45],[4,.3],[5,.3]]},
    {bars:1.5,title:'抢修',time:'第 3 小时',color:'red',black:'六国抢同一条船，要看清谁都拉着它，放在世界地图上线会缠在一起',show:'唯一的修缆船，|也是它家的',caps:[0,2],layers:[{type:'links',icon:'cableship',center:'修缆船',at:0,inEvery:.25,items:[['us','美国'],['gb','英国'],['jp','日本'],['fr','法国'],['sg','新加坡'],['au','澳大利亚']].map(([flag,name])=>({flag,name}))}],hits:[[0,.5],[2,.9,'255,110,80']]},
  ],
  '安静1':[
    {bars:1.5,title:'抢修缆船',time:'第 4 小时',color:'blue',cam:[[0,[-48,42,.8],[-52,42,.86],'lin']],map:{dim:.3,fill:{'美国':{color:'#2a5f98',a:.8,rim:'#bfe0ff'}}},who:'us',show:'“先修我们，出两倍。”',caps:[0],layers:[{type:'icons',icon:'tower',country:'美国',box:[-86,31,-73,43],n:5,gap:4,size:1.25,color:'blue',offAt:0,offEvery:.3,cross:true},{type:'fleet',kind:'cableship',n:1,from:{ll:[-18,46]},to:{ll:[-73,40.3]},h:.08,size:3.2,color:'white',speed:.035}],sfx:[[0,'ring',.4]]},
    {bars:1,title:'抢修缆船',time:'第 4 小时',color:'teal',cam:[[0,[-16,49,1.05],[-12,50,1.15],'lin']],map:{dim:.3,fill:{'英国':{color:'#1f7f72',a:.8,rim:'#a8fff0'}}},who:'gb',show:'“我们出三倍。”',caps:[.5],layers:[{type:'icons',icon:'tower',country:'英国',box:[-5,50.5,1.5,57.5],n:3,gap:2.4,size:1.25,color:'teal',offAt:0,offEvery:.4,cross:true},{type:'fleet',kind:'cableship',n:1,from:{ll:[-38,46]},to:{ll:[-5.5,49.6]},h:.06,size:3.2,color:'white',speed:.05}]},
    {bars:1,title:'抢修缆船',time:'第 9 小时',color:'gold',cam:[[0,[-44,42,.72],[-43,42,.74],'lin']],map:{dim:.25},show:'先接哪根，|看谁出价高',caps:[0,1.5],layers:[{type:'prop',icon:'cableship',size:3,pos:{ll:[-22,44]},at:0,text:'等报价'},{type:'rows',pin:{to:[-22,44],w:600,pos:[110,190],label:'船上收到的报价（剧情设定）'},at:.5,every:.6,items:[['美国','两倍','blue'],['英国','三倍','teal'],['日本','四倍','gold'],['法国','五倍','red']]}],sfx:[[0,'heart',.8],[2,'heart',.8]]},
    // 接通放在安静段，让人松一口气；最后一拍留黑，下一镜就砸下来
    {bars:1.5,title:'第 1 根',time:'第 3 天',color:'gold',cam:[[0,[185,34,.75],PACIFIC,'out5']],map:{dim:.1},show:'第 3 天，|第一根接通了',caps:[0,2],cut:5,layers:[FIRST({at:2,dur:1}),SEA('splice',{at:0,joinAt:2}),FOUR({at:2.5,every:.4})],hits:[[2,.35,'255,240,205']]},
  ],
  '爆点2':[
    // 全片最响的一下：刚接通的线，第 0 拍就断
    {bars:2,title:'第 1 根',time:'第 3 天',color:'red',cam:[[0,[185,36,.95],[182,36,.7],'io']],map:{dim:.1},show:'才通了一分钟，|又被剪断了',caps:[0,2],layers:[FIRST({dur:.01,breakAt:0,w:9,seed:3}),SEA('cutter',{cutAt:0}),FOUR({offAt:0,offEvery:.5,cross:true})],hits:[[0,1.25,'255,90,60'],[2,.5],[4,.4]],sfx:[[0,'snap',.9]]},
    {bars:1.5,title:'断线',time:'第 4 天',color:'red',cam:[[0,[150,8,.235],[150,8,.24],'lin']],map:{dim:.3},show:'没抢到的人，|又弄出 6 个断点',caps:[0,2],layers:[{type:'icons',icon:'plug',size:1.15,color:'red',offAt:0,cross:true,halo:false,items:[[184,44],[206,-20],[84,4],[52,8],[136,8],[117,-16],[153,1],[-9,44]].map(ll=>({ll}))},{type:'icons',icon:'plug',size:1.5,color:'gold',at:1,every:.5,offAt:1.5,offEvery:.5,cross:true,items:[[222,30],[212,6],[232,-30],[75,-20],[20,-40],[86,-37]].map(ll=>({ll}))},{type:'label',text:'断点从 8 处变成 14 处（剧情设定）',pos:[960,742],size:28,color:'mute',at:2}],hits:[[0,.5],[2,.6,'255,120,80'],[4,.35]]},
    {bars:1.5,title:'最后一根',time:'第 5 天',color:'gold',cam:[[0,[186,32,.8],[186,33,.9],'lin']],map:{dim:.15},show:'重新接好的这根，|军舰日夜守着',caps:[0,2],layers:[FIRST({at:0,dur:1,w:9}),{type:'icons',icon:'warship',size:2.2,color:'blue',at:1,every:.5,items:[[163,31],[186,28],[210,27]].map(ll=>({ll}))}],hits:[[0,.4],[2,.5]]},
    {bars:2,title:'最后一根',time:'第 5 天',color:'gold',cam:[[0,WORLD,[136,8,.26],'lin']],map:{dim:.1},show:'全世界的网，|挤向这一根',caps:[0,4],layers:[FIRST({at:0,dur:.1,w:6}),...['新加坡','悉尼','马赛','纽约','伦敦'].map((p,i)=>({type:'arc',from:p,to:'东京',h:p==='新加坡'?-.2:p==='悉尼'?.1:p==='纽约'?-.18:.18,color:'teal',at:i,dur:.9,w:4,sfx:false}))],hits:[[0,.6],[1,.4],[2,.4],[3,.4],[4,.7],[5,.4]]},
    {bars:1.5,title:'最后一根',time:'第 6 天',color:'red',cam:[[0,[185,30,.6],[185,32,.72],'io']],map:{dim:.2},show:'一根线，|扛着全世界',caps:[0,2],layers:[FIRST({at:0,dur:.1,w:14,color:'nuke'}),{type:'gauge',rise:1,pos:[430,170],w:1060,rowH:130,items:[{name:'负载',from:35,to:100,unit:'%'}],at:0,dur:4}],hits:[[0,.4],[2,.7,'255,120,80'],[4,.35]]},
    {bars:1.5,title:'最后一根',time:'第 6 天',color:'red',black:'三样东西抢同一份网，要并排比长短',show:'视频先断，|接着付不了款',caps:[0,2],layers:[{type:'gauge',title:'还分得到的网',at:0,dur:5,items:[{name:'视频',icon:'phone',from:60,to:0,unit:'%'},{name:'付款',icon:'bank',from:60,to:4,unit:'%'},{name:'急救调度',icon:'hospital',from:60,to:22,unit:'%'}]}],hits:[[0,.45],[2,.5],[4,.4]]},
    {bars:2,title:'新规定',time:'第 7 天',color:'gold',cam:[[0,[160,-31,1.15],[159,-31.5,1.25],'lin']],map:{dim:.1},show:'从这天起，|上网要排队',caps:[0,4],layers:[{type:'queue',pin:{to:'悉尼',w:800},head:'上网窗口',icon:'phone',n:84,dur:7,sub:'今天只放 100 人',at:0}],hits:[[0,.4],[2,.4],[4,.7]]},
    {bars:1.5,title:'第 2 根',time:'第 9 天',color:'gold',black:'六样东西等同一根线，讲的是分配',show:'第 2 根修好了，|只剩三家能抢',caps:[0,3],layers:[{type:'links',icon:'plug',center:'第 2 根',at:0,cutAt:3,every:.4,items:[{name:'医院',icon:'hospital',keep:1},{name:'工厂',icon:'factory'},{name:'银行',icon:'bank',keep:1},{name:'学校',icon:'school'},{name:'你家',icon:'house',keep:1},{name:'机场',icon:'plane'}]}],hits:[[0,.6,'220,235,255'],[3,.8]]},
    {bars:1.5,title:'第 2 根',time:'第 9 天',color:'red',black:'让观众做选择，三个选项要并排',show:'只能先通一个，|你选谁？',caps:[0,3],layers:[{type:'prop',icon:'hospital',size:4.2,pos:[400,370],text:'等着救人',color:'teal',at:0},{type:'prop',icon:'bank',size:4.2,pos:[960,370],text:'等着发工资',color:'gold',at:1},{type:'prop',icon:'house',size:4.2,pos:[1520,370],text:'等着报平安',color:'red',at:2}],hits:[[0,.5],[1,.35],[2,.35],[3,.8,'255,90,60']]},
    {bars:1,title:'',time:'',nohud:1,nobar:1,black:'最后一句，留给观众',cut:2.5,thin:'最后一句，留给观众自己选',layers:[{type:'text',text:'选一个',pos:[960,560],size:150,color:'white',at:0}],hits:[[0,.35]]},
  ]},
  // 看图返工记录：每次 preview 之后，把 build/review 里每一张放大看，每一镜都要写到。
  // ok=看过没问题的镜号；fix=[镜号,'看到什么','改了什么']。至少三遍，最后一遍没有新问题，改写 saw。这里是示例真实改过的五遍
  rounds:[
    {ok:[1,3,5,6,8,9,10,11,12,13,14,17,18,19,20,21,23,24],fix:[
      [2,'光缆来源的小字压在悉尼那几条线上，看不清','小字挪到左下的印度洋上'],
      [4,'“它要各国抢着付钱修”是全片动机，却是一行灰色小字，手机上读不到','放大到 58 号白字，“剧情设定”另起一行'],
      [7,'断续线有一段贴着右上角的时间','把镜头往西挪'],
      [15,'线断的那一下只剩几点火星，看不出断在哪','断口加一个打叉的插头和一圈冲击波'],
      [16,'新增的断点有两个被画面右边切掉，一个压住小字；“没抢到船的人”画面上也没有船','断点换位置，字幕改成“又剪断 6 处”，和 8 变 14 对上'],
      [22,'字幕说只剩三家，切走时机场还亮着，数出来是四家','断开的间隔从 0.75 拍缩到 0.4 拍']]},
    {ok:[1,2,3,4,5,6,8,9,10,11,12,13,14,17,18,19,20,21,22,23,24],fix:[
      [7,'断续线还是挨着“架空推演”那行字','镜头再往西挪一点'],
      [15,'新加的插头太低，插脚压住字幕的“被”字','插头往北挪 7 度'],
      [16,'南边那个断点紧贴小字的第一个字','往左下挪开']]},
    {ok:[1,2,3,4,5,6,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24],fix:[
      [7,'上一遍挪过头，“南沙群岛（中国）”钻到右上角的时间底下','换成往东看的取景，三行清单放到右边，岛名和断续线都露出来']]},
    {ok:[1,2,4,5,6,7,8,9,10,11,12,13,17,18,19,20,21,22,23,24],fix:[
      [3,'字幕说“亲手剪断”，画面却是六个图标自己断开，看不出是有人剪的','自己画一把海底机械剪，真的把光缆剪成两截'],
      [14,'“接通了”只有一根线变亮，看不出是修好的','自己画修缆船把两头吊起来接上，图标跟着亮'],
      [15,'最响的那一下是一个打叉的插头，最重要的画面最轻','换成同一把剪刀再剪一次，上面四个图标陆续熄灭'],
      [16,'字幕说“又剪断 6 处”，画面上只有打叉的插头，没有人在剪','字幕改成“又弄出 6 个断点”，和看得见的对上']]},
    // 最后一遍不写 fix，改写 saw：每一镜实际看见了什么。写画面上的东西，不抄字幕
    {saw:{
      1:'大西洋上几根绿线连着美洲和欧洲，片名两行，第二行金色',2:'八根绿线连着各大洲，左下一行小字写着总长和来源',
      3:'海底剪刀落下，发光的管子变成两截灰的，断口露铜丝',4:'线从中间炸开变红，最后只剩暗虚线，中间一行白字写它要钱',
      5:'伦敦旁边的聊天框里三句话，左边都是红字发送失败',6:'港口吊机停住盖了红章，海上四条货船停成一排变红',
      7:'信号塔打了红叉，右边三行红字离线，断续线和岛名都露着',8:'卫星连着纽约，圆环只有 0.37%，来源写在右下',
      9:'两排六块牌子，国旗和国名对得上，都是同一句话',10:'一条船在正中，六根绳子绷向六个国家',
      11:'白船在大西洋上朝左，美国东岸五座塔都打了叉',12:'同一条船朝右，英国三座塔打了叉，没有压住船',
      13:'船停着，左边报价单从两倍加到五倍',14:'船吊起两截断缆接上，管子变绿，四个图标全亮',
      15:'剪刀又落下，管子断开冒火花，四个图标陆续打叉',16:'地图上断点从八个变成十四个，没有一个被切掉',
      17:'金线上停着三艘蓝色军舰，都在海里',18:'五条绿线从各洲汇到东京，再挤进那根金线',
      19:'线变成粗红线，负载条从四成多涨满到 100%',20:'三条一起往下掉，视频归零打叉，付款剩 4%，急救剩 22%',
      21:'悉尼旁边的窗口，三排人排到了框外面',22:'机场、工厂、学校被划掉，剩医院、银行、你家还连着',
      23:'医院、银行、房子并排亮着，下面各写在等什么',24:'黑底三个白色大字，两秒后全黑'}},
  ],
  cover:{shot:4,beat:.2},          // 封面大字就是上面的 title，不用另写
};

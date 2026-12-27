// 画法范例：三个会动的部件。只用来学怎么画，不许原样搬进片子充数。
// 看效果：python kit.py try example_parts         三个都画
//         python kit.py try example_parts bridge  只画一个
//
// 画任何东西都是这五步：
//   1. 先写三句话：前面是什么样，中间那一下发生什么，最后变成什么样。
//   2. 拆形状：背景（不动）、主体（大块、最亮）、会动的那几块。全用方块、三角、圆和粗线，不求像照片，剪影认得出就行。
//   3. 每块会动的，只用一个从 0 到 1 的进度 k 管着：k=0 是“前”，k=1 是“后”。c.prog({at:第几拍,dur:几拍,ease}) 就给这个数。
//      ease：'in3' 越来越快，适合掉下去、倒下；'out5' 猛冲后停住，适合砸下来、刹住；'io' 慢起慢停；'lin' 匀速。
//   4. 要转、要移动：g.save() → g.translate(转轴) → g.rotate(角度*k) → 按转轴为原点画 → g.restore()。
//   5. 那一下要有反应：火花、水花、灯灭、别的东西跟着停。
// 屏幕 1920×1080，画在 y 从 150 到 750 之间（下面是字幕）。c.kit 里有现成的小工具：txt 写字、glow 光点、sparks 火花、
// icon 图标、lerp(a,b,k) 从 a 走到 b、cl 夹在 0 和 1 之间、rng(种子) 固定的随机数。不能用 Math.random()，每一帧都会不一样。
const box=(g,c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};                                   // 方块
const poly=(g,c,P)=>{g.fillStyle=c;g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill()};  // 多边形
const line=(g,c,w,P)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()};  // 粗线

module.exports={
  // 一、断：长桥中间断开，两截往下折，掉进水里
  // 前：完整的桥，桥灯亮着。中：正中间裂开，火花。后：两截斜插进水里，断口的灯灭了
  bridge:{
    draws:['桥'], does:['断','塌'],            // 画了什么、真的做了什么动作。检查器拿它和字幕对
    box:[200,150,1520,600],                    // 画在屏幕哪一块。写了它就能用 pin 钉在地图上
    demo:{beats:8,layer:{breakAt:2.5},look:[1.5,4,7.5]},   // 单独试画用：共几拍、参数、前中后各看第几拍
    draw(g,l,c){const{lerp,sparks,glow}=c.kit,k=c.prog({at:l.breakAt??2,dur:3,ease:'in3'}),Y=400;   // Y=桥面高度
      box(g,'#07131f',200,150,1520,600);                                                      // 夜空
      box(g,'#12324a',200,620,1520,130);for(let i=0;i<9;i++)box(g,'#1f5273',230+i*165+Math.sin(c.t*2+i)*14,650+i%3*28,90,5);   // 水和波纹
      const half=s=>{g.save();g.translate(s<0?640:1280,Y);g.rotate(-s*.82*k);                  // 转轴在桥墩顶上：左半截顺时针折，右半截反过来
        const L=s<0?1:-1;box(g,'#c9d3df',s<0?0:-320,-14,320,28);box(g,'#7c8a9a',s<0?0:-320,14,320,12);     // 桥面和下面的梁
        for(let i=0;i<4;i++){const on=k<.1+i*.02;glow(g,L*(50+i*75),-40,on?46:0,'#ffc35a');box(g,on?'#ffe9b0':'#3a4552',L*(50+i*75)-3,-46,6,34)}g.restore()};   // 桥灯，断了就灭
      for(const s of[-1,1])half(s);
      box(g,'#c9d3df',200,Y-14,440,28);box(g,'#c9d3df',1280,Y-14,440,28);                      // 两头没断的桥面
      for(const x of[640,1280]){box(g,'#93a2b3',x-26,230,52,420);for(const d of[-1,1])for(let i=1;i<5;i++)if(k<.05||d===(x<960?-1:1))line(g,'#7c8a9a',4,[[x,240],[x+d*i*76,Y-14]])}   // 桥塔和拉索，断的那一侧拉索没了
      const t=(c.b-c.T(l.breakAt??2))*c.beat;if(t>0){sparks(g,960,Y,t,5,60,'gold',620,.9);if(k>.55)for(let i=0;i<14;i++){const u=c.kit.cl((k-.55)/.45),a=i/13*2-1;g.globalAlpha=1-u*.7;box(g,'#bfe6ff',960+a*330*u,620-Math.sin(u*3.1)*(150-Math.abs(a)*90),12,26)}g.globalAlpha=1}},   // 火花，桥面碰水以后的水花
  },

  // 二、放：闸门升起来，水冲下来，把下面的田淹掉
  // 前：闸门关着，右边是干的田和房子。中：闸门升起，水柱冲出来。后：水漫过田，房子只剩屋顶
  gate:{
    draws:['水坝','闸门'], does:['开闸','淹'],
    box:[200,150,1520,600],
    demo:{beats:8,layer:{openAt:1.5},look:[1,3,7.8]},
    draw(g,l,c){const{lerp,cl}=c.kit,a=c.T(l.openAt??1),up=c.prog({at:a,dur:2,ease:'io'}),fl=c.prog({at:a+1,dur:5,ease:'out3'});   // 两个进度：闸门升多高，水漫多深
      box(g,'#0a1826',200,150,1520,600);box(g,'#1c5f8c',200,lerp(250,330,fl),470,420);                 // 天，坝里的水（放水后降下去）
      box(g,'#5a4a2e',800,690,920,60);for(let i=0;i<22;i++)box(g,'#8fa14a',830+i*40,664,10,28);         // 干的地和庄稼
      for(const[x,h]of[[1130,120],[1330,150],[1540,110]]){box(g,'#b9a98c',x,690-h,120,h);poly(g,'#b4442f',[[x-18,690-h],[x+138,690-h],[x+60,630-h]]);box(g,fl<.45?'#ffd27a':'#26303a',x+44,720-h,32,34)}   // 三座房子，淹了灯就灭
      const Y=lerp(752,592,fl),W=[[800,752]];for(let x=800;x<=1720;x+=20)W.push([x,Math.max(Y,752-cl(fl*3-(x-800)/920)*999)+Math.sin(x/60+c.t*5)*7]);W.push([1720,752]);if(fl>0){g.globalAlpha=.88;poly(g,'#2f86bd',W);g.globalAlpha=1}   // 漫上来的水，浪头从左往右推
      if(up>.02){const r=60*up;for(let i=0;i<26;i++){const u=((i/26+c.t*1.7)%1);box(g,i%3?'#8fd0f5':'#e6f7ff',745+u*230,690-r+u*u*90+(i%5)*r/6,34,9)}poly(g,'#3f9bd1',[[745,690-r*1.6],[745,740],[1010,745],[900,690]])}   // 闸口冲出来的水柱
      poly(g,'#8c97a4',[[640,200],[745,200],[800,750],[600,750]]);box(g,'#6d7886',620,186,150,20);          // 坝身
      box(g,'#e0a030',738,lerp(560,380,up),26,190);for(let i=0;i<4;i++)box(g,'#7a5312',738,lerp(585,405,up)+i*42,26,8);box(g,'#c9d3df',746,200,8,lerp(360,180,up))},   // 黄色闸门和吊杆
  },

  // 三、倒：塔吊倒下来，吊臂砸进楼里
  // 前：塔吊立着，吊着一捆钢筋。中：整个往右歪。后：吊臂砸进楼里，楼缺了一角，灯全灭
  crane:{
    draws:['塔吊','楼'], does:['倒','砸'],
    box:[200,150,1520,600],
    demo:{beats:8,layer:{fallAt:2},look:[1.5,4,7]},
    draw(g,l,c){const{sparks,cl,rng}=c.kit,a=c.T(l.fallAt??2),k=c.prog({at:a,dur:3,ease:'in3'}),hit=(c.b-a-3)*c.beat;   // hit=砸中以后过了几秒
      box(g,'#0d1622',200,150,1520,600);box(g,'#2a3440',200,725,1520,25);
      poly(g,'#4a5a6c',hit>0?[[960,725],[960,610],[1010,585],[1050,600],[1100,520],[1150,500],[1190,430],[1240,400],[1420,400],[1420,725]]:[[960,725],[960,400],[1420,400],[1420,725]]);   // 楼；砸中后左上角没了，断口参差不齐
      for(let i=0;i<6;i++)for(let j=0;j<4;j++)if(hit<=0||i*70+j*74>200)box(g,hit>0?'#1a232d':'#ffd27a',990+i*70,430+j*74,36,40);                                // 窗，砸中就黑
      g.save();g.translate(520,725);g.rotate(.56*k);                                               // 转轴在塔吊脚下，整个往右倒
      const cc='#e8b23a';line(g,cc,10,[[-24,0],[-24,-470]]);line(g,cc,10,[[24,0],[24,-470]]);for(let i=0;i<10;i++)line(g,cc,5,[[-24,-i*47],[24,-(i+1)*47]]);   // 塔身
      line(g,cc,12,[[-150,-470],[470,-470]]);line(g,cc,5,[[0,-530],[470,-470]]);line(g,cc,5,[[0,-530],[-150,-470]]);line(g,cc,8,[[0,-470],[0,-530]]);box(g,'#8a94a0',-160,-470,60,46);   // 吊臂、拉杆、配重
      if(k<.5){line(g,'#c9d3df',3,[[300,-466],[300,-300]]);box(g,'#a9552f',250,-300,100,22)}g.restore();     // 吊着的钢筋
      if(hit>0){sparks(g,1060,540,hit,11,70,'gold',700,.9);const r=rng(9);for(let i=0;i<26;i++){const u=cl(hit*1.1+r()*.1),x=960+r()*220;g.globalAlpha=.9;box(g,'#6b7b8d',x+(r()-.5)*160*u,560+u*u*160*(.7+r()*.3),10+r()*20,8+r()*14)}g.globalAlpha=1}},   // 火花和掉下来的碎块
  },
};

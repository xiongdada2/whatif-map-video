// 这条示例片自己画的两样东西。写法一步步的讲解在 examples/example_parts/parts.js。
// 为什么要自己画：故事最关键的两下，一是“亲手剪断”，二是“第一根接通”，包里都没有现成的画面。
// 用打叉的插头代替，观众看不出是有人剪的；用一条线变亮代替，看不出是修好的。
const box=(g,c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
const poly=(g,c,P)=>{g.fillStyle=c;g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill()};
const curve=(g,c,w,a,q,b)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(...a);g.quadraticCurveTo(...q,...b);g.stroke()};   // 一段弯的粗线
const seabed=(g,c)=>{const m=g.createLinearGradient(0,150,0,760);m.addColorStop(0,'#0c3350');m.addColorStop(1,'#04121f');box(g,m,200,150,1520,610);   // 海水，越深越暗
  poly(g,'#3b3a33',[[200,760],[200,690],[420,668],[700,694],[980,672],[1280,696],[1500,670],[1720,688],[1720,760]]);                      // 海床
  const r=c.kit.rng(7);for(let i=0;i<26;i++){const x=200+r()*1520,y=(r()*600-c.t*(14+r()*20))%600;g.globalAlpha=.35;box(g,'#9fd4f0',x,170+(y+600)%600,4,4)}g.globalAlpha=1};   // 往上冒的小气泡

module.exports={
  // 海底的机械剪把光缆剪断
  // 前：光缆亮着，光点在里面跑，剪口张着。中：剪口合上。后：两头弹开，光灭了，断口冒火花
  cutter:{
    draws:['光缆','剪刀'],does:['剪断','断'],box:[200,150,1520,610],
    demo:{beats:6,layer:{cutAt:2.5},look:[1,2.55,5]},
    draw(g,l,c){const{lerp,glow,sparks,cl}=c.kit,a=c.T(l.cutAt??2),arm=c.prog({at:a-1.2,dur:1.2,ease:'in3'}),back=c.prog({at:a+.6,dur:2,ease:'io'}),k=c.prog({at:a,dur:1.2,ease:'out5'}),cut=c.b>=a;   // arm 剪子落下，k 断口弹开，back 剪子收回
      seabed(g,c);const Y=560,gap=230*k,dead=cut?'#46525e':'#1fae92';
      for(const s of[-1,1])curve(g,'#0b0f14',46,[960+s*760,Y+40],[960+s*420,Y-10],[960+s*gap,Y-70*k*(s<0?1:.6)]);   // 先画外皮
      for(const s of[-1,1]){const x0=960+s*760,x1=960+s*gap;curve(g,dead,26,[x0,Y+40],[960+s*420,Y-10],[x1,Y-70*k*(s<0?1:.6)]);if(cut)for(let i=-1;i<2;i++)curve(g,'#e8b23a',5,[x1,Y-70*k*(s<0?1:.6)+i*7],[x1-s*20,Y-70*k*(s<0?1:.6)+i*12],[x1-s*38,Y-70*k*(s<0?1:.6)+i*20])}   // 两截光缆，断口露出铜芯
      if(!cut)for(let i=0;i<9;i++){const u=(i/9+c.t*.35)%1,x=lerp(200,1720,u);glow(g,x,Y+Math.abs(x-960)/760*28-2,34,'#a8fff0')}                 // 跑动的光
      const y=lerp(230,Y-120,arm)-back*210,op=lerp(.62,.05,cl(k*3+arm*.35));                                                              // 剪子的高度和张开的角度
      box(g,'#8a94a0',940,150,40,y-190);box(g,'#5b6673',900,y-60,120,70);box(g,'#e0a030',900,y-22,120,12);
      for(const s of[-1,1]){g.save();g.translate(960,y);g.rotate(-s*op);poly(g,'#c9d3df',[[s*-4,0],[s*46,20],[s*52,120],[s*4,190],[s*2,60]]);poly(g,'#ffffff',[[s*2,60],[s*14,70],[s*12,160],[s*4,190]]);g.restore()}                  // 两片刀口
      if(cut)sparks(g,960,Y,(c.b-a)*c.beat,3,70,'gold',760,.9)},
  },

  // 修缆船把断掉的两头捞上来，接成一根，光重新通过
  // 前：船吊着一头往上拉，光缆是灰的。中：两头碰到一起。后：接头亮了，光从左跑到右
  splice:{
    draws:['修缆船','光缆'],does:['接通'],box:[200,150,1520,610],
    demo:{beats:6,layer:{joinAt:3},look:[.8,2.7,5]},
    draw(g,l,c){const{lerp,glow,ring}=c.kit,a=c.T(l.joinAt??3),up=c.prog({at:l.at??0,dur:a-c.T(l.at??0),ease:'io'}),on=c.b>=a,run=c.prog({at:a,dur:1.5,ease:'lin'});
      seabed(g,c);box(g,'#050d16',200,150,1520,130);for(let i=0;i<12;i++)box(g,'#2f6f96',210+i*128+Math.sin(c.t*2+i)*10,276+Math.sin(c.t*2+i)*4,86,7);             // 海面以上是夜空
      const b=Math.sin(c.t*1.8)*5;poly(g,'#d9e2ec',[[690,232+b],[1230,232+b],[1190,300+b],[740,300+b]]);box(g,'#b4442f',742,288+b,446,14);box(g,'#f2f6fa',1050,176+b,110,56);box(g,'#ffd27a',1066,192+b,78,16);   // 船身和驾驶台
      for(const s of[-1,1]){const y=lerp(640,430,up),x=960+s*lerp(210,0,up);g.strokeStyle='#c9d3df';g.lineWidth=5;g.beginPath();g.moveTo(960+s*90,300+b);g.lineTo(x+s*24,y);g.stroke();                               // 吊索
        curve(g,'#0b0f14',46,[960+s*760,650],[960+s*430,690],[x,y]);curve(g,'#46525e',26,[960+s*760,650],[960+s*430,690],[x,y])}
      if(on){const P=u=>{const s=u<.5?-1:1,t=Math.abs(u-.5)*2,q=1-t;return[(1-q)**2*(960+s*760)+2*(1-q)*q*(960+s*430)+q*q*960,(1-q)**2*650+2*(1-q)*q*690+q*q*430]};g.strokeStyle='#35e0b8';g.lineWidth=26;g.beginPath();for(let i=0;i<=60*run;i++){const p=P(i/60);i?g.lineTo(...p):g.moveTo(...p)}g.stroke();   // 光从左边一路亮到右边
        if(run>=1)for(let i=0;i<7;i++)glow(g,...P((i/7+c.t*.3)%1),34,'#d8fff6');glow(g,960,430,90,'#ffc35a');ring(g,960,430,(c.b-a)*c.beat*500,'gold',8,1-(c.b-a)*.4)}
      box(g,on?'#ffc35a':'#8a94a0',922,lerp(-99,404,up>.97?1:0),76,52)},                                                                          // 接头盒，两头碰上才套上去
  },
};

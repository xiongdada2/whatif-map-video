// 地图底图：墨卡托投影，近黑海面、地形浮雕、国家上色、中国地图标准画法（断续线、南海诸岛、钓鱼岛默认打开）
const L=require('./lib.js'),fs=require('fs'),path=require('path');const{W,H,cl,lerp,hexa,col,cv,fr,rng,Path2D}=L;
const B=8192,CY=H*.47,D=path.join(__dirname,'../data/');           // B=底图上全世界的宽度；镜头 z=1 时世界宽 8192 像素
const mx=lo=>(lo/360+.5)*B,my=la=>B/2-B/(2*Math.PI)*Math.log(Math.tan(Math.PI/4+la*Math.PI/360));
const world=JSON.parse(fs.readFileSync(D+'world.json','utf8'));
const pf=g=>{let s='';for(const p of g)for(const r of p){r.forEach((q,i)=>{s+=(i?'L':'M')+mx(q[0]).toFixed(3)+' '+my(q[1]).toFixed(3)});s+='Z'}return new Path2D(s)};
const ps=g=>{let s='';for(const p of g)for(const r of p){let up=1;for(let i=0;i<r.length;i++){const q=r[i],e=x=>Math.abs(Math.abs(x)-180)<.15;s+=(up||(i&&e(q[0])&&e(r[i-1][0]))?'M':'L')+mx(q[0]).toFixed(3)+' '+my(q[1]).toFixed(3);up=0}}return new Path2D(s)};
const area=r=>{let s=0;for(let i=0;i<r.length-1;i++)s+=r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1];return Math.abs(s/2)};
// 国旗贴在哪一块：取本土（最大的一块和它附近的），不然法国、美国的旗会被海外领土拉歪。中国的旗要靠左上，让大星落在西北
const BOX={cn:[73.5,53.6,135.1,18.1],us:[-125,49.6,-66.5,24.4],ru:[27,78,190,41],fr:[-5.2,51.2,9.8,41.2]};
const C={},ALIAS={};let relief=null,region=null;
function addCountry(c){const big=Math.max(...c.g.map(p=>area(p[0]))),m=c.g.filter(p=>area(p[0])>big*.03);let b=BOX[c.a2];if(!b){b=[999,-99,-999,99];for(const p of m)for(const q of p[0]){b[0]=Math.min(b[0],q[0]);b[1]=Math.max(b[1],q[1]);b[2]=Math.max(b[2],q[0]);b[3]=Math.min(b[3],q[1])}}C[c.name]={...c,F:pf(c.g),S:ps(c.g),box:b};ALIAS[c.name]=c.name;ALIAS[c.en]=c.name;if(c.a2)ALIAS[c.a2]=c.name}
world.countries.forEach(addCountry);
const find=n=>{const k=ALIAS[n]||ALIAS[String(n).toLowerCase()];if(!k)throw Error('地图上没有这个国家或地区：'+n+'（用中文简称、英文名或两位代码）');return C[k]};
const NEU=pf([...world.neutral.kashmir,...world.neutral.kuril]),NEUS=ps([...world.neutral.kashmir,...world.neutral.kuril]),DASH=pf(world.dashes.map(d=>[d]));
let ALL,ALLS;const rebuild=()=>{ALL=new Path2D();ALLS=new Path2D();for(const n in C){ALL.addPath(C[n].F);ALLS.addPath(C[n].S)}};rebuild();
async function init(dir){relief=await L.loadImage(D+'relief.jpg');const f=path.join(dir||'.','region.json');if(fs.existsSync(f)){region=JSON.parse(fs.readFileSync(f,'utf8'));region.img=await L.loadImage(path.join(dir,'region.jpg'));for(const c of region.countries)addCountry({...C[ALIAS[c.name]],...c});rebuild()}}
// 镜头：cam=[经度,纬度,倍数]。返回投影函数 P([经度,纬度])->屏幕坐标
function proj(lon,yy,z,sx=0,sy=0){const cx=mx(lon),x0=W/2+sx-cx*z,y0=CY+sy-yy*z,wx=B*z;return{z,cx,cy:yy,x0,y0,P:l=>{let x=mx(l[0])*z+x0;const c=W/2;while(x-c>wx/2)x-=wx;while(c-x>wx/2)x+=wx;return[x,my(l[1])*z+y0]}}}
// 画面里有没有中国或南海：检查器会用它列出必须逐镜核对的镜头
function chinaIn(p){const hit=(a,b,c,d)=>{const[x0,y0]=p.P([(a+c)/2,(b+d)/2]),w=(c-a)/360*B*p.z/2,h=Math.abs(my(b)-my(d))*p.z/2;return x0+w>0&&x0-w<W&&y0+h>0&&y0-h<H};return{china:hit(73.5,53.6,135.1,18.1),nanhai:hit(105,25,125,3)}}
// 台湾岛、钓鱼岛、断续线各段在屏幕上的位置，china 命令用它提醒“被字幕或进度线压住了”
function chinaSpots(p){const on=(l)=>{const[x,y]=p.P(l);return x>0&&x<W&&y>0&&y<H?[Math.round(x),Math.round(y)]:null},o={'台湾':on([121,23.7]),'钓鱼岛':on(world.labels['钓鱼岛'])};world.dashes.forEach((d,i)=>{const n=d.length;o['断续线第'+(i+1)+'段']=on([d.reduce((a,q)=>a+q[0],0)/n,d.reduce((a,q)=>a+q[1],0)/n])});return Object.fromEntries(Object.entries(o).filter(q=>q[1]))}
function draw(g,c,m){const p=c.proj,{z,x0,y0}=p,wx=B*z,off=[];for(const o of[-2*wx,-wx,0,wx,2*wx])if(x0+o<W&&x0+o+wx*1.03>0)off.push(o);
  const V=c.V,sea=g.createLinearGradient(0,0,0,H);sea.addColorStop(0,'#03070d');sea.addColorStop(.5,'#061221');sea.addColorStop(1,'#020407');g.fillStyle=sea;g.fillRect(0,0,W,H);
  const st=z>12?.25:z>4?1:z>1.2?5:z>.4?10:15;g.strokeStyle='rgba(100,145,190,.085)';g.lineWidth=1;const l0=Math.floor(((p.cx-W/2/z)/B-.5)*360/st),l1=l0+Math.ceil(W/z/B*360/st)+2;g.beginPath();for(let i=l0;i<=l1;i++){const x=Math.round(mx(i*st)*z+x0)+.5;g.moveTo(x,0);g.lineTo(x,H)}for(let la=-75;la<=80;la+=st){const y=my(la)*z+y0;if(y>0&&y<H){g.moveTo(0,Math.round(y)+.5);g.lineTo(W,Math.round(y)+.5)}}g.stroke();
  const[l,q]=cv(),T=o=>q.setTransform(z,0,0,z,x0+o,y0),I=()=>q.setTransform(1,0,0,1,0,0),each=f=>{for(const o of off){T(o);f(o)}I()};
  each(()=>{q.fillStyle=m.land||'#2f3b49';q.fill(ALL,'evenodd');q.fill(NEU,'evenodd')});
  const clip=(P,f)=>{for(const o of off){T(o);q.save();q.clip(P,'evenodd');I();f(o);q.restore()}I()};
  // 国家上色：flag=贴国旗，color=纯色；grow=从某点向外扩散
  for(const[n,v0]of Object.entries(m.fill||{})){const v=v0===true?{flag:true}:v0,k=find(n),a=V(v.a,.92)*c.on(v);if(a<=0)continue;const paint=(q,o)=>{q.globalAlpha=a;if(v.flag){const f=v.flag===true?k.a2:v.flag,[b0,b1,b2,b3]=k.box;q.fillStyle='#d9d9d9';if(!v.nofill)q.fillRect(0,0,W,H);if(L.FC[f])L.FC[f](q,mx(b0)*z+x0+o,my(b1)*z+y0,(mx(b2)-mx(b0))*z,(my(b3)-my(b1))*z);else q.drawImage(L.flags[f],mx(b0)*z+x0+o,my(b1)*z+y0,(mx(b2)-mx(b0))*z,(my(b3)-my(b1))*z);q.fillStyle='rgba(10,18,32,.26)';q.fillRect(0,0,W,H)}else{q.fillStyle=col(v.color||'gold');q.fillRect(0,0,W,H)}q.globalAlpha=1};
    if(v.grow){const u=c.prog(v.grow);if(u<=0)continue;const[e,eq]=cv(),s=p.P(c.place(v.grow.from||n)),R=V(v.grow.r,1500*Math.max(1,z*.6))*u;for(const o of off){eq.setTransform(z,0,0,z,x0+o,y0);eq.save();eq.clip(k.F,'evenodd');eq.setTransform(1,0,0,1,0,0);paint(eq,o);eq.restore()}eq.setTransform(1,0,0,1,0,0);eq.globalCompositeOperation='destination-in';const gr=eq.createRadialGradient(...s,R*.8,...s,R+1);gr.addColorStop(0,'#000');gr.addColorStop(1,'rgba(0,0,0,0)');eq.fillStyle=gr;eq.fillRect(0,0,W,H);q.drawImage(e,0,0);fr(e)}else clip(k.F,o=>paint(q,o))}
  // 地形浮雕，按陆地形状叠加
  const[r,rg]=cv(),near=region?cl((z-1.2)/.8):0;for(const o of off){rg.drawImage(relief,x0+o,1024*z+y0,B*z,5120*z);rg.drawImage(relief,0,0,relief.width*.03,relief.height,x0+o+wx,1024*z+y0,B*z*.03,5120*z);if(near>0){rg.globalAlpha=near;const R=region.box;rg.drawImage(region.img,R[0]*z+x0+o,R[1]*z+y0,(R[2]-R[0])*z,(R[3]-R[1])*z);rg.globalAlpha=1}}
  rg.globalCompositeOperation='destination-in';rg.drawImage(l,0,0);q.globalCompositeOperation='overlay';q.globalAlpha=.95;q.drawImage(r,0,0);q.globalAlpha=1;q.globalCompositeOperation='source-over';fr(r);
  each(()=>{q.strokeStyle=m.border||'rgba(165,190,218,.40)';q.lineWidth=1.2/z;q.lineJoin='round';q.stroke(ALLS)});
  for(const[n,v]of Object.entries(m.fill||{}))if(v&&v.rim){const a=c.on(v)*(v.grow?c.prog(v.grow)>=.98?1:0:1);if(a>0){q.save();q.globalAlpha=a;q.shadowColor=col(v.rim);q.shadowBlur=V(v.glow,16);each(()=>{q.strokeStyle=col(v.rim);q.lineWidth=2/z;q.lineJoin='round';q.stroke(find(n).S)});q.restore()}}
  for(const v of m.lit||[]){const a=V(v.a,1)*c.on(v);if(a<=0)continue;q.save();q.globalAlpha=a;q.shadowColor=col(v.color||'teal');q.shadowBlur=18;each(()=>{q.strokeStyle=col(v.color||'teal');q.lineWidth=2/z;q.lineJoin='round';q.stroke(find(v.name).S)});q.restore()}
  g.drawImage(l,0,0);fr(l);
  if(m.old){const a=V(m.old,0);g.save();g.globalCompositeOperation='color';g.fillStyle=`rgba(150,112,62,${a})`;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';g.fillStyle=`rgba(96,64,24,${.2*a})`;g.fillRect(0,0,W,H);g.restore()}
  let v=g.createRadialGradient(W/2,CY,H*.45,W/2,CY,H*1.12);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.78)');g.fillStyle=v;g.fillRect(0,0,W,H);
  const dim=V(m.dim,0);if(dim>0){g.fillStyle=`rgba(2,5,10,${cl(dim)})`;g.fillRect(0,0,W,H)}
  nanhai(g,c,off,m,dim);
  if(m.tint){const a=V(m.tint.a,.3)*c.on(m.tint);g.save();g.globalCompositeOperation='screen';L.halo(g,...(m.tint.pos?c.xy(m.tint.pos):[W/2,CY]),V(m.tint.r,1300),m.tint.color||'nuke',a);g.restore()}}
// 南海断续线、南海诸岛、钓鱼岛。默认开，压暗时也保留可见度。只有不涉及中国和南海的特写才允许 chinaLine:'off'，检查器会报出来
function nanhai(g,c,off,m,dim){if(m.chinaLine==='off')return;const{z,x0,y0}=c.proj,k=Math.max(.5,1-dim*.7),cnf=(m.fill||{})['中国']||(m.fill||{}).cn;
  g.save();g.globalAlpha=k;for(const o of off){g.setTransform(z,0,0,z,x0+o,y0);g.lineJoin='round';g.strokeStyle='#e9eef7';g.fillStyle='#e9eef7';g.shadowColor='rgba(150,190,255,.8)';g.shadowBlur=5;g.lineWidth=Math.max(1.8,Math.min(3.4,1.7+z*.35))/z;g.fill(DASH);g.stroke(DASH);g.shadowBlur=0;g.shadowColor='transparent';
    g.setTransform(1,0,0,1,0,0);const s=cl(.7+z*.55,1,5);g.fillStyle=cnf?col(cnf.rim||cnf.color||'#ff8a7a'):'#b9c7da';if(z>.32)for(const[a,b]of world.nanhaiDots)g.fillRect(mx(a)*z+x0+o-s/2,my(b)*z+y0-s/2,s,s);for(const n of['钓鱼岛','赤尾屿']){const[a,b]=world.labels[n];g.fillRect(mx(a)*z+x0+o-s/2,my(b)*z+y0-s/2,s,s)}
    // 镜头拉近到南海一带时标注群岛名；大陆不在画面里时按规范括注“中国”
    if(z>=1.5&&!m.nolabel){const land=chinaMainIn(c.proj);for(const n of['东沙群岛','西沙群岛','中沙群岛','南沙群岛','黄岩岛','曾母暗沙','钓鱼岛']){const[a,b]=world.labels[n],x=mx(a)*z+x0+o,y=my(b)*z+y0;if(x<40||x>W-40||y<150||y>H*.72)continue;const t=land?n:n+'（中国）',fz=Math.min(30,17+z*3),hw=L.tw(g,t,fz,'Hei')/2+16;L.txt(g,t,cl(x,hw,W-hw),y-14*Math.sqrt(z),fz,'Hei','#dbe5f3','center',{stroke:4})}}}
  g.restore()}
const chinaMainIn=p=>{for(const l of[[110,23.5],[113.3,23.1],[108.4,22.8],[117,25],[103,25],[120,29]]){const[x,y]=p.P(l);if(x>0&&x<W&&y>0&&y<H)return true}return false};
// 陆地判断，随机光点用
const inside=(g,x,y)=>{let k=false;for(const p of g)for(const r of p)for(let i=0,j=r.length-1;i<r.length;j=i++){const[a,b]=r[i],[d,e]=r[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)k=!k}return k};
module.exports={B,CY,mx,my,world,C,find,init,proj,draw,chinaIn,chinaSpots,inside,DASH};

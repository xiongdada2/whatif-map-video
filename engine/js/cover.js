// 竖版封面 1080x1440：上半张用片中某一镜（去掉字幕、角标、小注释），下半张大字。
// 规矩：大字就是话题本身，也就是剧本的 title，一个字都不改、不加。剧本里只写 cover:{shot,beat}
//   lines  自动断行不满意时手工断：lines:['假如中国和美国','互换国际地位']，拼起来必须和 title 一样，不一样就停下
//   hide 不画的部件，默认 HIDE 里这几种：小注释一裁就只剩半句，别的大字会和话题抢；x、scale 调画面位置
const R=require('./render.js'),{L,S,abs,frame,init,dir}=R,fs=require('fs'),path=require('path');
const W=1080,H=1440,MAXW=990,BOTTOM=1322,LEAD=1.2;                 // 字最宽多少、最下面一行的底、行距
const HIDE=['label','note','text','stamp','card','rows'];
const bare=s=>s.replace(/[\s，,。、：:；;]/g,'');                    // 比对时不管空格和停顿标点
const tidy=s=>s.trim().replace(/[，,、：:；;。]+$/,'');              // 行尾的逗号不画
// 断行：先分词，再把所有断法都试一遍，挑“字最大、又没有断在词中间”的
const KEEP=/(国际空间站|空间站|核潜艇|潜艇|航母|倒计时|失联|断流|明早|海底光缆|核武器|导弹|外星人|人类|互联网|人工智能)/;      // 分词会切碎的常用词，不够就往里加
function breakTitle(t,width){
  const seg=[];for(const part of t.split(KEEP).filter(Boolean)){if(KEEP.test(part)){seg.push(part);continue}for(const q of new Intl.Segmenter('zh',{granularity:'word'}).segment(part))seg.push(q.segment)}const n=seg.length;
  const FN='和与跟同及或把被让给向从对在比只都全再又就也还的地得了着过吗呢吧人国',han=s=>/^[\u4e00-\u9fff]$/.test(s);
  const cost=i=>{const a=seg[i-1],b=seg[i];                          // 在第 i 个词前面断开，要扣多少分（1=不扣）
    if(/^[，,、：:；;。？！?!”』」）)]/.test(b)||/[“『「（(]$/.test(a))return 0;      // 标点不能放行首，左引号不能放行尾
    if(/[，,：:；;。？！?!]\s*$/.test(a))return 1.12;                 // 本来就有停顿的地方最好
    if(/^[的地得了着过吗呢吧们]$/.test(b))return 0;
    if(/\d\s*$/.test(a)||(a.trim()===''&&/\d$/.test(seg[i-2]||''))||(b.trim()===''))return 0;   // 数字和量词不分开
    let k=1;if(han(a)&&!FN.includes(a))k*=.62;if(han(b)&&!FN.includes(b))k*=.62;               // 单字多半是词被切碎了，例如 航|母
    if(/^[和与跟及或把被让给向从对在比只全再又就也还]$/.test(a))k*=.6;if(/^[和与跟及或]$/.test(b))k*=.8;
    if(/^(突然|同时|忽然|只有|只剩|没有|所有|各自|一夜|明早|早|的|不|没)$/.test(a))k*=.7;if(/^(海峡|运河|半岛|群岛|大陆|海沟|合众国|联邦|国家|地区)$/.test(b))k*=.6;   // 修饰词跟着后面走，地名不拆
    if(i===1&&/^(假如|如果)$/.test(a))k*=.7;return k};
  let best=null;const lens=ls=>ls.map(width);
  const go=(i,cuts,k)=>{const lines=[...cuts,n].map((c,j)=>tidy(seg.slice(j?cuts[j-1]:0,c).join('')));const m=lines.length;
    if(lines.every(Boolean)){const ws=lens(lines),mx=Math.max(...ws),mn=Math.min(...ws),z=Math.min(230,MAXW/mx,[0,230,205,158,126][m]);   // width 按 1 像素字号算
      const s=z**1.4*k*(1-.3*(1-mn/mx))*lines.reduce((q,l)=>q*(/[，,；;]/.test(l)?.7:1),1);if(!best||s>best.s)best={s,z,lines}}
    if(m<4)for(let c=i;c<n;c++){const q=cost(c);if(q)go(c+1,[...cuts,c],k*q)}};
  go(1,[],1);return best}
function layoutTitle(t,manual,g){const width=s=>{g.font='100px Song';return g.measureText(s).width/100};
  if(manual){if(bare(manual.join(''))!==bare(t))throw Error(`封面大字必须是话题本身。lines 拼起来是“${manual.join('')}”，话题是“${t}”`);const lines=manual.map(tidy);return{lines,z:Math.min(230,MAXW/Math.max(...lines.map(width)),[0,230,205,158,126][Math.min(4,lines.length)])}}
  return breakTitle(t,width)}
async function cover(){await init();const C=S.cover||{},T=(S.title||'').trim();if(!T)throw Error('剧本没有写 title，封面大字就是它');
  if(C.line1||C.line2)console.log('  注意：封面大字现在就是话题本身，剧本 cover 里的 line1、line2 没有用上，可以删掉');
  if(C.corner)console.log('  注意：封面角落不再放小字，cover 里的 corner 没有用上，可以删掉');
  const[s0,t]=abs(C.shot||1,C.beat??1),hide=[...(C.hide||HIDE),'title'],s={...s0,layers:(s0.layers||[]).filter(l=>!hide.includes(l.type))};   // 片头标题不重复画
  const f=await frame({...s,show:'',nohud:1,nobar:1,hits:[],cut:null,fade:0},t),k=L.createCanvas(W,H),g=k.getContext('2d');
  const{lines,z}=layoutTitle(T,C.lines,g),n=lines.length,top=BOTTOM-z*LEAD*(n-1)-z*.92,edge=Math.min(900,top+30);        // 字多几行，画面就让出几行
  g.fillStyle='#03070d';g.fillRect(0,0,W,H);const sc=C.scale||.92,cx=C.x??960,ih=Math.min(900/sc,1040);g.drawImage(f,cx-540/sc,40,W/sc,ih,0,0,W,ih*sc);
  let v=g.createLinearGradient(0,edge-280,0,edge);v.addColorStop(0,'rgba(3,7,13,0)');v.addColorStop(1,'#03070d');g.fillStyle=v;g.fillRect(0,edge-280,W,282);g.fillStyle='#03070d';g.fillRect(0,edge-1,W,H);
  lines.forEach((q,i)=>{const y=BOTTOM-z*.1-z*LEAD*(n-1-i),last=n>1&&i===n-1;let fill='#fff6dc';if(last){fill=g.createLinearGradient(0,y-z*.85,0,y+z*.1);fill.addColorStop(0,'#ffeaa8');fill.addColorStop(1,'#e2902a')}
    g.save();g.font=`${z}px Song`;g.textAlign='center';g.lineJoin='round';g.lineWidth=z*.1;g.strokeStyle='rgba(0,0,0,.92)';g.strokeText(q,W/2,y);g.shadowColor='#000';g.shadowBlur=24;g.shadowOffsetY=8;g.fillStyle=fill;g.fillText(q,W/2,y);g.restore()});
  g.textAlign='center';g.font='32px Hei';g.fillStyle='#a9bdd6';g.fillText('架空推演 · 纯属虚构',W/2,1386);
  const o=path.join(dir,'out');fs.mkdirSync(o,{recursive:true});fs.writeFileSync(path.join(o,'cover.jpg'),await k.encode('jpeg',93));
  const p=L.createCanvas(180,240),h=p.getContext('2d');h.imageSmoothingQuality='high';h.drawImage(k,0,0,180,240);fs.mkdirSync(path.join(dir,'build'),{recursive:true});fs.writeFileSync(path.join(dir,'build','cover_phone.jpg'),await p.encode('jpeg',90));
  console.log(`封面 out/cover.jpg：${lines.join(' / ')}（字高 ${Math.round(z)}）；手机上大约的大小 build/cover_phone.jpg`);if(z<115)console.log('  注意：话题太长，封面的字偏小。话题最好在 18 个字以内')}
module.exports={breakTitle,layoutTitle};
if(require.main===module)cover().catch(e=>{console.error('【停止】'+e.message);process.exit(2)});

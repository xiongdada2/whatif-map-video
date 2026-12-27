// 把“按段落写的剧本”排到“某一首歌的网格”上。剧本里没有秒数：换歌只要重排，全片跟着动。
// node engine/js/layout.js 项目目录            打印时间表并写 build/timeline.json
const fs=require('fs'),path=require('path');
// 自己画的部件：写在项目的 parts.js（推荐）或剧本的 components 里。
// 写成 {draw(g,l,c){…}, draws:['桥'], does:['断'], box:[x,y,宽,高], demo:{…}}；只写一个函数也行
const asPart=v=>typeof v==='function'?v:Object.assign((g,l,c)=>{if(v.box){g.beginPath();g.rect(...v.box);g.clip()}v.draw(g,l,c)},{src:String(v.draw),draws:v.draws||[],does:v.does||[],box:v.box,demo:v.demo});
function parts(dir,S={}){const f=path.join(dir,'parts.js'),A={...(S.components||{}),...(fs.existsSync(f)?require(f):{})};return Object.fromEntries(Object.entries(A).map(([k,v])=>[k,asPart(v)]))}
// 单独试画：不用剧本，也不用歌。用部件自己的 demo 排一个只有它的镜头
function tryLoad(dir,name){const f=path.join(dir,'script.js');let S={};try{if(fs.existsSync(f))S=require(f)}catch(e){console.log('剧本还读不了，先不管它：'+e.message)}const C=parts(dir,S),p=C[name];if(!p)throw new ScriptError(`parts.js 里没有“${name}”。现在有：${Object.keys(C).join('、')||'一个都没有'}`);const d=p.demo||{},n=(d.beats||8)/4;
  return{dir,S:{title:'试画',series:'TRY',places:{...S.places,...d.places},cast:S.cast,components:C,use:['试'],sections:{'试':[{bars:n,nohud:1,nobar:1,still:1,black:d.cam?undefined:'试画',cam:d.cam,map:d.map,layers:[{type:name,at:0,...d.layer}]}]}},M:{beat:.6,beatsPerBar:4,offset:0,duration:n*2.4+9,sections:[{name:'试',kind:'静',start:0,end:n},{name:'后',kind:'静',start:n,end:n+1}]}}}
function load(dir){dir=path.resolve(dir);if(process.env.KIT_TRY)return tryLoad(dir,process.env.KIT_TRY);const f=path.join(dir,'script.js');if(!fs.existsSync(f))throw Error('找不到剧本：'+f);const S=require(f),mf=path.join(dir,'music.json');S.components=parts(dir,S);
  // 价签有旧价时，旧价先停 2 拍再翻（flipAt 可以自己定），不然观众看不出涨了
  for(const k in S.sections||{})for(const s of S.sections[k])for(const l of s.layers||[])if(l.type==='tags'&&l.flipAt==null)l.flipAt=typeof(l.at??0)==='number'?(l.at??0)+((l.items||[]).some(q=>Array.isArray(q)&&q.length>2)?2:0):l.at;
  if(!fs.existsSync(mf))throw Error('还没有音乐网格，请先跑：python kit.py analyze '+path.basename(dir)+' 歌曲文件');return{dir,S,M:JSON.parse(fs.readFileSync(mf,'utf8'))}}
class ScriptError extends Error{}
// 右上角标：剧情镜头写“架空推演 · 纯属虚构”，历史镜头写“历史回放”，真实新闻或数据写 tag:'本镜为真实背景'
const tagOf=s=>s.tag||(s.hist?'历史回放':'架空推演 · 纯属虚构');
function layout({S,M}){const m=M.beatsPerBar,BEAT=M.beat,BAR=m*BEAT,OFF=M.offset,warn=[],err=[];// use 里可以写 ['爆点1',8]：这一段只用前 8 小节。只能写在最后一项
  const U=(S.use||M.sections.map(s=>s.name)).map(q=>Array.isArray(q)?q:[q]),names=U.map(q=>q[0]),secs=M.sections.filter(s=>names.includes(s.name)).map(s=>{const n=U.find(q=>q[0]===s.name)[1];return n&&n<s.end-s.start?{...s,end:s.start+n,part:1}:s});
  U.forEach(([n,k],i)=>{if(k!=null&&i<U.length-1)err.push(`use 里只有最后一段能写用几小节，“${n}”后面还有别的段落`);if(k!=null&&!(k>0))err.push(`use 里“${n}”的小节数写错了：${k}`)});
  const table=()=>'这首歌的段落：'+M.sections.map(s=>`${s.name}(${+(s.end-s.start).toFixed(1)}小节)`).join('、')+'；剧本写了：'+Object.keys(S.sections).map(k=>`${k}(${S.sections[k].reduce((a,q)=>a+(q.bars||1),0)}小节/${S.sections[k].length}镜)`).join('、');
  for(const n of names)if(!M.sections.some(s=>s.name===n))err.push(`剧本 use 里的“${n}”在这首歌里没有`);
  for(const s of secs)if(!S.sections[s.name]?.length)err.push(`这首歌有“${s.name}”，剧本没有给它写镜头`);
  for(const k in S.sections)if(!secs.some(s=>s.name===k))err.push(`剧本写了“${k}”，这首歌${M.sections.some(s=>s.name===k)?'有，但 use 里没列':'没有这一段'}`);
  for(let i=1;i<secs.length;i++)if(secs[i].start!==secs[i-1].end)err.push(`use 的段落必须前后相连：${secs[i-1].name} 和 ${secs[i].name} 之间断开了`);
  if(err.length)throw new ScriptError(err.join('\n')+'\n'+table()+'\n剧情要按新歌的段落重新分配：把镜头挪到存在的段落里，或删减。');
  const shots=[];
  for(const sec of secs){const Q=S.sections[sec.name],Lb=sec.end-sec.start,want=Q.map(q=>q.bars||1),sum=want.reduce((a,b)=>a+b,0),k=Lb/sum;
    const mn=Q.map(q=>q.minBars||Math.min(.5,q.bars||1)),step=m%2?1/m:.5;if(mn.reduce((a,b)=>a+b,0)>Lb+1e-6)throw new ScriptError(`“${sec.name}”只有 ${Lb} 小节，放不下 ${Q.length} 镜。请删掉几镜，或挪到别的段落`);
    if(k<.6||k>1.6)warn.push(`“${sec.name}”剧本写了 ${sum} 小节，这首歌是 ${Lb} 小节，差得太多，会显得${k<1?'赶':'拖'}：请${k<1?'删':'加'}镜头`);
    // 先按比例缩放并取整到半小节（三拍子取整到拍），再把零头分给误差最大的镜头
    let a=want.map((w,i)=>Math.max(mn[i],Math.round(w*k/step)*step));let d=Math.round((Lb-a.reduce((x,y)=>x+y,0))/step);while(d!==0){const e=a.map((x,i)=>(want[i]*k-x)*Math.sign(d)-(d<0&&x-step<mn[i]-1e-9?1e9:0)-(Q[i].lock?.4:0));const i=e.indexOf(Math.max(...e));a[i]+=step*Math.sign(d);d-=Math.sign(d)}
    const rest=Lb-a.reduce((x,y)=>x+y,0);a[a.length-1]+=rest;let b=sec.start;Q.forEach((q,i)=>{shots.push({...q,sec:sec.name,kind:sec.kind,bar0:b,nbars:a[i],b0:b*m,len:a[i]*m});b+=a[i]})}
  // 网格和真实鼓点本来就有一两毫秒误差；首镜从 0 秒开始，末镜到该段结束（最后一段则到歌曲放完，最多再留 2 小节）
  const last=secs.at(-1),isEnd=last.name===M.sections.at(-1).name&&!last.part,t=b=>OFF+b*BEAT;shots.forEach((s,i)=>{s.no=i+1;s.start=i?t(s.b0):0;s.end=t(s.b0+s.len)});if(shots[0].b0>0){const z=shots[0].start=t(shots[0].b0);shots.forEach(s=>{s.start-=z;s.end-=z});shots.shift0=z}
  if(isEnd)shots.at(-1).end=Math.min(M.duration,shots.at(-1).end+2*BAR);const END=shots.at(-1).end,fps=S.fps||30,cut=shots.shift0||0;
  // 镜头内的时间：数字=从本镜开头数的拍；'end-1'=结尾前 1 拍；'50%'=本镜一半，取整到半拍
  const T=(v,s)=>{if(typeof v==='number')return v;if(v==null)return 0;let r=/^end(?:-([\d.]+))?$/.exec(v);if(r)return s.len-(+r[1]||0);r=/^([\d.]+)%$/.exec(v);if(r)return Math.round(s.len*r[1]/100*2)/2;throw new ScriptError(`第 ${s.no} 镜的时间写法看不懂：${v}`)};
  const auto=(p,h)=>p>=.8?'boom':p>=.45?'thud':p>=.25?'tick':null,ev=[];
  const PERLAYER={city:'blip',phone:'ring',stamp:'thud',callcard:'blip',envelope:'whoosh',paper:'whoosh',card:'thud',arc:'whoosh',door:'metal',key:'metal',cut:'snap',prop:'thud',bill:'whoosh',checklist:'whoosh',podium:'power'};
  // 部件里的变化也自动配音效：停下、熄灭、断开、翻牌、弹出
  const CHG={prop:{offAt:'off'},fleet:{stopAt:'power',turnAt:'whoosh'},assembly:{stopAt:'power'},harbor:{stopAt:'power'},queue:{shutAt:'thud'},shelf:{signAt:'thud'},donut:{flip:'snap'}},SEQ={links:['cutAt','snap',1],routes:['cutAt','snap',1],chain:['at','thud',1],tags:['flipAt','tick',1],checklist:['at','tick',1],icons:['at','tick',0]};
  for(const s of shots){const segs=(s.show||'').split('|');s.caps=segs.map((_,i)=>T((s.caps||[])[i]??(i?`${Math.round(i/segs.length*100)}%`:0),s));s.hits=(s.hits||[]).map(h=>[T(h[0],s),h[1],h[2]]);
    const sf=[];for(const h of s.hits){const n=auto(h[1]);if(n)sf.push([h[0],n,Math.min(1.1,.35+.65*h[1])])}const used=b=>sf.some(q=>Math.abs(q[0]-b)<.12);
    for(const l of s.layers||[]){const b=T(l.at,s),n=l.sfx===false?null:l.sfx||PERLAYER[l.type];const reps=l.count&&l.every?Array.from({length:l.count},(_,i)=>b+i*l.every):[b];if(n)for(const x of reps)if((l.sfx||!used(x))&&x<s.len)sf.push([x,n,l.gain??.6,l.pan||0])}
    for(const l of s.layers||[]){if(l.sfx===false)continue;for(const[k,n]of Object.entries(CHG[l.type]||{})){const b=l[k]==null?null:T(l[k],s);if(b!=null&&b<s.len&&!used(b))sf.push([b,n,.6,0])}const q=SEQ[l.type];if(q&&l[q[0]]!=null){const e=l.every??q[2],n=e>=.25?(l.items||[]).length:0;for(let i=0;i<n;i++){const b=T(l[q[0]],s)+i*e;if(b<s.len&&!used(b))sf.push([b,q[1],.5,(i%3-1)*.3])}}if(l.type==='chat')for(const m of l.items){const b=T(m[2],s);if(b<s.len&&!used(b))sf.push([b,'blip',.5,0])}}
    for(const q of s.sfx||[])sf.push([T(q[0],s),q[1],q[2]??.7,q[3]||0,q[4]]);
    s.sfx=sf.map(q=>[+(t(s.b0+q[0])-cut).toFixed(4),...q.slice(1)]).filter(q=>q[0]<END);
    for(const h of s.hits)ev.push({t:+(t(s.b0+h[0])-cut).toFixed(4),name:`${s.no} 镜 ${h[0]} 拍`,power:h[1],shot:s.no})}
  return{shots,END,fps,frames:Math.floor(END*fps),warn:[...(M.warnings||[]),...warn],T,ev,secs:secs.map(s=>({name:s.name,kind:s.kind,level:s.level_db,t0:+(t(s.start*m)-cut).toFixed(4),t1:+(t(s.end*m)-cut).toFixed(4),b0:s.start*m,b1:s.end*m})),gaps:(M.gaps||[]).map(x=>[x.bar*m+x.beat,x.bar*m+x.beat+x.beats]),BEAT,OFF,m,musicStart:cut}}
// 交给检查器看的画面清单：每个部件的类型、文字和时间（全部换成拍数）
const TK=['at','out','breakAt','offAt','stopAt','turnAt','go','cutAt','signAt','shutAt','stampAt','flip','flipAt','at2','emptyAt'];
const plain=(v,d=0)=>v==null||typeof v==='number'||typeof v==='string'||typeof v==='boolean'?v:typeof v==='function'?'(函数)':d>5?null:Array.isArray(v)?v.map(q=>plain(q,d+1)):Object.fromEntries(Object.entries(v).map(([k,q])=>[k,plain(q,d+1)]));
const scene=(s,L,S)=>({len:s.len,thin:s.thin||'',offmap:typeof s.black==='string'?s.black:'',fn:!!s.draw,draws:s.draws||[],cam:plain(s.cam||[]),fill:plain(s.map?.fill||{}),lit:plain(s.map?.lit||[]),layers:(s.layers||[]).map(l=>{const o=plain(l);for(const k of TK)if(o[k]!=null&&typeof o[k]!=='object')o[k]=L.T(o[k],s);const K=S.components&&S.components[l.type];if(K){o.custom=1;o.draws??=K.draws||[];o.does??=K.does||[]}if(l.type==='gauge')o.items=(l.items||[]).map(q=>({...plain(q),full:fullOf(S)(q)}));return o})});
const words=l=>[l.text,l.line1,l.line2,l.name,l.label,l.title,l.head,l.sub,l.center,l.word,l.word2,l.sign,l.offText,l.shut,l.note,l.source,l.unit,l.corner,l.of,l.pin?.label,l.from,l.to,typeof l.big==='string'?l.big:null,typeof l.value==='string'?l.value:null,typeof l.stamp==='string'?l.stamp:null,...(l.lines||[]).map(q=>Array.isArray(q)?q[0]:q),...(l.items||[]).flatMap(q=>Array.isArray(q)?q:typeof q==='string'?[q]:[q.name,q.text,q.offText,q.unit])];
// 画面有没有改过：把剧本里会影响画面的部分算成一串指纹。看图记录、常识回答不算
const sha=({S,M})=>{const v=(q,d=0)=>typeof q==='function'?(q.src||String(q)):q==null||typeof q!=='object'||d>9?q:Array.isArray(q)?q.map(x=>v(x,d+1)):Object.fromEntries(Object.entries(q).map(([k,x])=>[k,v(x,d+1)]));const{rounds,answers,premise,peak,...o}=S;return require('crypto').createHash('sha1').update(JSON.stringify([v(o),M.beat,M.offset,M.sections])).digest('hex').slice(0,12)};
const phash=v=>require('crypto').createHash('sha1').update(v.src||String(v)).digest('hex').slice(0,12);
function write(dir){const P=load(dir),L=layout(P),S=P.S;fs.mkdirSync(path.join(P.dir,'build'),{recursive:true});
  const out={title:S.title,fps:L.fps,end:L.END,frames:L.frames,beat:L.BEAT,offset:L.OFF,meter:L.m,musicStart:L.musicStart,parts:Object.fromEntries(Object.entries(S.components||{}).map(([k,v])=>[k,phash(v)])),songEnd:P.M.duration,loop:!!S.loop,sections:L.secs,gaps:L.gaps.map(g=>g.map(b=>+(L.OFF+b*L.BEAT-L.musicStart).toFixed(4))),events:L.ev,warnings:L.warn,places:S.places||{},cast:S.cast||{},premise:S.premise||null,peak:S.peak||null,rounds:plain(S.rounds||null),sha:sha(P),answers:S.answers||null,
    shots:L.shots.map(s=>({no:s.no,sec:s.sec,bar:s.bar0,bars:s.nbars,start:+s.start.toFixed(4),end:+s.end.toFixed(4),title:s.title||'',tag:s.nohud?'':tagOf(s),time:typeof s.time==='string'?s.time:'',show:s.show||'',who:s.who||'',whoFlag:(S.cast||{})[s.who]?.flag||'',caps:s.caps.map(c=>+(c*L.BEAT).toFixed(4)),capBeats:s.caps,black:!!s.black,cut:s.cut!=null?+(L.T(s.cut,s)*L.BEAT).toFixed(4):null,sfx:s.sfx,texts:(s.layers||[]).flatMap(l=>l.type==='arc'||l.type==='fleet'||l.type==='line'?[l.text]:words(l)).filter(q=>typeof q==='string'&&!/^#|^(red|gold|blue|teal|white|mute|grey|cream|nuke)$/.test(q)),scene:scene(s,L,S)}))};
  fs.writeFileSync(path.join(P.dir,'build','timeline.json'),JSON.stringify(out,null,1));return{P,L,out}}
// 库存条的满格：同一样东西全片用同一个满格。写了 max 用 max；百分比是 100；没写就取全片里出现过的最大值
const fullOf=S=>{const o={};for(const k in S.sections)for(const s of S.sections[k])for(const l of s.layers||[])if(l.type==='gauge')for(const q of l.items||[])o[q.name]=Math.max(o[q.name]||0,q.max??Math.max(q.from,q.to));return q=>q.max??(q.unit==='%'?100:o[q.name]||Math.max(q.from,q.to))};
module.exports={load,parts,phash,layout,write,sha,tagOf,ScriptError,fullOf};
if(require.main===module){try{const{L,out}=write(process.argv[2]);console.log(`全片 ${out.end.toFixed(2)} 秒，${L.shots.length} 镜，一拍 ${L.BEAT.toFixed(4)} 秒，${L.m}/4 拍`);let sec='';for(const s of out.shots){if(s.sec!==sec){sec=s.sec;console.log('—— '+sec)}console.log(`${String(s.no).padStart(3)}  小节 ${String(s.bar).padStart(5)} +${s.bars}  ${s.start.toFixed(2).padStart(7)} 秒  ${(s.end-s.start).toFixed(2)} 秒  ${s.show.replace(/\|/g,' / ')||s.title}`)}for(const w of L.warn)console.log('注意：'+w)}catch(e){console.error('【停止】'+(e instanceof ScriptError?e.message:e.stack));process.exit(2)}}

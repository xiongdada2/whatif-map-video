// 中国地图数据自动检查：kit.py 在 region、script、preview、still、china、render、cover、all 时自动运行；也可单独跑 node engine/js/geocheck.js [项目]
// 查的是“哪块地记在谁名下”。画面有没有被挡住、颜色对不对，还要看 kit.py china 导出的图。
const fs=require('fs'),path=require('path');
const bb=r=>{let a=999,b=999,c=-999,d=-999;for(const q of r){a=Math.min(a,q[0]);b=Math.min(b,q[1]);c=Math.max(c,q[0]);d=Math.max(d,q[1])}return[a,b,c,d]};
const hit=(b,q)=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1],inB=(b,q)=>b[0]>=q[0]&&b[2]<=q[2]&&b[1]>=q[1]&&b[3]<=q[3];
const inRing=(r,x,y)=>{let k=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const[a,b]=r[i],[d,e]=r[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)k=!k}return k};
const has=(c,[x,y])=>c.g.some(p=>inRing(p[0],x,y)&&!p.slice(1).some(h=>inRing(h,x,y)));
// 钓鱼岛及其附属岛屿（含赤尾屿）的范围；这个框里没有任何日本岛屿（与那国岛在北纬 24.5 度，宫古岛在东经 125 度以东）
const DIAOYU=[123.2,25.4,124.9,26.3],DOKDO=[131.6,37.0,132.1,37.5],KURIL=[145.38,43.36,149.2,45.7];   // 从国后岛西端算起，不含北海道的野付半岛
const MUST={'台湾省台中一带':[120.9,24.1],'台湾省台东一带':[121.1,23.0],'藏南':[93.5,28.0],'藏南东段':[95.5,28.3],'阿克赛钦':[79.5,35.2],'海南岛':[109.8,19.2]};
// 近景数据要去掉的块：别国名下的钓鱼岛一带、任何国家名下的独岛/竹岛
const drop=(c,p)=>{const b=bb(p[0]);return(c.a2!=='cn'&&hit(b,DIAOYU)&&inB(b,[DIAOYU[0]-.3,DIAOYU[1]-.3,DIAOYU[2]+.3,DIAOYU[3]+.3]))||inB(b,DOKDO)};
function check(W,R){const bad=[],ok=[],t=(c,n,d='')=>(c?ok:bad).push(n+(c||!d?'':'：'+d));
  for(const[src,cs]of[['全球底图',W.countries],...(R?[['近景地图',R.countries]]:[])]){const cn=cs.find(c=>c.a2==='cn'),others=cs.filter(c=>c.a2!=='cn'),inside=q=>others.flatMap(c=>c.g.filter(p=>p[0].some(([x,y])=>x>q[0]&&x<q[2]&&y>q[1]&&y<q[3])).map(()=>c.name));
    const d=inside(DIAOYU);t(!d.length,src+'：钓鱼岛及其附属岛屿没有记在别国名下',`有 ${d.length} 块记在 ${[...new Set(d)]} 名下，一上色就是错的`);
    const k=cs.flatMap(c=>c.g.filter(p=>inB(bb(p[0]),DOKDO)).map(()=>c.name));t(!k.length,src+'：独岛/竹岛没有画进任何国家',`记在 ${[...new Set(k)]} 名下`);
    const u=others.filter(c=>['日本','俄罗斯'].includes(c.name)&&c.g.some(p=>{const b=bb(p[0]);return inB(b,KURIL)})).map(c=>c.name);t(!u.length,src+'：南千岛群岛没有跟着日本或俄罗斯上色','记在 '+u+' 名下');
    if(src==='全球底图'||cn)for(const[n,l]of Object.entries(MUST)){const o=others.filter(c=>has(c,l)).map(c=>c.name);t(cn&&has(cn,l)&&!o.length,src+'：'+n+'在中国轮廓里',o.length?'被记在 '+o+' 名下':'中国轮廓里没有')}
    const ks=others.filter(c=>['印度','巴基斯坦'].includes(c.name)&&has(c,[75.0,34.2])).map(c=>c.name);t(!ks.length,src+'：克什米尔没有跟着印度或巴基斯坦上色','记在 '+ks+' 名下');
    const loop=W.dashes.map(d=>{const b=bb(d);return[(b[0]+b[2])/2,(b[1]+b[3])/2]}),s=others.filter(c=>c.g.some(p=>{const b=bb(p[0]);return b[2]-b[0]<1.5&&inRing(loop,(b[0]+b[2])/2,(b[1]+b[3])/2)})).map(c=>c.name);t(!s.length,src+'：断续线以内没有别国名下的岛','有 '+s+' 的岛');
    t(!cs.some(c=>/台湾|香港|澳门|Taiwan|Hong Kong|Maca[uo]/.test(c.name+' '+c.en)),src+'：没有把台湾、香港、澳门列成单独的国家')}
  t(W.dashes.length===10,'南海断续线 10 段','现在是 '+W.dashes.length+' 段');t(W.nanhaiDots.length>=20,'南海诸岛岛礁点都在','只有 '+W.nanhaiDots.length+' 个');t(['钓鱼岛','赤尾屿','黄岩岛','曾母暗沙','东沙群岛','西沙群岛','中沙群岛','南沙群岛'].every(n=>W.labels[n]),'钓鱼岛、赤尾屿和南海诸岛的标注都在');
  return{ok,bad}}
module.exports={check,drop,DIAOYU,DOKDO};
if(require.main===module){const W=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/world.json'),'utf8')),f=process.argv[2]&&path.join(path.resolve(process.argv[2]),'build','region.json'),R=f&&fs.existsSync(f)?JSON.parse(fs.readFileSync(f,'utf8')):null,{ok,bad}=check(W,R&&R.countries?R:null);
  if(process.argv.includes('-v'))for(const s of ok)console.log('  通过   '+s);for(const s of bad)console.log('  不合格 '+s);
  console.log(`中国地图数据：${bad.length?'不合格':'合格'}（查了 ${ok.length+bad.length} 项${R?'，含近景地图':''}）`);if(bad.length){console.log(bad.some(s=>s.startsWith('近景'))?'近景地图有错，请重新运行 python kit.py region …':'engine/data/world.json 被改过，请删掉它，重新运行 python kit.py setup');process.exit(1)}}

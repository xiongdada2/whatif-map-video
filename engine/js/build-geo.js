// 生成 engine/data/world.json。由 python kit.py setup 调用：node engine/js/build-geo.js 下载好的数据所在文件夹
// 数据来源：world-atlas 2.0.2（Natural Earth 1:5000 万）+ echarts 4.9.0 的中国轮廓 + @surbowl/world-geo-json-zh 2.1.5 的南海断续线、钓鱼岛、国名
//           + cn-atlas 0.1.2 的南海岛礁位置 + engine/data/own.json 里自己描的克什米尔范围。许可见 NOTICE.md
// 和 Natural Earth 原始数据不同的地方，都在下面写明原因。生成的结果会和核对过的那一份比校验码，不要改这个文件来改中国地图。
const fs=require('fs'),path=require('path'),{feature}=require('topojson-client'),pc=require('polygon-clipping');
const J=f=>JSON.parse(fs.readFileSync(f,'utf8')),SRC=f=>J(path.join(process.argv[2],f)),D=path.join(__dirname,'../data/');
const topo=J(require.resolve('world-atlas/countries-50m.json')),F=feature(topo,topo.objects.countries).features,mp=g=>g.type==='Polygon'?[g.coordinates]:g.coordinates;
const by=n=>mp(F.find(f=>f.properties.name===n).geometry);
// echarts 压缩格式解码
function decode(j){const ring=(e,o)=>{const r=[];let[px,py]=o;for(let i=0;i<e.length;i+=2){let x=e.charCodeAt(i)-64,y=e.charCodeAt(i+1)-64;x=(x>>1)^(-(x&1));y=(y>>1)^(-(y&1));px+=x;py+=y;r.push([px/1024,py/1024])}const a=r[0],b=r[r.length-1];if(a[0]!==b[0]||a[1]!==b[1])r.push(a);return r};
  const G=j.features[0].geometry,o=G.encodeOffsets;return G.type==='Polygon'?[G.coordinates.map((c,i)=>ring(c,o[i]))]:G.coordinates.map((c,i)=>c.map((e,k)=>ring(e,o[i][k])))}
const zh=SRC('world.zh.json').features,zc=mp(zh.find(f=>f.properties.iso_a2==='CN').geometry),EX=J(D+'own.json');
const bb=r=>{let a=999,b=999,c=-999,d=-999;for(const q of r){a=Math.min(a,q[0]);b=Math.min(b,q[1]);c=Math.max(c,q[0]);d=Math.max(d,q[1])}return[a,b,c,d]};
// 1. 中国：国内标准轮廓（含台湾、藏南、阿克赛钦），补上钓鱼岛、赤尾屿一带
const diaoyu=zc.filter(p=>{const b=bb(p[0]);return b[0]>123&&b[2]<125&&b[1]>25.4&&b[3]<26.2});
const cn=pc.union(...decode(SRC('china-contour.json')).map(p=>[p]),...diaoyu.map(p=>[p]));
// 2. 南海断续线：10 段，含台湾岛以东一段
const dashes=zc.slice(-10).map(p=>p[0].map(q=>q.slice(0,2)));if(dashes.some(d=>{const b=bb(d);return b[2]-b[0]>1.4||b[3]-b[1]>1.4}))throw Error('断续线数据结构变了，请停下核对');
// 3. 俄罗斯跨过东经 180 度：把西经部分平移到 180 以东，避免地图上出现横条
const uw=r=>{const o=[r[0].slice()];for(let i=1;i<r.length;i++){let x=r[i][0];while(x-o[i-1][0]>180)x-=360;while(x-o[i-1][0]<-180)x+=360;o.push([x,r[i][1]])}const m=o.reduce((a,q)=>a+q[0],0)/o.length;return m<0?o.map(q=>[q[0]+360,q[1]]):o};
// 4. 克里米亚：Natural Earth 划给俄罗斯，这里划回乌克兰
const crimea=[[[32.4,44.2],[36.62,44.2],[36.62,45.45],[35.2,45.6],[34.9,46.1],[33.6,46.2],[32.4,45.9],[32.4,44.2]]];
const ru0=by('Russia'),cr=pc.intersection(ru0,[crimea]);let ru=pc.difference(ru0.map(p=>p.map(uw)),[crimea],cn);const ua=pc.union(by('Ukraine'),cr);
// 5. 归属有争议的千岛群岛南部：单独拿出来，永远用中性底色，不跟任何国家一起上色
const isK=p=>{const b=bb(p[0]);return b[0]>145.2&&b[2]<149.2&&b[1]>43.2&&b[3]<45.7};const kuril=ru.filter(isK);ru=ru.filter(p=>!isK(p));
// 6. 克什米尔：《公开地图内容表示规范》要求分国设色时不着色
const kash=pc.difference([EX.kashmir],cn);
const near=new Set(['India','Bhutan','Nepal','Myanmar','Vietnam','Laos','Pakistan','Siachen Glacier','Afghanistan','Tajikistan','Kyrgyzstan','Kazakhstan','Mongolia','North Korea']);
// 7. 科索沃并入塞尔维亚（标准世界地图 GS(2021)5443 号，见 world-geo-json-zh 说明）；索马里兰、北塞浦路斯不是我国承认的国家，并入索马里、塞浦路斯
const merge={'Kosovo':'Serbia','Somaliland':'Somalia','N. Cyprus':'Cyprus'},skip=new Set(['China','Taiwan','Hong Kong','Macao','Macau','Russia','Ukraine','Antarctica','Siachen Glacier',...Object.keys(merge)]);
const NAME={'Australia':'澳大利亚','Ashmore and Cartier Is.':'阿什莫尔和卡捷群岛','Indian Ocean Ter.':'澳属印度洋领地'};   // 数字代码重复，单独写死
const byN3={};for(const f of zh)byN3[+f.properties.iso_n3]=f.properties;const C=[];
const add=(name,en,a2,g)=>C.push({name,en,a2:a2.toLowerCase(),g});
for(const f of F){const n=f.properties.name;if(skip.has(n))continue;let g=mp(f.geometry);for(const k in merge)if(merge[k]===n)g=pc.union(g,by(k));if(near.has(n))g=pc.difference(g,cn);if(n==='India'||n==='Pakistan')g=pc.difference(g,kash);const z=byN3[+f.id];add(NAME[n]||(z?z.name:n),n,z?z.iso_a2:'',g)}
add('俄罗斯','Russia','ru',ru);add('乌克兰','Ukraine','ua',ua);add('中国','China','cn',cn);
// 8. 南海诸岛的岛礁点：取海南省、广东省面数据里的岛礁，从南到北，0.14 度以内的合并成一点。叠到 GS(2021)5447 号标准地图上看过
const reef=SRC('provinces.json').features.filter(f=>/海南|广东/.test(f.properties['地名'])).flatMap(f=>mp(f.geometry)).map(p=>[0,1].map(i=>p[0].reduce((a,q)=>a+q[i],0)/p[0].length)).filter(q=>q[1]<17.9||(q[1]<21.2&&q[0]>115)).sort((a,b)=>a[1]-b[1]),gs=[];
for(const q of reef){const g=gs.find(g=>Math.hypot(g.c[0]-q[0],g.c[1]-q[1])<.14);if(g){g.n.push(q);g.c=[0,1].map(i=>g.n.reduce((a,z)=>a+z[i],0)/g.n.length)}else gs.push({c:q,n:[q]})}
const nanhaiDots=gs.map(g=>g.c.map(v=>+v.toFixed(2)));
const rd=g=>g.map(p=>p.map(r=>r.map(q=>[+q[0].toFixed(3),+q[1].toFixed(3)]))).filter(p=>p[0].length>3);
const out={countries:C.map(c=>({...c,g:rd(c.g)})),neutral:{kashmir:rd(kash),kuril:rd(kuril)},dashes:dashes.map(d=>d.map(q=>[+q[0].toFixed(4),+q[1].toFixed(4)])),nanhaiDots,labels:EX.labels};
fs.writeFileSync(D+'world.json',JSON.stringify(out));
const miss=C.filter(c=>!c.a2||c.a2==='-9'||c.a2==='-99').map(c=>c.en);console.log('国家和地区',C.length,'没有中文名的',miss.join(','),'断续线',dashes.length,'段；岛礁点',nanhaiDots.length,'；钓鱼岛面',diaoyu.length,'；文件',(fs.statSync(D+'world.json').size/1e6).toFixed(2)+'MB');

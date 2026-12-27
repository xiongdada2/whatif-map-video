// 近景用的 1:1000 万国界：把地区范围内的国家换成更细的轮廓，中国仍用国内标准轮廓。由 kit.py region 调用
const fs=require('fs'),path=require('path'),{feature}=require('topojson-client'),pc=require('polygon-clipping');
const {check,drop}=require('./geocheck.js');
const f=path.join(path.resolve(process.argv[2]),'build','region.json'),R=JSON.parse(fs.readFileSync(f,'utf8')),[w,s,e,n]=R.lonlat,W=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/world.json'),'utf8'));
const t=JSON.parse(fs.readFileSync(require.resolve('world-atlas/countries-10m.json'),'utf8')),F=feature(t,t.objects.countries).features,mp=g=>g.type==='Polygon'?[g.coordinates]:g.coordinates;
const ov=p=>{let a=999,b=999,c=-999,d=-999;for(const q of p[0]){a=Math.min(a,q[0]);b=Math.min(b,q[1]);c=Math.max(c,q[0]);d=Math.max(d,q[1])}return c>w&&a<e&&d>s&&b<n},rd=g=>g.map(p=>p.map(r=>r.map(q=>[+q[0].toFixed(4),+q[1].toFixed(4)]))).filter(p=>p[0].length>3);
const box=(a,b,c,d)=>[[[a,b],[c,b],[c,d],[a,d],[a,b]]],cn0=W.countries.find(c=>c.a2==='cn').g;
// 中国轮廓在鸭绿江、图们江一带比较粗，近景补上更细的河界（只补这一小块）
const cnNE=pc.intersection(mp(F.find(f=>f.properties.name==='China').geometry),[box(123.9,39.7,131.2,43.4)]),cn=pc.union(cn0,cnNE),keep=[...W.neutral.kashmir,...W.neutral.kuril],same={'United States of America':1};
const skip=new Set(['China','Russia','Ukraine','Serbia','Somalia','Cyprus','Taiwan']);
const out=[];if(cn0.some(ov))out.push({name:'中国',en:'China',a2:'cn',g:rd(cn)});
for(const c of W.countries){if(skip.has(c.en)||!c.g.some(ov))continue;const q=F.find(f=>f.properties.name===c.en);if(!q)continue;let g=mp(q.geometry);g=pc.difference(g,cn,...(keep.length?[keep]:[])).filter(p=>!drop(c,p));out.push({name:c.name,en:c.en,a2:c.a2,g:rd(g)})}   // Natural Earth 把钓鱼岛附近的小岛放在日本名下、独岛/竹岛放在韩国名下，这里去掉
const{bad}=check(W,{countries:out});if(bad.length){console.error('【停止】近景国界有错，没有写入：\n'+bad.join('\n'));process.exit(1)}
R.countries=out;fs.writeFileSync(f,JSON.stringify(R));console.log('近景国界：'+out.map(c=>c.name).join('、'));

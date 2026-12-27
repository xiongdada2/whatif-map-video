// 用 GeoNames（all-the-cities 包）核对剧本 places 的坐标：node geonames.js 项目
// en 写城市英文名：名字一样，或“名字, 后缀”（Washington 能对上 Washington, D.C.），同名取人口最多的。
// 不是城市的地点（桥、港、遗址、山）写 near:'最近的城市英文名'，km 写最多离多远，默认 30。
const fs=require('fs'),path=require('path'),dir=path.resolve(process.argv[2]),S=require(path.join(dir,'script.js')),A=require('all-the-cities'),out={};const n=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
for(const[k,v]of Object.entries(S.places||{})){const w=v.near||v.en;if(!w)continue;const q=A.filter(c=>(n(c.name)===n(w)||n(c.name).startsWith(n(w)+', '))&&(!v.cc||c.country===v.cc)).sort((a,b)=>b.population-a.population)[0];if(q)out[k]=[...q.loc.coordinates,q.population,q.name];
  else{const km=c=>111.2*Math.hypot(c.loc.coordinates[1]-v.ll[1],(c.loc.coordinates[0]-v.ll[0])*Math.cos(v.ll[1]*Math.PI/180));out[k]={try:A.filter(c=>(!v.cc||c.country===v.cc)&&Math.abs(c.loc.coordinates[1]-v.ll[1])<3&&Math.abs(c.loc.coordinates[0]-v.ll[0])<4&&c.population>50000).map(c=>[c.name,km(c)]).sort((a,b)=>a[1]-b[1]).slice(0,4)}}}
fs.mkdirSync(path.join(dir,'build'),{recursive:true});fs.writeFileSync(path.join(dir,'build','geonames.json'),JSON.stringify(out));

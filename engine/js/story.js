// 故事卡：三个不同的故事，自己打分，给用户挑。node engine/js/story.js 项目 [quiet]
// 没有 story.js 就写一份空表。检查器只能查“写没写、是不是套话、三个是不是同一个故事”，故事好不好要人看。
const fs=require('fs'),path=require('path'),dir=path.resolve(process.argv[2]),quiet=process.argv[3]==='quiet',f=path.join(dir,'story.js');
const TPL=`// 故事卡。先写完三个，再打分，然后把 python kit.py story 打印的表整个给用户看，停下来等。
// 三个故事的发起方、中间的转折、结尾都要不一样，不是同一个故事换说法。
module.exports={
  topic:'',                    // 话题，18 字以内
  stories:[
${[1,2,3].map(i=>`    { name:'',                 // 第 ${i} 个故事，几个字的名字
      who:'',                  // 谁干的。真实国家不要写成会被当真的指控，可以用虚构的公司、组织
      want:'',                 // 他想要什么：要钱、要地、要人、报复、保住什么。“没人承认”“查不清”不算
      worse:['','',''],        // 一步比一步糟，至少三步，每步写清谁付出了什么代价
      turn:'',                 // 中间的转折：哪件事让局面反过来。从前面的后果里推出来，不是揭谜底
      peak:'',                 // 音乐最响那一拍发生的大事：一瞬间、看得见、回不了头。要真的发生，“差点”“险些”不算
      fits:'',                 // 题目说的事，从头到尾都成立吗？哪一步会被人说“这不是又能……了吗”，你怎么圆
      names:[],                // 编出来的公司、组织、人名，每个一行：['名字','搜过哪些词','搜到什么']。全名搜一次，前两个字单独再搜一次
      stop:'',                 // 结尾停在哪一刻，观众最想知道什么
      score:{动机:[0,''],代价:[0,''],升级:[0,''],最响一拍:[0,''],结尾:[0,'']} },   // 每项 1 到 5 分，写理由`).join('\n')}
  ],
  pick:0,pickWhy:'',           // 你推荐第几个，为什么。用户可以不选它
  chosen:0,said:'',            // 用户点头之后才填：选了第几个，用户的原话
  given:'',                    // 只有用户自己把故事写好给你时才填，抄用户的原话。这时 stories 只写这一个，不用打分
};
`;
if(!fs.existsSync(f)){if(quiet){console.error('【停止】还没有故事卡。先跑 python kit.py story 项目，写三个故事给用户挑，用户选定了才写分镜');process.exit(2)}fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(f,TPL);console.log('已写空的故事卡：'+path.relative(process.cwd(),f)+'\n填好三个故事，再跑一次这条命令。');process.exit(0)}
const S=require(f),bad=[],s=v=>String(v??'').trim(),Q=S.stories||[],K=['动机','代价','升级','最响一拍','结尾'];
const VAGUE=/没有?人(承认|认领|知道)|无人(承认|认领)|查不(到|清|出)|不明(?!的)|未知|不清楚|不知道|说不清|成谜|是个谜/,NEAR=/差点|差一点|险些|几乎|擦(着|肩)|有惊无险|虚惊|最后一秒/,WEAK=/排队|排起|长队|观望|紧张|升级|关注|讨论|开会|表态|震惊|恐慌|气氛|蔓延|受到影响|陷入/,END=/未完待续|敬请期待|会怎样|拭目以待|一切只是|是一场梦/;
const gram=t=>{const z=s(t).replace(/虚构的?|一家|一个|一群|公司|组织|国家|结尾|最后/g,'').replace(/[^\u4e00-\u9fffA-Za-z0-9]/g,''),o=new Set();for(let i=0;i<z.length-1;i++)o.add(z.slice(i,i+2));return o},like=(a,b)=>{const A=gram(a),B=gram(b);let n=0;for(const x of A)if(B.has(x))n++;return n/Math.max(1,Math.min(A.size,B.size))};
if(s(S.topic).length<4||[...s(S.topic)].length>18)bad.push('topic 要写话题，18 字以内');
const GV=s(S.given).length>=6;if(!GV&&Q.length<3)bad.push(`只有 ${Q.length} 个故事，要三个`);
Q.forEach((q,i)=>{const n=`第 ${i+1} 个`;for(const[k,t]of[['name','名字'],['who','谁干的'],['want','想要什么'],['turn','中间的转折'],['peak','最响那一拍的大事'],['stop','结尾停在哪']])if([...s(q[k])].length<(k==='name'?2:k==='who'?3:6))bad.push(`${n}：没写清${t}`);
  let m=VAGUE.exec(s(q.want));if(m)bad.push(`${n}：“${m[0]}”不算动机，写清他想要什么`);m=/没有?人(承认|认领)|无人(承认|认领)|查不(到|清|出)/.exec(s(q.who));if(m)bad.push(`${n}：“${m[0]}”不是发起的人。可以写“身份不明的勒索者”，但要写清他想要什么`);
  m=WEAK.exec(s(q.peak));if(m)bad.push(`${n}：最响那一拍写的是“${m[0]}”，那是慢慢形成的状态。换成一瞬间发生、回不了头的事`);m=END.exec(s(q.stop));if(m)bad.push(`${n}：结尾“${m[0]}”是空的，写清停在哪一刻`);
  m=NEAR.exec(s(q.peak));if(m)bad.push(`${n}：最响那一拍写的是“${m[0]}”，等于没出事。让它真的发生`);if([...s(q.fits)].length<10)bad.push(`${n}：没写 fits。题目说的事从头到尾都成立吗，哪一步会被人挑出来`);
  const N=(q.names||[]).filter(Array.isArray),inv=[...new Set([...`${s(q.who)}${s(q.want)}${s(q.turn)}`.matchAll(/[“「]([^”」]{2,12})[”」]/g)].map(x=>x[1]))];for(const x of inv)if(/虚构|公司|组织|集团|银行|平台|黑客/.test(s(q.who)+s(q.turn))&&!N.some(y=>s(y[0])===x))bad.push(`${n}：编的名字“${x}”没写搜过什么。填进 names`);for(const y of N)if([...s(y[1])].length<4||[...s(y[2])].length<6)bad.push(`${n}：“${y[0]}”没写清搜过哪些词、搜到什么`);
  const W=(q.worse||[]).filter(x=>[...s(x)].length>=6);if(W.length<3)bad.push(`${n}：一步比一步糟只写了 ${W.length} 步，至少三步`);
  if(!GV)for(const k of K){const v=(q.score||{})[k]||[];if(!(v[0]>=1&&v[0]<=5)||[...s(v[1])].length<6)bad.push(`${n}：“${k}”没打分或没写理由`)}});
for(let i=0;i<Q.length;i++)for(let j=i+1;j<Q.length;j++)for(const[k,t]of[['who','发起方'],['turn','转折'],['stop','结尾']])if(s(Q[i][k])&&like(Q[i][k],Q[j][k])>.5)bad.push(`第 ${i+1} 个和第 ${j+1} 个的${t}差不多，要换成真的不同的，不是换说法`);
const sum=q=>K.reduce((a,k)=>a+(+((q.score||{})[k]||[])[0]||0),0);if(Q.length>=3&&new Set(Q.map(sum)).size===1&&sum(Q[0]))bad.push('三个故事的总分一样，等于没挑。重新比一比');
if(!GV&&(!(S.pick>=1&&S.pick<=Q.length)||[...s(S.pickWhy)].length<6))bad.push('没写推荐第几个、为什么');
if(!quiet){console.log(`话题：${S.topic}\n`);Q.forEach((q,i)=>console.log(`故事 ${i+1}：${q.name}${GV?'':`（${sum(q)} 分，满分 25）`}${S.pick===i+1?'  ← 推荐':''}\n  谁干的：${q.who}\n  想要什么：${q.want}\n${(q.worse||[]).map((x,j)=>`  第 ${j+1} 步：${x}`).join('\n')}\n  转折：${q.turn}\n  音乐最响那一拍：${q.peak}\n  结尾停在：${q.stop}\n  和题目对得上吗：${q.fits}\n${(q.names||[]).map(y=>`  编的名字：${y[0]}；搜过：${y[1]}；搜到：${y[2]}`).join('\n')||'  编的名字：没有'}\n${GV?'':'  打分：'+K.map(k=>{const v=(q.score||{})[k]||['',''];return`${k} ${v[0]}，${v[1]}`}).join('；')}\n`));console.log(GV?`故事是用户给的，原话“${S.given}”\n`:`推荐第 ${S.pick} 个：${S.pickWhy}\n`)}
if(bad.length){console.log('故事卡：不合格\n  '+bad.join('\n  '));process.exit(1)}
if(S.chosen>=1&&S.chosen<=Q.length&&s(S.said)){if(!quiet)console.log(`故事卡：合格。用户选了第 ${S.chosen} 个，原话“${S.said}”`)}
else if(quiet){console.error('【停止】故事卡还没有用户点头。用户选定后，把 chosen（第几个）和 said（用户的原话）填进 story.js，不许替用户填');process.exit(2)}
else console.log('故事卡：合格。现在整张给用户看，停下来等。用户选定后才填 chosen 和 said，再写大纲。');

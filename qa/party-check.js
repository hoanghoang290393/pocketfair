const fs=require('fs');const root=process.argv[2];
let bad=0;const fail=m=>{console.log('FAIL',m);bad++};
// trivia
let h=fs.readFileSync(root+'/family-trivia-quiz/index.html','utf8');
const m=h.match(/const TCATS=[\s\S]*?const QS=(\[[\s\S]*?\]);\n/);const QS=JSON.parse(m[1]);
const seen=new Set(),cnt={},lv={};
for(const q of QS){const k=q.q.toLowerCase().trim();if(seen.has(k))fail('dup '+q.q);seen.add(k);
 if(!Array.isArray(q.o)||q.o.length!==4)fail('opts '+q.q);if(new Set(q.o.map(x=>x.toLowerCase())).size!==4)fail('dup opt '+q.q);
 if(!Number.isInteger(q.a)||q.a<0||q.a>3)fail('idx '+q.q);cnt[q.c]=(cnt[q.c]||0)+1;lv[q.c+q.l]=(lv[q.c+q.l]||0)+1}
console.log('trivia',QS.length,JSON.stringify(cnt));console.log('levels',JSON.stringify(lv));
for(const c in cnt)if(cnt[c]<30)fail('count '+c);
// charades
h=fs.readFileSync(root+'/charades-generator/index.html','utf8');
const cats=new Function(h.match(/const CATS=\[[\s\S]*?\n\];/)[0]+';return CATS')();
let all=new Set();for(const c of cats){const it=c.items.split('|');if(it.length<40||new Set(it).size!==it.length)fail('charades '+c.id);it.forEach(x=>all.add(c.id+x))}
console.log('charades',cats.length,'cats',all.size,'prompts');
// board AI
h=fs.readFileSync(root+'/honeycomb-drop/index.html','utf8');
const logic=h.split('//LOGIC-START')[1].split('//LOGIC-END')[0];
const L=new Function(logic+';return{newState,legal,legalMoves,play,winAt,aiMove,NCELL,HT,WINS}')();
let games=0,illegal=0,t0=Date.now(),res={ai:0,rnd:0,draw:0};
for(let g=0;g<200;g++){const s=L.newState();const lvl=1+g%3;const aiP=1+(g>>1)%2;let done=false;
 while(!done){let c;if(s.turn===aiP){c=L.aiMove(s,lvl)}else{const ms=L.legalMoves(s);c=ms[Math.random()*ms.length|0]}
  if(!L.legal(s,c)){illegal++;break}
  const i=L.play(s,c);if(L.winAt(s,i)){res[s.turn===aiP?'ai':'rnd']++;done=true}else if(s.n===L.NCELL){res.draw++;done=true}else s.turn=3-s.turn}
 games++}
console.log('board: cells',L.NCELL,'windows',L.WINS.length,'games',games,'illegal',illegal,JSON.stringify(res),(Date.now()-t0)+'ms');
// AI self-play hard vs medium sanity
if(illegal)fail('illegal moves');
// js syntax check
for(const f of ['charades-generator','family-trivia-quiz','honeycomb-drop']){const hh=fs.readFileSync(root+'/'+f+'/index.html','utf8');const scripts=[...hh.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]);scripts.forEach(sc=>{try{new Function(sc)}catch(e){fail(f+' syntax '+e.message)}})}
console.log(bad?'CHECK FAILED':'ALL OK');process.exit(bad?1:0)

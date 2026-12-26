// node tools/test_gin.js : checks the Gin Rummy rules and plays bots against each other
const G=require('./gin_core.js');
const {arrange,settle,cid}=G;let fails=0;
const ok=(c,m)=>{if(!c){fails++;console.log('FAIL',m)}};
const C=s=>s.split(' ').map(t=>{const r={A:1,J:11,Q:12,K:13}[t.slice(0,-1)]||+t.slice(0,-1);return cid('shdc'.indexOf(t.slice(-1)),r)});
// melds and deadwood
let a=arrange(C('As 2s 3s 4s 5h 5d 5c 9h Kd Qc'));ok(a.dw===29,'run+set dw '+a.dw);
a=arrange(C('3s 4s 5s 5h 5d 6s 7s 8s 2c 2d'));ok(a.dw===11,'overlap dw '+a.dw);
a=arrange(C('7s 7h 7d 7c 8s 9s 6h 5h 4h Kc'));ok(a.dw===10,'four-set vs run '+a.dw);
a=arrange(C('Qs Ks As 2s 3s 4h 4d 4c 9d 9h'));ok(a.dw===38,'no wraparound '+a.dw);
// gin
let r=settle(C('As 2s 3s 5h 5d 5c 9c 10c Jc Qc'),C('Kh Kd 2h 3h 4d 7s 8s 6c 6d Js'));ok(r.gin&&r.win==='k'&&r.pts===25+r.ddw,'gin');
// knock with a layoff: knocker run 4-6 hearts, defender holds 7h 8h
r=settle(C('4h 5h 6h Js Jd Jc 2c 2d 3s As'),C('7h 8h Kd Kc Ks Qd Qc 9s 9d 2s'));
ok(!r.gin&&r.kdw===8&&r.lay.length===2&&r.ddw===40&&r.win==='k'&&r.pts===32,'layoff '+JSON.stringify([r.kdw,r.ddw,r.lay.length,r.pts]));
// undercut
r=settle(C('4h 5h 6h Js Jd Jc 9c 2d'.concat(' Ac As')),C('7h 8h 9h Kd Kc Ks 2s 3s 4s Ah'));ok(r.under&&r.win==='d'&&r.pts===r.kdw-r.ddw+25,'undercut '+JSON.stringify([r.kdw,r.ddw]));
// big gin: all 11 cards in melds, 50 points, no layoffs
r=settle(C('As 2s 3s 5h 5d 5c 9c 10c Jc Qc Kc'),C('Kh Kd 2h 3h 4d 7s 8s 6c 6d 4s'));ok(r.gin&&r.big&&r.win==='k'&&r.lay.length===0&&r.pts===50+r.ddw,'big gin '+JSON.stringify([r.big,r.pts,r.ddw]));
ok(G.bigGin(C('As 2s 3s 5h 5d 5c 9c 10c Jc Qc Kc'))&&!G.bigGin(C('As 2s 3s 5h 5d 5c 9c 10c Jc Qc'))&&!G.bigGin(C('As 2s 3s 5h 5d 5c 9c 10c Jc Qc 2d')),'bigGin()');
// shuffle is the same for the same seed
ok(G.shuffled(G.seedOf('x|1|1')).join()===G.shuffled(G.seedOf('x|1|1')).join(),'seed');
ok(new Set(G.shuffled(5)).size===52,'52 cards');
// bots against each other
function hand(lv){const d=G.shuffled(Math.random()*4e9);const H={a:[],b:[]};for(let i=0;i<10;i++){H.a.push(d.pop());H.b.push(d.pop())}
  const pile=[d.pop()],stock=d,pick={a:[],b:[]},dis={a:[],b:[]};let turn='a';const o=s=>s==='a'?'b':'a';
  const info=s=>({hand:H[s],top:pile[pile.length-1],pile,oppPick:pick[o(s)].filter(c=>H[o(s)].includes(c)),oppDis:dis[o(s)],stock:stock.length,level:lv[s]});
  for(let t=0;t<200;t++){let drew=null;
    if(G.botTakes(info(turn))){drew=pile.pop();H[turn].push(drew);pick[turn].push(drew)}else H[turn].push(stock.pop());
    if(G.bigGin(H[turn])){const r=settle(H[turn],H[o(turn)]);return {w:turn,pts:r.pts,gin:true,big:true}}
    const k=G.botKnock(info(turn),drew);
    if(k!=null){H[turn].splice(H[turn].indexOf(k),1);const r=settle(H[turn],H[o(turn)]);return {w:r.win==='k'?turn:o(turn),pts:r.pts,gin:r.gin,under:!!r.under}}
    const c=G.botDiscard(info(turn),drew);ok(c!==drew&&H[turn].includes(c),'bad discard');H[turn].splice(H[turn].indexOf(c),1);pile.push(c);dis[turn].push(c);
    if(stock.length<=2)return {w:null};turn=o(turn)}
  return {w:null}}
const t0=Date.now();
for(const [x,y] of [['easy','normal'],['normal','hard'],['easy','hard'],['hard','hard']]){let A=0,B=0,v=0,gin=0,big=0,und=0;const N=300;
  for(let i=0;i<N;i++){const sw=i%2;const r=hand(sw?{a:y,b:x}:{a:x,b:y});if(!r.w){v++;continue}if(r.gin)gin++;if(r.big)big++;if(r.under)und++;
    const xw=(r.w==='a')!==!!sw;if(xw)A+=r.pts;else B+=r.pts}
  console.log(x,'vs',y,'points',A,B,'void',v,'gin',gin,'(big',big+')','undercuts',und)}
console.log('time',Date.now()-t0,'ms', fails?fails+' FAILED':'all passed');

// Checks the curling physics, rules and bots: node tools/test_curling.js [games]
const fs=require('fs'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'curling_core.js'),'utf8');
const C=new Function(src+';return {runShot,settle,countEnd,botShot,distOf,fFor,aimRange,TEE,HOG,HOUSE,BACK,SHEET,R,STONES,HZ,other,isGuard}')();
const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);if(!c)process.exitCode=1};
const thr=(a,f,s,sw,st=[],p='A')=>C.runShot(st,{a,f,s},p,sw?()=>sw:null);
for(const f of [0,.25,.5,.75,1]){const q=thr(-65,f,1),w=thr(-65,f,1,1);console.log('power',75+f*25,'stops y-tee',Math.round(q.me.y-C.TEE),'x',Math.round(q.me.x),'t',(q.n/C.HZ).toFixed(1),'| swept',Math.round(w.me.y-C.TEE),'x',Math.round(w.me.x),w.me.in?'':'out')}
ok(thr(0,0,1).me.in,'lowest power stays in play');
ok(Math.abs(thr(-130,.5,1).me.y-C.TEE)<C.HOUSE,'middle power stops in the rings');
ok(!thr(0,1,1).me.in,'full power with nothing to hit slides through');
let bad=0;for(const s of [-1,1])for(const sw of [0,1])for(let f=0;f<=1.001;f+=.05)for(const a of C.aimRange(s)){const sim=C.runShot([],{a,f,s},'A',()=>sw);if(!sim.me.in&&sim.me.y<C.TEE)bad++}
ok(bad===0,'no aim can hit a side wall before the rings ('+bad+')');
const g=[{o:'B',x:0,y:C.TEE-350}];let rm=null;for(let a=-100;a<60;a+=2){const sim=thr(a,1,1,0,g);if(!sim.bs[0].in){rm=sim;break}}
ok(rm&&C.settle(g,rm,'A',1).note==='guard'&&C.settle(g,rm,'A',1).st.length===1,'an early hit on a guard is put back');
ok(rm&&C.settle(g,rm,'A',3).st.every(s=>s.o==='A'),'a later hit on a guard counts');
const c=C.countEnd([{o:'A',x:10,y:C.TEE},{o:'A',x:60,y:C.TEE},{o:'B',x:90,y:C.TEE},{o:'A',x:120,y:C.TEE}]);ok(c.who==='A'&&c.n===2,'scoring counts stones closer than the other best');
ok(C.countEnd([{o:'A',x:0,y:C.TEE-400}]).n===0,'guards do not score');
function play(la,lb,first){let st=[],end=1,sc={A:0,B:0},f=first;const lv={A:la,B:lb};
  for(;end<9;end++){st=[];let p=f;for(let k=0;k<8;k++){const {shot,sweep}=C.botShot(st,p,k,lv[p],sc[p]-sc[C.other(p)],true);const sim=C.runShot(st,shot,p,sweep?m=>m.me.y>sweep[0]&&m.me.y<sweep[1]&&!m.touched?sweep[2]/4:0:null);st=C.settle(st,sim,p,k).st;p=C.other(p)}
    const r=C.countEnd(st);if(r.who){sc[r.who]+=r.n;ends[r.n]=(ends[r.n]||0)+1;return r.who}ends[0]=(ends[0]||0)+1}return null}
let ends={};const N=+process.argv[2]||60,t0=Date.now();
for(const [a,b] of [['hard','normal'],['normal','easy'],['hard','easy'],['hard','hard']]){let w=0,h=0;ends={};for(let i=0;i<N;i++){const first=i%2?'A':'B',r=play(a,b,first);if(r==='A')w++;if(r!==first)h++}console.log(a,'beats',b,Math.round(w/N*100)+'%','| last stone wins',Math.round(h/N*100)+'%','| points per end',JSON.stringify(ends))}
console.log('ms per game',Math.round((Date.now()-t0)/N/4));

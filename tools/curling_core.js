// ----- the ice, in units: the sheet is 500 wide; y runs up the ice from the release point (0) to the rings -----
// 3 things decide a throw: a (where it points, as a sideways distance at the rings), f (the power bar, 0 to 1) and s (-1 curls left, 1 curls right).
const SHEET=500,R=22,TEE=3000,HOUSE=190,EIGHT=127,FOUR=63,BUTTON=20,HOG=TEE-560,BACK=TEE+HOUSE;
const STONES=4;                        // stones each per end
const HZ=120,BLOCK=6;                  // physics steps a second; sweeping is recorded once per block of steps
const FRIC=95,CURL=7,HIT_E=.86;      // slowing down, sideways bend, bounce when stones hit
const SWEEP_FRIC=.12,SWEEP_CURL=.5;    // the most sweeping can take off each
const AIM_MAX=205,AIM_OUT=60;          // aim limits: toward the side it curls to, the limit is tighter, so no throw can drift into the wall
const aimRange=s=>s>0?[-AIM_MAX,AIM_OUT]:[-AIM_OUT,AIM_MAX];
const clampAim=(a,s)=>{const [lo,hi]=aimRange(s);return Math.max(lo,Math.min(hi,a))};
// how far a throw slides without sweeping: the bottom of the bar stops short of the rings, the middle reaches them, the top slides through
const distOf=f=>2540+880*f+1100*Math.pow(f,4);
const other=p=>p==='A'?'B':'A';
const distTee=s=>Math.hypot(s.x,s.y-TEE);
const inHouse=s=>distTee(s)<=HOUSE+R;
const isGuard=s=>s.y<TEE&&!inHouse(s)&&s.y-R>HOG;
function makeSim(stones,shot,p){
  const bs=stones.map(b=>({o:b.o,x:b.x,y:b.y,vx:0,vy:0,rot:b.rot||0,in:true}));
  const v0=Math.sqrt(2*FRIC*distOf(shot.f)),L=Math.hypot(shot.a,TEE);
  const me={o:p,x:0,y:0,vx:v0*shot.a/L,vy:v0*TEE/L,rot:0,in:true,live:true};bs.push(me);
  const sim={bs,me,s:shot.s,n:0,done:false,hits:0,lastHit:0,touched:false,out:[]};
  sim.step=lv=>{const dt=1/HZ;let moving=false;sim.n++;sim.lastHit=0;
    for(const b of bs){if(!b.in)continue;const v=Math.hypot(b.vx,b.vy);if(v===0)continue;
      const k=b===me?lv:0,nv=v-FRIC*(1-SWEEP_FRIC*k)*dt;if(nv<=0){b.vx=b.vy=0;continue}moving=true;
      let ux=b.vx/v,uy=b.vy/v;
      if(b===me&&!sim.touched){const c=sim.s*CURL*(1-SWEEP_CURL*k)*dt/v,ox=ux;ux+=uy*c;uy-=ox*c;const l=Math.hypot(ux,uy);ux/=l;uy/=l}
      b.vx=ux*nv;b.vy=uy*nv;b.x+=b.vx*dt;b.y+=b.vy*dt;b.rot+=(b===me?sim.s:(b.sp||0))*(.5+nv/330)*dt}
    for(let i=0;i<bs.length;i++){const a=bs[i];if(!a.in)continue;for(let j=i+1;j<bs.length;j++){const c=bs[j];if(!c.in)continue;
      const dx=c.x-a.x,dy=c.y-a.y,d2=dx*dx+dy*dy;if(d2>=4*R*R||d2===0)continue;const d=Math.sqrt(d2),nx=dx/d,ny=dy/d,ov=2*R-d;
      a.x-=nx*ov/2;a.y-=ny*ov/2;c.x+=nx*ov/2;c.y+=ny*ov/2;
      const rv=(a.vx-c.vx)*nx+(a.vy-c.vy)*ny;if(rv<=0)continue;const jn=rv*(1+HIT_E)/2;a.vx-=jn*nx;a.vy-=jn*ny;c.vx+=jn*nx;c.vy+=jn*ny;
      if(a===me||c===me){sim.touched=true;(a===me?c:a).sp=-sim.s}moving=true;sim.hits++;sim.lastHit=Math.max(sim.lastHit,rv);sim.hitAt=[(a.x+c.x)/2,(a.y+c.y)/2]}}
    // off the ice: touching a side wall, or completely past the back line
    for(const b of bs)if(b.in&&(Math.abs(b.x)+R>SHEET/2||b.y-R>BACK)){b.in=false;b.vx=b.vy=0;sim.out.push(b)}
    if(!moving){sim.done=true;if(me.in&&me.y-R<HOG&&!sim.touched){me.in=false;sim.out.push(me)}}};
  return sim}
// the table after a throw. The first 3 throws of an end can't knock an opponent's guard off the ice: if one does, everything is put back.
function settle(before,sim,p,k){
  if(k<3){const hit=before.some((b,i)=>b.o!==p&&isGuard(b)&&!sim.bs[i].in);if(hit)return {st:before.map(b=>({o:b.o,x:b.x,y:b.y,rot:b.rot||0})),note:'guard'}}
  return {st:sim.bs.filter(b=>b.in).map(b=>({o:b.o,x:Math.round(b.x*100)/100,y:Math.round(b.y*100)/100,rot:Math.round(b.rot*100)/100})),note:sim.me.in?'':'out'}}
// who scores the end: every stone closer than the other side's best one
function countEnd(st){const h=st.filter(inHouse).sort((a,b)=>distTee(a)-distTee(b));if(!h.length)return {who:null,n:0,list:[]};
  const who=h[0].o,list=[];for(const s of h){if(s.o!==who)break;list.push(s)}return {who,n:list.length,list}}
function runShot(stones,shot,p,sw){const sim=makeSim(stones,shot,p);while(!sim.done&&sim.n<HZ*30){const d=sw?sw(sim):0;for(let i=0;i<BLOCK&&!sim.done;i++)sim.step(d)}return sim}

// ---------- bots: try many throws in the physics, pick the best result, then miss by a little ----------
const BOT={easy:{aim:44,dist:150,pick:.3,sweep:false},normal:{aim:24,dist:75,pick:.08,sweep:false},hard:{aim:11,dist:45,pick:0,sweep:true}};
// how good a table is for p. left = throws still to come this end; lead = p's points minus the other side's before this end
function valueOf(st,p,left,lead,lastEnd){const c=countEnd(st),pts=c.who?(c.who===p?c.n:-c.n):0;
  if(left===0){const d=lead+pts;return lastEnd?Math.sign(d)*100+pts*4:pts*20}
  let v=pts*10;for(const s of st)if(inHouse(s)){const q=1-distTee(s)/(HOUSE+R);v+=(s.o===p?1:-1)*(1+q*4)}
  // a best stone hiding behind a guard is worth more
  if(c.who){const b=c.list[0];if(st.some(s=>s!==b&&s.y<b.y-2*R&&Math.abs(s.x-b.x)<R*1.5))v+=c.who===p?4:-4}
  return v}
const gauss=()=>{let u=0;for(let i=0;i<6;i++)u+=Math.random();return (u-3)/.7071};
const fFor=d=>{let lo=0,hi=1;for(let i=0;i<24;i++){const m=(lo+hi)/2;if(distOf(m)<d)lo=m;else hi=m}return (lo+hi)/2};
function botShot(st,p,k,level,lead,lastEnd){
  const B=BOT[level],left=STONES*2-k-1,cs=[];
  const score=(shot,sw)=>{const sim=runShot(st,shot,p,sw);return valueOf(settle(st,sim,p,k).st,p,left,lead,lastEnd)};
  for(const s of [-1,1]){const [lo,hi]=aimRange(s);
    for(const f of [.12,.34,.42,.48,.54,.7,.95])for(let a=lo;a<=hi;a+=f>.6?14:22){const shot={a,f,s};cs.push({shot,v:score(shot)+Math.random()*.4})}}
  cs.sort((a,b)=>b.v-a.v);
  // tighten up around the best few, and prefer throws that still work when they miss slightly
  const best=cs.slice(0,8).map(c=>{let v=0,n=0;for(const da of [-10,0,10])for(const df of [-.025,0,.025]){v+=score({a:clampAim(c.shot.a+da,c.shot.s),f:Math.max(0,Math.min(1,c.shot.f+df)),s:c.shot.s});n++}return {shot:c.shot,v:v/n}}).sort((a,b)=>b.v-a.v);
  const c=Math.random()<B.pick?cs[Math.random()*40|0]:best[0],s=c.shot.s;
  const d=distOf(c.shot.f)+gauss()*B.dist;
  const shot={a:Math.round(clampAim(c.shot.a+gauss()*B.aim,s)*10)/10,f:Math.round(fFor(Math.max(distOf(0),Math.min(distOf(1),d)))*1000)/1000,s};
  // sweeping: none, late, or most of the way, whichever ends best
  let sw=null;const plans=B.sweep?[null,[1700,9999,4],[700,9999,4],[1900,2700,2]]:level==='normal'?[null,[1500,9999,3]]:[null];
  let bv=-1e9;for(const pl of plans){const fn=pl?sim=>(sim.me.y>pl[0]&&sim.me.y<pl[1]&&!sim.touched?pl[2]/4:0):null,v=score(shot,fn);if(v>bv+.5){bv=v;sw=pl}}
  return {shot,sweep:sw}}

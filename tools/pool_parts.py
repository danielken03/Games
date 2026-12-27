import board_common as C

CSS = C.CSS + r'''
main{max-width:520px}
.poolwrap{display:flex;gap:10px;justify-content:center;align-items:stretch;margin:0 auto;touch-action:none;user-select:none;-webkit-user-select:none}
.side{display:flex;flex-direction:column;gap:10px;width:46px;flex:none}
.power{position:relative;width:46px;flex:1;border-radius:14px;background:var(--surface);border:1px solid var(--line);overflow:hidden;touch-action:none}
.power .track{position:absolute;left:50%;top:14px;bottom:30px;width:18px;margin-left:-9px;border-radius:9px;background:linear-gradient(#6fd08c,#ffd166 50%,#ff6b4a);overflow:hidden}
.power .fill{position:absolute;left:0;right:0;top:0;bottom:0;background:var(--line)}
.power .tick{position:absolute;left:0;right:0;height:1px;background:rgba(0,0,0,.35)}
.power.off{opacity:.35}
.power .lbl{position:absolute;bottom:8px;left:0;right:0;text-align:center;font-size:.62rem;font-weight:700;color:var(--faint)}
.power .lbl.on{color:var(--ink);font-size:.72rem}
.cueball{position:relative;border-radius:50%;background:radial-gradient(circle at 36% 30%,#fff,#ece8de 55%,#b9b2a2);box-shadow:0 3px 8px rgba(0,0,0,.45)}
.cueball .dot{position:absolute;width:22%;height:22%;margin:-11% 0 0 -11%;border-radius:50%;background:#e5484d;box-shadow:0 0 0 1px rgba(0,0,0,.25);left:50%;top:50%;pointer-events:none}
.spinbtn{width:46px;height:46px;flex:none;padding:0;border:0;cursor:pointer;touch-action:none}
.spinbtn.off{opacity:.35;pointer-events:none}
.spinov{position:fixed;inset:0;z-index:50;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,0);transition:background .25s;touch-action:none}
.spinov.show{background:rgba(0,0,0,.6)}
.spinov[hidden]{display:none}
.spinov .cueball{width:min(68vw,280px);height:min(68vw,280px);transform-origin:0 0;cursor:crosshair}
.spinov .cueball .dot{width:16%;height:16%;margin:-8% 0 0 -8%}
.spinov .ring{position:absolute;inset:15%;border-radius:50%;border:2px dashed rgba(0,0,0,.18);pointer-events:none}
.spinov .hair{position:absolute;background:rgba(0,0,0,.12);pointer-events:none}
#table{display:block;touch-action:none;border-radius:18px}
.grp{display:flex;gap:2px;flex-wrap:wrap;max-width:110px}
.pl.r .grp{justify-content:flex-end}
.grp i{width:9px;height:9px;border-radius:50%;display:block}
.grp i.st{background-image:linear-gradient(#fff 0 28%,transparent 28% 72%,#fff 72%)!important}
.feltpick{display:grid;grid-template-columns:repeat(auto-fit,minmax(88px,1fr));gap:10px}
#cuepick{grid-template-columns:minmax(0,1fr)}
#cuepick .felt{flex-direction:row;gap:12px}#cuepick svg{flex:1;width:0;height:16px;min-width:0}#cuepick b{min-width:4em;text-align:left;font-weight:700}
.felt{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);font-weight:700;color:var(--muted)}
.felt span{width:100%;height:34px;border-radius:8px;border:5px solid #4a2c17}
.felt[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}
'''

# only what's unlocked shows up (owner's rule), so both panels are hidden for a new player
FELT_PANEL = r'''    <div class="panel" id="feltpanel" hidden>
      <h2>Table</h2>
      <div class="feltpick" id="feltpick" role="radiogroup" aria-label="Table color"></div>
    </div>
    <div class="panel" id="cuepanel" hidden>
      <h2>Cue stick</h2>
      <div class="feltpick" id="cuepick" role="radiogroup" aria-label="Cue stick"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="poolwrap" id="poolwrap">
      <div class="side" id="side">
      <div class="power off" id="power" aria-label="Power: drag down, then let go to shoot" role="slider" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" tabindex="0"><div class="track"><div class="fill" id="pfill"></div><i class="tick" style="top:25%"></i><i class="tick" style="top:50%"></i><i class="tick" style="top:75%"></i></div><div class="lbl" id="plbl">POWER</div></div>
      <button type="button" class="cueball spinbtn off" id="spinbtn" aria-label="Spin: choose where the cue strikes the ball"><i class="dot" id="spindot"></i></button>
      </div>
      <canvas id="table" aria-label="Pool table"></canvas>
    </div>
    <div class="spinov" id="spinov" hidden><div class="cueball" id="bigball" role="slider" aria-label="Spin" tabindex="0"><i class="hair" style="left:50%;top:8%;bottom:8%;width:1px"></i><i class="hair" style="top:50%;left:8%;right:8%;height:1px"></i><i class="ring"></i><i class="dot" id="bigdot"></i></div></div>
''' + C.GAME_BOTTOM

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p><b>Aim:</b> Drag anywhere on the pool table to drag the cue stick left or right. You can see where the cue ball will travel and a dotted line of where that ball will go after you hit it. If the ball you will hit has a red outline, it is not your ball.</p>
  <p><b>Shoot:</b> Drag down on the power meter to shoot the ball. Drag back to the top to cancel if you want to move or change your aim.</p>
  <p><b>Spin:</b> Tap the white ball under the power meter to control your spin. Drag the red dot to show where your cue stick will strike the ball. After collision with another ball, back spin will bring the ball back and top spin will send the ball forward. After collision with a wall, side spin will change the angle the ball bounces.</p>
  <p><b>Rules:</b> The game starts with the first player "breaks" sending balls to various spots on the table. When a ball is made, players will need to sink either solids (1-7) or stripes (9-15). Sink all of your balls into pockets around the table, and sink the 8 ball at the very end to win!</p>
  <p><b>Fouls:</b> Do not hit your opponent's ball first, make the cue ball (white ball) into a pocket, or have no ball touch the side walls during your turn. If you foul, your opponent can place the cue ball anywhere on the table. If you sink the 8 ball in any pocket early, your opponent will win the game.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
const KEY='pool';
// ----- table and physics, in table units: the playing field is 500 x 1000 (portrait), balls have radius 11.25 -----
const TW=500,TH=1000,R=11.25,RAIL=40;
const POCKETS=[[-6,-6,25],[TW+6,-6,25],[-12,TH/2,23],[TW+12,TH/2,23],[-6,TH+6,25],[TW+6,TH+6,25]];
// cushions are straight segments with gaps at the pockets; rounded jaws at their ends
const CG=30,SG=32;
const SEGS=[[CG,0,TW-CG,0],[CG,TH,TW-CG,TH],[0,CG,0,TH/2-SG],[0,TH/2+SG,0,TH-CG],[TW,CG,TW,TH/2-SG],[TW,TH/2+SG,TW,TH-CG]];
const JAWS=[];for(const [x1,y1,x2,y2] of SEGS)JAWS.push([x1,y1],[x2,y2]);const JR=1;
const COL={1:'#f5c542',2:'#3b6fe0',3:'#e5484d',4:'#7b4fd6',5:'#f08a3a',6:'#2fa866',7:'#8f2a2a',8:'#1b1b1b'};
const colorOfBall=id=>id===0?'#f7f4ec':COL[id>8?id-8:id];
const groupOf=id=>id>=1&&id<=7?'solid':id>=9?'stripe':id===8?'eight':'cue';
// rolling slows a ball by a little all the time, plus drag that grows with speed: fast balls lose speed quickly, slow ones coast to a stop
const FRICTION=200,DRAG=.0005,BALL_E=.8,RAIL_E=.78,MAXV=1500;
// the break hits harder than a normal shot: full power on the break is twice a normal full-power shot
const BREAK_BOOST=2;
// start speed a ball needs to end at speed vEnd after rolling dist (from v^2+F/D falling by e^(-2*D*dist))
const speedFor=(dist,vEnd)=>Math.sqrt((vEnd*vEnd+FRICTION/DRAG)*Math.exp(2*DRAG*dist)-FRICTION/DRAG);
// quaternion helpers for the rolling look
const qmul=(a,b)=>[a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3],a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1],a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]];
const qnorm=q=>{const n=Math.hypot(...q);return q.map(v=>v/n)};
// both players need the same rack, so online it comes from a shared seed
function seeded(seed){let a=seed>>>0;return ()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}}
let RND=Math.random;
function randQ(){return qnorm([RND()-.5,RND()-.5,RND()-.5,RND()-.5])}
function rack(seed){RND=seed==null?Math.random:seeded(seed);
  const balls=[{id:0,x:TW/2,y:TH*.75,in:true,q:[1,0,0,0]}];
  // a triangle pointing at the cue ball, the 8 in the middle, a solid and a stripe in the back corners
  let ids=[1,2,3,4,5,6,7,9,10,11,12,13,14,15];for(let i=ids.length-1;i>0;i--){const j=RND()*(i+1)|0;[ids[i],ids[j]]=[ids[j],ids[i]]}
  const s=ids.find(i=>i<8),t=ids.find(i=>i>8);ids=ids.filter(i=>i!==s&&i!==t);
  const spots=[];for(let row=0;row<5;row++)for(let k=0;k<=row;k++)spots.push([TW/2+(k-row/2)*(2*R+.6),TH*.25-row*(Math.sqrt(3)*R+.5),row,k]);
  for(const [x,y,row,k] of spots){let id;if(row===2&&k===1)id=8;else if(row===4&&k===0)id=s;else if(row===4&&k===4)id=t;else id=ids.pop();
    balls.push({id,x:x+(RND()-.5)*.3,y,in:true,q:randQ()})}
  RND=Math.random;return balls}
const cloneBalls=bs=>bs.map(b=>({...b,q:b.q.slice()}));
// run a shot to the end. rec: record frames for the animation. Returns events for the rules.
function simulate(balls,angle,power,rec,spin){
  const bs=cloneBalls(balls).map(b=>({...b,vx:0,vy:0}));const cue=bs.find(b=>b.id===0);
  const sp=power*MAXV;cue.vx=Math.cos(angle)*sp;cue.vy=Math.sin(angle)*sp;
  // spin on the cue ball: f is top (+) or bottom (-), s is right (+) or left (-). It wears off as the ball rolls.
  let sf=spin?Math.max(-1,Math.min(1,+spin.y||0)):0,ss=spin?Math.max(-1,Math.min(1,+spin.x||0)):0,cueHit=false;
  const ev={first:null,potted:[],combo:[],bank:[],rail:false,railAfter:false,touched:false},frames=[];const dt=1/240;let t=0;
  for(let step=0;step<240*25;step++){t+=dt;let moving=false;
    for(const b of bs){if(!b.in)continue;const v=Math.hypot(b.vx,b.vy);if(v<.5){b.vx=b.vy=0;continue}moving=true;
      const nv=Math.max(0,v-(FRICTION+DRAG*v*v)*dt);
      if(b.id===0&&(sf||ss)){const k=Math.exp(-v*dt/1400);sf*=k;ss*=k}b.vx*=nv/v;b.vy*=nv/v;b.x+=b.vx*dt;b.y+=b.vy*dt;
      // roll: turn about the axis across the direction of travel
      const ang=nv*dt/R;if(ang>0){const ax=-b.vy/nv,ay=b.vx/nv,s=Math.sin(ang/2);b.q=qnorm(qmul([Math.cos(ang/2),ax*s,ay*s,0],b.q))}}
    // balls hitting balls
    for(let i=0;i<bs.length;i++){const a=bs[i];if(!a.in)continue;for(let j=i+1;j<bs.length;j++){const c=bs[j];if(!c.in)continue;
      const dx=c.x-a.x,dy=c.y-a.y,d2=dx*dx+dy*dy;if(d2>=4*R*R||d2===0)continue;const d=Math.sqrt(d2),nx=dx/d,ny=dy/d;
      const rv=(a.vx-c.vx)*nx+(a.vy-c.vy)*ny;const ov=2*R-d;a.x-=nx*ov/2;a.y-=ny*ov/2;c.x+=nx*ov/2;c.y+=ny*ov/2;
      if(rv>0){a.by=c.id;c.by=a.id;a.cu=a.cu||c.id===0;c.cu=c.cu||a.id===0;a.wall=c.wall=null;const cb=a.id===0?a:c.id===0?c:null,pre=cb&&!cueHit?[cb.vx,cb.vy]:null;
        const jn=rv*(1+BALL_E)/2;a.vx-=jn*nx;a.vy-=jn*ny;c.vx+=jn*nx;c.vy+=jn*ny;
        // follow or draw: on its first hit, the cue ball's spin pushes it on along (or back from) the way it was going
        if(pre){cueHit=true;if(sf){cb.vx+=pre[0]*.6*sf;cb.vy+=pre[1]*.6*sf;sf=0}}
        if(a.id===0&&ev.first==null)ev.first=c.id;else if(c.id===0&&ev.first==null)ev.first=a.id;ev.touched=true}}}
    // cushions and jaws
    for(const b of bs){if(!b.in)continue;
      for(const [x1,y1,x2,y2] of SEGS){const ex=x2-x1,ey=y2-y1,L=ex*ex+ey*ey;let u=((b.x-x1)*ex+(b.y-y1)*ey)/L;if(u<0||u>1)continue;
        const px=x1+u*ex,py=y1+u*ey,dx=b.x-px,dy=b.y-py,d=Math.hypot(dx,dy);
        // which side of the cushion is the table: push the ball back toward the inside
        const inside=y1===y2?(y1===0?1:-1):(x1===0?1:-1);const nx=y1===y2?0:inside,ny=y1===y2?inside:0;
        const dist=(b.x-px)*nx+(b.y-py)*ny;if(dist<R&&dist>-R){const vn=b.vx*nx+b.vy*ny;b.x+=(R-dist)*nx;b.y+=(R-dist)*ny;
          if(vn<0){const dx0=b.vx,dy0=b.vy;b.vx-=(1+RAIL_E)*vn*nx;b.vy-=(1+RAIL_E)*vn*ny;b.vx*=.97;b.vy*=.97;ev.rail=true;if(-vn>.25*Math.hypot(dx0,dy0))(b.wall=b.wall||[]).push([b.x,b.y]);if(ev.first!=null)ev.railAfter=true;
            // side spin bends the bounce: push along the cushion toward the side of the ball that was struck
            if(b.id===0&&ss){const sp0=Math.hypot(dx0,dy0)||1;let rx=-dy0/sp0,ry=dx0/sp0;const rn=rx*nx+ry*ny;rx-=rn*nx;ry-=rn*ny;const rl=Math.hypot(rx,ry);
              if(rl>.05){b.vx+=rx/rl*ss*-vn*.55;b.vy+=ry/rl*ss*-vn*.55}else{b.vx+=-ny*ss*-vn*.55;b.vy+=nx*ss*-vn*.55}ss*=.4}}}}
      for(const [jx,jy] of JAWS){const dx=b.x-jx,dy=b.y-jy,d=Math.hypot(dx,dy);if(d<R+JR&&d>0){const nx=dx/d,ny=dy/d,vn=b.vx*nx+b.vy*ny;b.x=jx+nx*(R+JR);b.y=jy+ny*(R+JR);
          if(vn<0){b.vx-=(1+RAIL_E)*vn*nx;b.vy-=(1+RAIL_E)*vn*ny;ev.rail=true;if(ev.first!=null)ev.railAfter=true}}}
      // into a pocket?
      for(const [px,py,pr] of POCKETS)if(Math.hypot(b.x-px,b.y-py)<pr){b.in=false;b.vx=b.vy=0;b.pocket=[px,py];ev.potted.push(b.id);
        // combo: sent in by another ball, never touched by the cue ball. Bank: bounced off a wall on its way in (a rattle beside the pocket, or sliding along a cushion, doesn't count)
        if(b.id&&b.by>0&&!b.cu)ev.combo.push(b.id);if(b.id&&b.wall&&b.wall.some(w=>Math.hypot(w[0]-px,w[1]-py)>110))ev.bank.push(b.id);if(ev.first!=null)ev.railAfter=true;break}
      if(b.in&&(b.x<-30||b.x>TW+30||b.y<-30||b.y>TH+30)){b.in=false;b.vx=b.vy=0;ev.potted.push(b.id)}}
    if(rec&&step%4===0)frames.push(bs.map(b=>[b.x,b.y,b.in?1:0,...b.q]));
    if(!moving&&step>4)break}
  if(rec)frames.push(bs.map(b=>[b.x,b.y,b.in?1:0,...b.q]));
  return {balls:bs.map(b=>({id:b.id,x:b.x,y:b.y,in:b.in,q:b.q})),ev,frames}}

// ----- drawing: a canvas with the table, pre-drawn, and balls shaded pixel by pixel so they visibly roll -----
const cv=$('table'),ctx=cv.getContext('2d');let S=1,dpr=1,bgCanvas=null;
// tables: f = cloth (middle, edge), c = cushions. Only green is free; the rest come with achievements (UNLOCK in /ach.js). Each player sees their own.
const FELTS={green:{n:'Green',f:['#238553','#196340'],c:'#1b6c43'},blue:{n:'Blue',f:['#2369ab','#1a4f84'],c:'#1b5793'},red:{n:'Red',f:['#a92c38','#751a24'],c:'#821e29'},
  purple:{n:'Purple',f:['#5f3a9e','#40256f'],c:'#4a2c80'},black:{n:'Black and gold',f:['#3b3b40','#232327'],c:'#2b2b30',gold:1}};
// cues: tip end to butt end, as [where, colour]. Your opponent sees yours.
const CUES=[{n:'Wood',g:[[0,'#f3efe6'],[.03,'#f3efe6'],[.035,'#d9b07a'],[.7,'#c9995f'],[.72,'#3a2414'],[1,'#2a190d']]},
  {n:'Silver',g:[[0,'#f3efe6'],[.03,'#f3efe6'],[.035,'#c3ccd5'],[.2,'#8995a1'],[.42,'#c9d2da'],[.6,'#8995a1'],[.68,'#d5dce3'],[.7,'#5b6670'],[.72,'#2f363d'],[.93,'#454e57'],[.94,'#e6ebf0'],[1,'#a9b3bd']],shine:.7},
  {n:'Gold',g:[[0,'#f3efe6'],[.03,'#f3efe6'],[.035,'#ffe488'],[.35,'#e2a925'],[.68,'#ffdf7d'],[.7,'#8a5a0c'],[.72,'#241a08'],[.93,'#3a2b0d'],[.94,'#ffe28a'],[1,'#c98f1b']],shine:.75,glint:1}];
const hasIt=(kind,k)=>k==='green'||k===0||!!(ACHU(kind)&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACHU(kind)[k]]);
const ACHU=kind=>window.ACH&&ACH.UNLOCK[kind];
let feltSaved='green',cueSaved=0;try{feltSaved=localStorage.getItem('pool-felt')||'green';cueSaved=+localStorage.getItem('pool-cue')||0}catch(e){}
const myFelt=()=>FELTS[feltSaved]&&hasIt('felt',feltSaved)?feltSaved:'green',myCue=()=>CUES[cueSaved]&&hasIt('cue',cueSaved)?cueSaved:0;
let felt=myFelt();
const cueArt=(c,i)=>`<svg viewBox="0 0 330 16" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="cg${i}">${c.g.map(([o,k])=>`<stop offset="${o}" stop-color="${k}"/>`).join('')}</linearGradient></defs><path d="M4 6.500L328 4a4 4 0 0 1 0 8L4 9.500a1.500 1.500 0 0 1 0-3z" fill="url(#cg${i})"/>${c.shine?`<path d="M12 7L322 5.800" stroke="#fff" stroke-width="1.300" opacity="${c.shine}"/>`:''}</svg>`;
function paintLooks(){const f=myFelt(),c=myCue();if(f!==felt){felt=f;bgCanvas=null}
  const fs=Object.keys(FELTS).filter(k=>hasIt('felt',k)),cs=CUES.map((x,i)=>i).filter(i=>hasIt('cue',i));$('feltpanel').hidden=fs.length<2;$('cuepanel').hidden=cs.length<2;
  $('feltpick').innerHTML=fs.map(k=>`<button class="felt" type="button" role="radio" data-f="${k}" aria-checked="${k===f}"><span style="background:${FELTS[k].f[0]}${FELTS[k].gold?';border-color:#d9a62e':''}"></span><b>${FELTS[k].n}</b></button>`).join('');
  $('cuepick').innerHTML=cs.map(i=>`<button class="felt" type="button" role="radio" data-c="${i}" aria-checked="${i===c}"><b>${CUES[i].n}</b>${cueArt(CUES[i],i)}</button>`).join('')}
$('feltpick').onclick=e=>{const b=e.target.closest('[data-f]');if(!b)return;feltSaved=b.dataset.f;try{localStorage.setItem('pool-felt',feltSaved)}catch(x){}paintLooks();const n=$('feltpick').querySelector(`[data-f="${feltSaved}"]`);if(n)n.focus()};
$('cuepick').onclick=e=>{const b=e.target.closest('[data-c]');if(!b)return;cueSaved=+b.dataset.c;try{localStorage.setItem('pool-cue',cueSaved)}catch(x){}paintLooks();const n=$('cuepick').querySelector(`[data-c="${cueSaved}"]`);if(n)n.focus()};
// the other player's cue: {t:'look',c}, sent once when a match starts
function lookIn(m){if(g&&g.mode==='net'&&CUES[m.c]){(g.look=g.look||{})[g.seat==='a'?'B':'A']=m.c;if(g.balls)render()}}
paintLooks();if(window.Acct&&Acct.on)Acct.on(()=>{const f=felt;paintLooks();if(g&&f!==felt)render()});
function sizeTable(){const wrap=$('poolwrap');const availW=Math.min(innerWidth-32,520)-56,availH=Math.max(360,innerHeight-250);
  const W=(TW+2*RAIL),H=(TH+2*RAIL);S=Math.min(availW/W,availH/H);dpr=Math.min(3,window.devicePixelRatio||1);
  cv.style.width=W*S+'px';cv.style.height=H*S+'px';cv.width=Math.round(W*S*dpr);cv.height=Math.round(H*S*dpr);$('side').style.height=H*S+'px';bgCanvas=null;ballCache={}}
addEventListener('resize',()=>{if(g)sizeTable()});
const tx=x=>(x+RAIL)*S*dpr,ty=y=>(y+RAIL)*S*dpr;
function drawBg(){const c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;const x=c.getContext('2d'),k=S*dpr;
  const F=FELTS[felt],wood=F.gold?['#0d0d0f','#17171a','#26262b']:['#3d2414','#5a3820','#6e4628'];
  x.fillStyle=wood[0];x.beginPath();x.roundRect(0,0,c.width,c.height,18*dpr);x.fill();
  const gr=x.createLinearGradient(0,0,c.width,0);gr.addColorStop(0,wood[1]);gr.addColorStop(.5,wood[2]);gr.addColorStop(1,wood[1]);x.fillStyle=gr;x.beginPath();x.roundRect(4*dpr,4*dpr,c.width-8*dpr,c.height-8*dpr,15*dpr);x.fill();
  const fc=F.f;const fg=x.createRadialGradient(tx(TW/2),ty(TH/2),10,tx(TW/2),ty(TH/2),TH*k*.7);fg.addColorStop(0,fc[0]);fg.addColorStop(1,fc[1]);
  x.fillStyle=fg;x.fillRect(tx(-14),ty(-14),(TW+28)*k,(TH+28)*k);
  // cushions
  x.fillStyle=F.c;
  for(const [x1,y1,x2,y2] of SEGS){x.beginPath();if(y1===y2){const d=y1===0?-14:14;x.moveTo(tx(x1-6),ty(y1+d));x.lineTo(tx(x2+6),ty(y1+d));x.lineTo(tx(x2-4),ty(y1));x.lineTo(tx(x1+4),ty(y1))}
    else{const d=x1===0?-14:14;x.moveTo(tx(x1+d),ty(y1-6));x.lineTo(tx(x1+d),ty(y2+6));x.lineTo(tx(x1),ty(y2-4));x.lineTo(tx(x1),ty(y1+4))}x.fill()}
  // the black table's gold trim: around the outside, along the cushions, and a ring round each pocket
  if(F.gold){const gg=x.createLinearGradient(0,0,c.width,c.height);for(const [o,q] of [[0,'#ffe38c'],[.3,'#c98f1b'],[.55,'#ffdf7d'],[.8,'#b27a12'],[1,'#ffe38c']])gg.addColorStop(o,q);x.strokeStyle=gg;
    x.lineWidth=2.5*k;x.beginPath();x.roundRect(3*k,3*k,c.width-6*k,c.height-6*k,15*dpr);x.stroke();x.lineWidth=2.5*k;x.strokeRect(tx(-15),ty(-15),(TW+30)*k,(TH+30)*k);
    for(const [px,py,pr] of POCKETS){x.lineWidth=4*k;x.beginPath();x.arc(tx(px),ty(py),pr*k*1.05+1.5*k,0,7);x.stroke()}}
  // pockets
  for(const [px,py,pr] of POCKETS){x.fillStyle='#0b0b0b';x.beginPath();x.arc(tx(px),ty(py),pr*k*1.05,0,7);x.fill()}
  // diamonds on the rails and the head string
  x.fillStyle=F.gold?'#ffd977':'#e9dcc2';const dm=(px,py)=>{x.beginPath();x.arc(tx(px),ty(py),2.6*k,0,7);x.fill()};
  for(let i=1;i<4;i++){dm(-27,i*TH/8);dm(-27,TH-i*TH/8);dm(TW+27,i*TH/8);dm(TW+27,TH-i*TH/8);dm(i*TW/4,-27);dm(i*TW/4,TH+27)}
  x.strokeStyle='rgba(255,255,255,.12)';x.lineWidth=1.5*dpr;x.beginPath();x.moveTo(tx(0),ty(TH*.75));x.lineTo(tx(TW),ty(TH*.75));x.stroke();
  x.fillStyle='rgba(255,255,255,.25)';x.beginPath();x.arc(tx(TW/2),ty(TH*.25),2.5*k,0,7);x.fill();
  return c}
// shade one ball: for every pixel, find which point of the ball faces us and colour it by the ball's markings
let ballCache={};
function ballImage(id,q){const rp=Math.max(4,Math.round(R*S*dpr)),size=rp*2+2;let c=ballCache[id];if(!c||c.width!==size){c=document.createElement('canvas');c.width=c.height=size;ballCache[id]=c}
  const x=c.getContext('2d'),img=x.createImageData(size,size),d=img.data;
  const [w,a,b,cc]=q;// rotation matrix rows (local -> camera); we need camera -> local = transpose
  const m00=1-2*(b*b+cc*cc),m01=2*(a*b-w*cc),m02=2*(a*cc+w*b),m10=2*(a*b+w*cc),m11=1-2*(a*a+cc*cc),m12=2*(b*cc-w*a),m20=2*(a*cc-w*b),m21=2*(b*cc+w*a),m22=1-2*(a*a+b*b);
  const col=colorOfBall(id),cr=parseInt(col.slice(1,3),16),cg=parseInt(col.slice(3,5),16),cb=parseInt(col.slice(5,7),16),stripe=id>8,plain=id===0;
  for(let py=0;py<size;py++)for(let px=0;px<size;px++){const nx=(px-rp-.5)/rp,ny=(py-rp-.5)/rp,r2=nx*nx+ny*ny;if(r2>1)continue;const nz=Math.sqrt(1-r2);
    // local point = M^T * camera normal
    const lx=m00*nx+m10*ny+m20*nz,ly=m01*nx+m11*ny+m21*nz,lz=m02*nx+m12*ny+m22*nz;
    let R0=cr,G0=cg,B0=cb;
    if(plain){R0=247;G0=244;B0=236}
    else if(lz>.8){R0=G0=B0=250}               // the white circle the number sits in
    else if(stripe&&Math.abs(ly)>.45){R0=G0=B0=246}           // stripes are white with a coloured band
    const lit=.55+.5*Math.max(0,-.35*nx-.45*ny+.82*nz),spec=Math.pow(Math.max(0,-.35*nx-.45*ny+.82*nz),40)*120;
    const k=(py*size+px)*4,edge=Math.min(1,(1-Math.sqrt(r2))*rp*1.5);
    d[k]=Math.min(255,R0*lit+spec);d[k+1]=Math.min(255,G0*lit+spec);d[k+2]=Math.min(255,B0*lit+spec);d[k+3]=255*edge}
  x.putImageData(img,0,0);
  // the number, where its circle faces us
  if(!plain){const fx=m02,fy=m12,fz=m22;if(fz>.35){x.save();x.translate(rp+1+fx*rp,rp+1+fy*rp);x.scale(fz,fz);x.fillStyle='#111';x.font=`800 ${Math.round(rp*.78)}px Inter,system-ui,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillText(String(id),0,1);x.restore()}}
  return c}
function render(){
  if(!g||!cv.width)return;if(!bgCanvas)bgCanvas=drawBg();ctx.clearRect(0,0,cv.width,cv.height);ctx.drawImage(bgCanvas,0,0);
  const k=S*dpr,aiming=canAim()||!!g.botAim,gh=!aiming&&ghostLive()?g.ghost:null,show=aiming||!!gh;
  const ang=gh?gh.a:g.angle,pull=gh?gh.p:g.pull,fade=gh?.42:1;
  // the guide: where the cue ball goes, and the ball it will hit
  const cue=g.balls.find(b=>b.id===0);
  ctx.globalAlpha=fade;
  if(show&&cue.in){const gd=guide(cue,ang);ctx.lineCap='round';
    ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=2*dpr;ctx.beginPath();ctx.moveTo(tx(cue.x),ty(cue.y));ctx.lineTo(tx(gd.x),ty(gd.y));ctx.stroke();
    ctx.beginPath();ctx.arc(tx(gd.x),ty(gd.y),R*k,0,7);ctx.strokeStyle='rgba(255,255,255,.55)';ctx.stroke();
    if(gd.ball){const t=gd.ball;ctx.strokeStyle=gd.bad?'rgba(255,90,90,.95)':'#fff';ctx.lineWidth=2.5*dpr;ctx.beginPath();ctx.arc(tx(t.x),ty(t.y),(R+3)*k,0,7);ctx.stroke();
      const dx=t.x-gd.x,dy=t.y-gd.y,dl=Math.hypot(dx,dy)||1,L=70;ctx.strokeStyle='rgba(255,255,255,.85)';ctx.lineWidth=2*dpr;ctx.setLineDash([5*dpr,5*dpr]);
      ctx.beginPath();ctx.moveTo(tx(t.x+dx/dl*(R+4)),ty(t.y+dy/dl*(R+4)));ctx.lineTo(tx(t.x+dx/dl*(R+4+L)),ty(t.y+dy/dl*(R+4+L)));ctx.stroke();ctx.setLineDash([])}}
  ctx.globalAlpha=1;
  // balls
  for(const b of g.balls){if(!b.in)continue;const img=ballImage(b.id,b.q),rp=(img.width-2)/2;
    ctx.fillStyle='rgba(0,0,0,.28)';ctx.beginPath();ctx.ellipse(tx(b.x)+2*dpr,ty(b.y)+3*dpr,R*k,R*k*.9,0,0,7);ctx.fill();
    ctx.drawImage(img,tx(b.x)-rp-1,ty(b.y)-rp-1)}
  // ball in hand: a hint ring around the cue ball
  if(aiming&&g.bih&&cue.in){ctx.strokeStyle='rgba(255,209,102,.9)';ctx.lineWidth=2*dpr;ctx.setLineDash([4*dpr,4*dpr]);ctx.beginPath();ctx.arc(tx(cue.x),ty(cue.y),(R+9)*k,0,7);ctx.stroke();ctx.setLineDash([])}
  // the cue stick behind the cue ball, pulled back by the power
  ctx.globalAlpha=fade;
  if(show&&cue.in){const back=12+pull*90,len=330,ca=Math.cos(ang),sa=Math.sin(ang);
    const x1=cue.x-ca*(R+back),y1=cue.y-sa*(R+back),x2=x1-ca*len,y2=y1-sa*len;
    ctx.lineCap='round';ctx.strokeStyle='rgba(0,0,0,.35)';ctx.lineWidth=9*k;ctx.beginPath();ctx.moveTo(tx(x1)+3*dpr,ty(y1)+4*dpr);ctx.lineTo(tx(x2)+3*dpr,ty(y2)+4*dpr);ctx.stroke();
    const grd=ctx.createLinearGradient(tx(x1),ty(y1),tx(x2),ty(y2));const C=CUES[g.look&&g.look[g.turn]||0]||CUES[0];for(const [o,q] of C.g)grd.addColorStop(o,q);
    ctx.strokeStyle=grd;ctx.lineWidth=7*k;ctx.beginPath();ctx.moveTo(tx(x1),ty(y1));ctx.lineTo(tx(x2),ty(y2));ctx.stroke();
    if(C.shine){// polished metal: a bright line along the top edge, and on gold a glint that runs along it
      const at=q=>[tx(x1-ca*len*q-sa*1.5),ty(y1-sa*len*q+ca*1.5)];ctx.lineCap='butt';ctx.strokeStyle=`rgba(255,255,255,${C.shine})`;ctx.lineWidth=1.5*k;ctx.beginPath();ctx.moveTo(...at(.04));ctx.lineTo(...at(.99));ctx.stroke();
      if(C.glint&&!calm){const q=(performance.now()/2600)%1.35;if(q<1){const g2=ctx.createLinearGradient(tx(x1),ty(y1),tx(x2),ty(y2)),st=v=>Math.max(0,Math.min(1,v));g2.addColorStop(st(q-.09),'rgba(255,255,255,0)');g2.addColorStop(st(q),'rgba(255,255,255,.95)');g2.addColorStop(st(q+.09),'rgba(255,255,255,0)');
        ctx.strokeStyle=g2;ctx.lineWidth=7*k;ctx.beginPath();ctx.moveTo(tx(x1),ty(y1));ctx.lineTo(tx(x2),ty(y2));ctx.stroke()}}}}
  ctx.globalAlpha=1}
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// keeps the glint moving while a gold cue is waiting to shoot
setInterval(()=>{if(!calm&&!document.hidden&&g&&!g.over&&!g.busy&&g.look&&(CUES[g.look[g.turn]]||{}).glint)render()},50);
// ---------- online: see your opponent line up their shot ----------
// Your aim rides along in the relay's heartbeat value ("snap"), which the other side already reads on every poll,
// so it costs one small database write per poll, and only while your cue is moving.
// Format: A|round|shot|angle|pull[|cueX|cueY]. The round and shot number keep an old aim from showing on a new turn.
function poolSnapOut(t){
  if(g&&g.mode==='net'&&canAim()){const cue=g.balls.find(b=>b.id===0);
    const s='A|'+g.round+'|'+(g.aimK||0)+'|'+g.angle.toFixed(3)+'|'+g.pull.toFixed(2)+(g.bih&&cue.in?'|'+Math.round(cue.x)+'|'+Math.round(cue.y):'');
    if(s!==t.lastAim){t.lastAim=s;return s}return t.n%3===0?s:undefined}
  return t.n%3===0?'1':undefined}
const ghostLive=()=>g&&g.mode==='net'&&g.ghost&&!g.over&&!g.busy&&g.turn!==g.me;
function poolSnapIn(snap){
  if(!g||g.mode!=='net'||typeof snap!=='string'||snap.slice(0,2)!=='A|')return;
  const f=snap.split('|'),rd=+f[1],k=+f[2],a=+f[3],p=+f[4];
  if(rd!==g.round||k!==(g.aimK||0)||g.turn===g.me||g.busy||g.over||!Number.isFinite(a)||!(p>=0&&p<=1))return;
  const cx=f.length>6?+f[5]:null,cy=f.length>6?+f[6]:null,okPos=Number.isFinite(cx)&&Number.isFinite(cy)&&cx>=0&&cx<=TW&&cy>=0&&cy<=TH;
  // first update of a turn: show it where it is; after that, glide toward each new update
  if(!g.ghost||g.ghost.k!==k)g.ghost={k,a,p};
  Object.assign(g.ghost,{ta:a,tp:p,tx:okPos?cx:null,ty:okPos?cy:null});
  if(!ghostAnim){ghostAnim=true;ghostLast=performance.now();requestAnimationFrame(ghostStep)}}
let ghostAnim=false,ghostLast=0;
function ghostStep(now){
  if(!ghostLive()){ghostAnim=false;render();return}
  const gh=g.ghost,e=Math.min(1,(now-ghostLast)/1000*10);ghostLast=now;
  const da=(((gh.ta-gh.a)+Math.PI*3)%(Math.PI*2))-Math.PI,dp=gh.tp-gh.p;let moved=Math.abs(da)>1e-4||Math.abs(dp)>1e-3;
  gh.a+=da*e;gh.p+=dp*e;
  // ball in hand: slide their cue ball to where they're placing it
  if(g.bih&&gh.tx!=null){const cue=g.balls.find(b=>b.id===0);if(cue.in){const dx=gh.tx-cue.x,dy=gh.ty-cue.y;if(Math.abs(dx)+Math.abs(dy)>.3){cue.x+=dx*e;cue.y+=dy*e;moved=true}}}
  if(moved)render();requestAnimationFrame(ghostStep)}
// first thing the cue ball meets going this way: a ball, or the cushion
function guide(cue,ang){const dx=Math.cos(ang),dy=Math.sin(ang);let best=1e9,ball=null;
  for(const b of g.balls){if(!b.in||b.id===0)continue;const fx=b.x-cue.x,fy=b.y-cue.y,t=fx*dx+fy*dy;if(t<=0)continue;const perp2=fx*fx+fy*fy-t*t;if(perp2>4*R*R)continue;
    const hit=t-Math.sqrt(4*R*R-perp2);if(hit<best){best=hit;ball=b}}
  let wall=1e9;if(dx>0)wall=Math.min(wall,(TW-R-cue.x)/dx);if(dx<0)wall=Math.min(wall,(R-cue.x)/dx);if(dy>0)wall=Math.min(wall,(TH-R-cue.y)/dy);if(dy<0)wall=Math.min(wall,(R-cue.y)/dy);
  if(wall<best){best=wall;ball=null}
  const res={x:cue.x+dx*best,y:cue.y+dy*best,ball};
  if(ball){const mg=myGroupNow();res.bad=mg?(groupOf(ball.id)!==mg):(ball.id===8)}
  return res}

// ---------- players and rules ----------
// players are "A" (you against a bot; online, whoever made the match) and "B". A breaks in odd rounds.
const otherP=p=>p==='A'?'B':'A';
function newRound(){
  g.me=g.mode==='bot'||g.seat==='a'?'A':'B';
  const seed=g.mode==='net'?[...(g.link.mid+':'+g.round)].reduce((h,c)=>Math.imul(h^c.charCodeAt(0),16777619)>>>0,2166136261):null;
  Object.assign(g,{balls:rack(seed),turn:g.round%2===1?'A':'B',groups:{A:null,B:null},bih:true,kitchen:true,isBreak:true,over:false,busy:false,myRe:false,oppRe:false,angle:-Math.PI/2,pull:0,seq:0,aimK:0,ghost:null,run:null,fouls:{A:0,B:0}});
  g.look=g.look||{};if(g.look[g.me]==null){g.look[g.me]=myCue();if(g.mode==='net')g.link.send({t:'look',c:g.look[g.me]})}
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  $('mkme').innerHTML='<circle cx="50" cy="50" r="40" fill="#f7f4ec"/>';$('mkopp').innerHTML='<circle cx="50" cy="50" r="40" fill="#f7f4ec"/>';
  sizeTable();startTurn()}
const canAim=()=>g&&!g.over&&!g.busy&&g.turn===g.me;
const myGroupNow=()=>{const gp=g.groups[g.turn];if(!gp)return null;return cleared(g.turn)?'eight':gp};
const cleared=p=>{const gp=g.groups[p];if(!gp)return false;return !g.balls.some(b=>b.in&&groupOf(b.id)===gp)};
function startTurn(){
  if(g.bih){const cue=g.balls.find(b=>b.id===0);if(!cue.in){cue.in=true;cue.q=[1,0,0,0];placeFree(cue,TW/2,TH*.75)}}
  paintStatus();render();if(g.mode==='bot'&&g.turn!==g.me)botTurn()}
function placeFree(cue,x,y){cue.x=x;cue.y=y;for(let k=0;k<200&&!spotOK(x,y);k++){x=TW/2+(Math.random()-.5)*TW*.8;y=g.kitchen?TH*.75+Math.random()*TH*.2:Math.random()*TH*.9+TH*.05}cue.x=x;cue.y=y}
function spotOK(x,y){if(x<R||x>TW-R||y<R||y>TH-R)return false;if(g.kitchen&&y<TH*.75)return false;return !g.balls.some(b=>b.in&&b.id!==0&&Math.hypot(b.x-x,b.y-y)<2*R+1)}
function grpHTML(p){const gp=g.groups[p];if(!gp)return '';const ids=gp==='solid'?[1,2,3,4,5,6,7]:[9,10,11,12,13,14,15];
  const left=ids.filter(id=>g.balls.find(b=>b.id===id).in);if(!left.length)return `<span class="grp"><i style="background:#1b1b1b"></i></span>`;
  return `<span class="grp">${left.map(id=>`<i class="${id>8?'st':''}" style="background:${colorOfBall(id)}"></i>`).join('')}</span>`}
function paintStatus(){
  $('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;const op=otherP(g.me);
  $('smme').innerHTML=g.groups[g.me]?grpHTML(g.me):(g.isBreak?'':'Table open');$('smopp').innerHTML=g.groups[op]?grpHTML(op):'';
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  if(g.over)return;const st=$('status');st.className='status';const mine=g.turn===g.me;
  st.textContent=mine?(g.isBreak?'Your break':'Your shot'):(g.mode==='bot'?'Bot is lining up…':g.oppName+"'s shot");
  if(mine&&!g.note)$('substatus').textContent=g.bih?(g.kitchen?'Drag the cue ball anywhere below the line, then shoot.':'Ball in hand: drag the cue ball anywhere.'):(cleared(g.me)?'Pot the 8 to win.':'');
  if(g.note){$('substatus').textContent=g.note;g.note=''}
  $('power').classList.toggle('off',!canAim());$('spinbtn').classList.toggle('off',!canAim());if(!canAim())closeSpin(true)}
// the rules, from what happened in the shot
// wasCleared: whether p was already on the 8 before this shot (worked out before the balls move)
function judge(p,ev,wasCleared){
  const grp=g.groups[p],pot=ev.potted,scratch=pot.includes(0),eight=pot.includes(8);
  let foul=false,why='';
  if(scratch){foul=true;why='Scratch!'}
  else if(ev.first==null){foul=true;why='No ball was hit.'}
  else if(grp&&!wasCleared&&groupOf(ev.first)!==grp){foul=true;why='Hit the wrong ball first.'}
  else if(grp&&wasCleared&&ev.first!==8){foul=true;why='You had to hit the 8 first.'}
  else if(!grp&&ev.first===8&&!g.isBreak){foul=true;why='Hit the 8 first.'}
  else if(!pot.length&&!ev.railAfter){foul=true;why='No ball reached a cushion.'}
  ev.foul=foul;
  if(eight){
    if(g.isBreak){const e=g.balls.find(b=>b.id===8);e.in=true;e.x=TW/2;e.y=TH*.25;e.q=randQ();g.note='The 8 went down on the break and was put back.'}
    else{const win=wasCleared&&!foul;return {end:win?p:otherP(p),why:win?'Potted the 8!':(scratch?'Scratched on the 8.':!wasCleared?'Potted the 8 too early.':'Fouled while potting the 8.')}}}
  // first ball potted on an open table decides the groups
  if(!g.groups.A&&!g.isBreak&&!foul){const f=pot.find(id=>id!==0&&id!==8);if(f!=null){const gp=groupOf(f);g.groups[p]=gp;g.groups[otherP(p)]=gp==='solid'?'stripe':'solid';g.note=(p===g.me?'You are ':(g.mode==='bot'?'The bot is ':g.oppName+' is '))+(gp==='solid'?'solids':'stripes')+'.'}}
  const mineDown=pot.some(id=>id!==0&&id!==8&&(g.groups[p]?groupOf(id)===g.groups[p]:true));
  if(foul){g.note=(why+' '+(otherP(p)===g.me?'Ball in hand for you.':'Ball in hand for '+(g.mode==='bot'?'the bot':g.oppName)+'.')).trim();return {next:otherP(p),bih:true}}
  return {next:mineDown?p:otherP(p),bih:false}}
// for achievements. Fouls never count. The break only counts for its own achievement and toward the balls made in a turn.
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('pool',k,v)}
function feats(p,ev,r,brk){
  if(ev.foul){g.fouls=g.fouls||{A:0,B:0};g.fouls[p]++}
  const won=r.end===p,own=ev.foul?[]:ev.potted.filter(id=>id===8?won:id>0&&(!g.groups[p]||groupOf(id)===g.groups[p]));
  const run=g.run&&g.run.p===p?g.run:{p,ids:[]};
  if(!ev.foul)run.ids.push(...ev.potted.filter(id=>id===8?won:id>0));
  // the balls made this turn that are this player's (all of them until the groups are decided)
  const made=run.ids.filter(id=>id===8||!g.groups[p]||groupOf(id)===g.groups[p]).length;
  g.run=!r.end&&r.next===p?run:null;
  if(p!==g.me)return;
  if(brk){if(own.length)reach('break',1)}
  else{const o=new Set(own);if((ev.combo||[]).some(id=>o.has(id)))reach('combo',1);if((ev.bank||[]).some(id=>o.has(id)))reach('bank',1);if(own.length>1)reach('shot',own.length)}
  if(made>=4)reach('turn',made);
  if(r.end===g.me&&!(g.fouls&&g.fouls[g.me]))reach('clean',1);
  if(won&&made>=8)reach('run',1)}
// play a shot: run it, animate it, then apply the rules
function shoot(p,shot,final){
  if(g.busy)return;g.busy=true;g.aimK=(g.aimK||0)+1;g.ghost=null;const onEight=cleared(p),cue=g.balls.find(b=>b.id===0);if(shot.cx!=null){cue.x=shot.cx;cue.y=shot.cy}
  const res=simulate(g.balls,shot.a,shot.p*(g.isBreak?BREAK_BOOST:1),true,{x:shot.sx||0,y:shot.sy||0});const gg=g;let f=0;blip(180+shot.p*200,.08,'triangle',.08);
  const tick=()=>{if(g!==gg)return;if(f<res.frames.length){const fr=res.frames[f];g.balls.forEach((b,i)=>{b.x=fr[i][0];b.y=fr[i][1];b.in=!!fr[i][2];b.q=fr[i].slice(3)});f+=1;render();requestAnimationFrame(tick);return}
    // online, the shooter's result is the one that counts (the two screens can differ by a hair)
    const out=final||res;g.balls=cloneBalls(out.balls);const ev=out.ev;
    for(const id of ev.potted)if(id!==0)blip(300+id*30,.1,'sine',.06);
    const r=judge(p,ev,onEight);feats(p,ev,r,g.isBreak);g.isBreak=false;g.kitchen=false;g.busy=false;
    if(r.end){render();endRound(r.end,r.why);paintStatus();return}
    g.turn=r.next;g.bih=r.bih;g.pull=0;startTurn()};
  requestAnimationFrame(tick);return res}

// ---------- your controls: drag on the table to swing the cue (or move the cue ball), drag the power meter on the left to shoot ----------
let drag=null;
// how far the cue turns for a finger move around the cue ball (1 = follows your finger exactly)
const AIM_SENS=.7;
function tablePt(e){const r=cv.getBoundingClientRect();return [(e.clientX-r.left)/S-RAIL,(e.clientY-r.top)/S-RAIL]}
cv.addEventListener('pointerdown',e=>{if(!canAim())return;const [x,y]=tablePt(e),cue=g.balls.find(b=>b.id===0);
  drag={mode:g.bih&&Math.hypot(x-cue.x,y-cue.y)<R*3?'place':'aim',a0:null};cv.setPointerCapture(e.pointerId);move(e)});
cv.addEventListener('pointermove',e=>{if(drag)move(e)});
cv.addEventListener('pointerup',()=>{drag=null});cv.addEventListener('pointercancel',()=>{drag=null});
function move(e){const [x,y]=tablePt(e),cue=g.balls.find(b=>b.id===0);
  if(drag.mode==='place'){const nx=Math.max(R,Math.min(TW-R,x)),ny=Math.max(g.kitchen?TH*.75:R,Math.min(TH-R,y));if(spotOK(nx,ny)){cue.x=nx;cue.y=ny}}
  else if(Math.hypot(x-cue.x,y-cue.y)>R*3){const a=Math.atan2(y-cue.y,x-cue.x);
    // relative: the stick swings by however far your finger moves around the cue ball, it never jumps to your finger
    if(drag.a0!=null)g.angle+=AIM_SENS*((((a-drag.a0)+Math.PI*3)%(Math.PI*2))-Math.PI);drag.a0=a}
  render()}
// power: drag the cue down, let go to shoot
const pw=$('power');let pdrag=null;
pw.addEventListener('pointerdown',e=>{if(!canAim())return;pdrag={y0:e.clientY};pw.setPointerCapture(e.pointerId)});
pw.addEventListener('pointermove',e=>{if(!pdrag)return;const h=pw.clientHeight*.55;g.pull=Math.max(0,Math.min(1,(e.clientY-pdrag.y0)/h));paintPower();render()});
pw.addEventListener('pointerup',()=>{if(!pdrag)return;pdrag=null;const p=g.pull;g.pull=0;paintPower();if(p<.04){render();return}myShot(p)});
pw.addEventListener('pointercancel',()=>{pdrag=null;g.pull=0;paintPower();render()});
pw.addEventListener('keydown',e=>{if(!canAim())return;if(e.key==='ArrowDown'){g.pull=Math.min(1,g.pull+.05);paintPower();render()}else if(e.key==='ArrowUp'){g.pull=Math.max(0,g.pull-.05);paintPower();render()}
  else if(e.key==='Enter'||e.key===' '){e.preventDefault();const p=g.pull;g.pull=0;paintPower();if(p>.03)myShot(p)}else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){g.angle+=(e.key==='ArrowLeft'?-1:1)*.01;render()}});
function paintPower(){const p=g?g.pull:0,l=$('plbl');$('pfill').style.top=p*100+'%';l.textContent=p>0?Math.round(p*100)+'%':'POWER';l.classList.toggle('on',p>0);pw.setAttribute('aria-valuenow',Math.round(p*100))}
// ---------- spin: tap the small ball, drag the red dot on the big one, tap outside to lock it in ----------
const spin={x:0,y:0},SPIN_MAX=.7;// the dot can go 70% of the way to the edge
const sbtn=$('spinbtn'),sov=$('spinov'),big=$('bigball');let spinOpen=false,spinDrag=false;
function placeDot(el,max){el.style.left=(50+spin.x*max*50)+'%';el.style.top=(50-spin.y*max*50)+'%'}
function paintSpin(){placeDot($('spindot'),SPIN_MAX);placeDot($('bigdot'),SPIN_MAX)}
// the big ball grows out of the small one and shrinks back into it
function flipFrom(){const a=sbtn.getBoundingClientRect(),b=big.getBoundingClientRect();return `translate(${a.left-b.left}px,${a.top-b.top}px) scale(${a.width/b.width})`}
function openSpin(){if(!canAim()||spinOpen)return;spinOpen=true;paintSpin();sov.hidden=false;big.style.transition='none';big.style.transform=flipFrom();sbtn.style.visibility='hidden';
  big.getBoundingClientRect();requestAnimationFrame(()=>{big.style.transition='transform .28s cubic-bezier(.2,.8,.2,1)';big.style.transform='none';sov.classList.add('show');big.focus()})}
function closeSpin(now){if(!spinOpen)return;spinOpen=false;spinDrag=false;paintSpin();
  if(now){sov.hidden=true;sov.classList.remove('show');sbtn.style.visibility='';return}
  big.style.transition='transform .25s cubic-bezier(.4,0,.6,1)';big.style.transform=flipFrom();sov.classList.remove('show');
  setTimeout(()=>{if(spinOpen)return;sov.hidden=true;sbtn.style.visibility=''},260)}
function spinAt(e){const r=big.getBoundingClientRect(),rad=r.width/2*SPIN_MAX;let x=(e.clientX-r.left-r.width/2)/rad,y=-(e.clientY-r.top-r.height/2)/rad;const d=Math.hypot(x,y);if(d>1){x/=d;y/=d}
  spin.x=Math.abs(x)<.04?0:x;spin.y=Math.abs(y)<.04?0:y;paintSpin()}
sbtn.addEventListener('click',openSpin);
big.addEventListener('pointerdown',e=>{e.stopPropagation();spinDrag=true;big.setPointerCapture(e.pointerId);spinAt(e)});
big.addEventListener('pointermove',e=>{if(spinDrag)spinAt(e)});
big.addEventListener('pointerup',()=>{spinDrag=false});big.addEventListener('pointercancel',()=>{spinDrag=false});
sov.addEventListener('pointerdown',e=>{if(e.target===sov)closeSpin()});
big.addEventListener('keydown',e=>{const k={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];
  if(k){e.preventDefault();let x=spin.x+k[0],y=spin.y+k[1];const d=Math.hypot(x,y);if(d>1){x/=d;y/=d}spin.x=x;spin.y=y;paintSpin()}else if(e.key==='Escape'||e.key==='Enter'||e.key===' '){e.preventDefault();closeSpin();sbtn.focus()}});
paintSpin();
function myShot(power){closeSpin(true);const cue=g.balls.find(b=>b.id===0),shot={a:g.angle,p:power};if(g.bih){shot.cx=cue.x;shot.cy=cue.y}
  const r3=v=>Math.round(v*1000)/1000;if(spin.x||spin.y){shot.sx=r3(spin.x);shot.sy=r3(spin.y)}spin.x=spin.y=0;paintSpin();
  const res=shoot(g.me,shot);
  // the result goes along, rounded to keep the message small
  const r2=v=>Math.round(v*100)/100,r4=v=>Math.round(v*1e4)/1e4;
  if(g.mode==='net'&&res)g.link.send({t:'move',r:g.round,m:{shot,final:{balls:res.balls.map(b=>({id:b.id,x:r2(b.x),y:r2(b.y),in:b.in,q:b.q.map(r4)})),ev:res.ev}}})}
function theirMove(m){if(!g||g.over||g.turn===g.me||!m||!m.shot||!m.final)return;
  const s=m.shot;if(!(Number.isFinite(s.a)&&s.p>0&&s.p<=1))return;for(const k of ['sx','sy'])if(s[k]!=null&&!(Math.abs(s[k])<=1))delete s[k];shoot(g.turn,s,m.final)}

// rejoin: redraw the table from g; your own shot is replayed from its saved result
function restoreView(){$('mkme').innerHTML='<circle cx="50" cy="50" r="40" fill="#f7f4ec"/>';$('mkopp').innerHTML='<circle cx="50" cy="50" r="40" fill="#f7f4ec"/>';
  g.ghost=null;g.pull=0;sizeTable();paintStatus();render()}
function replayOwn(mv){if(mv&&mv.shot&&mv.final)shoot(g.me,mv.shot,mv.final)}
// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(!g.over&&g.turn!==g.me)botTurn()}

// ---------- bots ----------
// The bot looks for straight pots: a clear line from the cue ball to the spot behind its ball, and from its ball to a pocket.
// Hard tries its best few shots in the physics first and places the cue ball well; Easy aims loosely and doesn't check.
function clearLine(x1,y1,x2,y2,skip,balls){const dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy);if(!L)return true;
  for(const b of balls){if(!b.in||skip.includes(b.id))continue;const t=((b.x-x1)*dx+(b.y-y1)*dy)/(L*L);if(t<0||t>1)continue;if(Math.hypot(b.x-(x1+t*dx),b.y-(y1+t*dy))<2*R-.5)return false}return true}
const POCKET_AIM=[[4,4],[TW-4,4],[-2,TH/2],[TW+2,TH/2],[4,TH-4],[TW-4,TH-4]];
function candidates(p,cue,balls){const grp=g.groups[p],out=[];const done=grp&&!balls.some(b=>b.in&&groupOf(b.id)===grp);
  const targets=balls.filter(b=>b.in&&b.id!==0&&(done?b.id===8:grp?groupOf(b.id)===grp:b.id!==8));
  for(const t of targets)for(const [px,py] of POCKET_AIM){const dx=px-t.x,dy=py-t.y,dl=Math.hypot(dx,dy),ux=dx/dl,uy=dy/dl;
    const gx=t.x-ux*2*R,gy=t.y-uy*2*R;const cx=gx-cue.x,cy=gy-cue.y,cl=Math.hypot(cx,cy);if(cl<1)continue;
    const cut=Math.acos(Math.max(-1,Math.min(1,(cx*ux+cy*uy)/cl)));if(cut>1.32)continue;
    if(!clearLine(cue.x,cue.y,gx,gy,[0,t.id],balls)||!clearLine(t.x,t.y,px,py,[t.id],balls))continue;
    // speed the object ball needs to reach the pocket, what the cue ball needs to give it that, and what it needs at the start
    const vo=speedFor(dl+60,0),vc=vo/(Math.max(.25,Math.cos(cut))*(1+BALL_E)/2),v0=speedFor(cl,vc);
    const power=Math.min(1,Math.max(.22,v0*1.4/MAXV));
    out.push({a:Math.atan2(cy,cx),p:power,score:cut*2+cl/600+dl/500,t:t.id})}
  return out.sort((a,b)=>a.score-b.score)}
function botPlace(p){const cue=g.balls.find(b=>b.id===0);
  if(g.level!=='easy'){let best=null;for(let k=0;k<60;k++){const x=R+Math.random()*(TW-2*R),y=g.kitchen?TH*.75+Math.random()*(TH*.25-R):R+Math.random()*(TH-2*R);if(!spotOK(x,y))continue;
      cue.x=x;cue.y=y;const c=candidates(p,cue,g.balls)[0];if(c&&(!best||c.score<best.score))best={x,y,score:c.score}}
    if(best){cue.x=best.x;cue.y=best.y;return}}
  placeFree(cue,TW/2+(Math.random()-.5)*200,g.kitchen?TH*.8:TH*.6)}
function botShot(p){const cue=g.balls.find(b=>b.id===0);
  if(g.isBreak)return {a:-Math.PI/2+(Math.random()-.5)*.03,p:.9+Math.random()*.1};
  const noise={easy:.05,normal:.018,hard:.006}[g.level];let cs=candidates(p,cue,g.balls);
  if(g.level==='hard'&&cs.length){let pick=null;for(const c of cs.slice(0,6)){const r=simulate(g.balls,c.a,c.p,false);const ev=r.ev,grp=g.groups[p];
      const ok=ev.potted.includes(c.t)&&!ev.potted.includes(0)&&!(ev.potted.includes(8)&&c.t!==8);if(ok){pick=c;break}}if(pick)cs=[pick,...cs]}
  if(g.level==='easy'&&cs.length>1&&Math.random()<.4)cs=[cs[Math.random()*cs.length|0]];
  let s=cs[0];
  if(!s){// no clear pot: roll toward the nearest ball of ours so it isn't a foul
    const grp=g.groups[p],done=grp&&!g.balls.some(b=>b.in&&groupOf(b.id)===grp);
    const ts=g.balls.filter(b=>b.in&&b.id!==0&&(done?b.id===8:grp?groupOf(b.id)===grp:b.id!==8)).sort((a,b)=>Math.hypot(a.x-cue.x,a.y-cue.y)-Math.hypot(b.x-cue.x,b.y-cue.y));
    const t=ts.find(t=>clearLine(cue.x,cue.y,t.x,t.y,[0,t.id],g.balls))||ts[0];s={a:t?Math.atan2(t.y-cue.y,t.x-cue.x):Math.random()*6.28,p:.45}}
  return {a:s.a+(Math.random()-.5)*2*noise,p:Math.min(1,s.p*(1+(Math.random()-.5)*noise*3))}}
function botTurn(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.turn===g.me)return;
  const p=g.turn;if(g.bih)botPlace(p);const s=botShot(p);
  // show it lining up the shot for a moment
  let k=0;const from=g.angle,to=s.a,steps=24;const turn=()=>{if(g!==gg)return;k++;g.angle=from+(((to-from+Math.PI*3)%(Math.PI*2))-Math.PI)*Math.min(1,k/steps);g.pull=k>steps?Math.min(s.p,(k-steps)/14*s.p):0;
    render();if(k<steps+16){setTimeout(turn,30);return}g.botAim=false;g.pull=0;g.angle=to;shoot(p,{a:to,p:s.p})};
  g.botAim=true;turn()},700)}
// local tests only
if(location.hostname==='localhost'&&/[?&]pooltest/.test(location.search))window.__pool={g:()=>g,simulate,shoot,render,myShot,startTurn};
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="14" y="6" width="36" height="52" rx="6" fill="#5a3820"/><rect x="18" y="10" width="28" height="44" rx="2" fill="#238553"/><g fill="#0b0b0b"><circle cx="18" cy="10" r="3"/><circle cx="46" cy="10" r="3"/><circle cx="18" cy="54" r="3"/><circle cx="46" cy="54" r="3"/><circle cx="17" cy="32" r="2.6"/><circle cx="47" cy="32" r="2.6"/></g><circle cx="32" cy="22" r="5" fill="#1b1b1b"/><circle cx="32" cy="21" r="2" fill="#fff"/><circle cx="26" cy="27" r="4.6" fill="#f5c542"/><circle cx="38" cy="27" r="4.6" fill="#e5484d"/><circle cx="32" cy="44" r="4.6" fill="#f7f4ec"/></svg>'''

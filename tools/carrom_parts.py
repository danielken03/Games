import board_common as C

CSS = C.CSS + r'''
main{max-width:560px}
.cwrap{display:flex;justify-content:center;margin:0 auto;touch-action:none;user-select:none;-webkit-user-select:none}
#board{display:block;touch-action:none;border-radius:16px}
.boards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.boards button{display:flex;flex-direction:column;align-items:center;gap:8px;padding:12px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font-weight:700;cursor:pointer}
.boards button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}.boards canvas{width:96px;height:96px;border-radius:8px;display:block}
.cnt{display:inline-flex;align-items:center;gap:4px}
.cnt i{width:10px;height:10px;border-radius:50%;display:inline-block;box-shadow:inset 0 0 0 1.5px rgba(0,0,0,.35)}
'''

# only what's unlocked shows up (owner's rule), so the panel is hidden for a new player
BOARD_PANEL = r'''    <div class="panel" id="boardpanel" hidden>
      <h2>Board</h2>
      <div class="boards" id="boardpick" role="radiogroup" aria-label="Board"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="cwrap" id="cwrap"><canvas id="board" aria-label="Carrom board"></canvas></div>
''' + C.GAME_BOTTOM

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>Sink all of your coins while making sure to cover the queen to win. At the start of each turn, drag the striker left or right along your baseline. Touch anywhere else on the board and pull back like a slingshot to aim and adjust your power. The line shows where the striker goes and which coin it hits. Let go to flick the striker, and if you sink one of your coins in any pocket you can go again. Drag your finger back to the starting point to cancel your shot. The queen (red coin) can go in any time, but you must cover it by pocketing one of your own coins on the same shot or the next one. If you don't, the queen goes back to the middle. If you pocket the striker, your turn ends and one of your pocketed coins comes back to the middle. Pocket all 9 of your coins to win, but the queen has to be covered first. If your last coin goes in before that, it comes back.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
const KEY='carrom';
// ----- board and physics in board units: the playing surface is 740 x 740, close to a real board in mm -----
const W=740,RAIL=56,CR=15.9,SR=20.6,PR=22.5;
const POCKETS=[[PR,PR],[W-PR,PR],[PR,W-PR],[W-PR,W-PR]];
const BASE_IN=102,BASE_GAP=31.8,BX0=135,BX1=W-135;
const baseY=p=>p==='A'?W-(BASE_IN+BASE_GAP/2):BASE_IN+BASE_GAP/2;
const FRICTION=430,COIN_E=.9,WALL_E=.66,MAXV=2300,M_COIN=1,M_STRIKER=2.6;
const COLOR={w:'#efe4cc',b:'#2b2522',q:'#c8323a',s:'#f4f1ea'};
const colorOf=p=>p==='A'?'w':'b',otherP=p=>p==='A'?'B':'A';
const rad=b=>b.k==='s'?SR:CR,mass=b=>b.k==='s'?M_STRIKER:M_COIN;
// the classic starting circle: queen in the middle, a ring of 6, then a ring of 12, colours alternating
function setup(){const ps=[{id:0,k:'s',x:W/2,y:baseY('A'),in:false}];let id=1;const add=(k,x,y)=>ps.push({id:id++,k,x,y,in:true});
  add('q',W/2,W/2);const d=2*CR+.4;
  for(let i=0;i<6;i++){const a=i*Math.PI/3-Math.PI/2;add(i%2?'b':'w',W/2+Math.cos(a)*d,W/2+Math.sin(a)*d)}
  for(let i=0;i<6;i++){const a=i*Math.PI/3-Math.PI/2;add(i%2?'w':'b',W/2+Math.cos(a)*2*d,W/2+Math.sin(a)*2*d);
    const a2=a+Math.PI/6;add(i%2?'b':'w',W/2+Math.cos(a2)*Math.sqrt(3)*d,W/2+Math.sin(a2)*Math.sqrt(3)*d)}
  return ps}
const clone=ps=>ps.map(b=>({...b}));
// run a shot to the end; rec records frames for the animation
function simulate(pieces,sx,ang,power,p,rec){
  const ps=clone(pieces).map(b=>({...b,vx:0,vy:0}));const st=ps[0];st.in=true;st.x=sx;st.y=baseY(p);
  const sp=power*MAXV;st.vx=Math.cos(ang)*sp;st.vy=Math.sin(ang)*sp;
  const ev={potted:[],hit:false},frames=[];const dt=1/240;
  for(let step=0;step<240*20;step++){let moving=false;
    for(const b of ps){if(!b.in)continue;const v=Math.hypot(b.vx,b.vy);if(v<1){b.vx=b.vy=0;continue}moving=true;
      const nv=Math.max(0,v-FRICTION*dt);b.vx*=nv/v;b.vy*=nv/v;b.x+=b.vx*dt;b.y+=b.vy*dt}
    for(let i=0;i<ps.length;i++){const a=ps[i];if(!a.in)continue;for(let j=i+1;j<ps.length;j++){const c=ps[j];if(!c.in)continue;
      const rr=rad(a)+rad(c),dx=c.x-a.x,dy=c.y-a.y,d2=dx*dx+dy*dy;if(d2>=rr*rr||d2===0)continue;const d=Math.sqrt(d2),nx=dx/d,ny=dy/d;
      const ma=mass(a),mc=mass(c),ov=rr-d;a.x-=nx*ov*mc/(ma+mc);a.y-=ny*ov*mc/(ma+mc);c.x+=nx*ov*ma/(ma+mc);c.y+=ny*ov*ma/(ma+mc);
      const rv=(a.vx-c.vx)*nx+(a.vy-c.vy)*ny;if(rv>0){const jn=rv*(1+COIN_E)/(1/ma+1/mc);a.vx-=jn*nx/ma;a.vy-=jn*ny/ma;c.vx+=jn*nx/mc;c.vy+=jn*ny/mc;if(a.k==='s'||c.k==='s')ev.hit=true}}}
    for(const b of ps){if(!b.in)continue;const r=rad(b);
      for(const [px,py] of POCKETS)if(Math.hypot(b.x-px,b.y-py)<PR-(b.k==='s'?2:0)){b.in=false;b.vx=b.vy=0;b.pocket=[px,py];ev.potted.push(b.id);break}
      if(!b.in)continue;
      if(b.x<r){b.x=r;if(b.vx<0)b.vx=-b.vx*WALL_E}if(b.x>W-r){b.x=W-r;if(b.vx>0)b.vx=-b.vx*WALL_E}
      if(b.y<r){b.y=r;if(b.vy<0)b.vy=-b.vy*WALL_E}if(b.y>W-r){b.y=W-r;if(b.vy>0)b.vy=-b.vy*WALL_E}}
    if(rec&&step%4===0)frames.push(ps.map(b=>[b.x,b.y,b.in?1:0]));
    if(!moving&&step>4)break}
  if(rec)frames.push(ps.map(b=>[b.x,b.y,b.in?1:0]));
  return {pieces:ps.map(b=>({id:b.id,k:b.k,x:b.x,y:b.y,in:b.in})),ev,frames}}

// ----- drawing -----
const cv=$('board'),ctx=cv.getContext('2d');let S=1,dpr=1,bgCanvas=null;
function sizeBoard(){const avail=Math.min(innerWidth-32,560),availH=Math.max(320,innerHeight-230);const T=W+2*RAIL;S=Math.min(avail,availH)/T;dpr=Math.min(3,window.devicePixelRatio||1);
  cv.style.width=T*S+'px';cv.style.height=T*S+'px';cv.width=Math.round(T*S*dpr);cv.height=Math.round(T*S*dpr);bgCanvas=null}
addEventListener('resize',()=>{if(g){sizeBoard();render()}});
// you always sit at the bottom: player B sees the board turned around
const flipV=()=>g&&g.me==='B';
const vx=(x,y)=>((flipV()?W-x:x)+RAIL)*S*dpr,vy=(x,y)=>((flipV()?W-y:y)+RAIL)*S*dpr;
// boards: Wood is free, Midnight (black with white lines) comes with an achievement (UNLOCK in /ach.js) and only shows once unlocked. Each player sees their own
const BOARDS={wood:'Wood',midnight:'Midnight'};
const boardOpen=k=>k==='wood'||!!(window.ACH&&ACH.UNLOCK.carboard&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK.carboard[k]]);
let boardSaved='wood',bdNow='wood';try{boardSaved=localStorage.getItem('carrom-board')||'wood'}catch(e){}
const myBoard=()=>BOARDS[boardSaved]&&boardOpen(boardSaved)?boardSaved:'wood';
function paintBoards(){const t=myBoard(),have=Object.keys(BOARDS).filter(boardOpen);if(t!==bdNow){bdNow=t;bgCanvas=null}$('boardpanel').hidden=have.length<2;if(have.length<2)return;
  $('boardpick').innerHTML=have.map(k=>`<button type="button" role="radio" data-b="${k}" aria-checked="${k===t}"><canvas width="288" height="288"></canvas><span>${BOARDS[k]}</span></button>`).join('');
  // the small pictures are the real boards, drawn small
  const keep=[S,dpr,bdNow,ctx,cv.width,cv.height];
  for(const b of $('boardpick').querySelectorAll('button')){const c=b.querySelector('canvas');dpr=2;S=144/(W+2*RAIL);bdNow=b.dataset.b;const im=drawBg(288);c.getContext('2d').drawImage(im,0,0,288,288)}
  [S,dpr,bdNow]=keep}
$('boardpick').onclick=e=>{const b=e.target.closest('[data-b]');if(!b)return;boardSaved=b.dataset.b;try{localStorage.setItem('carrom-board',boardSaved)}catch(x){}paintBoards();const n=$('boardpick').querySelector(`[data-b="${boardSaved}"]`);if(n)n.focus()};
function drawBg(size){const c=document.createElement('canvas');c.width=size||cv.width;c.height=size||cv.height;const x=c.getContext('2d'),k=S*dpr,T=(W+2*RAIL)*k,N=bdNow==='midnight';
  // frame: dark wood
  const fr=x.createLinearGradient(0,0,T,T);fr.addColorStop(0,'#4f2f18');fr.addColorStop(.5,'#5f3a1f');fr.addColorStop(1,'#43280f');
  x.fillStyle=fr;x.beginPath();x.roundRect(0,0,T,T,16*dpr);x.fill();
  if(N){x.fillStyle='#000';x.beginPath();x.roundRect(0,0,T,T,16*dpr);x.fill()}
  x.strokeStyle=N?'#e9e9e9':'rgba(255,255,255,.07)';x.lineWidth=(N?1.6:2)*dpr;x.beginPath();x.roundRect(6*dpr,6*dpr,T-12*dpr,T-12*dpr,12*dpr);x.stroke();
  // playing surface: light wood with a little grain (always the same grain)
  const o=RAIL*k,s=W*k;const sf=x.createLinearGradient(o,o,o+s,o+s);sf.addColorStop(0,'#ecd3a1');sf.addColorStop(1,'#dcb87d');x.fillStyle=sf;x.fillRect(o,o,s,s);
  if(N){x.fillStyle='#000';x.fillRect(o,o,s,s)}
  let seed=7;const r=()=>(seed=(seed*16807)%2147483647)/2147483647;
  x.save();x.beginPath();x.rect(o,o,s,s);x.clip();
  if(!N)for(let i=0;i<70;i++){const yy=o+r()*s;x.strokeStyle=`rgba(120,80,35,${.05+r()*.07})`;x.lineWidth=(.6+r()*1.4)*dpr;x.beginPath();x.moveTo(o,yy);
    x.bezierCurveTo(o+s*.3,yy+(r()-.5)*14*k,o+s*.7,yy+(r()-.5)*14*k,o+s,yy+(r()-.5)*8*k);x.stroke()}
  x.restore();
  x.strokeStyle=N?'#e9e9e9':'rgba(0,0,0,.35)';x.lineWidth=(N?1.6:3)*dpr;x.strokeRect(o,o,s,s);
  const P=(px,py)=>[o+px*k,o+py*k];const line=N?'#e9e9e9':'#1d1712',red=N?'#d5343c':'#b8312b';
  // pockets
  for(const [px,py] of POCKETS){const [a,b]=P(px,py);x.fillStyle='#121212';x.beginPath();x.arc(a,b,PR*k,0,7);x.fill();x.strokeStyle=N?'#e9e9e9':'#2c1b0d';x.lineWidth=(N?1.6:2.5)*dpr;x.stroke()}
  // baselines on all four sides: two lines with a red circle at each end
  x.lineWidth=1.6*dpr;
  for(let side=0;side<4;side++){x.save();x.translate(o+s/2,o+s/2);x.rotate(side*Math.PI/2);x.translate(-s/2,-s/2);
    const y1=(W-BASE_IN)*k,y2=(W-BASE_IN-BASE_GAP)*k,xa=BX0*k,xb=BX1*k,cr=BASE_GAP/2*k;
    x.strokeStyle=line;x.beginPath();x.moveTo(xa,y1);x.lineTo(xb,y1);x.moveTo(xa,y2);x.lineTo(xb,y2);x.stroke();
    for(const cx of [xa,xb]){x.fillStyle=red;x.beginPath();x.arc(cx,(y1+y2)/2,cr,0,7);x.fill();x.strokeStyle=line;x.stroke();
      x.fillStyle=N?'#000':'#ecd3a1';x.beginPath();x.arc(cx,(y1+y2)/2,cr*.35,0,7);x.fill()}
    // the corner arrow, pointing from the pocket toward the middle
    const a0=60*k,a1=232*k;x.beginPath();x.moveTo(a0,s-a0);x.lineTo(a1,s-a1);x.stroke();
    x.beginPath();x.moveTo(a1,s-a1);x.lineTo(a1-10*k,s-a1+2*k);x.moveTo(a1,s-a1);x.lineTo(a1-2*k,s-a1+10*k);x.stroke();
    x.beginPath();x.arc(a1-14*k,s-a1+14*k,22*k,-Math.PI*.95,Math.PI*.45);x.stroke();
    x.restore()}
  // the middle: a circle and an eight-point star
  const [mx,my]=P(W/2,W/2);x.strokeStyle=line;x.lineWidth=1.6*dpr;x.beginPath();x.arc(mx,my,85*k,0,7);x.stroke();x.beginPath();x.arc(mx,my,80*k,0,7);x.stroke();
  x.beginPath();for(let i=0;i<16;i++){const a=i*Math.PI/8-Math.PI/2,rr=(i%2?28:74)*k;x.lineTo(mx+Math.cos(a)*rr,my+Math.sin(a)*rr)}x.closePath();
  x.fillStyle=red;x.fill();x.stroke();
  x.beginPath();for(let i=0;i<16;i++){const a=i*Math.PI/8-Math.PI/2+Math.PI/8,rr=(i%2?20:46)*k;x.lineTo(mx+Math.cos(a)*rr,my+Math.sin(a)*rr)}x.closePath();
  x.fillStyle=N?'#000':'#1d1712';x.fill();if(N){x.strokeStyle=line;x.stroke()}
  x.fillStyle=red;x.beginPath();x.arc(mx,my,CR*k,0,7);x.fill();x.stroke();
  return c}
function drawPiece(b,ghost){const k=S*dpr,r=rad(b)*k,X=vx(b.x,b.y),Y=vy(b.x,b.y);
  if(!ghost){ctx.fillStyle='rgba(0,0,0,.3)';ctx.beginPath();ctx.arc(X+1.6*dpr,Y+2.4*dpr,r,0,7);ctx.fill()}
  const base=COLOR[b.k];const gr=ctx.createRadialGradient(X-r*.35,Y-r*.4,r*.1,X,Y,r);
  gr.addColorStop(0,b.k==='b'?'#4a423d':b.k==='q'?'#e2575e':'#ffffff');gr.addColorStop(1,base);
  ctx.globalAlpha=ghost?.45:1;ctx.fillStyle=gr;ctx.beginPath();ctx.arc(X,Y,r,0,7);ctx.fill();
  ctx.strokeStyle=b.k==='w'?'rgba(150,120,70,.55)':b.k==='b'?'rgba(255,255,255,.14)':b.k==='q'?'rgba(90,0,0,.45)':'rgba(60,90,160,.6)';
  ctx.lineWidth=1.4*dpr;ctx.beginPath();ctx.arc(X,Y,r*.68,0,7);ctx.stroke();ctx.beginPath();ctx.arc(X,Y,r*.36,0,7);ctx.stroke();
  if(b.k==='b'&&bdNow==='midnight'){ctx.strokeStyle='#e9e9e9';ctx.lineWidth=1.3*dpr;ctx.beginPath();ctx.arc(X,Y,r-.7*dpr,0,7);ctx.stroke()}
  if(b.k==='s'){ctx.strokeStyle='rgba(60,90,160,.85)';ctx.lineWidth=2.2*dpr;ctx.beginPath();ctx.arc(X,Y,r*.86,0,7);ctx.stroke()}
  ctx.globalAlpha=1}
function render(){
  if(!g||!cv.width)return;if(!bgCanvas)bgCanvas=drawBg();ctx.clearRect(0,0,cv.width,cv.height);ctx.drawImage(bgCanvas,0,0);
  const k=S*dpr,st=g.pieces[0],aiming=(canAim()||g.botAim)&&st.in;
  if(aiming&&g.pull>0){const gd=guide(st,g.angle);ctx.lineCap='round';
    ctx.strokeStyle='rgba(255,255,255,.75)';ctx.lineWidth=2*dpr;ctx.beginPath();ctx.moveTo(vx(st.x,st.y),vy(st.x,st.y));ctx.lineTo(vx(gd.x,gd.y),vy(gd.x,gd.y));ctx.stroke();
    ctx.beginPath();ctx.arc(vx(gd.x,gd.y),vy(gd.x,gd.y),SR*k,0,7);ctx.strokeStyle='rgba(255,255,255,.5)';ctx.stroke();
    if(gd.coin){const t=gd.coin;ctx.strokeStyle='#fff';ctx.lineWidth=2.5*dpr;ctx.beginPath();ctx.arc(vx(t.x,t.y),vy(t.x,t.y),(CR+3.5)*k,0,7);ctx.stroke();
      const dx=t.x-gd.x,dy=t.y-gd.y,dl=Math.hypot(dx,dy)||1,L=70,ax=t.x+dx/dl*(CR+4),ay=t.y+dy/dl*(CR+4),bx=t.x+dx/dl*(CR+4+L),by=t.y+dy/dl*(CR+4+L);
      ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=2*dpr;ctx.setLineDash([5*dpr,5*dpr]);ctx.beginPath();ctx.moveTo(vx(ax,ay),vy(ax,ay));ctx.lineTo(vx(bx,by),vy(bx,by));ctx.stroke();ctx.setLineDash([])}
    // the pull: a band behind the striker, longer and redder with more power
    const ca=Math.cos(g.angle),sa=Math.sin(g.angle),L2=SR+g.pull*150,ex=st.x-ca*L2,ey=st.y-sa*L2;
    const hue=50-g.pull*50;ctx.strokeStyle=`hsla(${hue},95%,60%,.9)`;ctx.lineWidth=6*dpr;ctx.beginPath();ctx.moveTo(vx(st.x-ca*SR,st.y-sa*SR),vy(st.x-ca*SR,st.y-sa*SR));ctx.lineTo(vx(ex,ey),vy(ex,ey));ctx.stroke()}
  for(const b of g.pieces)if(b.in&&b.k!=='s')drawPiece(b);
  if(st.in){if(aiming&&!g.busy&&!strikerOK()){ctx.strokeStyle='rgba(255,90,90,.95)';ctx.lineWidth=3*dpr;ctx.beginPath();ctx.arc(vx(st.x,st.y),vy(st.x,st.y),(SR+4)*k,0,7);ctx.stroke()}
    else if(aiming&&!g.busy&&!g.pull){ctx.strokeStyle='rgba(255,209,102,.9)';ctx.lineWidth=2*dpr;ctx.setLineDash([4*dpr,4*dpr]);ctx.beginPath();ctx.arc(vx(st.x,st.y),vy(st.x,st.y),(SR+7)*k,0,7);ctx.stroke();ctx.setLineDash([])}
    drawPiece(st)}}
// first coin the striker meets going this way, or the wall
function guide(st,ang){const dx=Math.cos(ang),dy=Math.sin(ang);let best=1e9,coin=null;const rr=SR+CR;
  for(const b of g.pieces){if(!b.in||b.k==='s')continue;const fx=b.x-st.x,fy=b.y-st.y,t=fx*dx+fy*dy;if(t<=0)continue;const perp2=fx*fx+fy*fy-t*t;if(perp2>rr*rr)continue;
    const hit=t-Math.sqrt(rr*rr-perp2);if(hit<best){best=hit;coin=b}}
  let wall=1e9;if(dx>0)wall=Math.min(wall,(W-SR-st.x)/dx);if(dx<0)wall=Math.min(wall,(SR-st.x)/dx);if(dy>0)wall=Math.min(wall,(W-SR-st.y)/dy);if(dy<0)wall=Math.min(wall,(SR-st.y)/dy);
  if(wall<best){best=wall;coin=null}
  return {x:st.x+dx*best,y:st.y+dy*best,coin}}

// ---------- players and rules ----------
// for achievements
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('carrom',k,v)}
// "A" is white and sits at the bottom (you against a bot; online, whoever made the match). "B" is black, at the top.
function newRound(){
  g.me=g.mode==='bot'||g.seat==='a'?'A':'B';
  Object.assign(g,{pieces:setup(),turn:g.round%2===1?'A':'B',queen:null,queenPend:null,over:false,busy:false,myRe:false,oppRe:false,angle:0,pull:0,note:'',run:0});
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  $('mkme').innerHTML=`<circle cx="50" cy="50" r="40" fill="${COLOR[colorOf(g.me)]}" stroke="#777" stroke-width="4"/>`;$('mkopp').innerHTML=`<circle cx="50" cy="50" r="40" fill="${COLOR[colorOf(otherP(g.me))]}" stroke="#777" stroke-width="4"/>`;
  sizeBoard();startTurn()}
const canAim=()=>g&&!g.over&&!g.busy&&g.turn===g.me;
const left=k=>g.pieces.filter(b=>b.in&&b.k===k).length;
function strikerOK(){const st=g.pieces[0];return !g.pieces.some(b=>b.in&&b.k!=='s'&&Math.hypot(b.x-st.x,b.y-st.y)<SR+CR+.5)}
function placeStriker(p,x){const st=g.pieces[0];st.in=true;st.y=baseY(p);x=Math.max(BX0,Math.min(BX1,x));
  // nudge sideways if a coin is sitting on that spot
  for(let d=0;d<=BX1-BX0;d+=4)for(const s of [1,-1]){const nx=x+s*d;if(nx<BX0||nx>BX1)continue;st.x=nx;if(strikerOK())return}
  st.x=x}
function startTurn(){g.angle=g.turn==='A'?-Math.PI/2:Math.PI/2;g.pull=0;placeStriker(g.turn,W/2);paintStatus();render();if(g.mode==='bot'&&g.turn!==g.me)botTurn()}
const coinHTML=(k,n)=>`<span class="cnt"><i style="background:${COLOR[k]}"></i>${n}/9</span>`;
function paintStatus(){
  $('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;const op=otherP(g.me),q='<span class="cnt" style="margin-left:6px"><i style="background:#c8323a"></i></span>';
  $('smme').innerHTML=coinHTML(colorOf(g.me),9-left(colorOf(g.me)))+(g.queen===g.me?q:'');$('smopp').innerHTML=coinHTML(colorOf(op),9-left(colorOf(op)))+(g.queen===op?q:'');
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  if(g.over)return;const st=$('status');st.className='status';const mine=g.turn===g.me;
  st.textContent=mine?'Your shot':(g.mode==='bot'?'Bot is lining up…':g.oppName+"'s shot");
  if(g.note){$('substatus').textContent=g.note;g.note=''}
  else if(mine)$('substatus').textContent=g.queenPend===g.me?'Cover the queen: pocket one of yours.':'Slide the striker, then pull back anywhere to shoot.';
  else $('substatus').textContent=''}
// put a coin back near the middle, wherever there's room
function toCenter(b){b.in=true;for(let r=0;r<200;r+=3)for(let a=0;a<6.28;a+=.35){const x=W/2+Math.cos(a)*r,y=W/2+Math.sin(a)*r;
    if(!g.pieces.some(o=>o!==b&&o.in&&o.k!=='s'&&Math.hypot(o.x-x,o.y-y)<2*CR+.5)){b.x=x;b.y=y;return}if(!r)break}}
function judge(p,ev){
  const mine=colorOf(p),theirs=colorOf(otherP(p)),byId=id=>g.pieces.find(b=>b.id===id);
  const pot=ev.potted.map(byId).filter(Boolean),foul=pot.some(b=>b.k==='s');
  const ownIn=pot.filter(b=>b.k===mine),queenIn=pot.some(b=>b.k==='q');const who=p===g.me?'You':(g.mode==='bot'?'The bot':g.oppName);
  let note='',keep=ownIn.length>0&&!foul;
  const queenPiece=g.pieces.find(b=>b.k==='q');
  if(foul){
    // the striker went in: one of your pocketed coins comes back, and so does the queen if it just went in
    if(queenIn){toCenter(queenPiece);g.queenPend=null}
    if(g.queenPend===p){toCenter(queenPiece);g.queenPend=null}
    const back=g.pieces.find(b=>!b.in&&b.k===mine&&!ownIn.includes(b))||ownIn[0];if(back)toCenter(back);
    for(const b of ownIn)if(b!==back){}
    note=who+' pocketed the striker. '+(back?'A coin comes back. ':'')}
  else if(queenIn){if(ownIn.length){g.queen=p;note=who+' pocketed and covered the queen!'}else{g.queenPend=p;keep=true;note=p===g.me?'Queen! Now cover it with one of yours.':who+' pocketed the queen and needs to cover it.'}}
  else if(g.queenPend===p){if(ownIn.length){g.queen=p;note=who+' covered the queen!'}else{toCenter(queenPiece);note='The queen wasn\'t covered and goes back to the middle.'}g.queenPend=null}
  // a colour can't be finished while the queen is still out there
  for(const k of [mine,theirs])if(!left(k)&&g.queen==null){const b=pot.filter(x=>x.k===k).pop()||g.pieces.find(x=>!x.in&&x.k===k);if(b){toCenter(b);note+=' The queen has to go in first, so that coin comes back.';if(k===mine)keep=false}}
  // own coins that went in and stayed in, added up over the turn (g.run)
  g.run=foul?0:(g.run||0)+ownIn.filter(b=>!b.in).length;
  if(p===g.me&&!foul){if(g.run>=5)reach('run',g.run);if(queenIn&&ownIn.length)reach('queen',1)}
  if(!keep)g.run=0;
  if(g.queen!=null){if(!left(mine))return {end:p,why:p===g.me?'You cleared all your coins!':who+' cleared all their coins.'};
    if(!left(theirs))return {end:otherP(p),why:'The last '+(theirs==='w'?'white':'black')+' coin went in.'}}
  g.note=note.trim();return {next:keep?p:otherP(p)}}
function shoot(p,shot,final){
  if(g.busy)return;g.busy=true;const res=simulate(g.pieces,shot.x,shot.a,shot.p,p,true);const gg=g;let f=0;blip(160+shot.p*220,.07,'triangle',.08);
  const st=g.pieces[0];st.in=true;st.x=shot.x;st.y=baseY(p);
  const tick=()=>{if(g!==gg)return;if(f<res.frames.length){const fr=res.frames[f];g.pieces.forEach((b,i)=>{const was=b.in;b.x=fr[i][0];b.y=fr[i][1];b.in=!!fr[i][2];if(was&&!b.in)blip(b.k==='s'?160:420,.09,'sine',.07)});f++;render();requestAnimationFrame(tick);return}
    // online, the shooter's result is the one that counts
    const out=final||res;g.pieces=clone(out.pieces);const r=judge(p,out.ev);g.busy=false;
    if(r.end){g.pieces[0].in=false;render();endRound(r.end,r.why);paintStatus();return}
    g.turn=r.next;startTurn()};
  requestAnimationFrame(tick);return res}

// ---------- your controls: drag the striker along the baseline, or pull back anywhere to shoot ----------
let drag=null;
function boardPt(e){const r=cv.getBoundingClientRect();let x=(e.clientX-r.left)/S-RAIL,y=(e.clientY-r.top)/S-RAIL;if(flipV()){x=W-x;y=W-y}return [x,y]}
cv.addEventListener('pointerdown',e=>{if(!canAim())return;const [x,y]=boardPt(e),st=g.pieces[0];
  const near=Math.abs(x-st.x)<SR*2.2&&Math.abs(y-st.y)<SR*2.4;
  drag=near?{mode:'place',dx:st.x-x}:{mode:'aim',x0:x,y0:y};cv.setPointerCapture(e.pointerId);move(e)});
cv.addEventListener('pointermove',e=>{if(drag)move(e)});
cv.addEventListener('pointerup',()=>{if(!drag)return;const d=drag;drag=null;if(d.mode==='aim'){const p=g.pull;g.pull=0;if(p>=.04&&strikerOK()){myShot(p);return}}render()});
cv.addEventListener('pointercancel',()=>{drag=null;if(g){g.pull=0;render()}});
function move(e){const [x,y]=boardPt(e),st=g.pieces[0];
  if(drag.mode==='place'){st.x=Math.max(BX0,Math.min(BX1,x+drag.dx));g.pull=0}
  else{const dx=drag.x0-x,dy=drag.y0-y,L=Math.hypot(dx,dy);if(L>6){g.angle=Math.atan2(dy,dx);g.pull=Math.min(1,(L-6)/300)}else g.pull=0}
  render()}
function myShot(power){const st=g.pieces[0],shot={x:Math.round(st.x*100)/100,a:g.angle,p:power};
  const res=shoot(g.me,shot);const r2=v=>Math.round(v*100)/100;
  if(g.mode==='net'&&res)g.link.send({t:'move',r:g.round,m:{shot,final:{pieces:res.pieces.map(b=>({id:b.id,k:b.k,x:r2(b.x),y:r2(b.y),in:b.in})),ev:res.ev}}})}
function theirMove(m){if(!g||g.over||g.turn===g.me||!m||!m.shot||!m.final)return;
  const s=m.shot;if(!(Number.isFinite(s.a)&&Number.isFinite(s.x)&&s.p>0&&s.p<=1))return;shoot(g.turn,s,m.final)}

// rejoin: redraw the board from g; your own shot is replayed from its saved result
function restoreView(){$('mkme').innerHTML=`<circle cx="50" cy="50" r="40" fill="${COLOR[colorOf(g.me)]}" stroke="#777" stroke-width="4"/>`;$('mkopp').innerHTML=`<circle cx="50" cy="50" r="40" fill="${COLOR[colorOf(otherP(g.me))]}" stroke="#777" stroke-width="4"/>`;
  g.pull=0;sizeBoard();paintStatus();render()}
function replayOwn(mv){if(mv&&mv.shot&&mv.final)shoot(g.me,mv.shot,mv.final)}
// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(!g.over&&g.turn!==g.me)botTurn()}

// ---------- bots ----------
// The bot tries striker spots along its baseline and looks for cut shots: a clear path to the spot behind a coin,
// and from the coin to a pocket. Hard runs its best options through the physics first; Easy aims loosely.
function clearPath(x1,y1,x2,y2,w,skip,ps){const dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy);if(!L)return true;
  for(const b of ps){if(!b.in||b.k==='s'||skip.includes(b.id))continue;const t=((b.x-x1)*dx+(b.y-y1)*dy)/(L*L);if(t<0||t>1)continue;if(Math.hypot(b.x-(x1+t*dx),b.y-(y1+t*dy))<w+CR-.5)return false}return true}
function speedFor(cl,dl,cut){const vc=Math.sqrt(2*FRICTION*(dl+30))*1.2,vs=vc/Math.max(.25,Math.cos(cut))/((1+COIN_E)*M_STRIKER/(M_STRIKER+M_COIN));return Math.sqrt(vs*vs+2*FRICTION*cl)}
function candidates(p){const mine=colorOf(p),out=[],sy=baseY(p),ps=g.pieces;
  const targets=ps.filter(b=>b.in&&(b.k===mine||b.k==='q'));
  for(let i=0;i<=16;i++){const sx=BX0+(BX1-BX0)*i/16;if(ps.some(b=>b.in&&b.k!=='s'&&Math.hypot(b.x-sx,b.y-sy)<SR+CR+.5))continue;
    for(const t of targets)for(const [px,py] of POCKETS){const dx=px-t.x,dy=py-t.y,dl=Math.hypot(dx,dy),ux=dx/dl,uy=dy/dl;
      const gx=t.x-ux*(CR+SR),gy=t.y-uy*(CR+SR),cx=gx-sx,cy=gy-sy,cl=Math.hypot(cx,cy);if(cl<1)continue;
      const cut=Math.acos(Math.max(-1,Math.min(1,(cx*ux+cy*uy)/cl)));if(cut>1.2)continue;
      if(!clearPath(sx,sy,gx,gy,SR,[t.id],ps)||!clearPath(t.x,t.y,px,py,CR,[t.id],ps))continue;
      const p0=Math.min(1,speedFor(cl,dl,cut)/MAXV);
      out.push({x:sx,a:Math.atan2(cy,cx),p:p0,t:t.id,q:t.k==='q',score:cut*2+cl/500+dl/400+(t.k==='q'&&g.queen==null&&left(mine)>1?-.3:t.k==='q'?2:0)})}}
  return out.sort((a,b)=>a.score-b.score)}
function outcome(p,c){const r=simulate(g.pieces,c.x,c.a,c.p,p,false),mine=colorOf(p),by=id=>g.pieces.find(b=>b.id===id);
  const pot=r.ev.potted.map(by);if(pot.some(b=>b.k==='s'))return -5;let v=0;for(const b of pot)v+=b.k===mine?2:b.k==='q'?1.5:-1.5;return v}
function botShot(p){const noise={easy:.045,normal:.016,hard:.004}[g.level];let cs=candidates(p);
  if(cs.length&&g.level!=='easy'){const n=g.level==='hard'?10:3;let best=null;
    for(const c of cs.slice(0,n))for(const f of g.level==='hard'?[1,1.25,.85]:[1]){const cc={...c,p:Math.min(1,c.p*f)},v=outcome(p,cc);if(!best||v>best.v)best={c:cc,v}}
    if(best&&best.v>0)cs=[best.c,...cs]}
  if(g.level==='easy'&&cs.length>1&&Math.random()<.4)cs=[cs[Math.random()*Math.min(cs.length,8)|0]];
  let s=cs[0];
  if(!s){// nothing clean: knock into the pack from the middle of the baseline
    const st=g.pieces[0];const ts=g.pieces.filter(b=>b.in&&b.k===colorOf(p));const t=ts.sort((a,b)=>Math.hypot(a.x-W/2,a.y-baseY(p))-Math.hypot(b.x-W/2,b.y-baseY(p)))[0]||{x:W/2,y:W/2};
    s={x:Math.max(BX0,Math.min(BX1,t.x+(Math.random()-.5)*80)),p:.75};s.a=Math.atan2(t.y-baseY(p),t.x-s.x)}
  return {x:s.x,a:s.a+(Math.random()-.5)*2*noise,p:Math.min(1,s.p*(1+(Math.random()-.5)*noise*4))}}
function botTurn(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.turn===g.me)return;
  const p=g.turn,s=botShot(p),st=g.pieces[0];placeStriker(p,s.x);s.x=st.x;
  // slide the striker over, then pull back
  const fromX=W/2,fromA=g.angle;let k=0;const steps=20;g.botAim=true;
  const anim=()=>{if(g!==gg)return;k++;const t=Math.min(1,k/steps);st.x=fromX+(s.x-fromX)*t;g.angle=fromA+(((s.a-fromA+Math.PI*3)%(Math.PI*2))-Math.PI)*t;
    g.pull=k>steps?Math.min(s.p,(k-steps)/14*s.p):0;render();if(k<steps+16){setTimeout(anim,30);return}
    g.botAim=false;g.pull=0;g.angle=s.a;st.x=s.x;shoot(p,s)};
  anim()},700)}
paintBoards();if(window.Acct&&Acct.on)Acct.on(()=>{paintBoards();if(g&&!g.busy)render()});
// local tests only
if(location.hostname==='localhost'&&/[?&]cartest/.test(location.search))window.__car={g:()=>g,simulate,judge,myShot,startTurn,render};
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="6" y="6" width="52" height="52" rx="6" fill="#55331b"/><rect x="11" y="11" width="42" height="42" fill="#e6c88f"/><g fill="#121212"><circle cx="14" cy="14" r="3"/><circle cx="50" cy="14" r="3"/><circle cx="14" cy="50" r="3"/><circle cx="50" cy="50" r="3"/></g><path d="M32 22L34.3 27.7L40 26L36.6 30.9L42 32L36.6 33.1L40 38L34.3 36.3L32 42L29.7 36.3L24 38L27.4 33.1L22 32L27.4 30.9L24 26L29.7 27.7Z" fill="#b8312b"/><circle cx="32" cy="32" r="3.4" fill="#c8323a" stroke="#1d1712" stroke-width=".8"/><circle cx="25" cy="31" r="3" fill="#efe4cc"/><circle cx="39" cy="33" r="3" fill="#2b2522"/><circle cx="32" cy="47" r="4" fill="#f4f1ea" stroke="#3c5aa0" stroke-width="1"/></svg>'''

import board_common as C

CSS = C.CSS + r'''
.golfwrap{position:relative;display:flex;justify-content:center;touch-action:none;user-select:none;-webkit-user-select:none}
#course{display:block;touch-action:none;border-radius:14px}
.holebar{display:flex;justify-content:space-between;align-items:center;margin:0 2px 8px;font-weight:700;color:var(--muted);font-size:.9rem}
.holebar b{color:var(--ink);font-family:var(--display);font-size:1.1rem}
.card{width:100%;border-collapse:collapse;font-size:.82rem;margin-top:10px}
.card th,.card td{padding:5px 4px;text-align:center;border-bottom:1px solid var(--line)}
.card th{color:var(--faint);font-weight:700}
.card td.me{font-weight:800}
.card .under{color:var(--online)}.card .over{color:var(--danger)}
.solo .row2{display:flex;gap:10px}.solo .row2 .btn{flex:1}
'''

SOLO_PANEL = r'''    <div class="panel solo">
      <h2>Play solo</h2>
      <div class="seg" role="radiogroup" aria-label="Course length">
        <button type="button" role="radio" id="len9" aria-checked="true">9 holes</button>
        <button type="button" role="radio" id="len18" aria-checked="false">18 holes</button>
      </div>
      <div class="row2"><button class="btn" id="playsolo" type="button">Play 9 holes</button><button class="btn ghost" id="sololb" type="button" style="flex:none;width:auto">Leaderboard</button></div>
      <p class="hint" id="solobest" style="margin:0;text-align:center;color:var(--faint);font-size:.85rem"></p>
    </div>
'''

GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players" id="players">
      <div class="pl" id="plme"><svg class="mk" id="mkme" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="34" fill="#fff"/></svg><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><svg class="mk" id="mkopp" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="34" fill="#ffd166"/></svg><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <div class="holebar"><span>Hole <b id="holen">1</b> / <span id="holes">9</span></span><span>Par <b id="par">2</b></span><span>Strokes <b id="strokes">0</b></span></div>
    <p class="status" id="status" aria-live="polite"></p>
    <p class="substatus" id="substatus"></p>
    <div class="golfwrap"><canvas id="course" aria-label="Mini golf hole"></canvas></div>
    <div id="cardwrap"></div>
    <div class="actions" id="actions" hidden>
      <button class="btn" id="again" type="button">Play again</button>
      <button class="btn ghost" id="leave2" type="button">Leave</button>
    </div>
    <p class="sub" id="sub" aria-live="polite"></p>
    <div class="actions" id="playactions"><button class="btn ghost" id="leave" type="button">Leave game</button></div>
  </section>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <ul>
    <li>Before your first shot on a hole, drag your ball anywhere inside the starting box.</li>
    <li>To putt, touch anywhere and pull back like a slingshot. The line shows the direction and how hard, but not the bounces: it goes straight through walls, so you have to read them yourself.</li>
    <li>Let go to putt. Let go with a tiny pull to cancel.</li>
    <li>Sand slows the ball. Water costs a stroke and puts you back where you were.</li>
    <li><b>Solo:</b> the same 9 or 18 holes every time. Fewest strokes goes on the leaderboard (a hole ends at 10 strokes).</li>
    <li><b>Against a bot or online:</b> you both play each hole at the same time; a hole ends at 3 over par. Fewest total strokes after 9 holes wins.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI. These holes are placeholders while the real course is designed.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
// Holes are drawn in course units: 300 wide, 520 tall. The ball has radius 7, the cup radius 11.
const CW=300,CH=520,BR=7,CUP=11;
// the course: an outline the ball stays inside, solid blocks, round bumpers, sand, water, the starting box and the cup
const RECT=(x1,y1,x2,y2)=>[[x1,y1],[x2,y1],[x2,y2],[x1,y2]];
const BASE=[
  {par:2,out:RECT(30,30,270,490),start:[60,420,240,470],cup:[150,95]},
  {par:3,out:[[30,490],[30,40],[270,40],[270,210],[150,210],[150,490]],start:[45,420,135,475],cup:[220,110]},
  {par:2,out:RECT(30,30,270,490),start:[60,420,240,470],cup:[150,90],bump:[[110,250,18],[190,250,18],[150,320,18]]},
  {par:3,out:RECT(30,30,270,490),start:[50,430,250,475],cup:[220,80],walls:[RECT(30,330,190,345),RECT(110,190,270,205)]},
  {par:2,out:RECT(30,30,270,490),start:[60,420,240,470],cup:[150,85],sand:[RECT(80,170,220,260)]},
  {par:3,out:RECT(30,30,270,490),start:[60,420,240,470],cup:[150,90],water:[RECT(30,230,120,300),RECT(180,230,270,300)]},
  {par:2,out:[[110,30],[190,30],[270,110],[270,410],[190,490],[110,490],[30,410],[30,110]],start:[90,420,210,470],cup:[150,85],walls:[RECT(120,220,180,280)]},
  {par:3,out:[[30,490],[30,280],[160,280],[160,200],[30,200],[30,30],[270,30],[270,130],[190,130],[190,340],[110,340],[110,490]],start:[40,430,100,480],cup:[230,80]},
  {par:3,out:[[30,490],[30,300],[110,150],[110,30],[190,30],[190,150],[270,300],[270,490]],start:[50,430,250,475],cup:[150,70],bump:[[150,300,20],[95,360,14],[205,360,14]],sand:[RECT(120,180,180,215)]},
];
// holes 10 to 18 are the first nine flipped left to right, until the real back nine is designed
const flipX=p=>[CW-p[0],p[1]];
const flipRect=r=>[CW-r[2],r[1],CW-r[0],r[3]];
const HOLES=BASE.concat(BASE.map(h=>({par:h.par,out:h.out.map(flipX).reverse(),start:flipRect(h.start),cup:flipX(h.cup),
  walls:(h.walls||[]).map(w=>w.map(flipX).reverse()),bump:(h.bump||[]).map(b=>[CW-b[0],b[1],b[2]]),sand:(h.sand||[]).map(w=>w.map(flipX)),water:(h.water||[]).map(w=>w.map(flipX))})));
function segsOf(h){const s=[];const add=poly=>{for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];s.push([a[0],a[1],b[0],b[1]])}};add(h.out);for(const w of h.walls||[])add(w);return s}
function inPoly(x,y,poly){let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [xi,yi]=poly[i],[xj,yj]=poly[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c}
// ---------- physics ----------
const FRICTION=170,SAND=650,WALL_E=.72,MAXV=820;
function putt(h,x,y,ang,pw,rec){
  const segs=h._segs||(h._segs=segsOf(h));let vx=Math.cos(ang)*pw*MAXV,vy=Math.sin(ang)*pw*MAXV;const dt=1/240,frames=[];let res='rest';
  for(let st=0;st<240*20;st++){const v=Math.hypot(vx,vy);if(v<3){res='rest';break}
    const sand=(h.sand||[]).some(p=>inPoly(x,y,p));const nv=Math.max(0,v-(sand?SAND:FRICTION)*dt);vx*=nv/v;vy*=nv/v;x+=vx*dt;y+=vy*dt;
    for(const [x1,y1,x2,y2] of segs){const ex=x2-x1,ey=y2-y1,L=ex*ex+ey*ey;let u=((x-x1)*ex+(y-y1)*ey)/L;u=Math.max(0,Math.min(1,u));
      const px=x1+u*ex,py=y1+u*ey,dx=x-px,dy=y-py,d=Math.hypot(dx,dy);if(d<BR&&d>0){const nx=dx/d,ny=dy/d;x=px+nx*BR;y=py+ny*BR;const vn=vx*nx+vy*ny;if(vn<0){vx-=(1+WALL_E)*vn*nx;vy-=(1+WALL_E)*vn*ny}}}
    for(const [bx,by,r] of h.bump||[]){const dx=x-bx,dy=y-by,d=Math.hypot(dx,dy);if(d<r+BR&&d>0){const nx=dx/d,ny=dy/d;x=bx+nx*(r+BR);y=by+ny*(r+BR);const vn=vx*nx+vy*ny;if(vn<0){vx-=1.85*vn*nx;vy-=1.85*vn*ny}}}
    // the cup: slow enough and it drops; too fast and it rattles over
    const cd=Math.hypot(x-h.cup[0],y-h.cup[1]);
    if(cd<CUP){if(Math.hypot(vx,vy)<330){res='in';if(rec)frames.push([h.cup[0],h.cup[1]]);x=h.cup[0];y=h.cup[1];break}
      const pull=.0;if(cd<CUP*.5){vx*=.9;vy*=.9}}
    if((h.water||[]).some(p=>inPoly(x,y,p))){res='water';if(rec)frames.push([x,y]);break}
    if(rec&&st%4===0)frames.push([x,y])}
  if(rec)frames.push([x,y]);return {x,y,res,frames}}
// ---------- the bots: try many putts and keep the one that ends closest to the cup, counting the way around walls ----------
function field(h){if(h._field)return h._field;const G=5,nx=CW/G|0,ny=CH/G|0,F=new Float32Array(nx*ny).fill(1e9);
  const free=(x,y)=>inPoly(x,y,h.out)&&!(h.walls||[]).some(w=>inPoly(x,y,w))&&!(h.bump||[]).some(b=>Math.hypot(x-b[0],y-b[1])<b[2]+3)&&!(h.water||[]).some(w=>inPoly(x,y,w));
  const ok=new Uint8Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)ok[j*nx+i]=free(i*G+G/2,j*G+G/2)?1:0;
  const q=[];const ci=Math.min(nx-1,h.cup[0]/G|0),cj=Math.min(ny-1,h.cup[1]/G|0);F[cj*nx+ci]=0;q.push(cj*nx+ci);
  for(let k=0;k<q.length;k++){const c=q[k],i=c%nx,j=c/nx|0;for(const [di,dj,w] of [[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.41],[1,-1,1.41],[-1,1,1.41],[-1,-1,1.41]]){const a=i+di,b=j+dj;if(a<0||b<0||a>=nx||b>=ny)continue;const n=b*nx+a;if(!ok[n])continue;const v=F[c]+w*G;if(v<F[n]){F[n]=v;q.push(n)}}}
  h._field={F,nx,G};return h._field}
const distTo=(h,x,y)=>{const f=field(h),i=Math.max(0,Math.min(f.nx-1,x/f.G|0)),j=Math.max(0,y/f.G|0),v=f.F[j*f.nx+i];return v>=1e9?2000:v};
function botPutt(h,x,y,level){const tries={easy:30,normal:110,hard:320}[level];let best=null;
  for(let k=0;k<tries;k++){const a=Math.random()*Math.PI*2,p=.15+Math.random()*.85,r=putt(h,x,y,a,p,false);
    const sc=r.res==='in'?-1000:r.res==='water'?5000:distTo(h,r.x,r.y);if(!best||sc<best.sc)best={a,p,sc}}
  // hard bots fine-tune the best one they found
  if(level==='hard')for(let k=0;k<80;k++){const a=best.a+(Math.random()-.5)*.12,p=Math.max(.05,Math.min(1,best.p+(Math.random()-.5)*.1)),r=putt(h,x,y,a,p,false);
    const sc=r.res==='in'?-1000:r.res==='water'?5000:distTo(h,r.x,r.y);if(sc<best.sc)best={a,p,sc}}
  const n={easy:.12,normal:.09,hard:.045}[level];return {a:best.a+(Math.random()-.5)*2*n,p:Math.max(.05,Math.min(1,best.p*(1+(Math.random()-.5)*n*2)))}}

// ---------- drawing ----------
const cv=$('course'),ctx=cv.getContext('2d');let S=1,dpr=1;
function size(){const w=Math.min(innerWidth-32,460),hgt=Math.max(380,innerHeight-300);S=Math.min(w/CW,hgt/CH);dpr=Math.min(3,window.devicePixelRatio||1);
  cv.style.width=CW*S+'px';cv.style.height=CH*S+'px';cv.width=Math.round(CW*S*dpr);cv.height=Math.round(CH*S*dpr)}
addEventListener('resize',()=>{if(g){size();draw()}});
const P=(x,y)=>[x*S*dpr,y*S*dpr];
function path(poly){ctx.beginPath();poly.forEach(([x,y],i)=>{const [a,b]=P(x,y);i?ctx.lineTo(a,b):ctx.moveTo(a,b)});ctx.closePath()}
function draw(){
  if(!g)return;const h=HOLES[g.order[g.hole]],k=S*dpr;ctx.clearRect(0,0,cv.width,cv.height);
  // green with mowing stripes and a white border
  path(h.out);ctx.save();ctx.clip();ctx.fillStyle='#2f9e55';ctx.fillRect(0,0,cv.width,cv.height);
  ctx.fillStyle='rgba(255,255,255,.045)';for(let y=0;y<CH;y+=40){const [a,b]=P(0,y);ctx.fillRect(a,b,cv.width,20*k)}
  for(const s of h.sand||[]){path(s);ctx.fillStyle='#e6cf95';ctx.fill()}
  for(const w of h.water||[]){path(w);ctx.fillStyle='#2f86d0';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.25)';ctx.lineWidth=1.5*dpr;for(let y=w[0][1]+10;y<w[2][1];y+=14){ctx.beginPath();const [a,b]=P(w[0][0]+6,y),[c]=P(w[1][0]-6,y);ctx.moveTo(a,b);ctx.lineTo(c,b);ctx.stroke()}}
  // the starting box
  const [sx1,sy1]=P(h.start[0],h.start[1]),[sx2,sy2]=P(h.start[2],h.start[3]);ctx.fillStyle='rgba(255,255,255,.1)';ctx.fillRect(sx1,sy1,sx2-sx1,sy2-sy1);
  ctx.setLineDash([5*dpr,5*dpr]);ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=1.5*dpr;ctx.strokeRect(sx1,sy1,sx2-sx1,sy2-sy1);ctx.setLineDash([]);
  ctx.restore();
  ctx.lineJoin='round';path(h.out);ctx.strokeStyle='#f4f4f0';ctx.lineWidth=6*dpr;ctx.stroke();
  for(const w of h.walls||[]){path(w);ctx.fillStyle='#f4f4f0';ctx.fill()}
  for(const [bx,by,r] of h.bump||[]){const [a,b]=P(bx,by);ctx.beginPath();ctx.arc(a,b,r*k,0,7);ctx.fillStyle='#f4f4f0';ctx.fill();ctx.strokeStyle='#c9c9c2';ctx.lineWidth=3*dpr;ctx.stroke()}
  // the cup and its flag
  {const [a,b]=P(...h.cup);ctx.beginPath();ctx.arc(a,b,CUP*k,0,7);ctx.fillStyle='#101010';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.5)';ctx.lineWidth=1.5*dpr;ctx.stroke();
    if(!g.flagDown){ctx.strokeStyle='#ddd';ctx.lineWidth=2*dpr;ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(a,b-44*k);ctx.stroke();ctx.fillStyle='#e5484d';ctx.beginPath();ctx.moveTo(a,b-44*k);ctx.lineTo(a+22*k,b-37*k);ctx.lineTo(a,b-30*k);ctx.fill()}}
  // the other player's ball (a bot or online), then yours
  const ball=(x,y,col,alpha)=>{const [a,b]=P(x,y);ctx.globalAlpha=alpha;ctx.fillStyle='rgba(0,0,0,.3)';ctx.beginPath();ctx.arc(a+1.5*dpr,b+2*dpr,BR*k,0,7);ctx.fill();
    const gr=ctx.createRadialGradient(a-2*k,b-2.5*k,1,a,b,BR*k);gr.addColorStop(0,'#fff');gr.addColorStop(1,col);ctx.fillStyle=gr;ctx.beginPath();ctx.arc(a,b,BR*k,0,7);ctx.fill();ctx.globalAlpha=1};
  if(g.opp&&g.opp.hole===g.hole&&!g.opp.sunk)ball(g.opp.x,g.opp.y,'#ffd166',.8);
  if(!g.me.sunk)ball(g.me.x,g.me.y,'#d8d8d8',1);
  // the aiming line: straight, through walls, longer with more power
  if(aimNow){const [a,b]=P(g.me.x,g.me.y),L=(24+aimNow.p*190)*k,ca=Math.cos(aimNow.a),sa=Math.sin(aimNow.a);
    ctx.strokeStyle='rgba(255,255,255,.75)';ctx.lineWidth=3*dpr;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(a+ca*(BR+2)*k,b+sa*(BR+2)*k);ctx.lineTo(a+ca*L,b+sa*L);ctx.stroke();
    ctx.fillStyle=`hsl(${120-aimNow.p*120},85%,60%)`;ctx.beginPath();ctx.arc(a+ca*L,b+sa*L,4*dpr,0,7);ctx.fill()}}

// ---------- a round ----------
let g=null,aimNow=null,soloLen=9;
try{soloLen=+localStorage.getItem('golf-len')===18?18:9}catch(e){}
function paintSolo(){$('len9').setAttribute('aria-checked',soloLen===9?'true':'false');$('len18').setAttribute('aria-checked',soloLen===18?'true':'false');$('playsolo').textContent=`Play ${soloLen} holes`;
  let b=null;try{b=JSON.parse(localStorage.getItem('golf-best-'+soloLen))}catch(e){}$('solobest').textContent=b?`Your best for ${soloLen} holes: ${b} strokes`:''}
for(const n of [9,18])$('len'+n).onclick=()=>{soloLen=n;try{localStorage.setItem('golf-len',n)}catch(e){}paintSolo()};
paintSolo();
$('sololb').onclick=()=>TimesLB.open('golf',soloLen===18?'h18':'h9');
function startSolo(){stopWaiting(true);saveName();g={mode:'solo',oppName:'',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;if(window.Acct)Acct.match(API,j.mid);g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();blip(660,.12,'triangle')}
$('playsolo').onclick=startSolo;$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  $('players').hidden=g.mode==='solo';
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net')}size()}
let botTimer=null;
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;aimNow=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');paintSolo();hello()}
$('leave').onclick=leaveGame;$('leave2').onclick=leaveGame;
const capOf=h=>g.mode==='solo'?10:h.par+3;
function newRound(){
  const n=g.mode==='solo'?soloLen:9;g.order=[...Array(n).keys()];
  Object.assign(g,{hole:0,cards:{me:[],opp:[]},over:false,busy:false,myRe:false,oppRe:false});
  $('actions').hidden=true;$('playactions').hidden=false;$('sub').textContent='';$('again').disabled=false;$('cardwrap').innerHTML='';
  startHole()}
function startHole(){const h=HOLES[g.order[g.hole]],sx=(h.start[0]+h.start[2])/2,sy=(h.start[1]+h.start[3])/2;
  g.me={x:sx,y:sy,strokes:0,sunk:false,done:false};g.flagDown=false;
  g.opp=g.mode==='solo'?null:{hole:g.hole,x:sx+(g.mode==='bot'?18:-18),y:sy,strokes:0,sunk:false,done:false};
  if(g.opp&&g.mode==='net'&&g.pendingOpp&&g.pendingOpp.h===g.hole){Object.assign(g.opp,g.pendingOpp.s);g.pendingOpp=null}
  paint();draw();if(g.mode==='bot')botNext()}
function total(c){return c.reduce((a,b)=>a+b,0)}
function paint(){const h=HOLES[g.order[g.hole]];
  $('holen').textContent=g.hole+1;$('holes').textContent=g.order.length;$('par').textContent=h.par;$('strokes').textContent=g.me.strokes;
  $('scme').textContent=total(g.cards.me)+(g.me.done?0:g.me.strokes);if(g.opp)$('scopp').textContent=total(g.cards.opp)+(g.opp.done?0:g.opp.strokes);
  $('smme').textContent=g.me.done?'finished hole':'';$('smopp').textContent=g.opp&&g.opp.done?'finished hole':'';
  const st=$('status');st.className='status';
  if(g.over)return;
  if(g.me.done){st.textContent=g.me.sunk?(g.me.strokes===1?'Hole in one!':g.me.strokes-h.par<0?'Under par!':'In the cup!'):'Out of strokes';$('substatus').textContent=g.opp&&!g.opp.done?`Waiting for ${g.oppName} to finish…`:''}
  else{st.textContent=g.busy?'':(g.me.strokes?'Your putt':'Place your ball, then putt');$('substatus').textContent=g.me.strokes?'':'Drag the ball inside the box to move it.'}}
// ---------- your putts ----------
let drag=null;
const ptOf=e=>{const r=cv.getBoundingClientRect();return [(e.clientX-r.left)/S,(e.clientY-r.top)/S]};
cv.addEventListener('pointerdown',e=>{if(!g||g.over||g.busy||g.me.done)return;cv.setPointerCapture(e.pointerId);const [x,y]=ptOf(e),h=HOLES[g.order[g.hole]];
  if(!g.me.strokes&&Math.hypot(x-g.me.x,y-g.me.y)<BR*3.2)drag={mode:'place'};else drag={mode:'aim',x0:e.clientX,y0:e.clientY}});
cv.addEventListener('pointermove',e=>{if(!drag)return;const h=HOLES[g.order[g.hole]];
  if(drag.mode==='place'){const [x,y]=ptOf(e);g.me.x=Math.max(h.start[0]+BR,Math.min(h.start[2]-BR,x));g.me.y=Math.max(h.start[1]+BR,Math.min(h.start[3]-BR,y));draw();return}
  // pull back like a slingshot: the putt goes the opposite way
  const dx=drag.x0-e.clientX,dy=drag.y0-e.clientY,d=Math.hypot(dx,dy),p=Math.min(1,d/170);aimNow=d<6?null:{a:Math.atan2(dy,dx),p};draw()});
const endDrag=cancel=>{if(!drag)return;const was=drag;drag=null;if(was.mode==='aim'&&aimNow&&!cancel&&aimNow.p>.04){const s=aimNow;aimNow=null;myPutt(s)}else{aimNow=null;draw()}};
cv.addEventListener('pointerup',()=>endDrag(false));cv.addEventListener('pointercancel',()=>endDrag(true));
function animate(frames,set,done){const gg=g;let f=0;const tick=()=>{if(g!==gg)return;if(f<frames.length){set(frames[f]);f+=1;draw();requestAnimationFrame(tick)}else done()};requestAnimationFrame(tick)}
function myPutt(s){const h=HOLES[g.order[g.hole]],from={x:g.me.x,y:g.me.y};g.busy=true;g.me.strokes++;paint();blip(320+s.p*200,.07,'triangle',.07);
  const r=putt(h,g.me.x,g.me.y,s.a,s.p,true);
  if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{h:g.hole,a:s.a,p:s.p,fx:from.x,fy:from.y}});
  animate(r.frames,([x,y])=>{g.me.x=x;g.me.y=y},()=>{g.busy=false;
    if(r.res==='water'){g.me.strokes++;g.me.x=from.x;g.me.y=from.y;blip(160,.3,'sine',.06);toastMsg('Splash! One stroke penalty.')}
    if(r.res==='in'){g.me.sunk=true;g.me.done=true;g.flagDown=true;blip(660,.12,'triangle',.08);setTimeout(()=>blip(990,.18,'triangle',.08),110)}
    else if(g.me.strokes>=capOf(h)){g.me.done=true;g.me.strokes=capOf(h)}
    if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{h:g.hole,st:{x:g.me.x,y:g.me.y,strokes:g.me.strokes,sunk:g.me.sunk,done:g.me.done}}});
    paint();draw();checkHole()})}
function toastMsg(t){$('substatus').textContent=t}
// when both players are done with a hole, write the scores down and move on
function checkHole(){if(!g.me.done||(g.opp&&!g.opp.done))return;
  g.cards.me.push(g.me.strokes);if(g.opp)g.cards.opp.push(g.opp.strokes);paintCard();
  const gg=g;setTimeout(()=>{if(g!==gg)return;if(g.hole+1<g.order.length){g.hole++;startHole()}else finish()},1400)}
function paintCard(){const n=g.order.length,par=g.order.map(i=>HOLES[i].par);
  const cell=(v,p)=>v==null?'<td></td>':`<td class="${v<p?'under':v>p?'over':''}">${v}</td>`;
  // a compact scorecard, nine holes per table
  let h='';for(let s=0;s<n;s+=9){const idx=[...Array(Math.min(9,n-s)).keys()].map(i=>i+s);
    h+=`<table class="card"><tr><th>Hole</th>${idx.map(i=>`<th>${i+1}</th>`).join('')}</tr><tr><th>Par</th>${idx.map(i=>`<td>${par[i]}</td>`).join('')}</tr>`+
      `<tr><th>You</th>${idx.map(i=>cell(g.cards.me[i],par[i])).join('')}</tr>`+(g.opp?`<tr><th>${esc(g.oppName.split(' ')[0])}</th>${idx.map(i=>cell(g.cards.opp[i],par[i])).join('')}</tr>`:'')+'</table>'}
  $('cardwrap').innerHTML=h}
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function finish(){g.over=true;const me=total(g.cards.me),par=g.order.reduce((a,i)=>a+HOLES[i].par,0),st=$('status');
  $('actions').hidden=false;$('playactions').hidden=true;
  if(g.mode==='solo'){const d=me-par;st.textContent=`${me} strokes`;st.className='status win';
    let best=null;try{best=JSON.parse(localStorage.getItem('golf-best-'+g.order.length))}catch(e){}const isBest=!best||me<best;if(isBest)try{localStorage.setItem('golf-best-'+g.order.length,me)}catch(e){}
    $('substatus').textContent=(d===0?'Even par':d<0?`${-d} under par`:`${d} over par`)+(isBest?' · New personal best!':` · Your best: ${best}`);
    if(window.Acct&&Acct.profile){TimesLB.submit('golf',g.order.length===18?'h18':'h9',me).then(r=>{if(r&&r.rank)$('sub').textContent=`#${r.rank} on the ${g.order.length}-hole leaderboard`})}
    else $('sub').textContent='Sign in on the home screen to get on the leaderboard.';
    if(window.Acct)Acct.best('golf','h'+g.order.length,me,true);return}
  const op=total(g.cards.opp),w=me<op?'me':me>op?'opp':null;
  if(window.Acct)Acct.record('golf',g.mode==='bot'?'bot_'+g.level:'online',!w?'d':w==='me'?'w':'l');
  if(w==='me'){g.wins.me++;st.textContent='You win!';st.className='status win';blip(660,.15,'triangle',.08)}else if(w){g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot wins':g.oppName+' wins');st.className='status lose'}else st.textContent='Tie!';
  $('substatus').textContent=`${me} to ${op}`;$('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
$('again').onclick=()=>{if(!g)return;if(g.mode!=='net'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
// ---------- the other player ----------
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round&&m.m){const v=m.m;
    if(v.st){const s={x:+v.st.x,y:+v.st.y,strokes:+v.st.strokes|0,sunk:!!v.st.sunk,done:!!v.st.done};
      if(v.h===g.hole&&g.opp){Object.assign(g.opp,s);g.oppAnim=false;paint();draw();checkHole()}else if(v.h>g.hole)g.pendingOpp={h:v.h,s};return}
    // their putt: play it out here so you can watch, then the final spot arrives
    if(v.h===g.hole&&g.opp&&Number.isFinite(v.a)&&v.p>0&&v.p<=1){const h=HOLES[g.order[g.hole]];g.opp.x=+v.fx;g.opp.y=+v.fy;const r=putt(h,g.opp.x,g.opp.y,v.a,v.p,true);
      animate(r.frames,([x,y])=>{if(g.opp){g.opp.x=x;g.opp.y=y}},()=>{})}}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';$('actions').hidden=false;$('playactions').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
setInterval(()=>{if(g&&g.mode==='net'&&!g.oppLeft){const l=g.link;if(l.gone||(l.oppAge!=null&&l.oppAge>25000))onMessage({t:'leave'})}},1000);
// the bot plays the same hole alongside you, a putt every couple of seconds
function botNext(){clearTimeout(botTimer);const gg=g,hole=g.hole;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.hole!==hole||!g.opp||g.opp.done)return;
  const h=HOLES[g.order[g.hole]],o=g.opp;
  if(!o.strokes&&g.level!=='easy'){// a decent bot picks a good spot in the box
    let best=null;for(let k=0;k<12;k++){const x=h.start[0]+BR+Math.random()*(h.start[2]-h.start[0]-2*BR),y=h.start[1]+BR+Math.random()*(h.start[3]-h.start[1]-2*BR),d=distTo(h,x,y);if(!best||d<best.d)best={x,y,d}}o.x=best.x;o.y=best.y}
  const s=botPutt(h,o.x,o.y,g.level),from={x:o.x,y:o.y},r=putt(h,o.x,o.y,s.a,s.p,true);o.strokes++;paint();
  animate(r.frames,([x,y])=>{o.x=x;o.y=y},()=>{if(g!==gg)return;
    if(r.res==='water'){o.strokes++;o.x=from.x;o.y=from.y}
    if(r.res==='in'){o.sunk=true;o.done=true}else if(o.strokes>=capOf(h)){o.done=true;o.strokes=capOf(h)}
    paint();draw();if(o.done)checkHole();else botNext()})},1600+Math.random()*900)}
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><path d="M14 54V20L26 8H50V54Z" fill="#2f9e55" stroke="#f4f4f0" stroke-width="3" stroke-linejoin="round"/><circle cx="38" cy="22" r="4" fill="#101010"/><path d="M38 22V8" stroke="#ddd" stroke-width="1.6"/><path d="M38 8L46 10.5L38 13Z" fill="#e5484d"/><circle cx="26" cy="44" r="3.4" fill="#fff"/><path d="M27 41L35 27" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/></svg>'''

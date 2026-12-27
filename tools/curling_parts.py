import board_common as C
import os
CORE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'curling_core.js')).read()

CSS = C.CSS + r'''
main{max-width:520px}
.players{margin-bottom:8px}
.left{display:flex;gap:3px;margin-top:3px;min-height:9px}
.pl.r .left{justify-content:flex-end}
.left i{width:9px;height:9px;border-radius:50%;display:block}
.rink{position:relative;margin:0 auto;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;width:max-content}
#ice{display:block;border-radius:18px;touch-action:none}
.rink .ov{position:absolute;pointer-events:none;inset:0}
.rink .ov>*{pointer-events:auto}
.pwr{position:absolute;left:10px;bottom:16px;width:52px;height:min(58%,330px);border-radius:16px;background:rgba(25,25,25,.88);display:flex;flex-direction:column;align-items:center;padding:8px 0 10px;gap:6px;touch-action:none;cursor:ns-resize;color:#f3f1ec}
.pwr b{font-size:.84rem;font-variant-numeric:tabular-nums;white-space:nowrap}
.pwr .bar{position:relative;flex:1;width:20px;border-radius:10px;background:linear-gradient(to top,#5ac8ff,#6fd08c 38%,#ffd166 68%,#ff6b4a);pointer-events:none}
.pwr .knob{position:absolute;left:50%;width:36px;height:16px;margin:0 0 -8px -18px;border-radius:8px;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.55)}
.pwr .end{font-size:.64rem;font-weight:700;color:#c9c6bf}
.spins{position:absolute;right:10px;bottom:16px;display:flex;flex-direction:column;gap:8px;padding:8px 6px;border-radius:16px;background:rgba(25,25,25,.88);align-items:center;color:#f3f1ec}
.spins span{font-size:.7rem;font-weight:700}
.spins button{width:48px;height:48px;border-radius:12px;border:2px solid #4a4a4a;background:#2a2a2a;padding:0;display:grid;place-items:center;color:#f3f1ec}
.spins button svg{width:30px;height:30px}
.spins button[aria-checked="true"]{border-color:var(--accent);background:var(--accent);color:var(--accent-ink)}
#throwbtn,#lookbtn{position:absolute;left:50%;transform:translateX(-50%);bottom:16px;width:auto;box-shadow:0 6px 18px rgba(0,0,0,.4);white-space:nowrap}
#lookbtn{padding:14px 24px}
.hint{margin:0;text-align:center;color:var(--faint);font-size:.8rem}
.picks{display:flex;gap:8px;flex-wrap:wrap}
.picks button{flex:1;display:grid;place-items:center;padding:8px 6px;border-radius:14px;border:2px solid var(--line);background:var(--bg)}
.picks button[aria-checked="true"]{border-color:var(--accent)}
.picks svg{height:44px;width:auto;display:block}
.endpick{display:flex;flex-direction:column;gap:6px;font-size:.85rem;font-weight:600;color:var(--muted)}
'''

ENDS_PICK = r'''        <div class="endpick"><span id="endslbl">Ends (rounds) in a private room</span>
          <div class="seg" role="radiogroup" aria-labelledby="endslbl" id="endseg"><button type="button" role="radio" data-n="1">1</button><button type="button" role="radio" data-n="2">2</button><button type="button" role="radio" data-n="3">3</button><button type="button" role="radio" data-n="4">4</button></div></div>
'''

# stone colours and stone types; hidden until something is unlocked (owner's rule: locked things aren't shown)
STONE_PANEL = r'''    <div class="panel" id="stonepanel" hidden>
      <h2>Stones</h2>
      <div class="picks" id="colpicks" role="radiogroup" aria-label="Stone colors"></div>
      <p class="hint" id="colhint">The home team picks the colors.</p>
      <div class="picks" id="typepicks" role="radiogroup" aria-label="Stone type"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="rink" id="rink">
      <canvas id="ice" aria-label="Curling ice" tabindex="0"></canvas>
      <div class="ov" id="aimui" hidden>
        <div class="pwr" id="pwr" role="slider" tabindex="0" aria-label="Power" aria-valuemin="75" aria-valuemax="100" aria-valuenow="87"><b id="pval">87%</b><span class="end">100</span><div class="bar"><i class="knob" id="knob"></i></div><span class="end">75</span></div>
        <div class="spins" role="radiogroup" aria-label="Spin"><span>Spin</span>
          <button type="button" role="radio" id="spinl" aria-label="Curls left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21c0-8-3-13-10-15M12 3L7 6l3 5"/></svg></button>
          <button type="button" role="radio" id="spinr" aria-label="Curls right"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 21c0-8 3-13 10-15M12 3l5 3-3 5"/></svg></button></div>
        <button class="btn" id="throwbtn" type="button">Throw</button>
      </div>
      <div class="ov" id="lookui" hidden><button class="btn" id="lookbtn" type="button">Go to throw</button></div>
    </div>
''' + C.GAME_BOTTOM

# Written by Claude at the owner's request (Dec 2026); he plans to adjust it himself.
HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p><b>Goal:</b> Get your stones closer to the center of the rings than your opponent's. You take turns throwing 4 stones each for each round.</p>
  <p><b>Throw:</b> Drag left or right to aim your throw. Tap the curved arrow to choose which direction the stone will spin, and use the power meter on the left to control your power.</p>
  <p><b>Sweep:</b> Rub your finger across the screen in front of the stone to sweep the ice. Sweeping makes the stone travel farther and curve less.</p>
  <p><b>Score:</b> Only one player scores each round. You get 1 point for each stone that is closer to the center than your opponent's nearest stone. Get the most points after the final round to win!</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
const KEY='curl';
// ----- physics, rules and bots: from tools/curling_core.js (test with node tools/test_curling.js) -----
''' + CORE + r'''
// ---------- ends in a private room (quick match is always 2 ends, bot games 1) ----------
let roomEnds=1,hostEnds=0;try{roomEnds=Math.max(1,Math.min(4,+localStorage.getItem('curl-ends')||1))}catch(e){}
function paintEnds(){for(const b of $('endseg').children)b.setAttribute('aria-checked',+b.dataset.n===roomEnds?'true':'false')}
$('endseg').onclick=e=>{const n=+(e.target.dataset||{}).n;if(!n)return;roomEnds=n;try{localStorage.setItem('curl-ends',n)}catch(x){}paintEnds()};paintEnds();
// the host's choice travels to the player who joins as the room's tag ("e3")
const netEnds=j=>{const m=/^e([1-4])$/.exec(j.opp&&j.opp.meta||'');return m?+m[1]:j.seat==='b'&&hostEnds?hostEnds:2};

// ---------- drawing: a camera that slides along the sheet ----------
const cv=$('ice'),ctx=cv.getContext('2d'),SIDE=16,VW=SHEET+SIDE*2,TILE=600;
// Stone colours come in pairs (owner's idea, so the two sides never clash): the home team is the first colour for every end,
// the away team the second, and the home team's pick is used. Home = the host of a private room, whoever was waiting first in a
// quick match, or you against a bot. The kind of stone (classic, granite, gold) is each player's own.
const PAIRS=[{n:'Red and yellow',c:[['#e5484d','#a5262d','#ff8d8f'],['#f5c542','#b88a12','#ffe28a']]},
  {n:'Orange and purple',c:[['#f58a2e','#a9530e','#ffc592'],['#9a5be6','#5d2ca3','#d0aeff']]},
  {n:'Blue and green',c:[['#3f8cf0','#1b539e','#a9ceff'],['#3dbb63','#1b7838','#a6edb9']]}];
const TYPES=['Classic stones','Granite stones','Gold stones'];
const hasIt=(kind,i)=>!i||!!(window.ACH&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK[kind][i]]);
const pick={c:0,s:0};try{pick.c=+localStorage.getItem('curl-colors')||0;pick.s=+localStorage.getItem('curl-stone')||0}catch(e){}
const myLook=()=>({c:PAIRS[pick.c]&&hasIt('curlc',pick.c)?pick.c:0,s:TYPES[pick.s]&&hasIt('curls',pick.s)?pick.s:0});
const homeSide=()=>g.mode==='bot'?g.me:'B',lookOf=o=>g&&g.look&&g.look[o]||{c:0,s:0};
const handleOf=o=>PAIRS[g&&g.me?lookOf(homeSide()).c:0].c[g&&g.me?(o===homeSide()?0:1):(o==='A'?0:1)];
const HANDLE={get A(){return handleOf('A')},get B(){return handleOf('B')}};
// the other player's pick: {t:'look',c,s}, sent once when a match starts
function lookIn(m){if(!g||g.mode!=='net'||!PAIRS[m.c]||!TYPES[m.s])return;(g.look=g.look||{})[other(g.me||(g.seat==='a'?'A':'B'))]={c:m.c,s:m.s};stoneImg={};if(g.sc){marks();render()}}
function paintPicks(){const l=myLook(),btn=(k,i,on,label,svg)=>`<button type="button" role="radio" data-k="${k}" data-i="${i}" aria-checked="${on}" aria-label="${label}">${svg}</button>`;
  const cs=PAIRS.map((p,i)=>i).filter(i=>hasIt('curlc',i)),ts=TYPES.map((p,i)=>i).filter(i=>hasIt('curls',i));
  $('stonepanel').hidden=cs.length<2&&ts.length<2;$('colpicks').hidden=$('colhint').hidden=cs.length<2;$('typepicks').hidden=ts.length<2;
  $('colpicks').innerHTML=cs.map(i=>btn('c',i,l.c===i,PAIRS[i].n,`<svg viewBox="0 0 200 100">${stoneArt(PAIRS[i].c[0],l.s)}<g transform="translate(100)">${stoneArt(PAIRS[i].c[1],l.s)}</g></svg>`)).join('');
  $('typepicks').innerHTML=ts.map(i=>btn('s',i,l.s===i,TYPES[i],`<svg viewBox="0 0 100 100">${stoneArt(PAIRS[l.c].c[0],i)}</svg>`)).join('')}
$('stonepanel').onclick=e=>{const b=e.target.closest('[data-k]');if(!b)return;pick[b.dataset.k]=+b.dataset.i;try{localStorage.setItem(b.dataset.k==='c'?'curl-colors':'curl-stone',b.dataset.i)}catch(x){}
  const q=`[data-k="${b.dataset.k}"][data-i="${b.dataset.i}"]`;paintPicks();const n=$('stonepanel').querySelector(q);if(n)n.focus()};
// for achievements (each match reports a thing once, or again when it's bettered)
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('curl',k,v)}
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let S=1,dpr=1,VH=900,iceTile=null,houseImg=null,stoneImg={},cam=0;
// where the camera rests: at the rings (with room for guards), and at the throwing end
const camHouse=()=>BACK+46-VH,camThrow=()=>-VH*.2;
function sizeIce(){const aw=Math.min(innerWidth-32,488),ah=Math.max(400,innerHeight-232-(innerHeight>innerWidth?16:0));
  S=Math.min(aw/VW,ah/840);VH=Math.min(ah/S,1000);dpr=Math.min(2.5,window.devicePixelRatio||1);
  cv.style.width=VW*S+'px';cv.style.height=VH*S+'px';cv.width=Math.round(VW*S*dpr);cv.height=Math.round(VH*S*dpr);iceTile=houseImg=null;stoneImg={};dirty=true}
addEventListener('resize',()=>{if(!g)return;const atHouse=cam>TEE/2;sizeIce();if(!play&&!tween)cam=atHouse?camHouse():camThrow()});
const K=()=>S*dpr,px=x=>(x+VW/2)*K(),py=y=>(cam+VH-y)*K();
function mk(w,h){const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c}
function makeTile(){const k=K(),c=mk(cv.width,TILE*k),x=c.getContext('2d'),W=c.width,H=c.height;let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
  const gr=x.createLinearGradient(0,0,W,0);gr.addColorStop(0,'#cfe2ee');gr.addColorStop(.5,'#eaf4fa');gr.addColorStop(1,'#cfe2ee');x.fillStyle=gr;x.fillRect(0,0,W,H);
  // soft cloudy patches and long scratches make the ice visibly slide past
  for(let i=0;i<16;i++){const cx=rnd()*W,cy=rnd()*H,r=(50+rnd()*90)*k,w=rnd()<.5;for(const oy of [-H,0,H]){const g2=x.createRadialGradient(cx,cy+oy,0,cx,cy+oy,r);g2.addColorStop(0,w?'rgba(255,255,255,.5)':'rgba(150,190,215,.26)');g2.addColorStop(1,w?'rgba(255,255,255,0)':'rgba(150,190,215,0)');x.fillStyle=g2;x.fillRect(cx-r,cy+oy-r,2*r,2*r)}}
  for(let i=0;i<620;i++){x.fillStyle=rnd()<.5?'rgba(255,255,255,.75)':'rgba(110,155,185,.35)';x.beginPath();x.arc(rnd()*W,rnd()*H,(1+rnd()*1.8)*k,0,7);x.fill()}
  x.lineCap='round';for(let i=0;i<26;i++){const a=rnd()*W,b=rnd()*H*.8,l=(30+rnd()*90)*k;x.strokeStyle=rnd()<.5?'rgba(255,255,255,.7)':'rgba(120,165,195,.32)';x.lineWidth=(.8+rnd())*k;x.beginPath();x.moveTo(a,b);x.lineTo(a+(rnd()-.5)*24*k,b+l);x.stroke()}
  // boards along both sides, in blocks
  for(let i=0;i<6;i++){x.fillStyle=i%2?'#24507f':'#dfe6ea';x.fillRect(0,i*H/6,SIDE*k,H/6+1);x.fillRect(W-SIDE*k,i*H/6,SIDE*k,H/6+1)}
  x.fillStyle='rgba(0,0,0,.25)';x.fillRect((SIDE-3)*k,0,3*k,H);x.fillRect(W-SIDE*k,0,3*k,H);
  return c}
function makeHouse(){const k=K(),r=HOUSE+4,c=mk(2*r*k,2*r*k),x=c.getContext('2d');x.scale(k,k);x.translate(r,r);
  const ring=(q,col)=>{x.fillStyle=col;x.beginPath();x.arc(0,0,q,0,7);x.fill()};
  ring(HOUSE,'#3d7fc4');ring(EIGHT,'#eef6fb');ring(FOUR,'#d9484d');ring(BUTTON,'#f7fbfd');
  x.strokeStyle='rgba(20,50,80,.35)';x.lineWidth=1.5;for(const q of [HOUSE,EIGHT,FOUR,BUTTON]){x.beginPath();x.arc(0,0,q,0,7);x.stroke()}
  return c}
function stonePic(o){if(stoneImg[o])return stoneImg[o];const k=K(),r=R+2,c=mk(2*r*k,2*r*k),x=c.getContext('2d'),[h,d,l]=HANDLE[o];x.scale(k,k);x.translate(r,r);
  paintStone(x,h,d,l,lookOf(o).s);return stoneImg[o]=c}
// the stone itself: 0 classic grey, 1 granite (pale, with black, white and pink flecks), 2 gold
const BODY=[['#a9adb1','#777c81','#4d5155'],['#eceff1','#b9c0c6','#7d868d'],['#fff3b8','#eab72f','#94640c']];
const FLECK=['#2b2f33','#ffffff','#5b636a','#d59a8f','#2b2f33','#f6f8f9'];
const flecks=n=>Array.from({length:n},(_,i)=>{const a=i*2.39996,q=.69+.27*((i*37%23)/23);return [Math.cos(a)*q,Math.sin(a)*q,FLECK[i%6],.045+.03*((i*13)%5)/5]});
function paintStone(x,h,d,l,type){const B=BODY[type||0],g1=x.createRadialGradient(-6,-7,2,0,0,R);g1.addColorStop(0,B[0]);g1.addColorStop(.7,B[1]);g1.addColorStop(1,B[2]);x.fillStyle=g1;x.beginPath();x.arc(0,0,R,0,7);x.fill();
  if(type===1)for(const [a,b,c,r] of flecks(110)){x.fillStyle=c;x.beginPath();x.arc(a*R,b*R,r*R*.62,0,7);x.fill()}
  else if(type===2){x.lineCap='round';for(const [a0,a1,w,c] of [[3.5,4.7,2.4,'rgba(255,255,255,.9)'],[.5,1.3,1.8,'rgba(255,244,190,.75)'],[5.3,5.6,1.6,'rgba(255,255,255,.7)']]){x.strokeStyle=c;x.lineWidth=w;x.beginPath();x.arc(0,0,R*.82,a0,a1);x.stroke()}}
  else{x.fillStyle='rgba(30,33,36,.35)';for(let i=0;i<26;i++){const a=i*2.4,q=R*(.7+.24*((i*37%10)/10));x.fillRect(Math.cos(a)*q,Math.sin(a)*q,1.5,1.5)}}
  x.strokeStyle='rgba(0,0,0,.4)';x.lineWidth=1.2;x.beginPath();x.arc(0,0,R-.6,0,7);x.stroke();
  x.fillStyle=d;x.beginPath();x.arc(0,0,R*.66,0,7);x.fill();x.fillStyle=h;x.beginPath();x.arc(0,0,R*.58,0,7);x.fill();
  // the handle: this is what shows the stone turning
  x.lineCap='round';x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=8;x.beginPath();x.moveTo(1.5,-R*.32);x.lineTo(1.5,R*.62);x.stroke();
  x.strokeStyle=d;x.lineWidth=7;x.beginPath();x.moveTo(0,-R*.34);x.lineTo(0,R*.6);x.stroke();x.strokeStyle=l;x.lineWidth=3.6;x.beginPath();x.moveTo(0,-R*.34);x.lineTo(0,R*.6);x.stroke()}
// the same three as small pictures, for the menu and the players' names
const stoneArt=([h,d,l],type)=>{const B=BODY[type||0];return `<circle cx="50" cy="50" r="45" fill="${B[1]}" stroke="${B[2]}" stroke-width="3"/>${type===1?flecks(80).map(([a,b,c,r])=>`<circle cx="${(50+a*45).toFixed(1)}" cy="${(50+b*45).toFixed(1)}" r="${(r*30).toFixed(1)}" fill="${c}"/>`).join(''):type===2?'<path d="M14 40A38 38 0 0 1 42 13" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".9"/><path d="M85 64A38 38 0 0 1 66 84" stroke="#fff4be" stroke-width="4" stroke-linecap="round" fill="none" opacity=".8"/>':''}<circle cx="50" cy="50" r="31" fill="${h}" stroke="${d}" stroke-width="5"/><path d="M50 34V76" stroke="${d}" stroke-width="15" stroke-linecap="round"/><path d="M50 34V76" stroke="${l}" stroke-width="7" stroke-linecap="round"/>`};
const stoneSVG=o=>stoneArt(HANDLE[o],lookOf(o).s);
paintPicks();if(window.Acct&&Acct.on)Acct.on(()=>{if(!g)paintPicks()});
function drawStone(s,glow){const im=stonePic(s.o),k=K(),X=px(s.x),Y=py(s.y);if(Y<-60*k||Y>cv.height+60*k)return;
  ctx.fillStyle='rgba(20,50,75,.28)';ctx.beginPath();ctx.ellipse(X+3*k,Y+5*k,R*k,R*k,0,0,7);ctx.fill();
  if(glow){ctx.strokeStyle='rgba(255,209,102,'+(.65+.35*Math.sin(performance.now()/220))+')';ctx.lineWidth=5*k;ctx.beginPath();ctx.arc(X,Y,(R+6)*k,0,7);ctx.stroke()}
  ctx.save();ctx.translate(X,Y);ctx.rotate(s.rot||0);ctx.drawImage(im,-im.width/2,-im.height/2);ctx.restore()}
let dirty=true,fx=[],trail=[];
function render(){dirty=true;if(g)paintStatus()}
function draw(){if(!g||!cv.width)return;dirty=false;const k=K(),W=cv.width,H=cv.height;if(!iceTile){iceTile=makeTile();houseImg=makeHouse()}
  ctx.clearRect(0,0,W,H);
  for(let i=Math.floor(cam/TILE);i*TILE<cam+VH;i++)ctx.drawImage(iceTile,0,Math.round(py((i+1)*TILE)));
  const line=(y,col,w)=>{const Y=py(y);if(Y<-20||Y>H+20)return;ctx.fillStyle=col;ctx.fillRect(SIDE*k,Y-w*k/2,W-2*SIDE*k,w*k)};
  if(py(TEE-HOUSE)>0)ctx.drawImage(houseImg,px(0)-houseImg.width/2,py(TEE)-houseImg.height/2);
  // center line, far hog line, tee line, back line; and the line at the throwing end
  ctx.fillStyle='rgba(30,70,110,.4)';ctx.fillRect(px(0)-k,0,2*k,H);
  line(HOG,'#c8323a',9);line(TEE,'rgba(30,70,110,.45)',2);line(BACK,'rgba(30,70,110,.6)',3);line(760,'#c8323a',9);line(-60,'rgba(30,70,110,.45)',2);
  // swept ice shines for a moment
  for(const m of trail){ctx.globalAlpha=m.a*.6;ctx.fillStyle='#fff';ctx.beginPath();ctx.ellipse(px(m.x),py(m.y),24*k,9*k,m.r,0,7);ctx.fill()}ctx.globalAlpha=1;
  if(phase==='aim'||(play&&play.aim))drawAim();
  if(play){const me=play.sim.me;for(const b of play.sim.bs)if(b.in)drawStone(b);
    if(me.in&&!play.sim.done&&!play.sim.touched){const br=play.mine?(sweeping()?broom:null):play.lv>0?{x:me.x+Math.sin(play.sim.n/5)*34,y:me.y+58}:null;if(br)drawBroom(br,play.p)}}
  else{const cnt=g.count||[];g.stones.forEach((s,i)=>drawStone(s,cnt.includes(i)));if(phase==='aim'||phase==='down')drawStone({o:g.turn,x:0,y:0,rot:0})}
  for(const p of fx){ctx.globalAlpha=Math.max(0,p.t/p.T);ctx.fillStyle=p.c;ctx.beginPath();ctx.arc(px(p.x),py(p.y),p.r*k,0,7);ctx.fill()}ctx.globalAlpha=1;
  if(play&&!play.sim.done)drawMap()}
function drawBroom(b,p){const k=K(),X=px(b.x),Y=py(b.y),sd=b.x>play.sim.me.x?1:-1;ctx.lineCap='round';
  ctx.strokeStyle='rgba(0,0,0,.25)';ctx.lineWidth=7*k;ctx.beginPath();ctx.moveTo(X+4*k,Y+6*k);ctx.lineTo(X+sd*92*k,Y+76*k);ctx.stroke();
  ctx.strokeStyle='#2b2b2b';ctx.lineWidth=7*k;ctx.beginPath();ctx.moveTo(X,Y);ctx.lineTo(X+sd*90*k,Y+70*k);ctx.stroke();
  ctx.fillStyle=HANDLE[p][1];ctx.beginPath();ctx.roundRect(X-25*k,Y-9*k,50*k,18*k,7*k);ctx.fill();ctx.fillStyle=HANDLE[p][0];ctx.beginPath();ctx.roundRect(X-22*k,Y-7*k,44*k,10*k,5*k);ctx.fill()}
// how far along the sheet the stone is, since the rings aren't on screen for most of the slide
function drawMap(){const k=K(),x=cv.width-(SIDE+16)*k,t=26*k,h=Math.min(cv.height*.34,250*k),Y=y=>t+h*(1-Math.max(0,Math.min(1,y/(BACK+60)))),y=play.sim.me.y;
  ctx.fillStyle='rgba(25,25,25,.78)';ctx.beginPath();ctx.roundRect(x-13*k,t-14*k,26*k,h+28*k,13*k);ctx.fill();ctx.strokeStyle='#777';ctx.lineWidth=2*k;ctx.beginPath();ctx.moveTo(x,Y(0));ctx.lineTo(x,Y(BACK));ctx.stroke();
  for(const [q,c] of [[9,'#3d7fc4'],[6,'#eef6fb'],[3,'#d9484d']]){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,Y(TEE),q*k,0,7);ctx.fill()}
  if(play.sim.me.in){ctx.fillStyle=HANDLE[play.p][0];ctx.strokeStyle='#fff';ctx.lineWidth=1.6*k;ctx.beginPath();ctx.arc(x,Y(y),5.5*k,0,7);ctx.fill();ctx.stroke()}}
// the aim: a line from the stone, the range it can move in, and marks that point at the center and the edges of the rings
const MARKY=560;
function drawAim(){const k=K(),a=play?play.shot.a:aim.a,s=play?play.shot.s:aim.s,[lo,hi]=aimRange(s),at=(q,y)=>[px(q*y/TEE),py(y)];
  ctx.fillStyle='rgba(255,180,60,.2)';ctx.beginPath();ctx.moveTo(px(0),py(0));ctx.lineTo(...at(lo,MARKY));ctx.lineTo(...at(hi,MARKY));ctx.fill();
  for(const [q,c] of [[-HOUSE,'#3d7fc4'],[-EIGHT,'#8fb7dc'],[-FOUR,'#d9484d'],[0,'#1c1c1c'],[FOUR,'#d9484d'],[EIGHT,'#8fb7dc'],[HOUSE,'#3d7fc4']]){const [X,Y]=at(q,MARKY);ctx.fillStyle=c;ctx.beginPath();ctx.arc(X,Y-13*k,(q?3.4:4.4)*k,0,7);ctx.fill()}
  const [X,Y]=at(a,MARKY);ctx.strokeStyle='#fff';ctx.lineWidth=7*k;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(px(0),py(R));ctx.lineTo(X,Y);ctx.stroke();
  ctx.strokeStyle='#e0651a';ctx.lineWidth=3.4*k;ctx.setLineDash([12*k,8*k]);ctx.lineDashOffset=calm?0:-performance.now()/40*k;ctx.beginPath();ctx.moveTo(px(0),py(R));ctx.lineTo(X,Y);ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle='#e0651a';ctx.strokeStyle='#fff';ctx.lineWidth=2*k;ctx.beginPath();ctx.moveTo(X,Y-6*k);ctx.lineTo(X-9*k,Y+11*k);ctx.lineTo(X+9*k,Y+11*k);ctx.closePath();ctx.fill();ctx.stroke()}

// ---------- the loop: camera moves, the sliding stone, sweeping, ice spray ----------
let looping=false,last=0,tween=null,play=null,phase='',turnTok=0;
const aim={a:0,f:.5,s:1};
function startLoop(){if(looping)return;looping=true;last=performance.now();requestAnimationFrame(loop)}
function loop(now){if(!g){looping=false;play=tween=null;return}
  const dt=Math.min(.05,Math.max(0,(now-last)/1000));last=now;
  if(tween){const t=Math.min(1,(now-tween.t0)/tween.ms),e=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;cam=tween.from+(tween.to-tween.from)*e;dirty=true;if(t>=1){const f=tween.done;tween=null;if(f)f()}}
  if(play)advance(dt);
  sweepE*=Math.exp(-dt/.22);
  if(fx.length){for(const p of fx){p.t-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=.94;p.vy*=.94}fx=fx.filter(p=>p.t>0);dirty=true}
  if(trail.length){for(const m of trail)m.a-=dt*.9;trail=trail.filter(m=>m.a>0);dirty=true}
  if(dirty||(!calm&&phase==='aim')||(g&&g.count&&g.count.length))draw();
  requestAnimationFrame(loop)}
function moveCam(to,ms,done){if(calm||Math.abs(to-cam)<2)ms=Math.min(ms,60);tween={from:cam,to,ms,t0:performance.now(),done}}
function hiss(v){if(!soundOn()||!ac)return;const n=ac.sampleRate*.09|0,b=ac.createBuffer(1,n,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*(1-i/n);
  const s=ac.createBufferSource(),f=ac.createBiquadFilter(),q=ac.createGain();s.buffer=b;f.type='highpass';f.frequency.value=2600;q.gain.value=v;s.connect(f).connect(q).connect(ac.destination);s.start()}
function spray(x,y,n){if(calm)return;for(let i=0;i<n&&fx.length<160;i++){const a=Math.random()*6.28,v=40+Math.random()*150,T=.3+Math.random()*.35;fx.push({x:x+(Math.random()-.5)*40,y:y+(Math.random()-.5)*14,vx:Math.cos(a)*v,vy:Math.sin(a)*v*.6+60,r:1.8+Math.random()*3.4,t:T,T,c:['#fff','#5f9fc9','#8cc3e6'][Math.random()*3|0]})}}
// one frame of a throw. Your own throw takes its sweeping from your finger; the other side's comes from the messages (or the bot's plan).
function advance(dt){const P=play,sim=P.sim;if(g.over){play=null;return}
  if(P.hold)return;P.acc+=dt;
  while(P.acc>=1/HZ&&!sim.done){
    if(sim.n%BLOCK===0){const i=sim.n/BLOCK;
      if(P.mine)P.sw+=P.lvq=String(sim.touched?0:Math.min(4,Math.round(sweepE*4)));
      else if(P.plan){P.lvq=P.plan(sim)}
      else{const src=P.src.sw;if(i<src.length)P.lvq=src[i];else if(P.src.full)P.lvq='0';else{P.acc=0;break}}
      P.lv=+P.lvq/4;
      if(P.lv>0&&sim.me.in){const me=sim.me,bx=P.mine?broom.x:me.x+Math.sin(sim.n/5)*34,by=P.mine?broom.y:me.y+58;spray(bx,by,P.lv>.5?5:3);if(sim.n%12===0){trail.push({x:bx,y:by,a:1,r:(Math.random()-.5)*.5});hiss(.05*P.lv)}}}
    P.acc-=1/HZ;sim.step(P.lv);if(sim.lastHit>8){blip(170+Math.min(260,sim.lastHit*.5),.12,'triangle',Math.min(.12,.03+sim.lastHit/4000));spray(sim.hitAt[0],sim.hitAt[1],Math.min(12,sim.lastHit/30|0))}}
  // the camera keeps the stone low on the screen, so there's room ahead of it to sweep
  const me=sim.me;if(!P.camStop&&me.in)cam=Math.max(cam,Math.min(camHouse(),Math.max(camThrow(),me.y-VH*.26)));if(!me.in&&cam<camHouse()&&!tween)moveCam(camHouse(),500);
  dirty=true;
  if(P.mine&&g.mode==='net'&&!sim.done&&performance.now()-P.sent>380)sendLive();
  if(sim.done){if(P.fin)return;P.fin=true;finish(P)}}

// ---------- sweeping: rub the ice in front of your stone ----------
let sweepE=0,rub=null;const broom={x:0,y:0};
const sweeping=()=>sweepE>.12;
function icePt(e){const r=cv.getBoundingClientRect();return [(e.clientX-r.left)/S-VW/2,cam+VH-(e.clientY-r.top)/S]}
const canSweep=()=>play&&play.mine&&!play.hold&&!play.sim.done&&play.sim.me.in&&!play.sim.touched;
function rubTo(e){if(!canSweep()||!rub)return;const [x,y]=icePt(e),me=play.sim.me,d=Math.hypot(e.clientX-rub.x,e.clientY-rub.y)/S;rub.x=e.clientX;rub.y=e.clientY;
  // anywhere from the stone to a good way in front of it counts, so your finger doesn't have to cover the stone
  if(Math.abs(x-me.x)<150&&y>me.y-10&&y<me.y+330){sweepE=Math.min(1,sweepE+d/420);broom.x=Math.max(me.x-52,Math.min(me.x+52,x));broom.y=me.y+58}}
// ---------- aiming ----------
let adrag=null;
cv.addEventListener('pointerdown',e=>{if(!g)return;if(canSweep()){rub={x:e.clientX,y:e.clientY};cv.setPointerCapture(e.pointerId)}
  else if(phase==='aim'){adrag={x:e.clientX,a:aim.a};cv.setPointerCapture(e.pointerId)}});
cv.addEventListener('pointermove',e=>{if(rub){for(const q of e.getCoalescedEvents&&e.getCoalescedEvents().length?e.getCoalescedEvents():[e])rubTo(q)}else if(adrag&&phase==='aim'){aim.a=clampAim(adrag.a+(e.clientX-adrag.x)*1.7,aim.s);dirty=true}
  else if(canSweep()&&(e.buttons||e.pointerType==='mouse')){rub={x:e.clientX,y:e.clientY}}});
for(const t of ['pointerup','pointercancel'])cv.addEventListener(t,()=>{rub=adrag=null});
function setSpin(s){aim.s=s;aim.a=clampAim(aim.a,s);try{localStorage.setItem('curl-spin',s)}catch(e){}paintAim()}
$('spinl').onclick=()=>setSpin(-1);$('spinr').onclick=()=>setSpin(1);
const pw=$('pwr');let pdrag=null;
// the bar moves in half-percent steps, so a throw you liked can be repeated
function setF(f){aim.f=Math.round(Math.max(0,Math.min(1,f))*50)/50;paintAim()}
function paintAim(){const p=75+aim.f*25;$('pval').textContent=(Number.isInteger(p)?p:p.toFixed(1))+'%';$('knob').style.bottom=aim.f*100+'%';pw.setAttribute('aria-valuenow',p);
  $('spinl').setAttribute('aria-checked',aim.s<0?'true':'false');$('spinr').setAttribute('aria-checked',aim.s>0?'true':'false');dirty=true}
function pwAt(e){const r=pw.querySelector('.bar').getBoundingClientRect();return (r.bottom-e.clientY)/r.height}
pw.addEventListener('pointerdown',e=>{const f=pwAt(e);if(Math.abs(f-aim.f)>.09)setF(f);pdrag=aim.f-pwAt(e);pw.setPointerCapture(e.pointerId)});
pw.addEventListener('pointermove',e=>{if(pdrag!=null)setF(pwAt(e)+pdrag)});
for(const t of ['pointerup','pointercancel'])pw.addEventListener(t,()=>{pdrag=null});
pw.addEventListener('keydown',e=>{const d={ArrowUp:1,ArrowRight:1,ArrowDown:-1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();setF(aim.f+d*.02)}});
cv.addEventListener('keydown',e=>{if(!g)return;
  if(phase==='aim'){const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();aim.a=clampAim(aim.a+d*4,aim.s);dirty=true}else if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();setF(aim.f+(e.key==='ArrowUp'?.02:-.02))}else if(e.key==='Enter'){e.preventDefault();myThrow()}}
  else if(canSweep()&&e.key===' '){e.preventDefault();if(!e.repeat){sweepE=Math.min(1,sweepE+.45);broom.x=play.sim.me.x+(Math.random()-.5)*60;broom.y=play.sim.me.y+58}}});
$('lookbtn').onclick=()=>{if(phase==='look')goAim()};$('throwbtn').onclick=()=>{if(phase==='aim')myThrow()};

// ---------- players, turns and scoring ----------
// players are "A" and "B". A throws first in odd rounds online; against a bot, the bot throws first, so you get the last stone.
// g.k = throws made this end, g.end = which end, g.sc = points
function newRound(){
  g.me=g.mode==='bot'||g.seat==='a'?'A':'B';if(!g.ends)g.ends=1;
  const odd=g.round%2===1,first=g.mode==='bot'?(odd?'B':'A'):(odd?'A':'B');
  Object.assign(g,{stones:[],k:0,end:1,sc:{A:0,B:0},first,turn:first,count:[],over:false,busy:false,myRe:false,oppRe:false,note:''});
  g.look=g.look||{};stoneImg={};if(!g.look[g.me]){g.look[g.me]=myLook();if(g.mode==='net')g.link.send({t:'look',...myLook()})}
  play=tween=null;liveSrc=null;fx=[];trail=[];clearPend();
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  marks();sizeIce();cam=camHouse();startLoop();startTurn()}
function marks(){$('mkme').innerHTML=stoneSVG(g.me);$('mkopp').innerHTML=stoneSVG(other(g.me))}
const oppN=()=>g.mode==='bot'?'The bot':g.oppName;
function setPhase(p){phase=p;$('aimui').hidden=p!=='aim';$('lookui').hidden=p!=='look';dirty=true}
function startTurn(){turnTok++;g.busy=false;setPhase('');
  if(g.turn===g.me){setPhase('look');if(g.aimed===tk()){goAim(true)}}
  paintStatus();render();
  if(g.mode==='bot'&&g.turn!==g.me)botTurn();
  else if(g.turn!==g.me&&liveSrc)startLive()}
// one number per throw in a round, so a late message can't land on the wrong throw
const tk=()=>g.end*100+g.k;
const leftOf=p=>{const thrown=p===g.first?Math.ceil(g.k/2):Math.floor(g.k/2);return STONES-thrown};
function paintStatus(){const op=other(g.me);
  $('scme').textContent=g.sc?g.sc[g.me]:0;$('scopp').textContent=g.sc?g.sc[op]:0;if(!g.sc)return;
  const dots=p=>`<span class="left" aria-label="Stones left: ${leftOf(p)}">${`<i style="background:${HANDLE[p][0]}"></i>`.repeat(Math.max(0,leftOf(p)))}</span>`;$('smme').innerHTML=dots(g.me);$('smopp').innerHTML=dots(op);
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  if(g.over){setPhase('');return}if(g.show)return;
  const st=$('status'),mine=g.turn===g.me;st.className='status';
  st.textContent=play?(mine?'Sweep!':(g.mode==='bot'?'Bot throws':g.oppName+' throws')):mine?'Your throw':(g.mode==='bot'?'Bot is lining up…':g.oppName+' is lining up…');
  const tag=g.end>g.ends?'Extra end':g.ends>1?`End ${g.end} of ${g.ends}`:'';
  let sub=tag;if(g.note)sub=g.note;else if(mine)sub=play?'Rub the ice in front of the stone.':phase==='aim'||phase==='down'?'Drag to aim. Set the power and spin.':g.k?'Remember where the stones are.':tag||'Closest to the center scores.';
  $('substatus').textContent=sub}
function goAim(now){g.aimed=tk();g.note='';setPhase('down');paintStatus();const tok=turnTok;let sp=0;try{sp=+localStorage.getItem('curl-spin')}catch(e){}
  if(sp)aim.s=sp<0?-1:1;aim.a=clampAim(aim.a,aim.s);paintAim();
  moveCam(camThrow(),now?60:1500,()=>{if(tok!==turnTok||!g||g.over)return;setPhase('aim');cv.focus({preventScroll:true})})}
// a throw is remembered until it's over, so refreshing the page in the middle replays it instead of giving you another try
const PEND='curl-throw',pendId=()=>g.mode==='net'?g.link.mid:'bot';
function clearPend(){try{localStorage.removeItem(PEND)}catch(e){}}
function myThrow(){const shot={a:Math.round(aim.a*10)/10,f:aim.f,s:aim.s};try{localStorage.setItem(PEND,JSON.stringify({id:pendId(),r:g.round,k:tk(),shot}))}catch(e){}launch(shot)}
function launch(shot){g.busy=true;setPhase('');sweepE=0;rub=null;play={mine:true,p:g.me,shot,sim:makeSim(g.stones,shot,g.me),acc:0,sw:'',lv:0,lvq:'0',sent:0};cam=camThrow();tween=null;blip(150,.18,'sine',.09);if(g.mode==='net')sendLive();paintStatus()}
function sendLive(){play.sent=performance.now();g.link.send({t:'live',r:g.round,k:tk(),...play.shot,sw:play.sw})}
const okShot=m=>m&&Number.isFinite(m.a)&&Math.abs(m.a)<=AIM_MAX&&m.f>=0&&m.f<=1&&(m.s===1||m.s===-1)&&typeof m.sw==='string'&&/^[0-4]{0,700}$/.test(m.sw);
// ----- the other player's throw: shown live from small messages; the final positions come with the real move -----
let liveSrc=null;
function liveIn(m){if(!g||g.mode!=='net'||g.over||(g.link&&g.link.dummy)||m.r!==g.round||!okShot(m))return;
  if(liveSrc&&liveSrc.k===m.k){if(m.sw.length>liveSrc.sw.length&&m.a===liveSrc.a)liveSrc.sw=m.sw;return}
  liveSrc={k:m.k,a:m.a,f:m.f,s:m.s,sw:m.sw};if(!g.busy&&g.turn!==g.me)startLive()}
function startLive(){if(!liveSrc)return;if(liveSrc.k!==tk()){if(liveSrc.k<tk())liveSrc=null;return}showThrow({a:liveSrc.a,f:liveSrc.f,s:liveSrc.s},{src:liveSrc})}
// go down to the throwing end, show the aim for a moment, then let it slide
function showThrow(shot,how){const gg=g,p=g.turn;g.busy=true;g.note='';setPhase('');moveCam(camThrow(),1000,()=>{if(g!==gg||g.over)return;
  play=Object.assign({p,shot,sim:makeSim(g.stones,shot,p),acc:0,sw:'',lv:0,lvq:'0',hold:true,aim:true},how);const P=play;paintStatus();dirty=true;
  setTimeout(()=>{if(g!==gg||play!==P)return;P.hold=P.aim=false;blip(150,.18,'sine',.09)},how.src?450:900)});paintStatus()}
const okFin=m=>m&&okShot(m)&&m.fin&&Array.isArray(m.fin.st)&&m.fin.st.length<=STONES*2&&m.fin.st.every(s=>Array.isArray(s)&&(s[0]==='A'||s[0]==='B')&&s.slice(1,4).every(Number.isFinite));
// the real move arrives: if that throw is already on screen, hand it over so the slide can finish
function moveNow(m){if(!g||!okFin(m)||(g.link&&g.link.dummy))return false;if(liveSrc&&liveSrc.k===m.k&&g.busy&&tk()===m.k){liveSrc.sw=m.sw;liveSrc.full=m;return true}return false}
function theirMove(m){if(!g||g.over||g.turn===g.me||!okFin(m)||m.k!==tk())return;
  if(g.link&&g.link.dummy){apply(m.fin,g.turn);return}   // catching up after a reload: no animation
  liveSrc={k:m.k,a:m.a,f:m.f,s:m.s,sw:m.sw,full:m};startLive()}
function replayOwn(m){if(g&&okFin(m)&&m.k===tk()&&g.turn===g.me){clearPend();apply(m.fin,g.me)}}
// the slide is over
function finish(P){let fin;
  if(P.src&&P.src.full){fin=P.src.full.fin}
  else{const r=settle(g.stones,P.sim,P.p,g.k);fin={st:r.st.map(s=>[s.o,s.x,s.y,s.rot]),n:r.note}}
  if(P.mine){const r=P.sim;
    // achievements: the other side's stones sent off the ice by this throw, and a throw that rests on the button
    if(fin.n!=='guard'){const out=r.out.filter(b=>b.o!==P.p).length;if(out>=2)reach('out',out);if(r.me.in&&distTee(r.me)<=BUTTON)reach('button',1)}
    clearPend();if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{k:tk(),...P.shot,sw:P.sw,fin}})}
  const gg=g;if(cam<camHouse()-2)moveCam(camHouse(),650);
  setTimeout(()=>{if(g!==gg||play!==P||g.over)return;play=null;liveSrc=null;apply(fin,P.p)},900)}
function apply(fin,p){g.stones=fin.st.map(s=>({o:s[0],x:s[1],y:s[2],rot:s[3]}));g.k++;
  g.note=fin.n==='guard'?'Early guards are protected. The stones were put back.':fin.n==='out'?(p===g.me?'Your stone went out of play.':(g.mode==='bot'?"The bot's stone went out of play.":g.oppName+"'s stone went out of play.")):'';
  if(g.k<STONES*2){g.turn=other(p);cam=tween?cam:camHouse();startTurn();return}
  endOfEnd()}
// all 8 stones are down: count, then the next end (or an extra one if it's tied after the last)
function endOfEnd(){const c=countEnd(g.stones),gg=g;g.busy=true;g.show=true;setPhase('');if(c.who)g.sc[c.who]+=c.n;if(c.who===g.me&&c.n>=3)reach('end',c.n);g.count=c.list.map(s=>g.stones.indexOf(s));g.note='';
  const pts=c.n===1?'1 point':c.n+' points',st=$('status');st.className='status';
  const why=!c.who?'Nobody scored':c.who===g.me?`You score ${pts}`:`${oppN()} scores ${pts}`;
  const last=g.end>=g.ends,tie=g.sc.A===g.sc.B;paintStatus();
  if(last&&!tie){if(g.end>g.ends&&g.sc[g.me]>g.sc[other(g.me)])reach('extra',1);g.show=false;g.busy=false;endRound(g.sc.A>g.sc.B?'A':'B',g.ends>1||g.end>1?`Final score ${g.sc[g.me]}–${g.sc[other(g.me)]}`:why);return}
  st.textContent=why;blip(c.who===g.me?620:260,.2,'triangle');$('substatus').textContent=last?'Tied! Playing an extra end.':'Next end coming up.';
  // whoever scored throws first next; if nobody did, the order stays
  setTimeout(()=>{if(g!==gg||g.over)return;g.show=false;if(c.who)g.first=c.who;g.end++;g.k=0;g.stones=[];g.count=[];g.turn=g.first;cam=camHouse();startTurn();if(queue.length)drain()},g.link&&g.link.dummy?50:3600)}

// rejoin: redraw from g; a throw that was still sliding when the page closed is thrown again exactly the same way
function restoreView(){play=tween=null;liveSrc=null;fx=[];trail=[];g.show=false;marks();sizeIce();cam=camHouse();startLoop();
  if(g.over){setPhase('');paintStatus();return}
  startTurnQuiet()}
function startTurnQuiet(){turnTok++;setPhase('');let q=null;try{q=JSON.parse(localStorage.getItem(PEND))}catch(e){}
  const hit=()=>g.turn===g.me&&q&&q.id===pendId()&&q.r===g.round&&q.k===tk()&&okShot({...q.shot,sw:''});
  if(hit()){const gg=g,go=()=>{if(g!==gg||g.over||!hit())return;if(g.link&&g.link.dummy){setTimeout(go,120);return}turnTok++;launch(q.shot)};paintStatus();setTimeout(go,300);return}
  if(g.turn===g.me){setPhase('look');if(g.aimed===tk())goAim(true)}paintStatus()}
function botKick(){if(!g.over&&!g.busy&&g.turn!==g.me)botTurn()}

function botTurn(){clearTimeout(botTimer);const gg=g,tok=turnTok;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.busy||tok!==turnTok||g.turn===g.me)return;
  const p=g.turn,{shot,sweep}=botShot(g.stones,p,g.k,g.level,g.sc[p]-g.sc[g.me],g.end>=g.ends);
  showThrow(shot,{plan:sim=>sweep&&!sim.touched&&sim.me.y>sweep[0]&&sim.me.y<sweep[1]?String(sweep[2]):'0'})},1300)}
// local tests only
if(location.hostname==='localhost'&&/[?&]curltest/.test(location.search))window.__curl={g:()=>g,aim,play:()=>play,cam:()=>cam,phase:()=>phase,setSpin,setF,S:()=>S,sweepE:()=>sweepE,live:()=>liveSrc};
'''

ICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="8" y="8" width="48" height="48" rx="8" fill="#e4f0f7"/><circle cx="32" cy="29" r="19" fill="#3d7fc4"/><circle cx="32" cy="29" r="13" fill="#eef6fb"/><circle cx="32" cy="29" r="7" fill="#d9484d"/><circle cx="32" cy="29" r="2.4" fill="#fff"/><g transform="translate(41 42)"><circle r="10" fill="#6c7176"/><circle r="6.4" fill="#f5c542" stroke="#b88a12" stroke-width="1.4"/><path d="M0 -3V5.4" stroke="#8a6508" stroke-width="3" stroke-linecap="round"/></g><g transform="translate(21 37)"><circle r="8" fill="#6c7176"/><circle r="5" fill="#e5484d" stroke="#a5262d" stroke-width="1.2"/><path d="M-2 -1L3 3" stroke="#7d1a20" stroke-width="2.6" stroke-linecap="round"/></g></svg>'

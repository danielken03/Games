# Sea Battle's own parts (it was called Battleship), copied from battleship/index.html.
# There is no build script for Sea Battle: the page itself is edited directly, and this file is kept in step with it.

CSS = r'''/* game */
.players{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;margin:2px 0 12px}
.pl{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:16px;background:var(--surface);border:2px solid var(--line);min-width:0;transition:border-color .2s,background .2s}
.pl.r{flex-direction:row-reverse;text-align:right}
.pl .nm{font-weight:700;font-size:.92rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pl .who{min-width:0}
.pl small{display:block;color:var(--faint);font-size:.72rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pl .sc{font-family:var(--display);font-weight:800;font-size:1.3rem;margin-left:auto}
.pl.r .sc{margin-left:0;margin-right:auto}
.pl.turn{border-color:var(--accent);background:var(--surface2)}
.vs{color:var(--faint);font-weight:700;font-size:.8rem}
.status{font-family:var(--display);font-weight:800;font-size:1.25rem;margin:0;line-height:1.2}
.status.win{color:var(--online)}.status.lose{color:var(--danger)}
.substatus{margin:0;color:var(--muted);font-size:.85rem;line-height:1.35;min-height:1.2em}
.arena{display:grid;grid-template-columns:1fr 40%;grid-template-areas:"info small" "big big";gap:14px 12px;align-items:start}
.arena.placing{grid-template-areas:"big big"}
.info{grid-area:info;display:flex;flex-direction:column;gap:8px;min-width:0}
.slotS{grid-area:small;min-width:0}.slotB{grid-area:big;min-width:0}
.bwrap{will-change:transform}
.lbl{font-size:.7rem;font-weight:700;color:var(--faint);letter-spacing:.08em;text-transform:uppercase;margin:0 0 6px;display:flex;justify-content:space-between;gap:6px}
.slotS .lbl{font-size:.6rem;margin-bottom:4px}
.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:2px;background:#132a44;padding:4px;border-radius:12px;touch-action:manipulation;user-select:none;-webkit-user-select:none}
.slotS .grid{gap:1px;padding:2px;border-radius:7px}
.c{position:relative;border:0;padding:0;margin:0;background:#1f4166;border-radius:4px;aspect-ratio:1;display:grid;place-items:center;font:inherit;font-size:.72rem;font-weight:800;color:#ffe7a6;cursor:default}
.slotS .c{border-radius:2px;font-size:0}
.grid.aim .c:not(.m):not(.h):not(.s){cursor:crosshair}
.grid.aim .c:not(.m):not(.h):not(.s):hover{background:#2c5a8a}
.c .pc{position:absolute;inset:2px;background:#93a7bc;pointer-events:none}
.c.s .pc{background:#c2546a}
.c.m::after{content:"";width:26%;height:26%;border-radius:50%;background:#a9c1d9;opacity:.85;animation:pop .25s ease-out}
.c.h::after{content:"";position:relative;width:62%;height:62%;border-radius:50%;background:radial-gradient(circle,#ffe08a 0 28%,#ff6b4a 30% 68%,transparent 70%);animation:pop .3s ease-out}
.c.x{background:#18334f}
.c.x::after{content:"";width:14%;height:14%;border-radius:50%;background:#46698d}
.c.r::before{content:"";position:absolute;inset:16%;border:2px dashed #ffd166;border-radius:50%}
.c.son{box-shadow:inset 0 0 0 2px rgba(255,209,102,.55)}
.c .cnt{position:absolute;top:1px;right:2px;font-size:.62rem;line-height:1;color:#ffd166;z-index:1;pointer-events:none}
.slotS .c .cnt{display:none}
.grid.dragaim{touch-action:none}
.c.dim{opacity:.3;filter:grayscale(1)}
.c.dim.prev,.c.dim.bad{opacity:1;filter:none}
.pw[data-p="bomb"]{touch-action:none}
.c.prev{background:#4a7fb5!important}
.c.ghost .pc{opacity:.5}
.c.bad{background:#6b2735!important}
.c.last{box-shadow:inset 0 0 0 2px #fff}
.slotS .c.last{box-shadow:inset 0 0 0 1px #fff}
@keyframes pop{from{transform:scale(.2);opacity:0}}
/* the little ships beside each board: what's still afloat */
.pips{display:flex;gap:4px;flex-wrap:wrap;align-items:center;justify-content:flex-end}
.pips svg{display:block;fill:#93a7bc;flex:none}
.pips svg.dead{fill:#c2546a;opacity:.6}
.slotS .pips{gap:3px}.slotS .pips svg{zoom:.72}
/* how to play guide */
.howstep{font-size:.7rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--faint)!important}
.howart{width:100%;aspect-ratio:24/15;border-radius:14px;background:var(--bg);overflow:hidden;touch-action:pan-y}
.howart svg{display:block;width:100%;height:100%}
.dlg .howtext{color:var(--ink);font-size:.95rem;line-height:1.45;min-height:7.25em}
.hownav{display:flex;align-items:center;justify-content:space-between;gap:10px}
.navb{min-width:48px;height:44px;border-radius:14px;border:0;background:var(--accent);color:var(--accent-ink);font-weight:800;font-size:1.35rem;padding:0 14px}
.navb.ghost{background:var(--surface2);color:var(--ink);border:1px solid var(--line2)}
.navb.wide{font-size:1rem;padding:0 18px}
.navb:disabled{opacity:.3}
.howdots{display:flex;gap:7px}.howdots i{width:7px;height:7px;border-radius:50%;background:var(--line2)}.howdots i.on{background:var(--accent)}
.guide .ai{font-size:.72rem;color:var(--faint)}
.powers{display:flex;flex-direction:column;gap:6px}
.pw{display:flex;flex-direction:column;align-items:flex-start;gap:1px;width:100%;padding:8px 10px;border-radius:12px;border:1px solid var(--line2);background:var(--surface);font-weight:700;font-size:.82rem;text-align:left}
.pw small{font-weight:500;color:var(--muted);font-size:.72rem;line-height:1.25}
.pw[aria-pressed="true"]{border-color:var(--accent);background:#3a3218}
.pw:disabled{opacity:.45;cursor:default}
.tray{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{display:flex;align-items:center;gap:8px;padding:7px 10px;border-radius:12px;border:1.5px solid var(--line2);background:var(--surface);font-weight:600;font-size:.85rem}
.chip svg{height:18px;width:auto;flex:none}
.chip[aria-pressed="true"]{border-color:var(--accent);background:#3a3218}
.chip.done{display:none}
.arena.placing #mine,.tray .chip{touch-action:none;user-select:none;-webkit-user-select:none}
.tray .chip{cursor:grab}
.arena.placing #mine .c{cursor:pointer}
.c.pick .pc{background:#ffd166}
.dragghost{position:fixed;left:0;top:0;pointer-events:none;z-index:60;filter:drop-shadow(0 8px 10px rgba(0,0,0,.5))}
.dragghost i{position:absolute;border-radius:5px;background:#93a7bc;opacity:.92}
.placehint{color:var(--muted);font-size:.85rem;text-align:center;margin:10px 0 0}
.slotS .bwrap.under .grid{box-shadow:0 0 0 2px rgba(255,107,74,.7)}
.prow{display:flex;gap:10px;margin-top:12px}
.prow .btn{flex:1}
.classes{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.cls{display:flex;flex-direction:column;gap:3px;padding:10px;border-radius:14px;border:1.5px solid var(--line2);background:var(--surface);text-align:left}
.cls b{font-size:.9rem}.cls small{color:var(--muted);font-size:.72rem;line-height:1.3}
.cls[aria-checked="true"]{border-color:var(--accent);background:#3a3218}
.sect{font-size:.75rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--faint);margin:16px 0 0}
.actions{display:flex;gap:10px;margin-top:16px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}

'''

MENU_EXTRA = r'''    <div class="panel">
      <h2>Mode</h2>
      <div class="seg" role="radiogroup" aria-label="Game mode">
        <button type="button" role="radio" id="modeclassic" aria-checked="true">Classic</button>
        <button type="button" role="radio" id="modeadvanced" aria-checked="false">Advanced</button>
      </div>
      <p class="substatus" id="modedesc"></p>
    </div>
'''

GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players" id="playersbar">
      <div class="pl" id="plme"><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <div class="arena" id="field">
      <div class="info" id="info">
        <p class="status" id="status" aria-live="polite">Place your ships</p>
        <p class="substatus" id="substatus"></p>
        <div class="powers" id="powers" hidden></div>
      </div>
      <div class="slotS" id="slotS"></div>
      <div class="slotB" id="slotB"></div>
    </div>
    <div class="bwrap" id="wrapMine"><div class="lbl"><span>Your fleet</span><span class="pips" data-trctx="ship" id="pipsMine"></span></div><div class="grid" id="mine" role="grid" aria-label="Your board"></div></div>
    <div class="bwrap" id="wrapTheirs" hidden><div class="lbl"><span id="theirlbl">Their waters</span><span class="pips" data-trctx="ship" id="pipsTheirs"></span></div><div class="grid" id="theirs" role="grid" aria-label="Opponent's board"></div></div>
    <!-- placing ships -->
    <div id="placing">
      <p class="placehint" id="placehint">Drag your ships onto your board.</p>
      <div class="tray" data-trctx="ship" id="tray"></div>
      <div class="prow"><button class="btn ghost" id="rotate" type="button">Rotate</button><button class="btn ghost" id="random" type="button">Random</button></div>
      <div id="classbox" hidden>
        <p class="sect">Choose your class</p>
        <div class="classes" id="classes" role="radiogroup" aria-label="Class"></div>
        <p class="substatus" id="classdesc" style="margin-top:8px"></p>
      </div>
      <div class="prow"><button class="btn" id="ready" type="button" disabled>Ready</button></div>
    </div>
    <div class="actions" id="actions" hidden>
      <button class="btn" id="again" type="button">Play again</button>
      <button class="btn ghost" id="leave2" type="button">Leave</button>
    </div>
    <p class="sub" id="sub" aria-live="polite"></p>
  </section>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg guide">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <p class="howstep" id="howstep"></p>
  <h3 id="howtitle">How to play</h3>
  <div class="howart" id="howart" aria-hidden="true"></div>
  <p class="howtext" id="howtext"></p>
  <div class="hownav"><button class="navb ghost" id="howprev" type="button" aria-label="Previous">‹</button><div class="howdots" id="howdots"></div><button class="navb" id="hownext" type="button" aria-label="Next">›</button></div>
</div></dialog>'''

GAME_JS = r'''// ---------- rules ----------
const W=10,NC=W*W;
const line=n=>Array.from({length:n},(_,k)=>[k,0]);
const FLEETS={
  classic:[{id:'car',name:'Carrier',shape:line(5)},{id:'bat',name:'Battleship',shape:line(4)},{id:'cru',name:'Cruiser',shape:line(3)},{id:'sub',name:'Submarine',shape:line(3)},{id:'des',name:'Destroyer',shape:line(2)}],
  advanced:[{id:'car',name:'Carrier',shape:line(5)},{id:'bat',name:'Battleship',shape:line(4)},{id:'cru',name:'Cruiser',shape:line(3)},
    {id:'zig',name:'Zigzag',shape:[[0,0],[1,0],[1,1],[2,1]]},{id:'hook',name:'Hook',shape:[[0,0],[0,1],[0,2],[1,2]]},{id:'des',name:'Destroyer',shape:line(2)}]};
const MODEDESC={classic:'Five ships, one shot a turn. The original.',advanced:'Odd-shaped ships, and you pick a class with two powers.'};
// the keys (bomb, scout, raid) are what goes over the wire, so they stay the same when a class is renamed.
// "ends" powers use up your turn whatever they find; "drag" powers are aimed by dragging on their board.
const CLASSES={
  bomb:{name:'Bomber',tag:'Firepower',powers:[{id:'bomb',name:'Bomb',cd:3,drag:1,desc:'Hits a 2×2 area',how:'Drag the bomb onto their board.'},
    {id:'air',name:'Airstrike',cd:5,drag:1,desc:'Hits 4 squares in a line',how:'Press a square and drag the way it should go.'}]},
  scout:{name:'Scout',tag:'Intel',powers:[{id:'sonar',name:'Sonar',cd:9,ends:1,desc:'Counts ship squares in a 3×3. Ends your turn',how:'Tap the middle of the 3×3 to scan.'},
    {id:'spot',name:'Spotter',cd:11,ends:1,desc:'Reveals one of their ship squares. Ends your turn'}]},
  raid:{name:'Gunner',tag:'Speed',powers:[{id:'double',name:'Double shot',cd:3,desc:'Fire twice this turn'},
    {id:'torp',name:'Torpedo',cd:9,drag:1,desc:'Runs along a row or column, hits the first ship',how:'Press an edge square and drag into the board.'}]}};
const START_CD=2;   // every power needs this many of your turns before its first use
function rot(shape,k){let c=shape;for(let i=0;i<k;i++)c=c.map(([x,y])=>[-y,x]);const mx=Math.min(...c.map(p=>p[0])),my=Math.min(...c.map(p=>p[1]));return c.map(([x,y])=>[x-mx,y-my])}
function cellsAt(shape,k,ax,ay){const out=[];for(const [x,y] of rot(shape,k)){const X=x+ax,Y=y+ay;if(X<0||Y<0||X>=W||Y>=W)return null;out.push(Y*W+X)}return out}
function randomFleet(mode){
  for(;;){const taken=new Set(),fleet=[];let ok=true;
    for(const s of FLEETS[mode]){let placed=null;
      for(let t=0;t<200&&!placed;t++){const c=cellsAt(s.shape,Math.random()*4|0,Math.random()*W|0,Math.random()*W|0);if(c&&!c.some(i=>taken.has(i)))placed=c}
      if(!placed){ok=false;break}placed.forEach(i=>taken.add(i));fleet.push({id:s.id,name:s.name,cells:placed,hit:new Set()})}
    if(ok)return fleet}}
// directions: 0 right, 1 down, 2 left, 3 up
const DIRS=[[1,0],[0,1],[-1,0],[0,-1]];
// up to n squares from i heading in dir, stopping at the edge
function ray(i,dir,n){const [dx,dy]=DIRS[dir]||DIRS[0],o=[];let x=i%W,y=i/W|0;
  for(let k=0;k<n&&x>=0&&y>=0&&x<W&&y<W;k++){o.push(y*W+x);x+=dx;y+=dy}return o}
// a torpedo starts on the edge it comes in from
const onEdge=(i,dir)=>{const [dx,dy]=DIRS[dir]||[0,0],x=i%W-dx,y=(i/W|0)-dy;return x<0||y<0||x>=W||y>=W};
// the cells a shot or power covers, given the square aimed at (and the direction, for Airstrike and Torpedo); null if it doesn't fit
function area(kind,i,dir){const x=i%W,y=i/W|0,cl=(v,a,b)=>Math.max(a,Math.min(b,v)),sq=(ax,ay,w,h)=>{const o=[];for(let dy=0;dy<h;dy++)for(let dx=0;dx<w;dx++)o.push((ay+dy)*W+ax+dx);return o};
  if(kind==='bomb')return sq(cl(x,0,W-2),cl(y,0,W-2),2,2);
  if(kind==='air'){const c=ray(i,dir,4);return c.length===4?c:null}
  if(kind==='sonar'){const o=[];for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const X=x+dx,Y=y+dy;if(X>=0&&Y>=0&&X<W&&Y<W)o.push(Y*W+X)}return o}
  if(kind==='torp')return DIRS[dir]&&onEdge(i,dir)?ray(i,dir,W):null;
  return [i]}
// the defending side works out what an attack did to its own fleet
function resolve(def,a){
  const out={cells:[],sunk:[]},shipAt=i=>def.fleet.find(s=>s.cells.includes(i));
  const hit=i=>{if(def.shots[i]){out.cells.push({i,h:def.shots[i]==='h'?1:0});return}const s=shipAt(i);def.shots[i]=s?'h':'m';
    if(s){s.hit.add(i);if(s.hit.size===s.cells.length)out.sunk.push({id:s.id,name:s.name,cells:s.cells.slice()})}out.cells.push({i,h:s?1:0})};
  // sonar counts every ship square in the 3×3, hit or not; if there are none, every square there is a miss
  if(a.kind==='sonar'){const c=area('sonar',a.at);out.area=c;out.at=a.at;out.count=c.filter(i=>shipAt(i)).length;
    if(!out.count)for(const i of c)if(!def.shots[i])hit(i)}
  else if(a.kind==='spot'){const c=[];for(const s of def.fleet)for(const i of s.cells)if(!s.hit.has(i))c.push(i);out.reveal=c.length?c[Math.random()*c.length|0]:-1}
  else if(a.kind==='torp'){for(const i of area('torp',a.at,a.dir)||[]){const s=shipAt(i);if(s&&!s.hit.has(i)){hit(i);break}if(!def.shots[i])hit(i)}}
  else for(const i of area(a.kind,a.at,a.dir)||[])hit(i);
  out.over=def.fleet.every(s=>s.hit.size===s.cells.length);return out}
// the attacking side records what it learned
function learn(k,res){
  for(const c of res.cells)if(k.know[c.i]!=='s')k.know[c.i]=c.h?'h':'m';
  for(const s of res.sunk){k.sunk.push(s);for(const i of s.cells)k.know[i]='s'}
  if(res.area){k.sonar.push({area:res.area,at:res.at,count:res.count});if(res.count===0)for(const i of res.area)if(!k.know[i])k.know[i]='x'}
  if(res.reveal>=0&&!k.know[res.reveal])k.know[res.reveal]='r'}
const newKnow=()=>({know:Array(NC).fill(''),sunk:[],sonar:[]});

// ---------- the game ----------
let mode='classic';try{mode=localStorage.getItem('bs-mode')||'classic'}catch(e){}if(!FLEETS[mode])mode='classic';
function paintMode(){for(const k of ['classic','advanced'])$('mode'+k).setAttribute('aria-checked',mode===k?'true':'false');$('modedesc').textContent=MODEDESC[mode]}
for(const k of ['classic','advanced'])$('mode'+k).onclick=()=>{mode=k;try{localStorage.setItem('bs-mode',k)}catch(e){}paintMode()};
paintMode();
let g=null;
const mineEl=$('mine'),theirsEl=$('theirs');
for(const el of [mineEl,theirsEl])for(let i=0;i<NC;i++){const c=document.createElement('button');c.type='button';c.className='c';c.tabIndex=-1;c.dataset.i=i;
  c.setAttribute('aria-label',`${'ABCDEFGHIJ'[i%W]}${(i/W|0)+1}`);el.appendChild(c)}
const cellEl=(el,i)=>el.children[i];
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,game:mode,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};g.link=botLink(g);showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;window.__oppNc=j.opp&&j.opp.nc;if(window.Acct)Acct.match(API,j.mid);const gm=j.opp&&FLEETS[j.opp.meta]&&j.seat==='a'?j.opp.meta:mode;
  g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',game:gm,oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();rjTrack(j);blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p,p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net',g.mode==='net'?{nc:window.__oppNc}:null)}}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}g=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave2').onclick=leaveGame;

// ---------- placing ships ----------
function newRound(){
  Object.assign(g,{phase:'place',fleet:[],shots:Array(NC).fill(''),k:newKnow(),sel:null,pick:null,rots:{},myReady:false,oppReady:false,oppCls:null,cls:g.cls||'bomb',
    cds:{},shotsLeft:0,armed:null,pending:false,turn:null,myRe:false,oppRe:false,seq:0,lastMine:-1,lastTheirs:-1});
  const F=FLEETS[g.game];g.fleetDef=F;
  $('field').classList.add('placing');$('placing').hidden=false;$('wrapTheirs').hidden=true;$('powers').hidden=true;$('info').hidden=true;$('slotS').hidden=true;
  $('slotB').appendChild($('wrapMine'));$('slotS').appendChild($('wrapTheirs'));
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;
  $('classbox').hidden=g.game!=='advanced';paintClasses();
  $('tray').innerHTML=F.map((s,n)=>`<button class="chip" type="button" data-n="${n}" aria-pressed="false">${shapeSvg(s.shape)}${s.name}</button>`).join('');
  $('smme').textContent=g.wins.me?g.wins.me+(g.wins.me>1?' wins':' win'):'';$('smopp').textContent=g.wins.opp?g.wins.opp+(g.wins.opp>1?' wins':' win'):'';
  $('scme').textContent='';$('scopp').textContent='';
  paintPlace();if(g.mode==='bot')g.link.newRound();
  guideFirstTime(g.game)}
// a ship drawn small, lying flat, for the fleet beside each board (red with a line through it once sunk)
function shipIcon(shape,dead,name){const size=c=>[Math.max(...c.map(p=>p[0]))+1,Math.max(...c.map(p=>p[1]))+1];
  let c=shape,[w,h]=size(c);if(h>w){c=rot(shape,1);[w,h]=size(c)}const u=7,lab=name+(dead?', sunk':'');
  return `<svg class="${dead?'dead':''}" viewBox="0 0 ${w*u} ${h*u}" width="${w*u}" height="${h*u}" role="img" aria-label="${lab}"><title>${lab}</title>`+
    c.map(([x,y])=>`<rect x="${x*u+.5}" y="${y*u+.5}" width="${u-1.5}" height="${u-1.5}" rx="1.6"/>`).join('')+
    (dead?`<line x1="0" y1="${h*u/2}" x2="${w*u}" y2="${h*u/2}" stroke="#f3f1ec" stroke-width="1.4" opacity=".85"/>`:'')+`</svg>`}
function shapeSvg(shape){const w=Math.max(...shape.map(p=>p[0]))+1,h=Math.max(...shape.map(p=>p[1]))+1;
  return `<svg viewBox="0 0 ${w*10} ${h*10}" aria-hidden="true">${shape.map(([x,y])=>`<rect x="${x*10+1}" y="${y*10+1}" width="8" height="8" rx="2" fill="#93a7bc"/>`).join('')}</svg>`}
function paintClasses(){
  $('classes').innerHTML=Object.entries(CLASSES).map(([k,c])=>`<button class="cls" type="button" role="radio" data-k="${k}" aria-checked="${g.cls===k}"><b>${c.name}</b><small>${c.tag}</small></button>`).join('');
  for(const b of $('classes').children)b.onclick=()=>{g.cls=b.dataset.k;paintClasses()};
  const c=CLASSES[g.cls];$('classdesc').textContent=c.powers.map(p=>p.name).join(' + ')}
function placedCells(except){const s=new Set();for(const f of g.fleet)if(f.id!==except)f.cells.forEach(i=>s.add(i));return s}
function paintPlace(){
  const F=g.fleetDef,placed=id=>g.fleet.some(f=>f.id===id);
  if(g.sel!=null&&placed(F[g.sel].id))g.sel=null;
  for(const b of $('tray').children){const n=+b.dataset.n,done=placed(F[n].id)||(drag&&drag.moved&&drag.id===F[n].id);b.classList.toggle('done',done);b.setAttribute('aria-pressed',(!done&&n===g.sel)?'true':'false')}
  const all=g.fleet.length===F.length;$('ready').disabled=!all||g.myReady;$('rotate').disabled=g.myReady||(!g.pick&&g.sel==null);$('random').disabled=g.myReady;
  $('ready').textContent=g.myReady?'Waiting for '+g.oppName+'…':'Ready';
  $('placehint').textContent=g.myReady?'':all?(g.pick?'Drag it, or tap Rotate.':'Tap a ship to move or rotate it.'):'Drag your ships onto your board.';
  drawMine()}
function drawShips(el,ships,cls){
  for(const s of ships){const set=new Set(s.cells);
    for(const i of s.cells){const x=i%W,y=i/W|0,u=y>0&&set.has(i-W),d=y<W-1&&set.has(i+W),l=x>0&&set.has(i-1),r=x<W-1&&set.has(i+1);
      const pc=document.createElement('span');pc.className='pc';const R='45%';
      pc.style.borderRadius=`${u||l?0:R} ${u||r?0:R} ${d||r?0:R} ${d||l?0:R}`;
      pc.style.inset=`${u?-1:2}px ${r?-1:2}px ${d?-1:2}px ${l?-1:2}px`;if(cls)pc.dataset.k=cls;cellEl(el,i).appendChild(pc)}}}
function drawMine(preview){
  for(const c of mineEl.children){c.className='c';c.textContent='';c.innerHTML=''}
  drawShips(mineEl,g.fleet);
  if(g.phase==='place'&&g.pick){const f=g.fleet.find(f=>f.id===g.pick);if(f)for(const i of f.cells)cellEl(mineEl,i).classList.add('pick')}
  if(preview){for(const i of preview.cells)cellEl(mineEl,i).classList.add(preview.ok?'ghost':'bad');if(preview.ok)drawShips(mineEl,[{cells:preview.cells}]);}
  for(let i=0;i<NC;i++){const v=g.shots[i];if(v)cellEl(mineEl,i).classList.add(v==='h'?'h':'m')}
  if(g.lastMine>=0)cellEl(mineEl,g.lastMine).classList.add('last');
  $('pipsMine').innerHTML=g.phase==='place'?'':g.fleetDef.map(d=>{const f=g.fleet.find(x=>x.id===d.id);return shipIcon(d.shape,!!f&&f.hit.size===f.cells.length,d.name)}).join('')}
// ---- placing: drag ships from the tray or around the board, tap a placed ship to select it, Rotate turns it
const defOf=id=>g.fleetDef.find(s=>s.id===id);
const anchorOf=cells=>[Math.min(...cells.map(i=>i%W)),Math.min(...cells.map(i=>i/W|0))];
function rotOf(f){const d=defOf(f.id),[ax,ay]=anchorOf(f.cells),key=[...f.cells].sort((a,b)=>a-b).join();
  for(let k=0;k<4;k++){const c=cellsAt(d.shape,k,ax,ay);if(c&&[...c].sort((a,b)=>a-b).join()===key)return k}return g.rots[f.id]||0}
// where a ship would go with its top-left at (ax,ay); slides back inside the board if it hangs off an edge
function fit(id,k,ax,ay){const d=defOf(id),r=rot(d.shape,k),w=Math.max(...r.map(p=>p[0])),h=Math.max(...r.map(p=>p[1]));
  ax=Math.max(0,Math.min(ax,W-1-w));ay=Math.max(0,Math.min(ay,W-1-h));const cells=cellsAt(d.shape,k,ax,ay),taken=placedCells(id);
  return {cells,ok:!!cells&&!cells.some(c=>taken.has(c))}}
function putShip(id,k,cells){const at=g.fleet.findIndex(f=>f.id===id);if(at>=0)g.fleet.splice(at,1);
  g.fleet.push({id,name:defOf(id).name,cells,hit:new Set()});g.rots[id]=k}
let drag=null;
function cellUnder(x,y){const el=document.elementFromPoint(x,y),c=el&&el.closest&&el.closest('#mine .c');return c?+c.dataset.i:-1}
function ghostFor(d){const cs=mineEl.children[0].getBoundingClientRect().width,gh=document.createElement('div');gh.className='dragghost';
  gh.innerHTML=rot(defOf(d.id).shape,d.k).map(([x,y])=>`<i style="left:${x*cs+1}px;top:${y*cs+1}px;width:${cs-2}px;height:${cs-2}px"></i>`).join('');
  d.cs=cs;document.body.appendChild(gh);return gh}
function dropTarget(d,x,y){const i=cellUnder(x,y);if(i<0)return null;return fit(d.id,d.k,(i%W)-d.off[0],(i/W|0)-d.off[1])}
function startDrag(e,id,fromBoard,cell){
  if(!g||g.phase!=='place'||g.myReady)return;
  const k=fromBoard?rotOf(g.fleet.find(f=>f.id===id)):(g.rots[id]||0),r=rot(defOf(id).shape,k);
  let off;if(fromBoard){const [ax,ay]=anchorOf(g.fleet.find(f=>f.id===id).cells);off=[(cell%W)-ax,(cell/W|0)-ay]}else off=r[Math.floor(r.length/2)];
  drag={id,k,off,fromBoard,x0:e.clientX,y0:e.clientY,moved:false,cell};}
mineEl.addEventListener('pointerdown',e=>{if(!g||g.phase!=='place'||g.myReady)return;const c=e.target.closest('.c');if(!c)return;const i=+c.dataset.i;
  const f=g.fleet.find(f=>f.cells.includes(i));if(f){e.preventDefault();startDrag(e,f.id,true,i)}});
$('tray').addEventListener('pointerdown',e=>{const b=e.target.closest('.chip');if(!b||!g)return;e.preventDefault();startDrag(e,g.fleetDef[+b.dataset.n].id,false)});
addEventListener('pointermove',e=>{if(!drag)return;
  if(!drag.moved){if(Math.hypot(e.clientX-drag.x0,e.clientY-drag.y0)<6)return;drag.moved=true;
    if(drag.fromBoard){const at=g.fleet.findIndex(f=>f.id===drag.id);drag.orig=g.fleet.splice(at,1)[0]}
    g.pick=null;drag.ghost=ghostFor(drag);paintPlace()}
  const cs=drag.cs;drag.ghost.style.transform=`translate(${e.clientX-(drag.off[0]+.5)*cs}px,${e.clientY-(drag.off[1]+.5)*cs}px)`;
  const t=dropTarget(drag,e.clientX,e.clientY);drawMine(t&&t.cells?t:null)});
function endDrag(e,cancel){if(!drag)return;const d=drag;drag=null;
  if(!d.moved){ // a tap
    if(cancel)return;
    if(d.fromBoard){if(g.pick===d.id)rotatePicked();else{g.pick=d.id;g.sel=null;blip(520,.04,'triangle',.03)}}
    else{g.sel=g.fleetDef.findIndex(s=>s.id===d.id);g.pick=null}
    paintPlace();return}
  if(d.ghost)d.ghost.remove();
  const t=cancel?null:dropTarget(d,e.clientX,e.clientY);
  if(t&&t.ok){putShip(d.id,d.k,t.cells);g.pick=d.id;blip(440,.06,'triangle',.05)}
  else if(d.fromBoard&&t){g.fleet.push(d.orig);g.pick=d.id;blip(160,.12,'square',.04)}   // didn't fit: back where it was
  else if(d.fromBoard){g.pick=null;blip(300,.06,'sine',.04)}                                 // dropped off the board: back to the tray
  paintPlace()}
addEventListener('pointerup',e=>endDrag(e,false));addEventListener('pointercancel',e=>endDrag(e,true));
// tap an empty square to drop the ship picked in the tray there; tap empty water to clear the selection
mineEl.addEventListener('click',e=>{const c=e.target.closest('.c');if(!c||!g||g.phase!=='place'||g.myReady)return;const i=+c.dataset.i;
  if(g.fleet.some(f=>f.cells.includes(i)))return;
  if(g.sel!=null){const s0=g.fleetDef[g.sel],k=g.rots[s0.id]||0,r=rot(s0.shape,k),o=r[Math.floor(r.length/2)],t=fit(s0.id,k,(i%W)-o[0],(i/W|0)-o[1]);
    if(t.ok){putShip(s0.id,k,t.cells);g.pick=s0.id;g.sel=null;blip(440,.06,'triangle',.05)}else blip(160,.12,'square',.04)}
  else g.pick=null;
  paintPlace()});
// turn the selected ship a quarter turn around the square nearest its middle; nudges it if it would hit an edge or another ship
function rotatePicked(){const f=g.fleet.find(f=>f.id===g.pick);if(!f)return false;
  const k=(rotOf(f)+1)%4,d=defOf(f.id),cx=f.cells.reduce((a,i)=>a+i%W,0)/f.cells.length,cy=f.cells.reduce((a,i)=>a+(i/W|0),0)/f.cells.length;
  const r=rot(d.shape,k),w=Math.max(...r.map(p=>p[0])),h=Math.max(...r.map(p=>p[1])),bx=Math.round(cx-w/2),by=Math.round(cy-h/2);
  const tries=[[0,0],[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1],[2,0],[-2,0],[0,2],[0,-2]];
  for(const [dx,dy] of tries){const t=fit(f.id,k,bx+dx,by+dy);if(t.ok){putShip(f.id,k,t.cells);blip(520,.05,'triangle',.04);return true}}
  blip(160,.12,'square',.04);return false}
$('rotate').onclick=()=>{if(g.myReady)return;
  if(g.pick)rotatePicked();else if(g.sel!=null){const s0=g.fleetDef[g.sel];g.rots[s0.id]=((g.rots[s0.id]||0)+1)%4;blip(520,.05,'triangle',.04);
    $('tray').children[g.sel].querySelector('svg').outerHTML=shapeSvg(rot(s0.shape,g.rots[s0.id]))}
  paintPlace()};
$('random').onclick=()=>{if(g.myReady)return;g.fleet=randomFleet(g.game);g.pick=null;g.sel=null;for(const f of g.fleet)g.rots[f.id]=rotOf(f);paintPlace()};
$('ready').onclick=()=>{if(g.fleet.length!==g.fleetDef.length)return;g.myReady=true;g.pick=null;g.sel=null;g.link.send({t:'ready',r:g.round,cls:g.game==='advanced'?g.cls:null});
  paintPlace();maybeStart()};
function maybeStart(){if(g.phase==='place'&&g.myReady&&g.oppReady)startBattle()}

// ---------- battle ----------
// player "a" fires first in odd rounds (against a bot you're "a")
function startBattle(){
  g.phase='battle';$('placing').hidden=true;$('field').classList.remove('placing');$('wrapTheirs').hidden=false;$('info').hidden=false;$('slotS').hidden=false;
  g.cds={};if(g.game==='advanced')for(const p of CLASSES[g.cls].powers)g.cds[p.id]=START_CD;
  $('powers').hidden=g.game!=='advanced';
  $('theirlbl').textContent=g.oppCls?CLASSES[g.oppCls].name+"'s waters":'Their waters';
  const aFirst=g.round%2===1,iAmA=g.mode==='bot'||g.seat==='a';
  drawMine();drawTheirs();
  if(aFirst===iAmA)myTurn();else theirTurn(true)}
function myTurn(){g.turn='me';g.shotsLeft=1;g.armed=null;g.aimStart=-1;theirsEl.classList.remove('dragaim');for(const k in g.cds)if(g.cds[k]>0)g.cds[k]--;layout();paint()}
function theirTurn(first){g.turn='opp';g.armed=null;g.aimStart=-1;theirsEl.classList.remove('dragaim');layout(first);paint();if(first&&g.mode==='bot')g.link.go()}
// their waters stay big the whole battle; your fleet sits small in the top corner and glows while they're aiming at it
function layout(){
  if($('wrapTheirs').parentNode!==$('slotB')){$('slotB').appendChild($('wrapTheirs'));$('slotS').appendChild($('wrapMine'))}
  $('wrapMine').classList.toggle('under',g.phase==='battle'&&g.turn==='opp')}
function drawTheirs(prev){
  const k=g.k;
  for(const c of theirsEl.children){c.className='c';c.innerHTML=''}
  drawShips(theirsEl,k.sunk,'s');
  for(let i=0;i<NC;i++){const v=k.know[i],c=cellEl(theirsEl,i);if(v==='h'||v==='s'){c.classList.add('h');if(v==='s')c.classList.add('s')}else if(v==='m')c.classList.add('m');else if(v==='x')c.classList.add('x');else if(v==='r')c.classList.add('r')}
  for(const s of k.sonar){if(s.count===0)continue;for(const i of s.area)cellEl(theirsEl,i).classList.add('son');
    const mid=cellEl(theirsEl,s.at);if(!k.know[s.at]){mid.textContent=s.count;continue}
    const b=document.createElement('span');b.className='cnt';b.textContent=s.count;mid.appendChild(b)}
  if(g.lastTheirs>=0)cellEl(theirsEl,g.lastTheirs).classList.add('last');
  if(g.armed==='torp'&&g.turn==='me')for(let i=0;i<NC;i++)if(!anyEdge(i))cellEl(theirsEl,i).classList.add('dim');
  if(prev)for(const i of prev.cells||prev)cellEl(theirsEl,i).classList.add(prev.bad?'bad':'prev');
  const sunkIds=new Set(k.sunk.map(s=>s.id));
  $('pipsTheirs').innerHTML=g.fleetDef.map(s=>shipIcon(s.shape,sunkIds.has(s.id),s.name)).join('')}
function paint(){
  const mine=g.turn==='me'&&g.phase==='battle'&&!g.pending;
  theirsEl.classList.toggle('aim',mine);
  for(const c of theirsEl.children)c.tabIndex=mine&&!['m','h','s'].includes(g.k.know[+c.dataset.i])?0:-1;
  $('plme').classList.toggle('turn',g.phase==='battle'&&g.turn==='me');$('plopp').classList.toggle('turn',g.phase==='battle'&&g.turn==='opp');
  const left=f=>f.filter(s=>s.hit.size<s.cells.length).length;
  $('scme').textContent=left(g.fleet);$('scopp').textContent=g.fleetDef.length-g.k.sunk.length;
  const cn=k=>g.game==='advanced'&&CLASSES[k]?CLASSES[k].name+' · ':'';
  $('smme').textContent=cn(g.cls)+'ships left';$('smopp').textContent=cn(g.oppCls)+'ships left';
  const st=$('status');st.className='status';
  const keep=performance.now()<toastUntil&&!g.armed;   // leave a fresh message (a hit, a sinking) up for a moment
  if(g.phase==='battle'){
    if(g.turn==='me'){st.textContent=g.pending?'Firing…':g.armed?'Pick a target':'Your turn';
      if(!keep)$('substatus').textContent=g.armed?(g.aimStart>=0?'Now tap the way it should go.':powerOf(g.armed).how):g.shotsLeft>1?'Double shot: fire twice.':'Tap a square on their board to fire.'}
    else{st.textContent=g.mode==='bot'?'Bot is aiming…':g.oppName+' is aiming…';if(!keep)$('substatus').textContent='Watch your fleet.'}}
  paintPowers();drawTheirs()}
const powerOf=id=>CLASSES[g.cls].powers.find(p=>p.id===id);
function paintPowers(){
  if(g.game!=='advanced'){$('powers').innerHTML='';return}
  const my=g.turn==='me'&&!g.pending&&g.phase==='battle';
  $('powers').innerHTML=CLASSES[g.cls].powers.map(p=>{const cd=g.cds[p.id]||0;
    return `<button class="pw" type="button" data-p="${p.id}" aria-pressed="${g.armed===p.id}" ${!my||cd>0||(p.id==='double'&&g.shotsLeft>1)?'disabled':''}>${p.name}<small>${cd>0?'Ready in '+cd+(cd>1?' turns':' turn'):'Ready'}</small></button>`}).join('');
  for(const b of $('powers').children)b.onclick=()=>usePower(b.dataset.p)}
function arm(id){g.armed=id;g.aimStart=-1;theirsEl.classList.toggle('dragaim',!!(id&&powerOf(id).drag));paint()}
function usePower(id){
  if(g.turn!=='me'||g.pending||(g.cds[id]||0)>0)return;
  if(id==='double'){g.cds.double=powerOf('double').cd;g.shotsLeft=2;blip(700,.1,'triangle');arm(null);return}
  if(id==='spot'){firePower('spot',0);return}
  arm(g.armed===id?null:id)}
const myAim=()=>g&&g.phase==='battle'&&g.turn==='me'&&!g.pending;
// ---- aiming a power
// Airstrike and Torpedo: the line from start heading in dir (-1 = no direction yet)
function lineAim(kind,start,dir){if(dir<0)return {at:start,cells:[start],ok:false};
  const cells=area(kind,start,dir);
  return cells?{at:start,dir,cells,ok:true}:{at:start,dir,cells:ray(start,dir,kind==='air'?4:W),ok:false}}
// the way a drag points, from how far the finger has moved (dx, dy) since it pressed: none until it has moved
// about half a square, and near a diagonal it keeps the way it already pointed, so it doesn't flicker
function dragDir(dx,dy,prev,size){const ax=Math.abs(dx),ay=Math.abs(dy);if(Math.max(ax,ay)<size*.45)return -1;
  let across=ax>=ay;if(prev>=0){const wasAcross=prev%2===0;if(wasAcross&&ay<ax*1.35)across=true;else if(!wasAcross&&ax<ay*1.35)across=false}
  return across?(dx>0?0:2):(dy>0?1:3)}
// the way from one square to another, for the tap-then-tap way of aiming
const tapDir=(a,b)=>{const dx=b%W-a%W,dy=(b/W|0)-(a/W|0);return !dx&&!dy?-1:Math.abs(dx)>=Math.abs(dy)?(dx>0?0:2):(dy>0?1:3)};
function preview(a){drawTheirs(a?{cells:a.cells,bad:!a.ok}:null)}
const anyEdge=i=>[0,1,2,3].some(d=>onEdge(i,d));
function whyNot(kind,start){return kind==='torp'&&!anyEdge(start)?'Torpedoes start on an edge square.':kind==='torp'?'Drag from the edge into the board.':'Not enough room that way.'}
function refuse(kind,start){toast(whyNot(kind,start));blip(160,.12,'square',.04)}
function firePower(kind,at,dir){g.cds[kind]=powerOf(kind).cd;g.armed=null;g.aimStart=-1;theirsEl.classList.remove('dragaim');fire(kind,at,dir)}
// a tap (or a key press) on their board: fire, drop the bomb, use sonar, or set and then point an Airstrike or Torpedo
function tapAim(i){
  const kind=g.armed;
  if(!kind){if(!['m','h','s'].includes(g.k.know[i]))fire('shot',i);return}
  if(kind==='bomb'||kind==='sonar'){firePower(kind,i);return}
  if(g.aimStart<0||g.aimStart===i){
    if(g.aimStart===i){g.aimStart=-1;paint();return}
    if(kind==='torp'&&!anyEdge(i)){refuse(kind,i);return}
    g.aimStart=i;paint();preview({cells:[i],ok:true});return}
  const a=lineAim(kind,g.aimStart,tapDir(g.aimStart,i));
  if(a.ok)firePower(kind,a.at,a.dir);else{refuse(kind,g.aimStart);preview(a)}}
// ---- dragging. Bomb: the 2×2 follows the finger (also straight off the Bomb button).
// Airstrike and Torpedo: always start on the square pressed, and point the way the finger moves.
let aimDrag=null,skipClick=0;
const targetUnder=e=>{const el=document.elementFromPoint(e.clientX,e.clientY),c=el&&el.closest&&el.closest('#theirs .c');return c?+c.dataset.i:-1};
theirsEl.addEventListener('pointerdown',e=>{if(!myAim()||!g.armed||!powerOf(g.armed).drag||e.button>0)return;const c=e.target.closest('.c');if(!c)return;
  const i=+c.dataset.i,r=c.getBoundingClientRect();e.preventDefault();
  aimDrag={kind:g.armed,id:e.pointerId,start:i,cur:i,down:i,moved:false,dir:-1,x:e.clientX,y:e.clientY,size:r.width};
  try{theirsEl.setPointerCapture(e.pointerId)}catch(_){}
  if(g.armed!=='bomb')preview({cells:[i],ok:true})});
$('powers').addEventListener('pointerdown',e=>{const b=e.target.closest('.pw');if(!b||b.disabled||b.dataset.p!=='bomb'||!myAim()||e.button>0)return;
  e.preventDefault();aimDrag={kind:'bomb',id:e.pointerId,start:-1,cur:-1,down:-1,moved:false,btn:true}});
function dragMove(e){const d=aimDrag;
  if(d.kind==='bomb'){const i=targetUnder(e);if(i!==d.cur){d.cur=i;if(d.btn||i!==d.down)d.moved=true}
    if(!d.moved)return;if(d.btn&&g.armed!=='bomb')arm('bomb');preview(i<0?null:{cells:area('bomb',i),ok:true});return}
  const dir=dragDir(e.clientX-d.x,e.clientY-d.y,d.dir,d.size);
  if(dir<0&&!d.moved)return;
  d.moved=true;if(dir>=0)d.dir=dir;preview(lineAim(d.kind,d.start,d.dir))}
addEventListener('pointermove',e=>{
  if(aimDrag&&e.pointerId===aimDrag.id){dragMove(e);return}
  // hovering with a mouse shows what a power would cover
  if(!myAim()||!g.armed||e.pointerType==='touch')return;const i=targetUnder(e);if(i<0)return;
  if(g.armed==='air'||g.armed==='torp'){preview(g.aimStart>=0?lineAim(g.armed,g.aimStart,tapDir(g.aimStart,i)):{cells:[i],ok:true});return}
  preview({cells:area(g.armed,i),ok:true})});
addEventListener('pointerup',e=>{if(!aimDrag||e.pointerId!==aimDrag.id)return;const d=aimDrag;aimDrag=null;
  if(!d.moved&&d.btn)return;   // a press on the Bomb button: its own click arms it
  // the board holds on to the pointer while aiming, so its click lands on the board, not the square: handle taps here
  skipClick=performance.now()+400;
  if(!myAim()){paint();return}
  if(!d.moved){tapAim(d.down);return}
  if(d.kind==='bomb'){if(d.cur>=0)firePower('bomb',d.cur);else paint();return}
  const a=lineAim(d.kind,d.start,d.dir);
  if(a.ok)firePower(d.kind,a.at,a.dir);else{refuse(d.kind,d.start);g.aimStart=-1;paint()}});
addEventListener('pointercancel',e=>{if(aimDrag&&e.pointerId===aimDrag.id){aimDrag=null;if(g&&g.phase==='battle')paint()}});
// older iPhones can still scroll the page during a drag; stop that while aiming
theirsEl.addEventListener('touchmove',e=>{if(aimDrag)e.preventDefault()},{passive:false});
theirsEl.addEventListener('pointerleave',()=>{if(g&&g.phase==='battle'&&!aimDrag)preview(g.aimStart>=0?{cells:[g.aimStart],ok:true}:null)});
theirsEl.addEventListener('click',e=>{if(performance.now()<skipClick)return;const c=e.target.closest('.c');if(!c||!myAim())return;tapAim(+c.dataset.i)});
function fire(kind,at,dir){
  // Sonar and Spotter end the turn; anything else leaves the rest of a double shot
  const p=g.game==='advanced'&&kind!=='shot'?powerOf(kind):null;if(p&&p.ends)g.shotsLeft=1;
  const more=g.shotsLeft>1;
  g.pending=true;g.lastKind=kind;g.link.send({t:'atk',r:g.round,n:++g.seq,kind,at,dir,more});
  blip(kind==='shot'?300:220,.12,'triangle',.06);paint()}
// a regular shot that hits gets to fire again
const hitAgain=(kind,res)=>kind==='shot'&&!res.over&&res.cells.some(c=>c.h);
function onResult(m){
  if(!g.pending||m.n!==g.seq)return;
  g.pending=false;learn(g.k,m);
  const hits=m.cells.filter(c=>c.h).length;g.lastTheirs=m.cells.length?m.cells[m.cells.length-1].i:(m.reveal>=0?m.reveal:-1);
  if(m.sunk.length){blip(180,.4,'sawtooth',.08);toast('You sank their '+m.sunk.map(s=>s.name).join(' and ')+'!')}
  else if(m.area)toast(m.count?`Sonar: ${m.count} ship square${m.count>1?'s':''} in that 3×3`:'Sonar: no ships in that 3×3, all misses');
  else if(m.reveal>=0)toast('Spotted a ship square!');
  else if(hits)blip(620,.14,'triangle',.08);else blip(260,.08,'sine',.05);
  // show the last hit land before the result
  if(m.over){paint();theirsEl.classList.remove('aim');g.phase='ending';setTimeout(()=>{if(g&&g.phase==='ending')endRound(true)},1400);return}
  if(hitAgain(g.lastKind,m)){if(!m.sunk.length)toast('Hit! Fire again.');paint();return}
  g.shotsLeft--;if(g.shotsLeft>0){paint();return}
  // their turn starts now (so their shot is never missed), the boards catch up a moment later
  g.turn='opp';g.trans=true;const gg=g;setTimeout(()=>{if(g!==gg)return;g.trans=false;if(g.phase==='battle'&&g.turn==='opp')theirTurn()},650);paint()}
function onAttack(m){
  if(g.phase!=='battle'||g.turn!=='opp')return;
  const res=resolve({fleet:g.fleet,shots:g.shots},m);g.lastMine=res.cells.length?res.cells[res.cells.length-1].i:-1;
  g.link.send(Object.assign({t:'res',r:g.round,n:m.n},res));
  drawMine();paint();
  if(res.sunk.length){blip(140,.45,'sawtooth',.08);toast('They sank your '+res.sunk.map(s=>s.name).join(' and ')+'!')}
  else if(res.cells.some(c=>c.h))blip(200,.18,'square',.06);
  if(m.kind==='sonar'&&!res.sunk.length)toast(g.oppName+' used Sonar');else if(m.kind==='spot')toast(g.oppName+' spotted one of your ships');
  if(res.over){g.phase='ending';setTimeout(()=>{if(g&&g.phase==='ending')endRound(false)},1400);return}
  if(hitAgain(m.kind,res)){if(!res.sunk.length)toast(g.oppName+' hit you and fires again');return}
  if(!m.more){g.trans=true;const gg=g;setTimeout(()=>{if(g!==gg)return;g.trans=false;if(g.phase==='battle'&&g.turn==='opp')myTurn()},700)}}
let toastT=null,toastUntil=0;function toast(t){$('substatus').textContent=t;clearTimeout(toastT);toastUntil=performance.now()+2000}
// for achievements: the class you won with (Advanced), and how few misses it took (100 minus the misses, so higher is better)
function wonAs(done){if(!window.Acct)return;if(g.game==='advanced'&&CLASSES[g.cls])Acct.best('bs','won_'+g.cls,1);
  if(done)Acct.best('bs','clean',NC-g.k.know.filter(v=>v==='m').length)}
function endRound(won){
  g.phase='over';g.turn=null;const st=$('status');
  if(window.Acct)Acct.record('bs',g.mode==='bot'?'bot_'+g.level:'online',won?'w':'l');
  if(won)wonAs(true);
  if(won){g.wins.me++;st.textContent='You win!';st.className='status win';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.25,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot':g.oppName)+' wins';st.className='status lose';blip(200,.4,'sawtooth',.06)}
  $('substatus').textContent='';theirsEl.classList.remove('aim');
  // show where their ships were
  if(g.mode==='bot'){drawShips(theirsEl,g.link.fleet().filter(s=>!g.k.sunk.some(k=>k.id===s.id)).map(s=>({cells:s.cells})))}
  $('plme').classList.remove('turn');$('plopp').classList.remove('turn');
  $('actions').hidden=false;$('powers').hidden=true;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}
  setTimeout(()=>{if(g&&g.phase==='over')$('again').focus()},50)}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
function onMessage(m){
  if(!g||!m)return;
  if(m.r!=null&&m.r!==g.round&&m.t!=='leave')return;
  if(m.t==='ready'){g.oppReady=true;g.oppCls=CLASSES[m.cls]?m.cls:null;maybeStart()}
  else if(m.t==='atk')onAttack(m);
  else if(m.t==='res')onResult(m);
  else if(m.t==='rematch'){g.oppRe=true;if(g.phase==='over'){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(g.phase!=='over'){if(window.Acct)Acct.oppLeft();if(g.phase==='battle'||g.phase==='ending')wonAs(false);g.wins.me++;g.phase='over';const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';
      $('placing').hidden=true;$('actions').hidden=false;$('powers').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
// rejoin: saved between turns (not while a turn is changing hands or the round is ending); ships' hits are Sets
function gameSnap(){if(!g||g.trans||g.phase==='ending')return null;
  const o=JSON.parse(JSON.stringify(g,(k,v)=>k==='link'||k==='fleetDef'?undefined:v instanceof Set?{__set:[...v]}:v));o.__ui=uiSnap();return o}
function gameRestore(o){const ui=o.__ui;delete o.__ui;
  o=JSON.parse(JSON.stringify(o),(k,v)=>v&&typeof v==='object'&&Array.isArray(v.__set)?new Set(v.__set):v);
  Object.assign(g,o);g.trans=false;const F=g.fleetDef=FLEETS[g.game];
  $('classbox').hidden=g.game!=='advanced';paintClasses();
  $('tray').innerHTML=F.map((s,n)=>`<button class="chip" type="button" data-n="${n}" aria-pressed="false">${shapeSvg(s.shape)}${s.name}</button>`).join('');
  if(g.phase==='place'){$('field').classList.add('placing');$('placing').hidden=false;$('wrapTheirs').hidden=true;$('powers').hidden=true;$('info').hidden=true;$('slotS').hidden=true;
    $('slotB').appendChild($('wrapMine'));$('slotS').appendChild($('wrapTheirs'));
    $('smme').textContent=g.wins.me?g.wins.me+(g.wins.me>1?' wins':' win'):'';$('smopp').textContent=g.wins.opp?g.wins.opp+(g.wins.opp>1?' wins':' win'):'';paintPlace()}
  else{$('placing').hidden=true;$('field').classList.remove('placing');$('wrapTheirs').hidden=false;$('info').hidden=false;$('slotS').hidden=false;
    $('powers').hidden=g.game!=='advanced'||g.phase!=='battle';$('theirlbl').textContent=g.oppCls?CLASSES[g.oppCls].name+"'s waters":'Their waters';
    layout();drawMine();paint();
    if(g.phase==='over'){theirsEl.classList.remove('aim');$('plme').classList.remove('turn');$('plopp').classList.remove('turn');$('powers').hidden=true}}
  uiRestore(ui)}
// your own Ready or shot, redone without sending (your answers to their shots come back when their shot is replayed)
// bot games after a refresh: the bot's fleet and what it knows are saved too
function botSnap(){if(g.pending)return null;const s=gameSnap();if(s)s.__bot=g.link.dump();return s}   // (not while a shot is on its way)
function botPrep(s){g.link=botLink(g);g.link.load(s.__bot||{});delete s.__bot}
function botKick(){if(g.phase==='over')return;
  if(g.phase==='place'){if(!g.oppReady)g.link.ready();return}
  if(g.phase!=='battle')return;
  if(g.turn==='me'){if(g.pending){g.pending=false;paint()}}   // a shot the refresh cut off: take it again
  else g.link.go()}
function gameReplayOwn(m){if(m.t==='rematch'){rjRematch(m);return}if(m.r!==g.round)return;
  if(m.t==='ready'&&g.phase==='place'){g.myReady=true;g.pick=null;g.sel=null;if(m.cls&&CLASSES[m.cls])g.cls=m.cls;paintPlace();maybeStart()}
  else if(m.t==='atk'&&g.phase==='battle'&&g.turn==='me'&&!g.pending){if(m.kind!=='shot'&&g.game==='advanced'&&powerOf(m.kind))g.cds[m.kind]=powerOf(m.kind).cd;
    g.armed=null;g.seq=m.n-1;fire(m.kind,m.at,m.dir)}}

// ---------- bots ----------
// The bot is a pretend opponent that speaks the same messages an online player does.
// Easy fires at random. Normal hunts around its hits. Hard also searches in a checkerboard and
// follows a line of hits. Extreme works out where every remaining ship could fit and aims at the likeliest square,
// and uses its powers where they'll do the most.
function botLink(game){
  const lvl=game.level,mode=game.game,say=m=>setTimeout(()=>{if(g===game)onMessage(m)},260);
  const B={fleet:[],shots:[],k:null,cls:null,cds:{},timer:null};
  const t={kind:'bot',fleet:()=>B.fleet,close(){clearTimeout(B.timer)},
    newRound(){B.fleet=randomFleet(mode);B.shots=Array(NC).fill('');B.k=newKnow();B.cls=mode==='advanced'?['bomb','scout','raid'][Math.random()*3|0]:null;B.cds={};
      if(B.cls)for(const p of CLASSES[B.cls].powers)B.cds[p.id]=START_CD;B.left=0;B.seq=0;
      B.timer=setTimeout(()=>say({t:'ready',r:game.round,cls:B.cls}),500)},
    send(m){if(g!==game)return;
      if(m.t==='atk'){const res=resolve({fleet:B.fleet,shots:B.shots},m);setTimeout(()=>{say(Object.assign({t:'res',r:m.r,n:m.n},res));if(!res.over&&!m.more&&!hitAgain(m.kind,res))B.timer=setTimeout(botTurn,1100+Math.random()*600)},220)}
      else if(m.t==='res'){learn(B.k,m);if(m.over)return;if(hitAgain(B.lastKind,m))B.left++;if(B.left>0)B.timer=setTimeout(botShot,800+Math.random()*400)}
    }};
  t.go=()=>{clearTimeout(B.timer);B.timer=setTimeout(botTurn,1200)};
  // saved and put back with the game when the page is refreshed
  t.dump=()=>{const o=Object.assign({},B);delete o.timer;return JSON.parse(JSON.stringify(o,(k,v)=>v instanceof Set?{__set:[...v]}:v))};
  t.load=o=>{o=JSON.parse(JSON.stringify(o),(k,v)=>v&&typeof v==='object'&&Array.isArray(v.__set)?new Set(v.__set):v);Object.assign(B,o,{timer:null})};
  t.ready=()=>{clearTimeout(B.timer);B.timer=setTimeout(()=>say({t:'ready',r:game.round,cls:B.cls}),500)};
  function botTurn(){if(g!==game||game.phase!=='battle')return;for(const k in B.cds)if(B.cds[k]>0)B.cds[k]--;B.left=1;botShot()}
  function botShot(){if(g!==game||game.phase!=='battle'||game.turn!=='opp')return;
    let kind='shot',at=aim(),dir;
    if(B.cls&&lvl!=='easy'){const ready=CLASSES[B.cls].powers.filter(p=>!B.cds[p.id]);
      const smart=lvl==='hard'||lvl==='extreme',hunting=B.k.know.some(v=>v==='h'||v==='r');
      for(const p of ready){if(lvl==='normal'&&Math.random()<.5)continue;
        if(p.id==='double'&&B.left===1){B.cds.double=p.cd;B.left=2;break}
        if(p.id==='spot'&&!hunting){B.cds.spot=p.cd;kind='spot';at=0;B.left=1;break}
        if(p.id==='sonar'&&!hunting){const m=pick('sonar',smart);if(!m)continue;B.cds.sonar=p.cd;kind='sonar';at=m.at;B.left=1;break}
        if(p.id==='bomb'||p.id==='air'||p.id==='torp'){const m=pick(p.id,smart);if(!m)continue;B.cds[p.id]=p.cd;kind=p.id;at=m.at;dir=m.dir;break}}}
    B.left--;B.lastKind=kind;
    say({t:'atk',r:game.round,n:++B.seq,kind,at,dir,more:B.left>0})}
  // every way a power could be aimed; smart bots take the one over the likeliest squares, the rest pick at random
  function pick(kind,smart){const K=B.k.know,opts=[];
    for(let i=0;i<NC;i++)for(const d of (kind==='air'||kind==='torp'?[0,1,2,3]:[0])){const c=area(kind,i,d);if(!c)continue;
      if(kind==='sonar'&&['m','h','s'].includes(K[i]))continue;
      const open=c.filter(j=>!['m','h','s','x'].includes(K[j]));if(open.length)opts.push({at:i,dir:d,open})}
    if(!opts.length)return null;if(!smart)return rnd(opts);
    const P=density();let b=null,bv=-1;for(const o of opts){const v=o.open.reduce((t,j)=>t+P[j],0)+Math.random()*.01;if(v>bv){bv=v;b=o}}return b}
  const open=i=>!['m','h','s'].includes(B.k.know[i]);
  const rnd=a=>a[Math.random()*a.length|0];
  function remaining(){const sunk=new Set(B.k.sunk.map(s=>s.id));return FLEETS[mode].filter(s=>!sunk.has(s.id))}
  // how many ways each square could hold a ship, given what's known; squares next to hits count far more
  function density(){const P=Array(NC).fill(0),K=B.k.know;
    for(const s of remaining())for(let r=0;r<4;r++)for(let y=0;y<W;y++)for(let x=0;x<W;x++){const c=cellsAt(s.shape,r,x,y);if(!c||c.some(i=>['m','s','x'].includes(K[i])))continue;
      const w=1+30*c.filter(i=>K[i]==='h'||K[i]==='r').length;for(const i of c)if(!K[i]||K[i]==='r')P[i]+=w}
    return P}
  function best(cover){const P=density();let bi=0,bv=-1;for(let i=0;i<NC;i++){const v=cover(i).reduce((t,c)=>t+(P[c]||0),0)+Math.random()*.01;if(v>bv){bv=v;bi=i}}return bi}
  function aim(){
    const K=B.k.know,free=[...Array(NC).keys()].filter(open),hits=free.length?[...Array(NC).keys()].filter(i=>K[i]==='h'||K[i]==='r'):[];
    const nb=i=>{const x=i%W,y=i/W|0,o=[];if(x>0)o.push(i-1);if(x<W-1)o.push(i+1);if(y>0)o.push(i-W);if(y<W-1)o.push(i+W);return o};
    const around=[...new Set(hits.flatMap(nb))].filter(open);
    if(K.some(v=>v==='r')){const r=K.findIndex(v=>v==='r');if(lvl!=='easy')return r}
    if(lvl==='easy')return around.length&&Math.random()<.3?rnd(around):rnd(free);
    if(lvl==='normal')return around.length?rnd(around):rnd(free);
    if(lvl==='hard'){if(around.length){const P=density();return around.reduce((a,b)=>P[b]>P[a]?b:a)}
      const minLen=Math.min(...remaining().map(s=>s.shape.length)),par=free.filter(i=>((i%W)+(i/W|0))%Math.min(2,minLen)===0);
      return rnd(par.length?par:free)}
    const P=density();return free.reduce((a,b)=>P[b]+Math.random()*.01>P[a]?b:a)}
  return t}

'''

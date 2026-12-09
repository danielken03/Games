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
.field{display:grid;grid-template-columns:1fr 40%;grid-template-areas:"info small" "big big";gap:14px 12px;align-items:start}
.field.placing{grid-template-areas:"big big"}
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
.c.prev{background:#4a7fb5!important}
.c.ghost .pc{opacity:.5}
.c.bad{background:#6b2735!important}
.c.last{box-shadow:inset 0 0 0 2px #fff}
.slotS .c.last{box-shadow:inset 0 0 0 1px #fff}
@keyframes pop{from{transform:scale(.2);opacity:0}}
.pips{display:flex;gap:3px;flex-wrap:wrap}
.pips i{height:6px;border-radius:3px;background:#93a7bc}
.pips i.dead{background:#c2546a;opacity:.6}
.powers{display:flex;flex-direction:column;gap:6px}
.pw{display:flex;flex-direction:column;align-items:flex-start;gap:1px;width:100%;padding:8px 10px;border-radius:12px;border:1px solid var(--line2);background:var(--surface);font-weight:700;font-size:.82rem;text-align:left}
.pw small{font-weight:500;color:var(--muted);font-size:.72rem;line-height:1.25}
.pw[aria-pressed="true"]{border-color:var(--accent);background:#3a3218}
.pw:disabled{opacity:.45;cursor:default}
.tray{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{display:flex;align-items:center;gap:8px;padding:7px 10px;border-radius:12px;border:1.5px solid var(--line2);background:var(--surface);font-weight:600;font-size:.85rem}
.chip svg{height:18px;width:auto;flex:none}
.chip[aria-pressed="true"]{border-color:var(--accent);background:#3a3218}
.chip.done{opacity:.45}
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
    <div class="field" id="field">
      <div class="info" id="info">
        <p class="status" id="status" aria-live="polite">Place your ships</p>
        <p class="substatus" id="substatus"></p>
        <div class="powers" id="powers" hidden></div>
      </div>
      <div class="slotS" id="slotS"></div>
      <div class="slotB" id="slotB"></div>
    </div>
    <div class="bwrap" id="wrapMine"><div class="lbl"><span>Your fleet</span><span class="pips" id="pipsMine"></span></div><div class="grid" id="mine" role="grid" aria-label="Your board"></div></div>
    <div class="bwrap" id="wrapTheirs" hidden><div class="lbl"><span id="theirlbl">Their waters</span><span class="pips" id="pipsTheirs"></span></div><div class="grid" id="theirs" role="grid" aria-label="Opponent's board"></div></div>
    <!-- placing ships -->
    <div id="placing">
      <div class="tray" id="tray"></div>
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
    <div class="actions" id="playactions"><button class="btn ghost" id="leave" type="button">Leave game</button></div>
  </section>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <ul>
    <li>Place your ships: pick a ship, tap your board to drop it, tap it again to pick it back up. Rotate turns it, Random places everything.</li>
    <li>Take turns firing one shot at your opponent's waters. Their board grows big when it's your turn, and yours grows when they fire.</li>
    <li>Sink every ship to win.</li>
    <li><b>Advanced</b> adds Zigzag and Hook ships, and a class with two powers:
      <br><b>Bombardier</b>: Bomb (2×2) and Airstrike (4 in a row).
      <br><b>Scout</b>: Sonar (counts ship squares in a 3×3, then you still fire) and Spotter (reveals one of their ship squares).
      <br><b>Raider</b>: Double shot and Torpedo (runs down a column and hits the first ship).
      <br>Each power needs a few turns to recharge.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- rules ----------
const W=10,NC=W*W;
const line=n=>Array.from({length:n},(_,k)=>[k,0]);
const FLEETS={
  classic:[{id:'car',name:'Carrier',shape:line(5)},{id:'bat',name:'Battleship',shape:line(4)},{id:'cru',name:'Cruiser',shape:line(3)},{id:'sub',name:'Submarine',shape:line(3)},{id:'des',name:'Destroyer',shape:line(2)}],
  advanced:[{id:'car',name:'Carrier',shape:line(5)},{id:'bat',name:'Battleship',shape:line(4)},{id:'cru',name:'Cruiser',shape:line(3)},
    {id:'zig',name:'Zigzag',shape:[[0,0],[1,0],[1,1],[2,1]]},{id:'hook',name:'Hook',shape:[[0,0],[0,1],[0,2],[1,2]]},{id:'des',name:'Destroyer',shape:line(2)}]};
const MODEDESC={classic:'Five ships, one shot a turn. The original.',advanced:'Odd-shaped ships, and you pick a class with two powers.'};
const CLASSES={
  bomb:{name:'Bombardier',tag:'Firepower',powers:[{id:'bomb',name:'Bomb',cd:3,desc:'Hits a 2×2 area'},{id:'air',name:'Airstrike',cd:5,desc:'Hits 4 squares in a row'}]},
  scout:{name:'Scout',tag:'Intel',powers:[{id:'sonar',name:'Sonar',cd:3,free:1,desc:'Counts ship squares in a 3×3, then fire'},{id:'spot',name:'Spotter',cd:6,free:1,desc:'Reveals one of their ship squares'}]},
  raid:{name:'Raider',tag:'Speed',powers:[{id:'double',name:'Double shot',cd:4,desc:'Fire twice this turn'},{id:'torp',name:'Torpedo',cd:4,desc:'Runs down a column, hits the first ship'}]}};
const START_CD=2;   // every power needs this many of your turns before its first use
function rot(shape,k){let c=shape;for(let i=0;i<k;i++)c=c.map(([x,y])=>[-y,x]);const mx=Math.min(...c.map(p=>p[0])),my=Math.min(...c.map(p=>p[1]));return c.map(([x,y])=>[x-mx,y-my])}
function cellsAt(shape,k,ax,ay){const out=[];for(const [x,y] of rot(shape,k)){const X=x+ax,Y=y+ay;if(X<0||Y<0||X>=W||Y>=W)return null;out.push(Y*W+X)}return out}
function randomFleet(mode){
  for(;;){const taken=new Set(),fleet=[];let ok=true;
    for(const s of FLEETS[mode]){let placed=null;
      for(let t=0;t<200&&!placed;t++){const c=cellsAt(s.shape,Math.random()*4|0,Math.random()*W|0,Math.random()*W|0);if(c&&!c.some(i=>taken.has(i)))placed=c}
      if(!placed){ok=false;break}placed.forEach(i=>taken.add(i));fleet.push({id:s.id,name:s.name,cells:placed,hit:new Set()})}
    if(ok)return fleet}}
// the cells a shot or power covers, given the square that was tapped
function area(kind,i){const x=i%W,y=i/W|0,cl=(v,a,b)=>Math.max(a,Math.min(b,v)),sq=(ax,ay,w,h)=>{const o=[];for(let dy=0;dy<h;dy++)for(let dx=0;dx<w;dx++)o.push((ay+dy)*W+ax+dx);return o};
  if(kind==='bomb')return sq(cl(x,0,W-2),cl(y,0,W-2),2,2);
  if(kind==='air')return sq(cl(x,0,W-4),y,4,1);
  if(kind==='sonar')return sq(cl(x-1,0,W-3),cl(y-1,0,W-3),3,3);
  if(kind==='torp')return Array.from({length:W},(_,k)=>k*W+x);
  return [i]}
// the defending side works out what an attack did to its own fleet
function resolve(def,a){
  const out={cells:[],sunk:[]},shipAt=i=>def.fleet.find(s=>s.cells.includes(i));
  const hit=i=>{if(def.shots[i]){out.cells.push({i,h:def.shots[i]==='h'?1:0});return}const s=shipAt(i);def.shots[i]=s?'h':'m';
    if(s){s.hit.add(i);if(s.hit.size===s.cells.length)out.sunk.push({id:s.id,name:s.name,cells:s.cells.slice()})}out.cells.push({i,h:s?1:0})};
  if(a.kind==='sonar'){const c=area('sonar',a.at);out.area=c;out.count=c.filter(i=>{const s=shipAt(i);return s&&!s.hit.has(i)}).length}
  else if(a.kind==='spot'){const c=[];for(const s of def.fleet)for(const i of s.cells)if(!s.hit.has(i))c.push(i);out.reveal=c.length?c[Math.random()*c.length|0]:-1}
  else if(a.kind==='torp'){const x=a.at%W;for(let y=0;y<W;y++){const i=y*W+x,s=shipAt(i);if(s&&!s.hit.has(i)){hit(i);break}if(!def.shots[i])hit(i)}}
  else for(const i of area(a.kind,a.at))hit(i);
  out.over=def.fleet.every(s=>s.hit.size===s.cells.length);return out}
// the attacking side records what it learned
function learn(k,res){
  for(const c of res.cells)if(k.know[c.i]!=='s')k.know[c.i]=c.h?'h':'m';
  for(const s of res.sunk){k.sunk.push(s);for(const i of s.cells)k.know[i]='s'}
  if(res.area){k.sonar.push({area:res.area,count:res.count});if(res.count===0)for(const i of res.area)if(!k.know[i])k.know[i]='x'}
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
function startNet(j){const gm=j.opp&&FLEETS[j.opp.meta]&&j.seat==='a'?j.opp.meta:mode;
  g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',game:gm,oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}g=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave').onclick=leaveGame;$('leave2').onclick=leaveGame;

// ---------- placing ships ----------
function newRound(){
  Object.assign(g,{phase:'place',fleet:[],shots:Array(NC).fill(''),k:newKnow(),sel:0,rots:{},myReady:false,oppReady:false,oppCls:null,cls:g.cls||'bomb',
    cds:{},shotsLeft:0,armed:null,pending:false,turn:null,myRe:false,oppRe:false,seq:0,lastMine:-1,lastTheirs:-1});
  const F=FLEETS[g.game];g.fleetDef=F;
  $('field').classList.add('placing');$('placing').hidden=false;$('wrapTheirs').hidden=true;$('powers').hidden=true;$('info').hidden=true;$('slotS').hidden=true;
  $('slotB').appendChild($('wrapMine'));$('slotS').appendChild($('wrapTheirs'));
  $('actions').hidden=true;$('playactions').hidden=false;$('sub').textContent='';$('again').disabled=false;
  $('classbox').hidden=g.game!=='advanced';paintClasses();
  $('tray').innerHTML=F.map((s,n)=>`<button class="chip" type="button" data-n="${n}" aria-pressed="false">${shapeSvg(s.shape)}${s.name}</button>`).join('');
  for(const b of $('tray').children)b.onclick=()=>{g.sel=+b.dataset.n;const at=g.fleet.findIndex(f=>f.id===F[g.sel].id);if(at>=0)g.fleet.splice(at,1);paintPlace()};
  $('smme').textContent=g.wins.me?g.wins.me+(g.wins.me>1?' wins':' win'):'';$('smopp').textContent=g.wins.opp?g.wins.opp+(g.wins.opp>1?' wins':' win'):'';
  $('scme').textContent='';$('scopp').textContent='';
  paintPlace();if(g.mode==='bot')g.link.newRound()}
function shapeSvg(shape){const w=Math.max(...shape.map(p=>p[0]))+1,h=Math.max(...shape.map(p=>p[1]))+1;
  return `<svg viewBox="0 0 ${w*10} ${h*10}" aria-hidden="true">${shape.map(([x,y])=>`<rect x="${x*10+1}" y="${y*10+1}" width="8" height="8" rx="2" fill="#93a7bc"/>`).join('')}</svg>`}
function paintClasses(){
  $('classes').innerHTML=Object.entries(CLASSES).map(([k,c])=>`<button class="cls" type="button" role="radio" data-k="${k}" aria-checked="${g.cls===k}"><b>${c.name}</b><small>${c.tag}</small></button>`).join('');
  for(const b of $('classes').children)b.onclick=()=>{g.cls=b.dataset.k;paintClasses()};
  const c=CLASSES[g.cls];$('classdesc').textContent=c.powers.map(p=>p.name+': '+p.desc.toLowerCase()).join(' · ')}
function placedCells(except){const s=new Set();for(const f of g.fleet)if(f.id!==except)f.cells.forEach(i=>s.add(i));return s}
function paintPlace(){
  const F=g.fleetDef;
  // move the selection to the next ship not yet placed
  if(g.fleet.some(f=>f.id===F[g.sel].id)){const n=F.findIndex(s=>!g.fleet.some(f=>f.id===s.id));if(n>=0)g.sel=n}
  for(const b of $('tray').children){const n=+b.dataset.n,done=g.fleet.some(f=>f.id===F[n].id);b.classList.toggle('done',done);b.setAttribute('aria-pressed',(!done&&n===g.sel)?'true':'false')}
  const all=g.fleet.length===F.length;$('ready').disabled=!all||g.myReady;$('rotate').disabled=all;
  $('ready').textContent=g.myReady?'Waiting for '+g.oppName+'…':'Ready';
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
  if(preview){for(const i of preview.cells)cellEl(mineEl,i).classList.add(preview.ok?'ghost':'bad');if(preview.ok)drawShips(mineEl,[{cells:preview.cells}]);}
  for(let i=0;i<NC;i++){const v=g.shots[i];if(v)cellEl(mineEl,i).classList.add(v==='h'?'h':'m')}
  if(g.lastMine>=0)cellEl(mineEl,g.lastMine).classList.add('last');
  $('pipsMine').innerHTML=g.phase==='place'?'':g.fleet.map(f=>`<i class="${f.hit.size===f.cells.length?'dead':''}" style="width:${f.cells.length*6}px"></i>`).join('')}
function tryPlace(i,commit){
  const F=g.fleetDef,s=F[g.sel];if(!s||g.fleet.some(f=>f.id===s.id))return null;
  const x=i%W,y=i/W|0,k=g.rots[s.id]||0,r=rot(s.shape,k),w=Math.max(...r.map(p=>p[0])),h=Math.max(...r.map(p=>p[1]));
  const ax=Math.min(x,W-1-w),ay=Math.min(y,W-1-h),cells=cellsAt(s.shape,k,ax,ay),taken=placedCells(),ok=!!cells&&!cells.some(c=>taken.has(c));
  if(commit&&ok){g.fleet.push({id:s.id,name:s.name,cells,hit:new Set()});blip(440,.06,'triangle',.05)}
  return {cells:cells||[],ok}}
mineEl.addEventListener('click',e=>{const c=e.target.closest('.c');if(!c||!g||g.phase!=='place'||g.myReady)return;const i=+c.dataset.i;
  const at=g.fleet.findIndex(f=>f.cells.includes(i));
  if(at>=0){const f=g.fleet.splice(at,1)[0];g.sel=g.fleetDef.findIndex(s=>s.id===f.id);paintPlace();return}   // pick a placed ship back up
  const r=tryPlace(i,true);if(r&&!r.ok)blip(160,.12,'square',.04);paintPlace()});
mineEl.addEventListener('pointermove',e=>{if(!g||g.phase!=='place'||g.myReady||e.pointerType==='touch')return;const c=e.target.closest('.c');if(!c)return;
  const r=tryPlace(+c.dataset.i,false);drawMine(r&&r.cells.length?r:null)});
mineEl.addEventListener('pointerleave',()=>{if(g&&g.phase==='place')drawMine()});
$('rotate').onclick=()=>{const s=g.fleetDef[g.sel];g.rots[s.id]=((g.rots[s.id]||0)+1)%4;blip(520,.05,'triangle',.04);paintPlace()};
$('random').onclick=()=>{if(g.myReady)return;g.fleet=randomFleet(g.game);paintPlace()};
$('ready').onclick=()=>{if(g.fleet.length!==g.fleetDef.length)return;g.myReady=true;g.link.send({t:'ready',r:g.round,cls:g.game==='advanced'?g.cls:null});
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
function myTurn(){g.turn='me';g.shotsLeft=1;g.armed=null;for(const k in g.cds)if(g.cds[k]>0)g.cds[k]--;layout();paint()}
function theirTurn(first){g.turn='opp';g.armed=null;layout(first);paint()}
// the board being fired at is big; the other shrinks into the corner
function layout(instant){
  const big=g.turn==='me'?$('wrapTheirs'):$('wrapMine'),small=big.id==='wrapMine'?$('wrapTheirs'):$('wrapMine');
  if(big.parentNode===$('slotB'))return;
  const before=[big,small].map(el=>el.getBoundingClientRect());
  $('slotB').appendChild(big);$('slotS').appendChild(small);
  if(instant||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  [big,small].forEach((el,n)=>{const a=before[n],b=el.getBoundingClientRect();if(!a.width||!b.width)return;
    el.style.transition='none';el.style.transformOrigin='0 0';el.style.transform=`translate(${a.left-b.left}px,${a.top-b.top}px) scale(${a.width/b.width})`;
    el.offsetWidth;el.style.transition='transform .5s cubic-bezier(.2,.8,.2,1)';el.style.transform=''})}
function drawTheirs(prev){
  const k=g.k;
  for(const c of theirsEl.children){c.className='c';c.innerHTML=''}
  drawShips(theirsEl,k.sunk,'s');
  for(let i=0;i<NC;i++){const v=k.know[i],c=cellEl(theirsEl,i);if(v==='h'||v==='s'){c.classList.add('h');if(v==='s')c.classList.add('s')}else if(v==='m')c.classList.add('m');else if(v==='x')c.classList.add('x');else if(v==='r')c.classList.add('r')}
  for(const s of k.sonar){if(s.count===0)continue;const mid=s.area[4];for(const i of s.area)cellEl(theirsEl,i).classList.add('son');if(!k.know[mid])cellEl(theirsEl,mid).textContent=s.count}
  if(g.lastTheirs>=0)cellEl(theirsEl,g.lastTheirs).classList.add('last');
  if(prev)for(const i of prev)cellEl(theirsEl,i).classList.add('prev');
  const sunkIds=new Set(k.sunk.map(s=>s.id));
  $('pipsTheirs').innerHTML=g.fleetDef.map(s=>`<i class="${sunkIds.has(s.id)?'dead':''}" style="width:${s.shape.length*6}px"></i>`).join('')}
function paint(){
  const mine=g.turn==='me'&&g.phase==='battle'&&!g.pending;
  theirsEl.classList.toggle('aim',mine);
  for(const c of theirsEl.children)c.tabIndex=mine&&!['m','h','s'].includes(g.k.know[+c.dataset.i])?0:-1;
  $('plme').classList.toggle('turn',g.phase==='battle'&&g.turn==='me');$('plopp').classList.toggle('turn',g.phase==='battle'&&g.turn==='opp');
  const left=f=>f.filter(s=>s.hit.size<s.cells.length).length;
  $('scme').textContent=left(g.fleet);$('scopp').textContent=g.fleetDef.length-g.k.sunk.length;
  $('smme').textContent='ships left';$('smopp').textContent='ships left';
  const st=$('status');st.className='status';
  if(g.phase==='battle'){
    if(g.turn==='me'){st.textContent=g.pending?'Firing…':g.armed?'Pick a target':'Your turn';
      $('substatus').textContent=g.armed?powerOf(g.armed).desc+'. Tap their board.':g.shotsLeft>1?'Double shot: fire twice.':'Tap a square on their board to fire.'}
    else{st.textContent=g.mode==='bot'?'Bot is aiming…':g.oppName+' is aiming…';$('substatus').textContent='Watch your fleet.'}}
  paintPowers();drawTheirs()}
const powerOf=id=>CLASSES[g.cls].powers.find(p=>p.id===id);
function paintPowers(){
  if(g.game!=='advanced'){$('powers').innerHTML='';return}
  const my=g.turn==='me'&&!g.pending&&g.phase==='battle';
  $('powers').innerHTML=CLASSES[g.cls].powers.map(p=>{const cd=g.cds[p.id]||0;
    return `<button class="pw" type="button" data-p="${p.id}" aria-pressed="${g.armed===p.id}" ${!my||cd>0||(p.id==='double'&&g.shotsLeft>1)?'disabled':''}>${p.name}<small>${cd>0?'Ready in '+cd+(cd>1?' turns':' turn'):p.desc}</small></button>`}).join('');
  for(const b of $('powers').children)b.onclick=()=>usePower(b.dataset.p)}
function usePower(id){
  if(g.turn!=='me'||g.pending||(g.cds[id]||0)>0)return;
  if(id==='double'){g.cds.double=CLASSES.raid.powers[0].cd;g.shotsLeft=2;blip(700,.1,'triangle');paint();return}
  if(id==='spot'){g.cds.spot=powerOf('spot').cd;fire('spot',0);return}
  g.armed=g.armed===id?null:id;paint()}
theirsEl.addEventListener('pointermove',e=>{if(!g||g.turn!=='me'||g.pending||!g.armed||e.pointerType==='touch')return;const c=e.target.closest('.c');if(c)drawTheirs(area(g.armed,+c.dataset.i))});
theirsEl.addEventListener('pointerleave',()=>{if(g&&g.phase==='battle')drawTheirs()});
theirsEl.addEventListener('click',e=>{const c=e.target.closest('.c');if(!c||!g||g.phase!=='battle'||g.turn!=='me'||g.pending)return;const i=+c.dataset.i;
  const kind=g.armed||'shot';
  if(kind==='shot'&&['m','h','s'].includes(g.k.know[i]))return;
  if(kind!=='shot')g.cds[kind]=powerOf(kind).cd;
  g.armed=null;fire(kind,i)});
function fire(kind,at){
  const p=g.game==='advanced'&&kind!=='shot'?powerOf(kind):null,free=!!(p&&p.free);
  const more=free||(kind==='shot'&&g.shotsLeft>1);
  g.pending=true;g.lastFree=free;g.lastKind=kind;g.link.send({t:'atk',r:g.round,n:++g.seq,kind,at,more});
  blip(kind==='shot'?300:220,.12,'triangle',.06);paint()}
function onResult(m){
  if(!g.pending||m.n!==g.seq)return;
  g.pending=false;learn(g.k,m);
  const hits=m.cells.filter(c=>c.h).length;g.lastTheirs=m.cells.length?m.cells[m.cells.length-1].i:(m.reveal>=0?m.reveal:-1);
  if(m.sunk.length){blip(180,.4,'sawtooth',.08);toast('You sank their '+m.sunk.map(s=>s.name).join(' and ')+'!')}
  else if(m.area)toast(m.count?`Sonar: ${m.count} ship square${m.count>1?'s':''} in that area`:'Sonar: nothing there');
  else if(m.reveal>=0)toast('Spotted a ship square!');
  else if(hits)blip(620,.14,'triangle',.08);else blip(260,.08,'sine',.05);
  if(m.over){endRound(true);return}
  if(g.lastFree){paint();return}
  g.shotsLeft--;if(g.shotsLeft>0){paint();return}
  setTimeout(()=>{if(g&&g.phase==='battle')theirTurn()},650);paint()}
function onAttack(m){
  if(g.phase!=='battle'||g.turn!=='opp')return;
  const res=resolve({fleet:g.fleet,shots:g.shots},m);g.lastMine=res.cells.length?res.cells[res.cells.length-1].i:-1;
  g.link.send(Object.assign({t:'res',r:g.round,n:m.n},res));
  drawMine();paint();
  if(res.sunk.length){blip(140,.45,'sawtooth',.08);toast('They sank your '+res.sunk.map(s=>s.name).join(' and ')+'!')}
  else if(res.cells.some(c=>c.h))blip(200,.18,'square',.06);
  else if(m.kind==='sonar')toast(g.oppName+' used Sonar');else if(m.kind==='spot')toast(g.oppName+' spotted one of your ships');
  if(res.over){endRound(false);return}
  if(!m.more)setTimeout(()=>{if(g&&g.phase==='battle'&&g.turn==='opp')myTurn()},700)}
let toastT=null;function toast(t){$('substatus').textContent=t;clearTimeout(toastT)}
function endRound(won){
  g.phase='over';g.turn=null;const st=$('status');
  if(won){g.wins.me++;st.textContent='You win!';st.className='status win';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.25,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot':g.oppName)+' wins';st.className='status lose';blip(200,.4,'sawtooth',.06)}
  $('substatus').textContent='';theirsEl.classList.remove('aim');
  // show where their ships were
  if(g.mode==='bot'){drawShips(theirsEl,g.link.fleet().filter(s=>!g.k.sunk.some(k=>k.id===s.id)).map(s=>({cells:s.cells})))}
  $('plme').classList.remove('turn');$('plopp').classList.remove('turn');
  $('actions').hidden=false;$('playactions').hidden=true;$('powers').hidden=true;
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
  else if(m.t==='leave'){g.oppLeft=true;if(g.phase!=='over'){g.wins.me++;g.phase='over';const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';
      $('placing').hidden=true;$('actions').hidden=false;$('playactions').hidden=true;$('powers').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
setInterval(()=>{if(g&&g.mode==='net'&&!g.oppLeft){const l=g.link;if(l.gone||(l.oppAge!=null&&l.oppAge>20000))onMessage({t:'leave'})}},1000);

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
      if(m.t==='atk'){const res=resolve({fleet:B.fleet,shots:B.shots},m);setTimeout(()=>{say(Object.assign({t:'res',r:m.r,n:m.n},res));if(!res.over&&!m.more)B.timer=setTimeout(botTurn,1100+Math.random()*600)},220)}
      else if(m.t==='res'){learn(B.k,m);if(m.over)return;if(B.free||B.left>0)B.timer=setTimeout(botShot,800+Math.random()*400)}
      else if(m.t==='ready'&&game.round%2===0&&false){}}};
  function botTurn(){if(g!==game||game.phase!=='battle')return;for(const k in B.cds)if(B.cds[k]>0)B.cds[k]--;B.left=1;botShot()}
  function botShot(){if(g!==game||game.phase!=='battle'||game.turn!=='opp')return;
    let kind='shot',at=aim();B.free=false;
    if(B.cls&&lvl!=='easy'){const ready=CLASSES[B.cls].powers.filter(p=>!B.cds[p.id]);
      const smart=lvl==='hard'||lvl==='extreme',hunting=B.k.know.some(v=>v==='h'||v==='r');
      for(const p of ready){if(lvl==='normal'&&Math.random()<.5)continue;
        if(p.id==='double'&&B.left===1){B.cds.double=p.cd;B.left=2;break}
        if(p.id==='spot'&&!hunting){B.cds.spot=p.cd;kind='spot';at=0;B.free=true;break}
        if(p.id==='sonar'&&!hunting){B.cds.sonar=p.cd;kind='sonar';at=smart?best(i=>area('sonar',i)):Math.random()*NC|0;B.free=true;break}
        if(p.id==='bomb'||p.id==='air'||p.id==='torp'){B.cds[p.id]=p.cd;kind=p.id;at=smart?best(i=>area(p.id,i).filter(c=>!['m','h','s','x'].includes(B.k.know[c]))):Math.random()*NC|0;break}}}
    if(!B.free)B.left--;
    say({t:'atk',r:game.round,n:++B.seq,kind,at,more:B.free||B.left>0})}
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

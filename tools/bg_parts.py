CSS = r'''/* game */
.players{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;margin:2px 0 12px}
.pl{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:16px;background:var(--surface);border:2px solid var(--line);min-width:0;transition:border-color .2s,background .2s}
.pl.r{flex-direction:row-reverse;text-align:right}
.pl .mk{width:22px;height:22px;flex:none}
.pl .nm{font-weight:700;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pl .sc{font-family:var(--display);font-weight:800;font-size:1.4rem;margin-left:auto}
.pl.r .sc{margin-left:0;margin-right:auto}
.pl .who{min-width:0}
.pl small{display:block;color:var(--faint);font-size:.72rem;font-weight:600}
.pl.turn{border-color:var(--accent);background:var(--surface2)}
.vs{color:var(--faint);font-weight:700;font-size:.8rem}
.status{text-align:center;font-family:var(--display);font-weight:800;font-size:1.4rem;margin:0 0 4px;min-height:1.3em}
.status.win{color:var(--online)}.status.lose{color:var(--danger)}
.substatus{text-align:center;color:var(--muted);font-size:.88rem;margin:0 0 10px;min-height:1.2em}
.bg{position:relative;width:min(100%,620px);margin:0 auto;touch-action:manipulation;user-select:none;-webkit-user-select:none}
.bg svg{display:block;width:100%;height:auto}
/* board styles: Wood is light maple with brown points; Midnight is near-black with white and black points */
.bg{--frame:#6b4426;--frame2:#53331b;--field:#e2c79c;--ptA:#a96f3f;--ptB:#5c3a1f;--ptline:none;--bar:#6b4426;--tray:#4f311a;--glow:#ffd166;--dest:#00e5ff;
  --c1a:#f4efe4;--c1b:#cfc4ae;--c1c:#fbf8f1;--c2a:#2b2b2b;--c2b:#4a4a4a;--c2c:#3a3a3a}
.bg.midnight{--frame:#0b0b0b;--frame2:#2c2c2c;--field:#111111;--ptA:#e9e9e9;--ptB:#000000;--ptline:#5a5a5a;--bar:#161616;--tray:#0b0b0b;--glow:#ffd166;--dest:#7dff4f;
  --c1a:#2bb7c9;--c1b:#17899a;--c1c:#5fd6e4;--c2a:#e5484d;--c2b:#a8262b;--c2c:#f07a7e}
.players{--c1a:#f4efe4;--c1b:#cfc4ae;--c1c:#fbf8f1;--c2a:#2b2b2b;--c2b:#4a4a4a;--c2c:#3a3a3a}
.bg-mid .players{--c1a:#2bb7c9;--c1b:#17899a;--c1c:#5fd6e4;--c2a:#e5484d;--c2b:#a8262b;--c2c:#f07a7e}
.frame{fill:var(--frame)}.edge{fill:none;stroke:var(--frame2);stroke-width:3}
.field{fill:var(--field)}.barbg{fill:var(--bar)}.traybg{fill:var(--tray)}
.ptA{fill:var(--ptA);stroke:var(--ptline);stroke-width:1.5}.ptB{fill:var(--ptB);stroke:var(--ptline);stroke-width:1.5}
/* the checker drawing is shared, so its colours come in through these variables */
.ck1{--co:var(--c1a);--cr:var(--c1b);--ci:var(--c1c)}
.ck2{--co:var(--c2a);--cr:var(--c2b);--ci:var(--c2c)}
.slab1{fill:var(--c1a);stroke:var(--c1b);stroke-width:1.5}.slab2{fill:var(--c2a);stroke:var(--c2b);stroke-width:1.5}
.ck{transition:transform .32s cubic-bezier(.3,.7,.3,1)}
.ck.noanim{transition:none}
.ckmove{fill:none;stroke:var(--glow);stroke-width:2.5;opacity:.65}
.ckpick{fill:none;stroke:var(--glow);stroke-width:4}
/* where a picked checker can go: a bright dotted ring over a dark backing so it reads on light and dark points */
.destbk{fill:none;stroke:#000;stroke-width:6.5;opacity:.45}
.dest{fill:var(--dest);fill-opacity:.22;stroke:var(--dest);stroke-width:3.5;stroke-dasharray:3 4.5;stroke-linecap:round;animation:destp .9s ease-in-out infinite alternate}
.desttray{fill:var(--dest);fill-opacity:.15;stroke:var(--dest);stroke-width:4;stroke-dasharray:6 5;stroke-linecap:round;animation:destp .9s ease-in-out infinite alternate}
@keyframes destp{from{opacity:.65}to{opacity:1}}
.num{font:800 15px Inter,system-ui,sans-serif;text-anchor:middle;dominant-baseline:central;pointer-events:none}
.bg.mine .hit{cursor:pointer}
/* dice: two cubes that tumble in place when rolled */
.dicebar{display:flex;align-items:center;justify-content:center;gap:20px;margin:14px 0 0;min-height:64px}
.die{width:54px;height:54px;border:0;padding:0;background:none;perspective:320px;cursor:pointer;border-radius:12px;transition:opacity .25s,transform .2s,filter .25s}
.die:disabled{cursor:default}
.die .cube{pointer-events:none;position:relative;display:block;width:100%;height:100%;transform-style:preserve-3d;transition:transform .95s cubic-bezier(.2,.7,.25,1)}
.die .f{position:absolute;inset:0;border-radius:11px;background:#f6f2e8;box-shadow:inset 0 0 0 2px #d9d0bd;display:grid;grid-template:repeat(3,1fr)/repeat(3,1fr);padding:7px;backface-visibility:hidden}
.die .f i{width:9px;height:9px;border-radius:50%;background:#1d1d1d;place-self:center}
.die .f1{transform:translateZ(27px)}.die .f6{transform:rotateY(180deg) translateZ(27px)}
.die .f2{transform:rotateY(90deg) translateZ(27px)}.die .f5{transform:rotateY(-90deg) translateZ(27px)}
.die .f3{transform:rotateX(90deg) translateZ(27px)}.die .f4{transform:rotateX(-90deg) translateZ(27px)}
.die.used{opacity:.3;filter:grayscale(1)}
.die.sel{transform:translateY(-6px)}
.die.sel .f{box-shadow:inset 0 0 0 3px var(--accent)}
.die.ready{animation:nudge 1.4s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:rotate(0)}10%{transform:rotate(-8deg)}20%{transform:rotate(7deg)}30%{transform:rotate(0)}}
.uses{display:flex;flex-direction:column;gap:5px}
.uses i{width:9px;height:9px;border-radius:50%;background:var(--accent)}
.uses i.u{background:var(--line2)}
.rollbtn{width:auto;padding:12px 20px;border-radius:999px;font-weight:800}
.undo{width:auto;padding:10px 16px;border-radius:999px;font-weight:700}
.actions{display:flex;gap:10px;margin-top:16px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}
.themes{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.theme{display:flex;flex-direction:column;align-items:center;gap:8px;padding:10px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);font-weight:700;color:var(--muted)}
.theme svg{width:100%;height:auto;border-radius:8px}
.theme[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}
@media (prefers-reduced-motion:reduce){.ck,.die .cube{transition:none}.dest,.desttray,.die.ready{animation:none}}
'''

THEME_PANEL = r'''    <div class="panel">
      <h2>Board</h2>
      <div class="themes" role="radiogroup" aria-label="Board style">
        <button class="theme" type="button" role="radio" id="thwood" aria-checked="true"><svg viewBox="0 0 120 60" aria-hidden="true"><rect width="120" height="60" fill="#6b4426"/><rect x="5" y="5" width="110" height="50" fill="#e2c79c"/><path d="M8 5h12l-6 20zM32 5h12l-6 20zM56 5h12l-6 20zM80 5h12l-6 20z" fill="#a96f3f"/><path d="M20 5h12l-6 20zM44 5h12l-6 20zM68 5h12l-6 20zM92 5h12l-6 20z" fill="#5c3a1f"/><path d="M8 55h12l-6-20zM32 55h12l-6-20zM56 55h12l-6-20zM80 55h12l-6-20z" fill="#5c3a1f"/><path d="M20 55h12l-6-20zM44 55h12l-6-20zM68 55h12l-6-20zM92 55h12l-6-20z" fill="#a96f3f"/><circle cx="38" cy="48" r="5" fill="#f4efe4" stroke="#cfc4ae"/><circle cx="74" cy="12" r="5" fill="#2b2b2b" stroke="#4a4a4a"/></svg>Wood</button>
        <button class="theme" type="button" role="radio" id="thmidnight" aria-checked="false"><svg viewBox="0 0 120 60" aria-hidden="true"><rect width="120" height="60" fill="#0b0b0b"/><rect x="5" y="5" width="110" height="50" fill="#111" stroke="#2c2c2c"/><path d="M8 5h12l-6 20zM32 5h12l-6 20zM56 5h12l-6 20zM80 5h12l-6 20z" fill="#e9e9e9" stroke="#5a5a5a" stroke-width=".6"/><path d="M20 5h12l-6 20zM44 5h12l-6 20zM68 5h12l-6 20zM92 5h12l-6 20z" fill="#000" stroke="#5a5a5a" stroke-width=".6"/><path d="M8 55h12l-6-20zM32 55h12l-6-20zM56 55h12l-6-20zM80 55h12l-6-20z" fill="#000" stroke="#5a5a5a" stroke-width=".6"/><path d="M20 55h12l-6-20zM44 55h12l-6-20zM68 55h12l-6-20zM92 55h12l-6-20z" fill="#e9e9e9" stroke="#5a5a5a" stroke-width=".6"/><circle cx="38" cy="48" r="5" fill="#2bb7c9" stroke="#17899a"/><circle cx="74" cy="12" r="5" fill="#e5484d" stroke="#a8262b"/></svg>Midnight</button>
      </div>
    </div>
'''

def die(i):
    pips = {1: [5], 2: [3, 7], 3: [3, 5, 7], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9]}
    faces = ''.join('<span class="f f%d">%s</span>' % (v, ''.join('<i style="grid-area:%d/%d"></i>' % ((p - 1) // 3 + 1, (p - 1) % 3 + 1) for p in pips[v])) for v in range(1, 7))
    return '<button class="die" type="button" id="d%d" aria-label="Die"><span class="cube">%s</span></button>' % (i, faces)

GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players">
      <div class="pl" id="plme"><svg class="mk" id="mkme" viewBox="-20 -20 40 40" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><svg class="mk" id="mkopp" viewBox="-20 -20 40 40" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <p class="status" id="status" aria-live="polite"></p>
    <p class="substatus" id="substatus"></p>
    <div class="bg" id="bg" role="group" aria-label="Backgammon board">
      <svg viewBox="0 0 600 440" id="svg">
        <defs>
          <g id="ck"><circle r="17.5" style="fill:var(--co)"/><circle r="14.5" fill="none" stroke-width="5" stroke-dasharray="1.6 1.6" style="stroke:var(--cr)"/><circle r="10.5" style="fill:var(--ci)"/><ellipse cx="-4.5" cy="-5.5" rx="5" ry="2.8" fill="#fff" opacity=".18"/></g>
        </defs>
        <rect class="frame" x="0" y="0" width="600" height="440" rx="18"/>
        <rect class="field" x="14" y="14" width="240" height="412"/>
        <rect class="field" x="294" y="14" width="240" height="412"/>
        <rect class="barbg" x="254" y="14" width="40" height="412"/>
        <rect class="traybg" x="544" y="14" width="44" height="412" rx="8"/>
        <rect class="edge" x="14" y="14" width="520" height="412"/>
        <g id="points"></g>
        <g id="marks"></g>
        <g id="checkers"></g>
        <g id="overlay"></g>
        <g id="hits"></g>
      </svg>
    </div>
    <div class="dicebar" id="dicebar">
      DICE0
      DICE1
      <button class="btn rollbtn" id="roll" type="button" hidden>Roll dice</button>
      <span class="uses" id="uses" hidden></span>
      <button class="btn ghost undo" id="undo" type="button" hidden>Undo</button>
    </div>
    <div class="actions" id="actions" hidden>
      <button class="btn" id="again" type="button">Play again</button>
      <button class="btn ghost" id="leave2" type="button">Leave</button>
    </div>
    <p class="sub" id="sub" aria-live="polite"></p>
  </section>
'''.replace('DICE0', die(0)).replace('DICE1', die(1))

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>Move all of your checkers around the board and clear them off to win the game. Roll two dice and move your checkers forward toward your home board in the opposite direction of your opponent. To move, tap the checker you want to move and the space you want to move it to. You can land on any open point, including one with a single opponent checker to knock it onto the middle bar. If you have a checker on the bar, you have to bring it back onto your opponent's home board before making any other moves. Rolling doubles lets you play that number four times instead of two. Once all of your checkers are inside your home board, start rolling them off the edge. First player to remove every checker from the board wins!</p>
</div></dialog>'''

CORE = r'''// ---------- rules ----------
// The board is stored "absolutely": b[1..24], positive = White's checkers, negative = Black's.
// White moves 24 -> 1 and bears off below 1; Black moves 1 -> 24.
// The move logic works in the mover's own frame: points 1..24 counted toward their home, 25 = their bar, 0 = off.
const fresh=()=>{const b=Array(25).fill(0);b[24]=2;b[13]=5;b[8]=3;b[6]=5;b[1]=-2;b[12]=-5;b[17]=-3;b[19]=-5;return {b,bar:{W:0,B:0},off:{W:0,B:0}}};
const other=w=>w==='W'?'B':'W';
function rel(S,who){const m=Array(26).fill(0),o=Array(26).fill(0);
  for(let a=1;a<=24;a++){const v=S.b[a];if(!v)continue;const p=who==='W'?a:25-a;if((v>0)===(who==='W'))m[p]=Math.abs(v);else o[p]=Math.abs(v)}
  m[25]=S.bar[who];return {m,o,oBar:S.bar[other(who)],off:S.off[who],oOff:S.off[other(who)]}}
function fromRel(R,who){const b=Array(25).fill(0),sg=who==='W'?1:-1;
  for(let p=1;p<=24;p++){const a=who==='W'?p:25-p;if(R.m[p])b[a]=sg*R.m[p];else if(R.o[p])b[a]=-sg*R.o[p]}
  const bar={},off={};bar[who]=R.m[25];bar[other(who)]=R.oBar;off[who]=R.off;off[other(who)]=R.oOff;return {b,bar,off}}
// where a checker on point p lands with die d: -1 if it can't move, 0 if it bears off
function canStep(R,p,d){if(R.m[25]>0&&p!==25)return -1;if(!R.m[p])return -1;const q=p-d;
  if(q<=0){for(let k=7;k<=25;k++)if(R.m[k])return -1;if(q<0)for(let k=p+1;k<=6;k++)if(R.m[k])return -1;return 0}
  return R.o[q]>=2?-1:q}
function step(R,p,q){const n={m:R.m.slice(),o:R.o.slice(),oBar:R.oBar,off:R.off,oOff:R.oOff};n.m[p]--;
  if(q===0)n.off++;else{if(n.o[q]===1){n.o[q]=0;n.oBar++}n.m[q]++}return n}
// every legal way to play a roll: you must use as many dice as possible, and the bigger die if only one can be used
function plays(R,dice){const ds=dice[0]===dice[1]?[dice[0],dice[0],dice[0],dice[0]]:dice.slice();const out=[],seen=new Set();let best=0;
  (function rec(R,left,path){let moved=false;const tried=new Set();
    for(let i=0;i<left.length;i++){const d=left[i];if(tried.has(d))continue;tried.add(d);
      for(let p=25;p>=1;p--){if(!R.m[p])continue;const q=canStep(R,p,d);if(q<0)continue;moved=true;
        rec(step(R,p,q),left.slice(0,i).concat(left.slice(i+1)),path.concat([[p,q,d]]))}}
    if(!moved){if(path.length<best)return;const key=path.map(s=>s.join(',')).join(';');if(seen.has(key))return;seen.add(key);
      if(path.length>best){best=path.length;out.length=0}out.push({path,R})}})(R,ds,[]);
  let res=out;if(best===1&&ds.length===2&&ds[0]!==ds[1]){const hi=Math.max(...ds);if(res.some(s=>s.path[0][2]===hi))res=res.filter(s=>s.path[0][2]===hi)}
  return res}
const pips=R=>{let s=25*R.m[25];for(let p=1;p<=24;p++)s+=p*R.m[p];return s};
const oppPips=R=>{let s=25*R.oBar;for(let p=1;p<=24;p++)s+=(25-p)*R.o[p];return s};
// chance (out of 36) that a roll can travel exactly d pips, ignoring blocks
const SHOT=[0,11,12,14,15,15,17,6,6,5,3,2,3,0,0,1,0,1,0,1,0,0,0,0,1];
// how good a position is for the player who just moved (higher is better)
function evaluate(R,hard){
  let s=(oppPips(R)-pips(R))*1+R.off*3;
  let oppBack=0;for(let p=1;p<=24;p++)if(R.o[p])oppBack=Math.max(oppBack,p);if(R.oBar)oppBack=25;
  let myBack=R.m[25]?25:0;for(let p=24;p>=1;p--)if(R.m[p]){myBack=Math.max(myBack,p);break}
  const contact=R.oBar>0||myBack>(()=>{for(let p=1;p<=24;p++)if(R.o[p])return p;return 25})();
  if(!contact)return s*2+R.off*4;  // pure race
  let run=0,bestRun=0,home=0;
  for(let p=1;p<=24;p++){if(R.m[p]>=2){run++;bestRun=Math.max(bestRun,run);if(p<=6){home++;s+=p>=4?3.5:2.5}else if(p===7)s+=2;else if(p<=11)s+=1;else s+=.4}else run=0}
  if(bestRun>=3)s+=(bestRun-2)*(hard?3:2);
  s+=R.oBar*(4+home*(hard?1.6:1));
  for(let p=1;p<=24;p++)if(R.m[p]===1){
    if(hard){let sh=0;if(R.oBar)sh+=SHOT[p]||0;for(let q=1;q<p;q++)if(R.o[q])sh+=SHOT[p-q]||0;sh=Math.min(36,sh)/36;s-=sh*(5+(25-p)*.55)}
    else{let near=false;for(let q=Math.max(1,p-6);q<p;q++)if(R.o[q])near=true;if(near||(R.oBar&&p<=6))s-=5}}
  if(hard)for(let p=19;p<=24;p++)if(R.m[p]>=2)s+=1.2;   // an anchor in their home is a safe spot
  return s}
function choosePlay(R,dice,level){const all=plays(R,dice);if(!all.length||!all[0].path.length)return [];
  const rnd=a=>a[Math.random()*a.length|0];
  if(level==='easy'){if(Math.random()<.3)return rnd(all).path;
    let b=all[0],bv=-1e9;for(const p of all){const v=evaluate(p.R,false)+Math.random()*16;if(v>bv){bv=v;b=p}}return b.path}
  if(level==='hard')return hardPlay(all);
  let b=all[0],bv=-1e9;
  for(const p of all){const v=evaluate(p.R,false)+Math.random()*10;if(v>bv){bv=v;b=p}}return b.path}
// Hard looks one roll ahead: for its best few moves, it checks every roll you could get and your best answer to each
const ROLLS=[];for(let a=1;a<=6;a++)for(let b=a;b<=6;b++)ROLLS.push([[a,b],a===b?1:2]);
function flipR(R){const m=Array(26).fill(0),o=Array(26).fill(0);for(let p=1;p<=24;p++){m[p]=R.o[25-p];o[p]=R.m[25-p]}m[25]=R.oBar;return {m,o,oBar:R.m[25],off:R.oOff,oOff:R.off}}
function hardPlay(all){
  const seen=new Map();for(const p of all){const k=p.R.m.join()+'|'+p.R.o.join()+'|'+p.R.oBar;if(!seen.has(k))seen.set(k,p)}
  const uniq=[...seen.values()].map(p=>({p,v:evaluate(p.R,true)})).sort((a,b)=>b.v-a.v).slice(0,5);
  if(uniq.length===1)return uniq[0].p.path;
  let best=uniq[0],bv=-1e9;
  for(const c of uniq){const O=flipR(c.p.R);let tot=0;
    for(const [d,w] of ROLLS){const rep=plays(O,d);let mx=-1e9;
      if(!rep.length||!rep[0].path.length)mx=evaluate(O,true)-0;else for(const r of rep){const v=evaluate(r.R,true);if(v>mx)mx=v}
      tot+=w*mx}
    const v=-tot/36+Math.random()*.2;if(v>bv){bv=v;best=c}}
  return best.p.path}
'''

GAME_JS = r'''// ---------- the game ----------
''' + CORE + r'''
// ---------- board drawing: always from your side, your home bottom right ----------
// your points 1..12 run right to left along the bottom, 13..24 left to right along the top
const colOf=p=>p<=12?12-p:p-13,xOf=p=>{const c=colOf(p);return 14+c*40+(c>=6?40:0)+20},isTop=p=>p>=13;
const SVGNS='http://www.w3.org/2000/svg';
(function drawPoints(){let h='';for(let p=1;p<=24;p++){const x=xOf(p),top=isTop(p),cls=(p%2)?'ptA':'ptB';
  h+=top?`<path class="${cls}" d="M${x-19} 14L${x+19} 14L${x} 184Z"/>`:`<path class="${cls}" d="M${x-19} 426L${x+19} 426L${x} 256Z"/>`}
  $('points').innerHTML=h;
  let hh='';for(let p=1;p<=24;p++){const x=xOf(p)-20;hh+=`<rect class="hit" data-p="${p}" x="${x}" y="${isTop(p)?14:220}" width="40" height="206" fill="transparent"/>`}
  hh+=`<rect class="hit" data-p="25" x="254" y="14" width="40" height="412" fill="transparent"/><rect class="hit" data-p="0" x="540" y="14" width="56" height="412" fill="transparent"/>`;
  $('hits').innerHTML=hh})();
// where the i-th checker of a stack of n sits; mine=true for your checkers
function spot(mine,p,i,n){
  if(p===25){const st=n<=4?34:100/Math.max(1,n-1);return mine?[274,256+18+i*st]:[274,184-18-i*st]}
  if(p===0){return mine?[566,420-6-i*11]:[566,20+6+i*11]}
  const st=n<=5?36:134/(n-1),top=isTop(p);return [xOf(p),top?14+18+i*st:426-18-i*st]}
let theme='wood';try{theme=localStorage.getItem('bg-theme')||'wood'}catch(e){}if(!['wood','midnight'].includes(theme))theme='wood';
function paintTheme(){$('bg').classList.toggle('midnight',theme==='midnight');document.body.classList.toggle('bg-mid',theme==='midnight');
  for(const k of ['wood','midnight'])$('th'+k).setAttribute('aria-checked',theme===k?'true':'false')}
for(const k of ['wood','midnight'])$('th'+k).onclick=()=>{theme=k;try{localStorage.setItem('bg-theme',k)}catch(e){}paintTheme()};
paintTheme();
// White checkers are style 1 (white / teal), Black are style 2 (black / red)
const ckClass=who=>who==='W'?'ck1':'ck2';
function draw(anim){
  const R=rel(g.S,g.me),me=g.me,them=other(me),out=[],add=(who,p,i,n,key)=>{const [x,y]=spot(who===me,p,i,n);out.push({who,p,i,x,y,key})};
  for(let p=1;p<=24;p++){if(R.m[p])for(let i=0;i<R.m[p];i++)add(me,p,i,R.m[p]);if(R.o[p])for(let i=0;i<R.o[p];i++)add(them,25-p,i,R.o[p])}
  for(let i=0;i<R.m[25];i++)add(me,25,i,R.m[25]);for(let i=0;i<R.oBar;i++)add(them,25,i,R.oBar);
  // the "p" of an opponent's checker is kept in their own frame; spot() needs your frame for the board position
  let h='';
  for(const c of out){const mine=c.who===me,dp=mine||c.p===25?c.p:25-c.p,[x,y]=spot(mine,dp,c.i,mine?(dp===25?R.m[25]:R.m[dp]):(dp===25?R.oBar:R.o[dp]));c.x=x;c.y=y;
    h+=`<g class="ck ${ckClass(c.who)}" data-w="${c.who}" data-p="${c.p}" data-i="${c.i}"><use href="#ck" x="${x}" y="${y}"/></g>`}
  for(let i=0;i<R.off;i++){const [x,y]=spot(true,0,i);h+=`<rect class="ck slab${me==='W'?1:2}" data-w="${me}" data-p="0" data-i="${i}" x="${x-17}" y="${y-4.5}" width="34" height="9" rx="3"/>`}
  for(let i=0;i<R.oOff;i++){const [x,y]=spot(false,0,i);h+=`<rect class="ck slab${them==='W'?1:2}" data-w="${them}" data-p="0" data-i="${i}" x="${x-17}" y="${y-4.5}" width="34" height="9" rx="3"/>`}
  // tall stacks: show the count on the top checker
  const cnt=(mine,dp,n)=>{if(n<=5||dp===0)return '';const [x,y]=spot(mine,dp,n-1,n);return `<text class="num" x="${x}" y="${y}" fill="${(mine?me:them)==='W'?(theme==='midnight'?'#fff':'#333'):'#fff'}">${n}</text>`};
  for(let p=1;p<=24;p++){h+=cnt(true,p,R.m[p]);h+=cnt(false,p,R.o[p])}
  $('checkers').innerHTML=h;
  if(anim)animate(anim);
  drawOverlay()}
// slide the checker that just moved from where it was
function animate(a){if(REDUCED)return;
  const el=$('checkers').querySelector(`[data-w="${a.who}"][data-p="${a.to}"][data-i="${a.i}"]`);if(!el)return;
  el.classList.add('noanim');el.style.transform=`translate(${a.fx-a.tx}px,${a.fy-a.ty}px)`;el.getBoundingClientRect();
  el.classList.remove('noanim');requestAnimationFrame(()=>{el.style.transform=''})}
const REDUCED=matchMedia('(prefers-reduced-motion: reduce)').matches;
// position on screen of the top checker of a stack, in your frame
function topSpot(who,p){const R=rel(g.S,g.me),mine=who===g.me,dp=mine||p===25||p===0?p:25-p;
  const n=p===0?(mine?R.off:R.oOff):p===25?(mine?R.m[25]:R.oBar):(mine?R.m[dp]:R.o[dp]);
  return spot(mine,dp,Math.max(0,n-1),Math.max(1,n))}

// ---------- players, rounds ----------
let g=null;
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;window.__oppNc=j.opp&&j.opp.nc;if(window.Acct)Acct.match(API,j.mid);g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();rjTrack(j);blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p,p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net',g.mode==='net'?{nc:window.__oppNc}:null)}}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;queue.length=0;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave2').onclick=leaveGame;
function newRound(){
  // against a bot you're White; online, the player who made the match is White
  g.me=g.mode==='bot'||g.seat==='a'?'W':'B';
  Object.assign(g,{S:fresh(),turn:null,phase:'open',dice:null,left:[],all:[],done:[],hist:[],picked:null,dieSel:null,over:false,busy:false,myRe:false,oppRe:false,dbl:0});
  $('mkme').innerHTML=`<g class="${ckClass(g.me)}"><use href="#ck"/></g>`;$('mkopp').innerHTML=`<g class="${ckClass(other(g.me))}"><use href="#ck"/></g>`;
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;
  draw();paintDice();render();
  // opening roll: each side rolls one die, the higher one starts and plays both
  if(g.mode==='bot'||g.seat==='a'){let a,b;do{a=1+Math.random()*6|0;b=1+Math.random()*6|0}while(a===b);
    const m={t:'open',r:g.round,d:[a,b]};if(g.mode==='net')g.link.send(m);setTimeout(()=>onOpen(m),400)}
  else{$('status').textContent='Rolling to see who starts…'}}
function onOpen(m){if(!g||g.phase!=='open')return;const [a,b]=m.d;  // a is White's die, b is Black's
  const mine=g.me==='W'?a:b,theirs=g.me==='W'?b:a;
  g.dice=[mine,theirs];g.diceOwners=[g.me,other(g.me)];rollDice([mine,theirs]);
  $('status').textContent='Rolling to see who starts…';
  setTimeout(()=>{if(!g||g.phase!=='open')return;
    const first=a>b?'W':'B';$('substatus').textContent=first===g.me?`You rolled ${mine}, they rolled ${theirs}. You start!`:`You rolled ${mine}, they rolled ${theirs}. ${g.mode==='bot'?'The bot starts':g.oppName+' starts'}.`;
    g.dice=[a,b].sort((x,y)=>y-x);g.diceOwners=null;startTurn(first,g.dice)},1300)}
function startTurn(who,dice){
  g.turn=who;g.picked=null;g.dieSel=null;g.done=[];g.hist=[];
  if(dice){g.dice=dice;g.phase='move';setupMoves()}
  else{g.phase='roll';g.dice=null;g.left=[];$('substatus').textContent='';
    if(who!==g.me&&g.mode==='bot')botRoll()}
  render()}
function setupMoves(){
  g.startS=JSON.parse(JSON.stringify(g.S));   // where the turn started, for Undo
  const R=rel(g.S,g.turn);g.left=g.dice[0]===g.dice[1]?[g.dice[0],g.dice[0],g.dice[0],g.dice[0]]:g.dice.slice();
  g.all=plays(R,g.dice);g.prefix=[];
  if(!g.all.length||!g.all[0].path.length){
    if(g.turn!==g.me&&g.mode==='net')return;   // an online opponent tells us themselves
    g.phase='none';render();if(g.turn===g.me&&g.mode==='net')g.link.send({t:'turn',r:g.round,moves:[]});
    const gg=g;setTimeout(()=>{if(g!==gg||g.phase!=='none')return;finishTurn()},1500);return}
  if(g.turn===g.me){autoPick()}else if(g.mode==='bot')botPlay()}
// steps still allowed after the ones already played this turn
function nextSteps(){const k=g.done.length,key=g.done.map(s=>s.join(',')).join(';');
  return g.all.filter(s=>s.path.slice(0,k).map(x=>x.join(',')).join(';')===key&&s.path.length>k).map(s=>s.path[k])}
function myOptions(p){const seen=new Map();for(const [a,q,d] of nextSteps())if(a===p&&(g.dieSel==null||d===g.dieSel)){const prev=seen.get(q);if(!prev||d<prev[2])seen.set(q,[a,q,d])}return [...seen.values()]}
function movable(){return [...new Set(nextSteps().map(s=>s[0]))]}
// a checker on the bar is picked for you
function autoPick(){g.picked=null;const mv=movable();if(mv.length===1&&mv[0]===25)g.picked=25;drawOverlay()}

function render(){
  if(!g)return;const my=g.turn===g.me;
  $('bg').classList.toggle('mine',my&&g.phase==='move'&&!g.over);
  $('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  const R=rel(g.S,g.me);$('smme').textContent=pips(R)+' pips';$('smopp').textContent=oppPips(R)+' pips';
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn&&g.turn!==g.me);
  const st=$('status');if(g.over)return;st.className='status';const who=g.mode==='bot'?'The bot':g.oppName;
  if(g.phase==='open')return;
  if(g.phase==='roll')st.textContent=my?'Your roll':(who+' is rolling…');
  else if(g.phase==='none')st.textContent=my?'No moves this roll':(who+' can\'t move');
  else if(g.phase==='move'){st.textContent=my?'Your move':(who+' is moving…');
}
  $('undo').hidden=!(my&&g.phase==='move'&&g.done.length);
  paintDice()}
function drawOverlay(){
  let h='';const my=g&&g.turn===g.me&&g.phase==='move'&&!g.over&&!g.busy;
  if(my){const R=rel(g.S,g.me);
    for(const p of movable()){const n=p===25?R.m[25]:R.m[p];const [x,y]=spot(true,p,n-1,n);h+=`<circle class="${p===g.picked?'ckpick':'ckmove'}" cx="${x}" cy="${y}" r="19"/>`}
    if(g.picked!=null)for(const [,q] of myOptions(g.picked)){
      if(q===0)h+=`<rect class="desttray" x="546" y="230" width="40" height="194" rx="8"/>`;
      else{const cnt=R.o[q]===1?0:R.m[q];const [x,y]=spot(true,q,cnt,cnt+1);h+=`<circle class="destbk" cx="${x}" cy="${y}" r="16"/><circle class="dest" cx="${x}" cy="${y}" r="16"/>`}}}
  $('overlay').innerHTML=h}

// ---------- dice ----------
const FACE={1:[0,0],2:[0,-90],3:[-90,0],4:[90,0],5:[0,90],6:[0,180]};
const spin=[0,0];
function rollDice(vals,owner){
  for(let k=0;k<2;k++){const el=$('d'+k).querySelector('.cube'),[x,y]=FACE[vals[k]];spin[k]+=1;const t=spin[k]*720;
    el.style.transform=`rotateX(${x+t+(k?360:0)}deg) rotateY(${y+t}deg)`}
  blip(240,.06,'square',.03);setTimeout(()=>blip(300,.06,'square',.03),180);setTimeout(()=>blip(360,.07,'square',.03),420)}
function showDice(vals){for(let k=0;k<2;k++){const el=$('d'+k).querySelector('.cube'),[x,y]=FACE[vals[k]],t=spin[k]*720;el.style.transform=`rotateX(${x+t+(k?360:0)}deg) rotateY(${y+t}deg)`}}
function paintDice(){
  if(!g)return;const my=g.turn===g.me;
  // dice are always white, whoever rolled them
  for(let k=0;k<2;k++){const d=$('d'+k);
    d.disabled=!(my&&(g.phase==='roll'||g.phase==='move')&&!g.over);d.classList.toggle('ready',my&&g.phase==='roll'&&!g.over);
    let used=false;
    if(g.phase==='move'&&g.dice){if(g.dice[0]===g.dice[1])used=g.done.length>=(k+1)*2;else used=g.done.some(s=>s[2]===g.dice[k])}
    if(g.phase==='none')used=true;
    d.classList.toggle('used',used);d.classList.toggle('sel',g.phase==='move'&&my&&g.dieSel!=null&&g.dice&&g.dice[k]===g.dieSel&&!used);
    d.setAttribute('aria-label',g.dice?`Die showing ${g.dice[k]}${used?', used':''}`:'Roll the dice')}
  $('roll').hidden=!(my&&g.phase==='roll'&&!g.over);
  const dbl=g.phase==='move'&&g.dice&&g.dice[0]===g.dice[1];$('uses').hidden=!dbl;
  if(dbl)$('uses').innerHTML=[0,1,2,3].map(i=>`<i class="${i<g.done.length?'u':''}"></i>`).join('')}
for(let k=0;k<2;k++)$('d'+k).onclick=()=>{if(!g||g.turn!==g.me||g.over)return;
  if(g.phase==='roll'){myRoll();return}
  if(g.phase==='move'&&g.dice){const v=g.dice[k];if(!g.done.some(s=>s[2]===v)||g.dice[0]===g.dice[1]){g.dieSel=g.dieSel===v?null:v;blip(520,.04,'triangle',.03);render();drawOverlay()}}};
$('roll').onclick=()=>{if(g&&g.turn===g.me&&g.phase==='roll'&&!g.over)myRoll()};
// for achievements
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('bg',k,v)}
// doubles you've rolled this round (g.dbl, saved with the game)
function countDoubles(d){if(d[0]!==d[1])return;g.dbl=(g.dbl||0)+1;if(g.dbl>=3)reach('doubles',g.dbl)}
function myRoll(){const d=[1+Math.random()*6|0,1+Math.random()*6|0];g.phase='rolling';if(g.mode==='net')g.link.send({t:'roll',r:g.round,d});
  g.diceOwners=null;rollDice(d);render();const gg=g;setTimeout(()=>{if(g!==gg)return;$('substatus').textContent=d[0]===d[1]?'Doubles!':'';countDoubles(d);g.dice=d;g.phase='move';setupMoves();render()},1000)}

// ---------- moving ----------
function doStep(who,p,q,d,record){
  const from=topSpot(who,p),R=rel(g.S,who),hit=q>0&&R.o[q]===1;
  const hitFrom=hit?topSpot(other(who),25-q):null;
  g.S=fromRel(step(R,p,q),who);
  if(record){g.done.push([p,q,d]);g.hist.push(null)}
  const R2=rel(g.S,who),to=q===0?R2.off-1:R2.m[q]-1,tspot=topSpot(who,q);
  draw({who,to:q,i:to,fx:from[0],fy:from[1],tx:tspot[0],ty:tspot[1]});
  if(hit){const hs=topSpot(other(who),25);animate({who:other(who),to:25,i:rel(g.S,other(who)).m[25]-1,fx:hitFrom[0],fy:hitFrom[1],tx:hs[0],ty:hs[1]})}
  blip(hit?180:q===0?660:420+p*8,hit?.2:.06,hit?'sawtooth':'triangle',.06);render()}
function tapPoint(p){
  if(!g||g.turn!==g.me||g.phase!=='move'||g.over||g.busy)return;
  if(g.picked!=null){const opt=myOptions(g.picked).find(o=>o[1]===p);
    if(opt){const from=g.picked;doStep(g.me,opt[0],opt[1],opt[2],true);g.dieSel=null;
      if(nextSteps().length===0){g.picked=null;drawOverlay();endMyTurn();return}
      // keep the same checker picked if it can keep going
      const R=rel(g.S,g.me);g.picked=opt[1]>0&&R.m[opt[1]]&&movable().includes(opt[1])?opt[1]:null;autoPick2();render();drawOverlay();return}}
  if(movable().includes(p)){g.picked=g.picked===p?null:p;blip(520,.03,'triangle',.03)}else g.picked=null;
  render();drawOverlay()}
function autoPick2(){if(g.picked==null){const mv=movable();if(mv.length===1&&mv[0]===25)g.picked=25}}
$('hits').addEventListener('click',e=>{const r=e.target.closest('.hit');if(r)tapPoint(+r.dataset.p)});
$('undo').onclick=()=>{if(!g||g.turn!==g.me||g.phase!=='move'||!g.done.length)return;
  // replay the turn from the start without the last step
  const steps=g.done.slice(0,-1);g.S=g.startS;g.done=[];for(const s of steps){g.S=fromRel(step(rel(g.S,g.me),s[0],s[1]),g.me);g.done.push(s)}
  g.picked=null;g.dieSel=null;autoPick2();draw();render();drawOverlay()};
function endMyTurn(){g.busy=true;render();const gg=g;
  setTimeout(()=>{if(g!==gg)return;g.busy=false;if(g.mode==='net')g.link.send({t:'turn',r:g.round,moves:g.done});finishTurn()},450)}
function finishTurn(){
  const R=rel(g.S,g.turn);
  if(R.off===15){endRound(g.turn);return}
  startTurn(other(g.turn))}

// ---------- the other player's moves (online or bot) arrive one at a time ----------
const queue=[];let draining=false;
function drain(){if(draining||!g||!queue.length)return;draining=true;const m=queue.shift(),gg=g;
  const next=(ms)=>setTimeout(()=>{draining=false;if(g===gg)drain()},ms);
  if(m.t==='open'){onOpen(m);next(1500);return}
  if(m.t==='roll'){if(g.phase!=='roll'||g.turn===g.me){next(0);return}g.phase='rolling';g.diceOwners=null;rollDice(m.d);render();
    setTimeout(()=>{if(g!==gg)return;g.dice=m.d;g.phase='move';g.done=[];
      if(g.mode==='bot')setupMoves();else{g.all=[];g.startS=JSON.parse(JSON.stringify(g.S))}render()},1000);next(1150);return}
  if(m.t==='turn'){const who=other(g.me),moves=(m.moves||[]).filter(s=>Array.isArray(s)&&s.length===3).slice(0,4);let k=0;
    if(!moves.length){g.phase='none';render();setTimeout(()=>{if(g===gg&&g.turn===who)finishTurn()},1300);next(1400);return}
    const one=()=>{if(g!==gg)return;if(k>=moves.length){finishTurn();next(200);return}
      const [p,q,d]=moves[k++];const R=rel(g.S,who);if(canStep(R,p,d)!==q){next(0);return}g.done.push([p,q,d]);doStep(who,p,q,d,false);paintDice();setTimeout(one,520)};
    setTimeout(one,250);return}
  next(0)}

function endRound(w){
  g.over=true;g.phase='over';const R=rel(g.S,w),L=rel(g.S,other(w));
  // gammon: the loser bore off nothing; backgammon: and still has a checker on the bar or in the winner's home
  let pts=1;if(L.off===0){pts=2;if(L.m[25]>0)pts=3;else for(let p=19;p<=24;p++)if(L.m[p])pts=3}
  const kind=pts===3?' Backgammon!':pts===2?' Gammon!':'';
  if(window.Acct)Acct.record('bg',g.mode==='bot'?'bot_'+g.level:'online',w===g.me?'w':'l');
  if(w===g.me&&pts>1)reach('gammon',1);
  const st=$('status');
  if(w===g.me){g.wins.me+=pts;st.textContent='You win!'+kind;st.className='status win';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}
  else{g.wins.opp+=pts;st.textContent=(g.mode==='bot'?'The bot wins':g.oppName+' wins')+kind;st.className='status lose';blip(200,.4,'sawtooth',.06)}
  $('substatus').textContent=pts>1?`Worth ${pts} points.`:'';
  render();$('undo').hidden=true;drawOverlay();
  $('actions').hidden=false;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}
  setTimeout(()=>{if(g&&g.over)$('again').focus()},50)}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
function onMessage(m){
  if(!g||!m)return;
  if((m.t==='open'||m.t==='roll'||m.t==='turn')&&m.r===g.round){
    if(m.t==='open'&&!(Array.isArray(m.d)&&m.d.length===2&&m.d.every(v=>Number.isInteger(v)&&v>=1&&v<=6)&&m.d[0]!==m.d[1]))return;
    if(m.t==='roll'&&!(Array.isArray(m.d)&&m.d.length===2&&m.d.every(v=>Number.isInteger(v)&&v>=1&&v<=6)))return;
    queue.push(m);drain()}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';render();$('actions').hidden=false;}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
// rejoin: saved between the timed steps (never mid-roll or mid-animation); redrawn without animation
function gameSnap(){if(!g||g.busy||draining||queue.length||['open','rolling','none'].includes(g.phase))return null;
  const o=JSON.parse(JSON.stringify(g,(k,v)=>k==='link'?undefined:v));o.__ui=uiSnap();return o}
function gameRestore(o){const ui=o.__ui;delete o.__ui;Object.assign(g,o);g.busy=false;
  $('mkme').innerHTML=`<g class="${ckClass(g.me)}"><use href="#ck"/></g>`;$('mkopp').innerHTML=`<g class="${ckClass(other(g.me))}"><use href="#ck"/></g>`;
  draw();if(g.dice)showDice(g.dice);render();paintDice();drawOverlay();if(g.over)$('undo').hidden=true;uiRestore(ui)}
// your own opening roll, roll or finished turn, redone without sending
function gameReplayOwn(m){if(m.t==='rematch'){rjRematch(m);return}if(m.r!==g.round)return;
  if(m.t==='open'&&g.phase==='open')onOpen(m);
  else if(m.t==='roll'&&g.turn===g.me&&g.phase==='roll'){countDoubles(m.d);g.dice=m.d;showDice(m.d);g.phase='move';setupMoves();render()}
  else if(m.t==='turn'&&g.turn===g.me&&(g.phase==='move'||g.phase==='none')){const moves=(m.moves||[]).slice(g.done.length);
    for(const [p,q,d] of moves)doStep(g.me,p,q,d,true);finishTurn()}}

// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(g.over||g.turn===g.me)return;if(g.phase==='roll')botRoll();else if(g.phase==='move')botPlay()}

// ---------- bots ----------
// Easy plays a random legal move about half the time. Normal weighs the race, safe points and blots.
// Hard also counts the exact chances of each blot being hit and values primes and anchors.
let botTimer=null;
function botRoll(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over)return;
  queue.push({t:'roll',r:g.round,d:[1+Math.random()*6|0,1+Math.random()*6|0]});drain()},700)}
function botPlay(){const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over)return;
  const path=choosePlay(rel(g.S,g.turn),g.dice,g.level);queue.push({t:'turn',r:g.round,moves:path});drain()},450)}
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="7" y="10" width="50" height="44" rx="5" fill="#6b4426"/><rect x="10" y="13" width="44" height="38" fill="#e2c79c"/><path d="M11 13h7l-3.5 15zM25 13h7l-3.5 15zM39 13h7l-3.5 15z" fill="#a96f3f"/><path d="M18 13h7l-3.5 15zM32 13h7l-3.5 15zM46 13h7l-3.5 15z" fill="#5c3a1f"/><path d="M11 51h7l-3.5-15zM25 51h7l-3.5-15zM39 51h7l-3.5-15z" fill="#5c3a1f"/><path d="M18 51h7l-3.5-15zM32 51h7l-3.5-15zM46 51h7l-3.5-15z" fill="#a96f3f"/><circle cx="21.5" cy="45" r="4.5" fill="#f4efe4" stroke="#cfc4ae" stroke-width="1.2"/><circle cx="21.5" cy="37" r="4.5" fill="#f4efe4" stroke="#cfc4ae" stroke-width="1.2"/><circle cx="42.5" cy="19" r="4.5" fill="#2b2b2b" stroke="#4a4a4a" stroke-width="1.2"/></svg>'''

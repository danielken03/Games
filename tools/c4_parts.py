CSS = r'''/* game */
.players{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;margin:2px 0 16px}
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
.status{text-align:center;font-family:var(--display);font-weight:800;font-size:1.5rem;margin:0 0 10px;min-height:1.3em}
.status.win{color:var(--online)}.status.lose{color:var(--danger)}
.c4{position:relative;width:min(100%,440px);margin:0 auto;touch-action:manipulation;user-select:none;-webkit-user-select:none}
.c4 svg{display:block;width:100%;height:auto;overflow:visible}
.c4.mine{cursor:pointer}
.piece{transition:transform var(--d,.4s) cubic-bezier(.5,0,1,1)}
.piece.land{animation:bounce .22s ease-out}
@keyframes bounce{0%{transform:translateY(0)}40%{transform:translateY(-14px)}100%{transform:translateY(0)}}
.hov{opacity:0;transition:opacity .12s,transform .12s}
.c4.mine .hov.on{opacity:.55}
.winring{fill:none;stroke:#fff;stroke-width:6;animation:pulse 1s ease-in-out infinite alternate}
@keyframes pulse{from{stroke-opacity:.95}to{stroke-opacity:.35}}
.dim{opacity:.45;transition:opacity .4s}
.actions{display:flex;gap:10px;margin-top:18px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}
@media (prefers-reduced-motion:reduce){.piece{transition:none}.piece.land,.winring{animation:none}}

'''
GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players">
      <div class="pl" id="plme"><svg class="mk" id="mkme" viewBox="-50 -50 100 100" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><svg class="mk" id="mkopp" viewBox="-50 -50 100 100" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <p class="status" id="status" aria-live="polite">Your turn</p>
    <div class="c4" id="c4" role="group" aria-label="Board: tap a column to drop a piece">
      <svg viewBox="0 -110 700 715" id="svg">
        <defs>
          <linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3159c4"/><stop offset="1" stop-color="#2346a3"/></linearGradient>
          <g id="pR"><circle r="43" fill="#c9343c"/><circle r="37" fill="none" stroke="#a5262d" stroke-width="10" stroke-dasharray="3.4 3.4"/><circle r="29" fill="#e5484d"/><circle r="29" fill="none" stroke="#f06b6f" stroke-width="2"/><ellipse cx="-10" cy="-12" rx="11" ry="6" fill="#fff" opacity=".18"/></g>
          <g id="pY"><circle r="43" fill="#e0ad22"/><circle r="37" fill="none" stroke="#b88a12" stroke-width="10" stroke-dasharray="3.4 3.4"/><circle r="29" fill="#f5c542"/><circle r="29" fill="none" stroke="#ffd96b" stroke-width="2"/><ellipse cx="-10" cy="-12" rx="11" ry="6" fill="#fff" opacity=".22"/></g>
        </defs>
        <use class="hov" id="ghost" href="#pR" x="50" y="-55"/>
        <g id="pieces"></g>
        <path id="front" fill="url(#bd)" fill-rule="evenodd"/>
        <g id="rings"></g>
        <rect id="hits" x="0" y="-110" width="700" height="715" fill="transparent"/>
      </svg>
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
    <li>Tap a column to drop your piece. It falls to the lowest open spot.</li>
    <li>Get four of your pieces in a row (across, down or diagonal) to win.</li>
    <li>Red always goes first, and you swap colors every round.</li>
    <li>If the board fills up with no four in a row, it's a draw.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''
GAME_JS = r'''// ---------- the game ----------
// 7 columns x 6 rows; cell (c,r) with r=0 at the top. Red always moves first.
const COLS=7,ROWS=6,SZ=100;
const front=(()=>{let d=`M24 0H676A24 24 0 0 1 700 24V576A24 24 0 0 1 676 600H24A24 24 0 0 1 0 576V24A24 24 0 0 1 24 0Z`;for(let c=0;c<COLS;c++)for(let r=0;r<ROWS;r++){const x=c*SZ+50,y=r*SZ+50;d+=`M${x-40} ${y}a40 40 0 1 0 80 0a40 40 0 1 0 -80 0Z`}return d})();
$('front').setAttribute('d',front);
const pieceUse=(col,x,y)=>`<use href="#p${col}" x="${x}" y="${y}"/>`;
$('mkme').innerHTML=pieceUse('R',0,0);$('mkopp').innerHTML=pieceUse('Y',0,0);
function lowest(b,c){for(let r=ROWS-1;r>=0;r--)if(!b[r*COLS+c])return r;return -1}
function fours(b){const out=[];const at=(c,r)=>c>=0&&c<COLS&&r>=0&&r<ROWS?b[r*COLS+c]:'';
  for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++){const v=at(c,r);if(!v)continue;
    for(const [dc,dr] of [[1,0],[0,1],[1,1],[1,-1]]){let k=1;while(k<4&&at(c+dc*k,r+dr*k)===v)k++;if(k===4)out.push([0,1,2,3].map(j=>(r+dr*j)*COLS+c+dc*j))}}
  return out}
let g=null;
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave').onclick=leaveGame;$('leave2').onclick=leaveGame;
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'R':'Y'):((g.seat==='a')===aFirst?'R':'Y');
  g.b=Array(COLS*ROWS).fill('');g.turn='R';g.over=false;g.busy=false;g.myRe=false;g.oppRe=false;
  $('pieces').innerHTML='';$('rings').innerHTML='';
  $('mkme').innerHTML=pieceUse(g.me,0,0);$('mkopp').innerHTML=pieceUse(g.me==='R'?'Y':'R',0,0);$('ghost').setAttribute('href','#p'+g.me);
  $('actions').hidden=true;$('playactions').hidden=false;$('sub').textContent='';$('again').disabled=false;
  render();if(g.mode==='bot'&&g.turn!==g.me)botMove()}
function render(){
  const my=!g.over&&!g.busy&&g.turn===g.me;$('c4').classList.toggle('mine',my);if(!my)$('ghost').classList.remove('on');
  $('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  $('smme').textContent=g.me==='R'?'goes first':'';$('smopp').textContent=g.me==='Y'?'goes first':'';
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  const st=$('status');st.className='status';
  if(!g.over)st.textContent=g.turn===g.me?'Your turn':(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn")}
// the piece starts above the board and falls behind the board's front, then bounces a little
function drop(c,who){
  if(g.over||g.busy||g.turn!==who)return false;const r=lowest(g.b,c);if(r<0)return false;
  g.b[r*COLS+c]=who;g.busy=true;const gg=g;
  const el=document.createElementNS('http://www.w3.org/2000/svg','g');el.setAttribute('class','piece');
  el.innerHTML=pieceUse(who,c*SZ+50,r*SZ+50);el.style.transform=`translateY(${-(r*SZ+160)}px)`;el.style.setProperty('--d',(0.22+r*0.055)+'s');
  $('pieces').appendChild(el);el.getBoundingClientRect();
  requestAnimationFrame(()=>{el.style.transform='translateY(0)'});
  const done=()=>{if(g!==gg)return;el.classList.add('land');blip(300+(ROWS-r)*30,.07,'triangle',.07);g.busy=false;
    const w=fours(g.b);
    if(w.length)return endRound(who,w);
    if(g.b.every(Boolean))return endRound(null,[]);
    g.turn=who==='R'?'Y':'R';render();if(g.mode==='bot'&&g.turn!==g.me)botMove()};
  setTimeout(done,(0.22+r*0.055)*1000+20);render();return true}
const svg=$('svg');
function colAt(e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform(svg.getScreenCTM().inverse());return Math.max(0,Math.min(COLS-1,Math.floor(q.x/SZ)))}
$('hits').addEventListener('pointermove',e=>{if(!g||g.over||g.busy||g.turn!==g.me)return;const c=colAt(e),gh=$('ghost');gh.setAttribute('x',c*SZ+50);gh.classList.toggle('on',lowest(g.b,c)>=0&&e.pointerType!=='touch')});
$('hits').addEventListener('pointerleave',()=>$('ghost').classList.remove('on'));
$('hits').addEventListener('click',e=>{if(!g)return;tap(colAt(e))});
$('c4').tabIndex=0;let kcol=3;
$('c4').addEventListener('keydown',e=>{if(!g||g.turn!==g.me)return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){kcol=Math.max(0,Math.min(COLS-1,kcol+(e.key==='ArrowLeft'?-1:1)));const gh=$('ghost');gh.setAttribute('x',kcol*SZ+50);gh.classList.add('on');e.preventDefault()}
  else if(e.key==='Enter'||e.key===' '){e.preventDefault();tap(kcol)}else if(/^[1-7]$/.test(e.key))tap(+e.key-1)});
function tap(c){if(!g||g.over||g.busy||g.turn!==g.me)return;
  if(drop(c,g.me)&&g.mode==='net')g.link.send({t:'move',r:g.round,i:c})}
function endRound(w,lines){
  g.over=true;const st=$('status');
  if(!w){st.textContent='Draw';blip(330,.25)}
  else if(w===g.me){g.wins.me++;st.textContent='You win!';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot wins':g.oppName+' wins');blip(200,.4,'sawtooth',.06)}
  const win=new Set(lines.flat());
  if(win.size){$('rings').innerHTML=[...win].map(i=>`<circle class="winring" cx="${i%COLS*SZ+50}" cy="${(i/COLS|0)*SZ+50}" r="40"/>`).join('');
    [...$('pieces').children].forEach(el=>{const u=el.firstChild,i=Math.round((+u.getAttribute('y')-50)/SZ)*COLS+Math.round((+u.getAttribute('x')-50)/SZ);if(!win.has(i))el.classList.add('dim')})}
  render();if(w)st.className='status '+(w===g.me?'win':'lose');
  $('actions').hidden=false;$('playactions').hidden=true;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}
  setTimeout(()=>{if(g&&g.over)$('again').focus()},50)}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
const queue=[];
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round&&Number.isInteger(m.i)&&m.i>=0&&m.i<COLS){queue.push(m.i);drain()}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';render();$('actions').hidden=false;$('playactions').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
function drain(){if(!g||!queue.length)return;if(g.busy){setTimeout(drain,120);return}drop(queue.shift(),g.me==='R'?'Y':'R');if(queue.length)setTimeout(drain,120)}
setInterval(()=>{if(g&&g.mode==='net'&&!g.oppLeft){const l=g.link;if(l.gone||(l.oppAge!=null&&l.oppAge>15000))onMessage({t:'leave'})}},1000);

// ---------- bots ----------
// Easy drops almost at random. Normal takes wins, blocks yours and avoids setting you up.
// Hard looks six moves ahead, but once in a while settles for its second choice.
let botTimer=null;
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over)return;if(g.busy){botMove();return}
  const w=g.me==='R'?'Y':'R';drop(pick(g.b,w,g.level),w)},550+Math.random()*450)}
const opens=b=>[3,2,4,1,5,0,6].filter(c=>lowest(b,c)>=0);
function wins(b,c,w){const r=lowest(b,c);if(r<0)return false;b[r*COLS+c]=w;const ok=fours(b).length>0;b[r*COLS+c]='';return ok}
function score(b,w){const o=w==='R'?'Y':'R';let s=0;const at=(c,r)=>b[r*COLS+c];
  for(let r=0;r<ROWS;r++)if(at(3,r)===w)s+=3;
  for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++)for(const [dc,dr] of [[1,0],[0,1],[1,1],[1,-1]]){const ec=c+dc*3,er=r+dr*3;if(ec>=COLS||er<0||er>=ROWS)continue;
    let mw=0,mo=0;for(let k=0;k<4;k++){const v=at(c+dc*k,r+dr*k);if(v===w)mw++;else if(v===o)mo++}
    if(mw&&!mo)s+=mw===3?5:mw===2?2:0;if(mo&&!mw)s-=mo===3?4:mo===2?1:0}
  return s}
function negamax(b,w,d,al,be){const o=w==='R'?'Y':'R',ms=opens(b);if(!ms.length)return 0;
  for(const c of ms)if(wins(b,c,w))return 1000+d;
  if(!d)return score(b,w);
  let best=-1e9;for(const c of ms){const r=lowest(b,c);b[r*COLS+c]=w;const v=-negamax(b,o,d-1,-be,-al);b[r*COLS+c]='';if(v>best)best=v;if(v>al)al=v;if(al>=be)break}
  return best}
function pick(board,w,level){
  const b=board.slice(),o=w==='R'?'Y':'R',ms=opens(b),rand=a=>a[Math.random()*a.length|0];
  if(level==='easy'){const win=ms.find(c=>wins(b,c,w));if(win!=null&&Math.random()<.5)return win;return rand(ms)}
  const win=ms.find(c=>wins(b,c,w));if(win!=null)return win;
  const block=ms.find(c=>wins(b,c,o));if(block!=null)return block;
  if(level==='normal'){
    // don't hand the opponent a win right on top of our piece
    const safe=ms.filter(c=>{const r=lowest(b,c);b[r*COLS+c]=w;const bad=wins(b,c,o);b[r*COLS+c]='';return !bad});
    const pool=safe.length?safe:ms;return Math.random()<.6?pool[0]:rand(pool)}
  const scored=ms.map(c=>{const r=lowest(b,c);b[r*COLS+c]=w;const v=-negamax(b,o,5,-1e9,1e9)+Math.random()*.5;b[r*COLS+c]='';return {c,v}}).sort((a,c)=>c.v-a.v);
  return scored.length>1&&scored[1].v>-500&&Math.random()<.08?scored[1].c:scored[0].c}

'''
ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="8" y="14" width="48" height="40" rx="7" fill="#2a50b5"/><g fill="#121212"><circle cx="18" cy="24" r="5"/><circle cx="32" cy="24" r="5"/><circle cx="46" cy="24" r="5"/><circle cx="18" cy="44" r="5"/></g><circle cx="32" cy="44" r="5.5" fill="#e5484d"/><circle cx="46" cy="44" r="5.5" fill="#f5c542"/><circle cx="46" cy="34" r="5.5" fill="#e5484d"/><circle cx="18" cy="34" r="5.5" fill="#f5c542"/><circle cx="32" cy="34" r="5.5" fill="#f5c542"/></svg>'''

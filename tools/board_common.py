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
.substatus{text-align:center;color:var(--muted);font-size:.86rem;margin:0 0 10px;min-height:1.2em}
.actions{display:flex;gap:10px;margin-top:16px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}
.board{position:relative;width:min(100%,520px);margin:0 auto;touch-action:manipulation;user-select:none;-webkit-user-select:none}
.board svg{display:block;width:100%;height:auto}
.pc{transition:transform .28s cubic-bezier(.3,.7,.3,1)}
.pc.noanim{transition:none}
.pc.gone{opacity:0;transition:opacity .35s}
.sq-sel{fill:rgba(255,209,102,.45)}
.sq-last{fill:rgba(255,209,102,.22)}
.dot{fill:rgba(20,20,20,.38)}
.ring{fill:none;stroke:rgba(20,20,20,.38);stroke-width:8}
.can{fill:none;stroke:#ffd166;stroke-width:4;opacity:.8}
.check{fill:url(#chk)}
.coord{font:700 13px Inter,system-ui,sans-serif;pointer-events:none}
@media (prefers-reduced-motion:reduce){.pc{transition:none}}
'''

GAME_TOP = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players">
      <div class="pl" id="plme"><svg class="mk" id="mkme" viewBox="0 0 100 100" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><svg class="mk" id="mkopp" viewBox="0 0 100 100" aria-hidden="true"></svg><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <p class="status" id="status" aria-live="polite"></p>
    <p class="substatus" id="substatus"></p>
'''
GAME_BOTTOM = r'''    <div class="actions" id="actions" hidden>
      <button class="btn" id="again" type="button">Play again</button>
      <button class="btn ghost" id="leave2" type="button">Leave</button>
    </div>
    <p class="sub" id="sub" aria-live="polite"></p>
  </section>
'''

# players, rounds, rematches, leaving: shared by the board games. The game supplies:
#   KEY (stats key), newBoard(), FIRST (side that moves first), SIDES [a,b], paintMarks(), draw(anim), legal(), applyMove(m,who) -> {over, winner}
# For rejoining after a refresh it also supplies restoreView() (redraw everything from g, no animation) and
# replayOwn(mv) (redo one of your own moves without sending it); g itself is saved as JSON whenever nothing is moving.
JS_SHELL = r'''let g=null;
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;window.__oppNc=j.opp&&j.opp.nc;if(window.Acct)Acct.match(API,j.mid);g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();rjTrack(j);blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p,p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net',g.mode==='net'?{nc:window.__oppNc}:null)}}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;queue.length=0;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave2').onclick=leaveGame;
function endRound(w,why){
  g.over=true;const st=$('status');
  if(window.Acct)Acct.record(KEY,g.mode==='bot'?'bot_'+g.level:'online',!w?'d':w===g.me?'w':'l');
  if(!w){st.textContent='Draw';blip(330,.25)}
  else if(w===g.me){g.wins.me++;st.textContent='You win!';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot wins':g.oppName+' wins');blip(200,.4,'sawtooth',.06)}
  st.className='status'+(w?(w===g.me?' win':' lose'):'');$('substatus').textContent=why||'';
  render();$('actions').hidden=false;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}
  setTimeout(()=>{if(g&&g.over)$('again').focus()},50)}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
const queue=[];
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round){queue.push(m.m);drain()}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';render();$('actions').hidden=false;}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
function drain(){if(!g||!queue.length)return;if(g.busy){setTimeout(drain,120);return}const m=queue.shift();theirMove(m);if(queue.length)setTimeout(drain,150)}
// rejoin (see the shell): g is saved whenever nothing is moving; the game redraws it with restoreView()
const RJ_SKIP=new Set(['link','ghost','rdTimer','nTimer','botAim']);
function gameSnap(){if(!g||g.busy||queue.length||(typeof rjBusy==='function'&&rjBusy()))return null;
  const o=JSON.parse(JSON.stringify(g,(k,v)=>RJ_SKIP.has(k)?undefined:v));o.__ui=uiSnap();return o}
function gameRestore(o){const ui=o.__ui;delete o.__ui;Object.assign(g,o);g.busy=false;restoreView();uiRestore(ui)}
function gameReplayOwn(m){if(m.t==='move'&&m.r===g.round)replayOwn(m.m);else if(m.t==='rematch')rjRematch(m)}
let botTimer=null;
'''

import board_common as C

CSS = C.CSS + r'''
.board .frame{fill:#3b2414}
.board .lt{fill:#ecd9b6}.board .dk{fill:#a8774e}
/* Midnight: black with white lines, and white outlines on the dark pieces */
.mid .frame{fill:#000;stroke:#e9e9e9;stroke-width:3}.mid .lt{fill:#262626}.mid .dk{fill:#000}.mid .lt,.mid .dk{stroke:#e9e9e9;stroke-width:2}
.mid .coord{fill:#9b9b9b}.mid .pb{--pf:#161616;--ps:#f1f1f1;--pd:#f1f1f1}.mid .pw{--ps:#111}
.mid .dot{fill:rgba(255,255,255,.55)}.mid .ring{stroke:rgba(255,255,255,.55)}.mid .sq-last{fill:rgba(255,209,102,.3)}
.boards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.boards button{display:flex;flex-direction:column;align-items:center;gap:8px;padding:12px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font-weight:700;cursor:pointer}
.boards button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}.boards svg{width:96px;height:96px;display:block}
.bmini .frame{fill:#3b2414}.bmini .lt{fill:#ecd9b6}.bmini .dk{fill:#a8774e}
.bmini.mid .frame{fill:#000}.bmini.mid .lt{fill:#262626}.bmini.mid .dk{fill:#000}
.board.mid .frame{fill:#000}.board.mid .lt{fill:#262626}.board.mid .dk{fill:#000}
/* piece colours reach the shared shapes through these variables */
.pw{--pf:#f6f1e6;--ps:#2a2a2a;--pd:#2a2a2a}.pb{--pf:#2b2b2b;--ps:#0e0e0e;--pd:#9a9a9a}
.coord{fill:#6b4a2e;font-size:15px}
.promo{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.promo button{aspect-ratio:1;border-radius:14px;border:1px solid var(--line2);background:#ecd9b6;padding:6px}
.promo svg{width:100%;height:100%}
.capt{display:flex;flex-wrap:wrap;gap:0;min-height:16px;justify-content:flex-start}
.pl.r .capt{justify-content:flex-end}
.capt svg{width:15px;height:15px;margin-right:-3px}
/* private rooms: saved games, 1 day for each move */
.daynote{margin:0;font-size:.85rem;line-height:1.45;color:var(--muted);text-align:center}
#daylist{display:flex;flex-direction:column;gap:8px}
.dayrow{display:flex;align-items:center;gap:4px;border-radius:14px;border:1px solid var(--line2);background:var(--surface2)}
.dayrow.turn{border-color:var(--accent)}
.daygo{flex:1;min-width:0;display:flex;align-items:center;gap:10px;padding:10px 6px 10px 12px;border:0;background:none;text-align:left}
.daygo span{min-width:0}.daygo b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.daygo small{color:var(--muted);font-weight:600}.dayrow.turn small{color:var(--accent)}
.dayx{flex:none;min-width:44px;min-height:44px;padding:0 14px;border:0;background:none;color:var(--muted);font-weight:600;font-size:.85rem}
.daytip{display:flex;align-items:center;gap:8px;margin-top:14px;padding:10px 6px 10px 14px;border-radius:14px;background:var(--surface);border:1px solid var(--line)}
.daytip p{flex:1;margin:0;font-size:.88rem;line-height:1.4;color:var(--muted)}
.daytip .btn{width:auto;flex:none;padding:9px 14px;font-size:.88rem}
'''

# original, simple piece shapes (viewBox -50..50)
PIECES = r'''
          <g id="sP"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-22 36H22V30Q22 25 16 25H-16Q-22 25-22 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-15 25Q-13 4-6-6H6Q13 4 15 25Z"/><ellipse style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="0" cy="-7" rx="12" ry="4"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="0" cy="-20" r="11"/></g>
          <g id="sR"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-24 36H24V30Q24 25 18 25H-18Q-24 25-24 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-16 25L-14-12H14L16 25Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-20-12V-32H-12V-24H-4V-32H4V-24H12V-32H20V-12Z"/><path style="fill:none;stroke:var(--pd);stroke-width:2.6;stroke-linecap:round" d="M-14-12H14"/></g>
          <g id="sB"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-22 36H22V30Q22 25 16 25H-16Q-22 25-22 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-13 25Q-11 10-7 2H7Q11 10 13 25Z"/><ellipse style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="0" cy="2" rx="13" ry="4"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M0-34C13-22 15-8 8 0H-8C-15-8-13-22 0-34Z"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="0" cy="-38" r="4"/><path style="fill:none;stroke:var(--pd);stroke-width:2.6;stroke-linecap:round" d="M5-24L-3-12"/></g>
          <g id="sN"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-22 36H22V30Q22 25 16 25H-16Q-22 25-22 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-14 25C-15 10-8 2 0-4C-6-2-14 0-20-6C-23-12-18-20-10-24L-7-34L-1-27C14-26 21-10 17 25Z"/><circle cx="-6" cy="-16" r="2.4" fill="currentColor"/><path style="fill:none;stroke:var(--pd);stroke-width:2.6;stroke-linecap:round" d="M-15-5L-11-7"/></g>
          <g id="sQ"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-24 36H24V30Q24 25 18 25H-18Q-24 25-24 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-16 25Q-15 8-19-6H19Q15 8 16 25Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-19-6L-24-28L-12-14L-6-34L0-16L6-34L12-14L24-28L19-6Z"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="-24" cy="-30" r="3.5"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="-6" cy="-36" r="3.5"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="6" cy="-36" r="3.5"/><circle style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" cx="24" cy="-30" r="3.5"/><path style="fill:none;stroke:var(--pd);stroke-width:2.6;stroke-linecap:round" d="M-19-6H19"/></g>
          <g id="sK"><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-24 36H24V30Q24 25 18 25H-18Q-24 25-24 30Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-16 25Q-15 6-20-10H20Q15 6 16 25Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-20-10C-22-24-8-28 0-20C8-28 22-24 20-10Z"/><path style="fill:var(--pf);stroke:var(--ps);stroke-width:2.6;stroke-linejoin:round" d="M-3-42H3V-36H9V-30H3V-22H-3V-30H-9V-36H-3Z"/><path style="fill:none;stroke:var(--pd);stroke-width:2.6;stroke-linecap:round" d="M-20-10H20"/></g>
'''

# only what's unlocked shows up (owner's rule), so the panel is hidden for a new player
BOARD_PANEL = r'''    <div class="panel" id="boardpanel" hidden>
      <h2>Board</h2>
      <div class="boards" id="boardpick" role="radiogroup" aria-label="Board"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="board" id="boardwrap">
      <svg viewBox="-24 -24 848 848" id="svg">
        <defs>''' + PIECES + r'''
          <radialGradient id="chk"><stop offset="0" stop-color="#ff3b3b" stop-opacity=".9"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>
        </defs>
        <rect class="frame" x="-24" y="-24" width="848" height="848" rx="22"/>
        <g id="squares"></g>
        <g id="marks"></g>
        <g id="pieces"></g>
        <g id="hints"></g>
        <rect id="hit" x="0" y="0" width="800" height="800" fill="transparent"/>
      </svg>
    </div>
''' + C.GAME_BOTTOM.replace('''  </section>''', '''    <div class="daytip" id="daytip" hidden><p id="daytiptext"></p><button class="btn" type="button" id="daytipon">Turn on</button><button class="dayx" type="button" id="daytipx" aria-label="Dismiss">✕</button></div>
  </section>''') + r'''
<dialog id="promo" aria-labelledby="promot"><div class="dlg">
  <h3 id="promot">Promote to</h3>
  <div class="promo" id="promobtns"></div>
</div></dialog>
<dialog id="resign" aria-labelledby="resignt"><div class="dlg">
  <h3 id="resignt">Resign this game?</h3>
  <p id="resignp"></p>
  <div class="joinrow"><button class="btn ghost" type="button" id="resignno" style="flex:1">Keep playing</button><button class="btn" type="button" id="resigngo" style="flex:1">Resign</button></div>
</div></dialog>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>Chess is a very complex game. Head to <a href="https://www.chess.com/learn-how-to-play-chess" target="_blank" rel="noopener">chess.com</a> to learn how to play by masters of the game!</p>
</div></dialog>'''

DAY_JS = r'''
// ---------- private rooms: saved games, 1 day for each move (server: lib/day.js) ----------
// g.mode is 'day'. The server has the real game; this page shows it, sends your moves and asks for news.
// Signed in, your games are on your account (any device). Signed out, this device keeps each game's key.
const DAY_LS='chess-day',dayMine=()=>{try{const a=JSON.parse(localStorage.getItem(DAY_LS));return Array.isArray(a)?a:[]}catch(e){return []}};
const dayKeep=a=>{try{a.length?localStorage.setItem(DAY_LS,JSON.stringify(a.slice(-40))):localStorage.removeItem(DAY_LS)}catch(e){}};
const dayTr=s=>window.Lang&&Lang.t?Lang.t(s):s;
let dayGames=[],dayOff=0,dayT=null,dayQuiet=0,dayOpening=false;
async function dayApi(op,b,signed){const t=signed&&window.Acct?await Acct.token():null;return api(op,t?Object.assign({token:t},b):b)}
const dayLeft=dl=>{const m=Math.max(1,Math.ceil((dl-Date.now()-dayOff)/60000));return m>=60?Math.floor(m/60)+' h':m+' min'};
{const live=startNet;startNet=j=>{if(j.day)dayOpen(j.mid,j.k,true);else live(j)}}

async function dayOpen(id,k,fresh){
  if(dayOpening||g)return;dayOpening=true;$('note').textContent='';
  let s;try{s=await dayApi('dstate',{id,k},!k)}
  catch(e){if(!g){$('note').textContent=e.message;history.replaceState(null,'','/chess/')}dayRefresh();return}
  finally{dayOpening=false}
  if(g)return;stopWaiting(true);
  if(!s.acct&&!dayMine().some(x=>x.id===id))dayKeep(dayMine().concat({id,k:s.k}));
  window.__oppAv=s.opp.av;
  g={mode:'day',id,k:s.k,seat:s.seat,oppName:s.opp.name,round:s.r,wins:s.wins,n:0};
  if(s.acct)myName=s.me;
  showGame();if(window.Acct)Acct.badge($('nmopp'),s.opp.av,true,s.opp);
  history.replaceState(null,'','/chess/?game='+id);   // a refresh opens it again
  if(window.Emote)Emote.link(g.dlink={closed:false,send(m){api('demote',{id,k:s.k,e:m.e}).catch(()=>{})},close(){this.closed=true}},e=>({t:'emote',e}));
  dayQuiet=Date.now();dayLoad(s);dayTake(s);dayTip();dayNext();if(fresh)blip(660,.12,'triangle')}
// set the board up from the server's list of moves
function dayLoad(s){queue.length=0;g.busy=false;g.round=s.r;g.wins=s.wins;newRound();
  for(const mv of s.moves){const m=legal(g.P).find(o=>same(o,mv));if(!m)break;g.P=make(g.P,m);feats(m);g.last=m;const k=keyOf(g.P);g.reps[k]=(g.reps[k]||0)+1}
  g.n=s.n;g.moves=legal(g.P);draw();render()}
function dayTake(s){if(!g||g.mode!=='day'||s.id!==g.id)return;
  dayOff=s.now-Date.now();g.sv=s;g.oppLeft=s.left;
  if(s.r!==g.round){if(s.from!==0||s.r<g.round)return;dayQuiet=Date.now();blip(660,.12,'triangle');dayLoad(s)}
  else s.moves.forEach((m,i)=>{if(s.from+i===g.n){g.n++;dayQuiet=Date.now();queue.push(m)}});
  drain();
  if(s.em&&s.em.t!==g.emT){g.emT=s.em.t;if(window.Emote)Emote.take({t:'emote',e:s.em.e},g.oppName)}
  dayShow()}
const DAY_WHY={mate:'Checkmate.',stale:'Stalemate.',rep:'The same position came up three times.',fifty:'50 moves without a capture or pawn move.',few:'Neither side has enough to checkmate.'};
// the lines under the board: the clock, or the rematch once it's over
function dayShow(){if(!g||g.mode!=='day'||!g.sv)return;const s=g.sv,gg=g;
  if(g.busy||queue.length){clearTimeout(g.showT);g.showT=setTimeout(()=>{if(g===gg)dayShow()},150);return}
  if(s.over&&!g.out){g.wins=s.wins;const w=s.over.me==='d'?null:s.over.me==='w'?g.me:other(g.me);
    dayEnd(w,DAY_WHY[s.over.why]||(s.over.why==='resign'?(w===g.me?g.oppName+' resigned.':'You resigned.'):w===g.me?g.oppName+' ran out of time.':'You ran out of time.'));
    render();$('again').disabled=s.left||s.again.me;
    $('sub').textContent=s.left?g.oppName+' left.':s.again.me?'Waiting for '+g.oppName+'…':s.again.opp?g.oppName+' wants a rematch!':''}
  else if(!g.over){const t=dayLeft(s.dl);
    $('sub').textContent=g.fail?'Your move hasn\'t been sent yet. Trying again…':g.out?'':g.P.turn===g.me?'You have '+t+' to move.':s.here?g.oppName+' is here. '+t+' left.':g.oppName+' has '+t+' to move. You can leave and come back.'}
  $('daytip').hidden=!g.tip||g.over}
function dayEnd(w,why){if(g.over)return;g.over=true;const st=$('status');
  st.textContent=!w?'Draw':w===g.me?'You win!':g.oppName+' wins';st.className='status'+(w?(w===g.me?' win':' lose'):'');$('substatus').textContent=why||'';
  if(!w)blip(330,.25);else if(w===g.me){blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}else blip(200,.4,'sawtooth',.06);
  render();$('actions').hidden=false}
// your move: shown at once, then sent until the server has it (even if you go back to the menu meanwhile)
function dayMove(m){const o=g.out={id:g.id,k:g.k,r:g.round,n:g.n,m};g.n++;g.fail=false;$('sub').textContent='';dayQuiet=Date.now();daySend(o)}
async function daySend(o){const mine=()=>g&&g.mode==='day'&&g.out===o;
  try{const s=await api('dmove',Object.assign({here:mine()&&!document.hidden?1:0},o));if(mine()){g.out=null;g.fail=false;dayTake(s);dayNext()}else if(!g)dayRefresh()}
  catch(e){if(e.status&&e.status<500){if(mine()){g.out=null;daySync()}return}   // refused: show the real position
    if(mine()){g.fail=true;dayShow()}setTimeout(()=>daySend(o),3000)}}
async function daySync(){try{const gg=g,s=await api('dstate',{id:g.id,k:g.k});if(g===gg&&!g.out){dayLoad(s);dayTake(s)}}catch(e){}dayNext()}
// ask for news: every second while you're both looking, slower while the other player is away, not at all in the background
function dayNext(ms){clearTimeout(dayT);if(!g||g.mode!=='day'||document.hidden)return;
  const s=g.sv,quiet=Date.now()-dayQuiet>180000;
  dayT=setTimeout(dayPoll,ms!=null?ms:g.over?3000:s&&s.turn?4000:s&&s.here&&!quiet?1000:quiet?5000:2000)}
async function dayPoll(){const gg=g;if(!g||g.mode!=='day')return;if(g.out){dayNext(1000);return}
  try{const s=await api('dstate',{id:g.id,k:g.k,r:g.round,n:g.n});if(g===gg&&!g.out)dayTake(s)}
  catch(e){if(g===gg&&e.status===404){dayGone();$('note').textContent=e.message;return}}
  if(g===gg)dayNext()}
// leaving the page: the other player's next move should send a notification (and a move still on its way goes out now)
function dayAway(){if(!g||g.mode!=='day')return;const send=b=>{try{navigator.sendBeacon(API,new Blob([JSON.stringify(Object.assign({pid:PID},b))],{type:'application/json'}))}catch(e){}};
  if(g.out)send(Object.assign({op:'dmove',here:0},g.out));send({op:'daway',id:g.id,k:g.k})}
addEventListener('pagehide',dayAway);
document.addEventListener('visibilitychange',()=>{if(document.hidden){clearTimeout(dayT);dayAway()}else{dayNext(0);dayRefresh()}});
addEventListener('pageshow',e=>{if(e.persisted)dayNext(0)});
try{navigator.serviceWorker&&navigator.serviceWorker.addEventListener('message',e=>{if(e.data&&e.data.t==='acct-ping'){dayNext(0);dayRefresh()}})}catch(e){}
// back to this game's menu, where the saved games are listed
function dayGone(){clearTimeout(dayT);if(g.dlink)g.dlink.close();$('daytip').hidden=true;leaveGame();history.replaceState(null,'','/chess/');dayRefresh();scrollTo(0,0)}
document.querySelector('header a.iconbtn[href="/"]').addEventListener('click',e=>{if(!g||g.mode!=='day')return;e.preventDefault();dayAway();dayGone()});
{const a=$('again').onclick,l=$('leave2').onclick;
  $('again').onclick=async()=>{if(!g||g.mode!=='day'){a();return}const gg=g;$('again').disabled=true;
    try{const s=await api('dagain',{id:g.id,k:g.k,r:g.round,n:g.n});if(g===gg)dayTake(s)}catch(e){if(g===gg){$('again').disabled=false;$('sub').textContent=e.message}}};
  $('leave2').onclick=async()=>{if(!g||g.mode!=='day'){l();return}const {id,k}=g;dayGames=dayGames.filter(x=>x.id!==id);dayGone();await dayDrop(id,k)}}
async function dayDrop(id,k){try{await api('dleave',{id,k})}catch(e){}dayKeep(dayMine().filter(x=>x.id!==id));dayRefresh()}

// notifications: offered under the board while they're off
function dayTip(){if(!g||g.mode!=='day')return;const st=window.Acct&&Acct.push?Acct.push.state():'',p=window.Acct&&Acct.profile;let later=0;try{later=+localStorage.getItem('push-later')||0}catch(e){}
  const t=$('daytiptext'),b=$('daytipon');b.hidden=true;b.disabled=false;g.tip=true;
  if(!p)t.textContent='Sign in on the home screen to get a notification when it\'s your turn.';
  else if(st==='off'&&Date.now()>later){t.textContent='Get a notification when it\'s your turn.';b.hidden=false}
  else if(st==='ios-install'&&Date.now()>later)t.textContent='For a notification when it\'s your turn, add Games to your Home Screen, open it from there and turn on notifications.';
  else g.tip=false;
  $('daytip').hidden=!g.tip||g.over}
$('daytipon').onclick=async()=>{const b=$('daytipon');b.disabled=true;
  try{const r=await Acct.push.enable();if(r==='granted')dayTip();else{$('daytiptext').textContent='Notifications are still off.';b.hidden=true}}
  catch(e){$('daytiptext').textContent='Notifications aren\'t available on this device.';b.hidden=true}};
$('daytipx').onclick=()=>{if(g)g.tip=false;$('daytip').hidden=true;if(window.Acct&&Acct.profile)try{localStorage.setItem('push-later',String(Date.now()+14*864e5))}catch(e){}};

// ---------- the menu's list of saved games ----------
async function dayRefresh(){if($('menu').hidden||document.hidden)return;const mine=dayMine();if(!mine.length&&!(window.Acct&&Acct.profile)){dayGames=[];dayPaint();return}
  try{const j=await dayApi('dlist',{mine},true);dayOff=j.now-Date.now();dayGames=j.games;
    // games that moved to the account, or are gone, don't need this device's key any more
    dayKeep(mine.filter(m=>dayGames.some(x=>x.id===m.id&&!x.acct)));dayPaint()}catch(e){}}
function dayPaint(){const box=$('daylist');$('daypanel').hidden=!dayGames.length;box.textContent='';
  for(const s of dayGames){const row=document.createElement('div');row.className='dayrow'+(!s.over&&s.turn?' turn':'');
    const go=document.createElement('button');go.type='button';go.className='daygo';
    go.innerHTML=(window.Acct?Acct.avatar(s.opp.av,38):'')+'<span><b class="notr"></b><small></small></span>';
    go.querySelector('b').textContent=s.opp.name;
    go.querySelector('small').textContent=s.over?dayTr(s.over.me==='d'?'Draw':s.over.me==='w'?'You won':'You lost')+(s.again.opp&&!s.left?' · '+dayTr('wants a rematch'):'')
      :dayTr(s.turn?'Your turn':'Their turn')+' · '+dayTr(dayLeft(s.dl)+' left');
    go.onclick=()=>dayOpen(s.id,s.k);
    const x=document.createElement('button');x.type='button';x.className='dayx';x.textContent=s.over?'✕':'Resign';if(s.over)x.setAttribute('aria-label','Remove this game');
    x.onclick=()=>{if(s.over){dayGames=dayGames.filter(z=>z!==s);dayPaint();dayDrop(s.id,s.k);return}
      $('resignp').textContent=s.opp.name+' will win this game.';$('resigngo').onclick=async()=>{$('resign').close();try{await api('dresign',{id:s.id,k:s.k,here:0})}catch(e){$('note').textContent=e.message}dayRefresh()};$('resign').showModal()};
    row.append(go,x);box.append(row)}}
$('resignno').onclick=()=>$('resign').close();
setInterval(()=>{if(g&&g.mode==='day'){if(!g.over)dayShow();return}if(dayGames.length)dayRefresh()},15000);
if(window.Acct)Acct.on(()=>{dayRefresh();dayTip()});else dayRefresh();
// opened from a notification, the hub, or a refresh mid-game
setTimeout(async()=>{const id=new URLSearchParams(location.search).get('game');if(!id)return;
  if(g||!/^[a-z0-9]{12}$/.test(id)){history.replaceState(null,'','/chess/');return}   // a live match is already on
  const m=dayMine().find(x=>x.id===id);$('note').textContent='Opening your game…';
  if(!m&&window.Acct)await Acct.ready;
  if(!g)dayOpen(id,m&&m.k)},0);
if(location.hostname==='localhost'&&/[?&]rjtest/.test(location.search))window.__day={g:()=>g,commit:m=>{const o=g.moves.find(x=>same(x,m));commit(o)},take:dayTake};
'''

GAME_JS = r'''// ---------- the game ----------
// b[0..63], row 0 is the 8th rank (Black's back row). White pieces are uppercase. White moves first.
const KEY='chess',SQ=100;
// the rules are in chess/core.js (the server uses them too)
const {colorOf,other,newPos,attacked,kingAt,inCheck,make,legal,keyOf,insufficient,same}=ChessCore;
const VAL={P:100,N:320,B:330,R:500,Q:900,K:0};

// ---------- drawing (your side always at the bottom) ----------
const flip=()=>g&&g.me==='b';
const xy=i=>{let r=i>>3,c=i&7;if(flip()){r=7-r;c=7-c}return [c*SQ+50,r*SQ+50]};
function paintSquares(){let h='';for(let r=0;r<8;r++)for(let c=0;c<8;c++)h+=`<rect class="${(r+c)%2?'dk':'lt'}" x="${c*SQ}" y="${r*SQ}" width="${SQ}" height="${SQ}"/>`;
  // file letters and rank numbers along the edge, from your side
  for(let k=0;k<8;k++){const f='abcdefgh'[flip()?7-k:k],rk=flip()?k+1:8-k;h+=`<text class="coord" x="${k*SQ+92}" y="${793}" text-anchor="end">${f}</text><text class="coord" x="5" y="${k*SQ+17}">${rk}</text>`}
  $('squares').innerHTML=h}
const pieceSVG=p=>`<g class="${colorOf(p)==='w'?'pw':'pb'}" style="color:${colorOf(p)==='w'?'#2a2a2a':'#8a8a8a'}"><use href="#s${p.toUpperCase()}"/></g>`;
function draw(anim){
  let h='';for(let i=0;i<64;i++)if(g.P.b[i]){const [x,y]=xy(i);h+=`<g class="pc" data-i="${i}" style="transform:translate(${x}px,${y}px) scale(1.38)">${pieceSVG(g.P.b[i])}</g>`}
  if(anim&&anim.cap!=null){const [x,y]=xy(anim.cap);h+=`<g class="pc cap" style="transform:translate(${x}px,${y}px) scale(1.38)">${pieceSVG(anim.capP)}</g>`}
  $('pieces').innerHTML=h;
  if(anim)for(const [f,t] of anim.moves){const el=$('pieces').querySelector(`[data-i="${t}"]`);if(!el)continue;const [fx,fy]=xy(f),[tx,ty]=xy(t);
    el.classList.add('noanim');el.style.transform=`translate(${fx}px,${fy}px) scale(1.38)`;el.getBoundingClientRect();el.classList.remove('noanim');requestAnimationFrame(()=>{el.style.transform=`translate(${tx}px,${ty}px) scale(1.38)`})}
  if(anim)requestAnimationFrame(()=>{for(const c of $('pieces').querySelectorAll('.cap'))c.classList.add('gone')});
  marks()}
function marks(){let m='',hn='';
  if(g.last)for(const i of [g.last.from,g.last.to]){const [x,y]=xy(i);m+=`<rect class="sq-last" x="${x-50}" y="${y-50}" width="${SQ}" height="${SQ}"/>`}
  if(!g.over&&inCheck(g.P,g.P.turn)){const [x,y]=xy(kingAt(g.P.b,g.P.turn));m+=`<circle class="check" cx="${x}" cy="${y}" r="50"/>`}
  if(!g.over&&!g.busy&&g.P.turn===g.me&&g.sel!=null){const [x,y]=xy(g.sel);m+=`<rect class="sq-sel" x="${x-50}" y="${y-50}" width="${SQ}" height="${SQ}"/>`;
    for(const to of new Set(g.moves.filter(o=>o.from===g.sel).map(o=>o.to))){const [a,b]=xy(to);hn+=g.P.b[to]||g.moves.some(o=>o.from===g.sel&&o.to===to&&o.ep)?`<circle class="ring" cx="${a}" cy="${b}" r="44"/>`:`<circle class="dot" cx="${a}" cy="${b}" r="16"/>`}}
  $('marks').innerHTML=m;$('hints').innerHTML=hn}

// ---------- boards ----------
// Wood is free, Midnight comes with an achievement (UNLOCK in /ach.js) and only shows once unlocked. Each player sees their own
const BOARDS={wood:'Wood',midnight:'Midnight'};
const boardOpen=k=>k==='wood'||!!(window.ACH&&ACH.UNLOCK.chboard&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK.chboard[k]]);
let boardSaved='wood';try{boardSaved=localStorage.getItem('chess-board')||'wood'}catch(e){}
function paintBoards(){const t=BOARDS[boardSaved]&&boardOpen(boardSaved)?boardSaved:'wood',have=Object.keys(BOARDS).filter(boardOpen);
  $('boardwrap').classList.toggle('mid',t==='midnight');$('boardpanel').hidden=have.length<2;if(have.length<2)return;
  let sq='';for(let i=0;i<16;i++)sq+=`<rect class="${((i>>2)+i)%2?'dk':'lt'}" x="${i%4*100}" y="${(i>>2)*100}" width="100" height="100"/>`;
  const pc=(p,c,r)=>`<g transform="translate(${c*100+50} ${r*100+50}) scale(1.3)">${pieceSVG(p)}</g>`;
  $('boardpick').innerHTML=have.map(k=>`<button type="button" role="radio" data-b="${k}" aria-checked="${k===t}"><svg class="bmini${k==='midnight'?' mid':''}" viewBox="-16 -16 432 432"><rect class="frame" x="-14" y="-14" width="428" height="428" rx="20"/>${sq}${pc('q',1,0)}${pc('n',2,1)}${pc('N',1,2)}${pc('K',2,3)}</svg><span>${BOARDS[k]}</span></button>`).join('')}
$('boardpick').onclick=e=>{const b=e.target.closest('[data-b]');if(!b)return;boardSaved=b.dataset.b;try{localStorage.setItem('chess-board',boardSaved)}catch(x){}paintBoards();const n=$('boardpick').querySelector(`[data-b="${boardSaved}"]`);if(n)n.focus()};

// ---------- for achievements ----------
function reach(k){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if(r[k])return;r[k]=1;Acct.best('chess',k,1)}
// after every move (g.P is the new position): a promotion of yours, and whether you still have never lost a queen (g.qk)
function feats(m){const mine=g.P.turn!==g.me;if(mine&&m.promo)reach('promo');if(!mine&&(g.P.cap||'').toUpperCase()==='Q')g.qk=false}
// you gave checkmate
function mated(){if(!g.P.b.includes(g.me==='w'?'Q':'q'))reach('noqueen');if(g.qk===true)reach('keepqueen')}

// ---------- rounds ----------
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'w':'b'):((g.seat==='a')===aFirst?'w':'b');
  Object.assign(g,{P:newPos(),over:false,busy:false,myRe:false,oppRe:false,last:null,sel:null,reps:{},taken:{w:[],b:[]},qk:true});
  $('mkme').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'K':'k')}</g>`;$('mkopp').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'k':'K')}</g>`;
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  paintSquares();startTurn();draw()}
// games against the clock of days (private rooms) are scored by the server, see below
const finish=(w,why)=>g.mode==='day'?dayEnd(w,why):endRound(w,why);
function startTurn(){
  g.moves=legal(g.P);g.sel=null;const k=keyOf(g.P);g.reps[k]=(g.reps[k]||0)+1;
  const mover=g.P.turn;
  if(!g.moves.length){if(inCheck(g.P,mover)){if(mover!==g.me)mated();finish(other(mover),'Checkmate.')}else finish(null,'Stalemate.');return}
  if(g.reps[k]>=3){finish(null,'The same position came up three times.');return}
  if(g.P.half>=100){finish(null,'50 moves without a capture or pawn move.');return}
  if(insufficient(g.P.b)){finish(null,'Neither side has enough to checkmate.');return}
  render();if(g.mode==='bot'&&g.P.turn!==g.me)botMove()}
function material(s){return g.P.b.reduce((a,p)=>a+(colorOf(p)===s?VAL[p.toUpperCase()]:0),0)}
function render(){
  if(!g)return;$('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  const d=Math.round((material(g.me)-material(other(g.me)))/100);
  $('smme').textContent=d>0?'+'+d:'';$('smopp').textContent=d<0?'+'+(-d):'';
  $('plme').classList.toggle('turn',!g.over&&g.P.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.P.turn!==g.me);
  if(!g.over){const st=$('status');st.className='status';st.textContent=g.P.turn===g.me?'Your turn':(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn");
    $('substatus').textContent=inCheck(g.P,g.P.turn)?(g.P.turn===g.me?'You are in check!':'Check!'):''}
  marks()}
function play(m,who){
  const before=g.P,p=before.b[m.from],cap=m.ep?m.to+(before.turn==='w'?8:-8):(before.b[m.to]?m.to:null),capP=cap!=null?before.b[cap]:null;
  g.P=make(before,m);g.last=m;g.sel=null;feats(m);
  const moves=[[m.from,m.to]];if(m.castle==='K')moves.push([m.to+1,m.to-1]);if(m.castle==='Q')moves.push([m.to-2,m.to+1]);
  draw({moves,cap,capP});
  blip(capP?220:m.castle?520:400,.07,'triangle',.06);if(m.promo)setTimeout(()=>blip(880,.15,'triangle',.07),120);
  g.busy=true;const gg=g;setTimeout(()=>{if(g!==gg)return;g.busy=false;startTurn();if(!g.over&&inCheck(g.P,g.P.turn))blip(700,.12,'square',.05)},300)}
$('hit').addEventListener('click',e=>{if(!g||g.over||g.busy||g.P.turn!==g.me)return;
  const pt=$('svg').createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const q=pt.matrixTransform($('svg').getScreenCTM().inverse());
  let c=Math.floor(q.x/SQ),r=Math.floor(q.y/SQ);if(c<0||r<0||c>7||r>7)return;if(flip()){r=7-r;c=7-c}const i=r*8+c;
  if(g.sel!=null){const ms=g.moves.filter(o=>o.from===g.sel&&o.to===i);
    if(ms.length){if(ms[0].promo){askPromo(ms);return}commit(ms[0]);return}}
  if(colorOf(g.P.b[i])===g.me&&g.moves.some(o=>o.from===i)){g.sel=g.sel===i?null:i;blip(520,.03,'triangle',.03)}else g.sel=null;marks()});
function askPromo(ms){const s=g.me;$('promobtns').innerHTML='QRBN'.split('').map(k=>`<button type="button" data-k="${k}" aria-label="${({Q:'Queen',R:'Rook',B:'Bishop',N:'Knight'})[k]}"><svg viewBox="-50 -50 100 100">${pieceSVG(s==='w'?k:k.toLowerCase())}</svg></button>`).join('');
  for(const b of $('promobtns').children)b.onclick=()=>{$('promo').close();commit(ms.find(o=>o.promo===b.dataset.k))};$('promo').showModal()}
function commit(m){if(g.mode==='day')dayMove({from:m.from,to:m.to,promo:m.promo||null});if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{from:m.from,to:m.to,promo:m.promo||null}});play(m,g.me)}
function theirMove(mv){if(!g||g.over||g.P.turn===g.me||!mv)return;const m=g.moves.find(o=>same(o,mv));if(m)play(m,g.P.turn)}

// rejoin: redraw the position from g; your own move is found in the legal moves and played again
function restoreView(){$('mkme').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'K':'k')}</g>`;$('mkopp').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'k':'K')}</g>`;
  g.sel=null;g.moves=legal(g.P);paintSquares();draw();render()}
function replayOwn(mv){if(!mv||g.P.turn!==g.me)return;const m=legal(g.P).find(o=>same(o,mv));if(m)play(m,g.me)}
// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(!g.over&&g.P.turn!==g.me)botMove()}

// ---------- bots ----------
// Easy: often a random move, otherwise the best capture it can see. Normal: looks 2 moves ahead plus captures.
// Hard: searches deeper (as far as it can in about a second) with captures played out to the end.
const PST={P:[0,0,0,0,0,0,0,0,50,50,50,50,50,50,50,50,10,10,20,30,30,20,10,10,5,5,10,25,25,10,5,5,0,0,0,20,20,0,0,0,5,-5,-10,0,0,-10,-5,5,5,10,10,-20,-20,10,10,5,0,0,0,0,0,0,0,0],
  N:[-50,-40,-30,-30,-30,-30,-40,-50,-40,-20,0,0,0,0,-20,-40,-30,0,10,15,15,10,0,-30,-30,5,15,20,20,15,5,-30,-30,0,15,20,20,15,0,-30,-30,5,10,15,15,10,5,-30,-40,-20,0,5,5,0,-20,-40,-50,-40,-30,-30,-30,-30,-40,-50],
  B:[-20,-10,-10,-10,-10,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,10,10,5,0,-10,-10,5,5,10,10,5,5,-10,-10,0,10,10,10,10,0,-10,-10,10,10,10,10,10,10,-10,-10,5,0,0,0,0,5,-10,-20,-10,-10,-10,-10,-10,-10,-20],
  R:[0,0,0,0,0,0,0,0,5,10,10,10,10,10,10,5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,0,0,0,5,5,0,0,0],
  Q:[-20,-10,-10,-5,-5,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,5,5,5,0,-10,-5,0,5,5,5,5,0,-5,0,0,5,5,5,5,0,-5,-10,5,5,5,5,5,0,-10,-10,0,5,0,0,0,0,-10,-20,-10,-10,-5,-5,-10,-10,-20],
  K:[-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-20,-30,-30,-40,-40,-30,-30,-20,-10,-20,-20,-20,-20,-20,-20,-10,20,20,0,0,0,0,20,20,20,30,10,0,0,10,30,20]};
function evalP(P){let v=0;for(let i=0;i<64;i++){const p=P.b[i];if(!p)continue;const t=p.toUpperCase(),w=colorOf(p)==='w';v+=(VAL[t]+PST[t][w?i:(7-(i>>3))*8+(i&7)])*(w?1:-1)}return P.turn==='w'?v:-v}
const order=(P,ms)=>ms.map(m=>({m,s:(P.b[m.to]?VAL[P.b[m.to].toUpperCase()]*10-VAL[P.b[m.from].toUpperCase()]:0)+(m.promo?800:0)})).sort((a,b)=>b.s-a.s).map(x=>x.m);
let nodes=0,stopAt=0;
function quiesce(P,al,be,d){nodes++;const sp=evalP(P);if(sp>=be)return be;if(sp>al)al=sp;if(d<=0)return al;
  for(const m of order(P,legal(P).filter(m=>P.b[m.to]||m.promo))){const v=-quiesce(make(P,m),-be,-al,d-1);if(v>=be)return be;if(v>al)al=v}return al}
function search(P,d,al,be,q){nodes++;if((nodes&1023)===0&&Date.now()>stopAt)throw 'time';
  const ms=legal(P);if(!ms.length)return inCheck(P,P.turn)?-100000-d:0;if(P.half>=100)return 0;
  if(d<=0)return q?quiesce(P,al,be,4):evalP(P);
  let best=-1e9;for(const m of order(P,ms)){const v=-search(make(P,m),d-1,-be,-al,q);if(v>best)best=v;if(v>al)al=v;if(al>=be)break}return best}
function pick(P,level){const ms=legal(P),rnd=a=>a[Math.random()*a.length|0];
  if(level==='easy'){if(Math.random()<.35)return rnd(ms);let b=ms[0],bv=-1e9;for(const m of ms){const v=-evalP(make(P,m))+Math.random()*120;if(v>bv){bv=v;b=m}}return b}
  const q=true,maxD=level==='normal'?2:5;stopAt=Date.now()+(level==='normal'?1500:1200);let best=order(P,ms)[0];
  try{for(let d=1;d<=maxD;d++){let al=-1e9,bm=best,bv=-1e9;
      for(const m of [best,...order(P,ms).filter(x=>x!==best)]){const v=-search(make(P,m),d-1,-1e9,-al,q)+(level==='normal'?Math.random()*25:Math.random()*4);if(v>bv){bv=v;bm=m}if(v>al)al=v}
      best=bm}}catch(e){}
  return best}
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.P.turn===g.me)return;if(g.busy){botMove();return}
  play(pick(g.P,g.level),g.P.turn)},350+Math.random()*300)}
paintBoards();if(window.Acct&&Acct.on)Acct.on(paintBoards);
// local tests only
if(location.hostname==='localhost'&&/[?&]chesstest/.test(location.search))window.__ch={g:()=>g,set(b,turn,qk){g.P=Object.assign(newPos(),{b,turn,castle:{K:0,Q:0,k:0,q:0}});g.reps={};g.qk=qk;g.moves=legal(g.P);draw();render()},mv(m,mine){const o=g.moves.find(x=>same(x,m));mine?commit(o):play(o,g.P.turn)}};
'''

GAME_JS += DAY_JS

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="8" y="8" width="48" height="48" rx="5" fill="#a8774e"/><g fill="#ecd9b6"><rect x="8" y="8" width="12" height="12"/><rect x="32" y="8" width="12" height="12"/><rect x="20" y="20" width="12" height="12"/><rect x="44" y="20" width="12" height="12"/><rect x="8" y="32" width="12" height="12"/><rect x="32" y="32" width="12" height="12"/><rect x="20" y="44" width="12" height="12"/><rect x="44" y="44" width="12" height="12"/></g><g transform="translate(32 33) scale(.42)" stroke="#2a2a2a" stroke-width="3" stroke-linejoin="round" fill="#f6f1e6"><path d="M-24 36H24V30Q24 25 18 25H-18Q-24 25-24 30Z"/><path d="M-16 25Q-15 6-20-10H20Q15 6 16 25Z"/><path d="M-20-10C-22-24-8-28 0-20C8-28 22-24 20-10Z"/><path d="M-3-42H3V-36H9V-30H3V-22H-3V-30H-9V-36H-3Z"/></g></svg>'''

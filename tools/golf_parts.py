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
/* players: up to 4 */
.ppl{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:6px;margin-bottom:8px}
.pp{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:6px 6px 5px;display:flex;flex-direction:column;align-items:center;gap:1px;min-width:0}
.pp .ptop{display:flex;align-items:center;gap:6px;max-width:100%}
.pp i{width:12px;height:12px;border-radius:50%;flex:none;box-shadow:0 0 0 2px rgba(0,0,0,.35)}
.pp .nm{font-weight:700;font-size:.8rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pp b{font-family:var(--display);font-size:1.15rem;line-height:1.2}
.pp small{font-size:.68rem;color:var(--faint);min-height:1.1em;white-space:nowrap}
.pp.me{border-color:var(--accent)}.pp.gone{opacity:.45}
/* ball and grass pickers */
.looks{display:flex;gap:7px;justify-content:center}
.looks button{display:flex;flex-direction:column;align-items:center;gap:6px;flex:1;min-width:0;max-width:84px;padding:8px 0;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font:inherit;font-weight:700;font-size:.85rem;cursor:pointer}
.looks button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}
.looks i{display:block;width:32px;height:32px;border-radius:50%}
#grasspick button{max-width:none;padding:8px}#grasspick i{width:100%;height:34px;border-radius:8px;border:3px solid #f4f4f0;box-sizing:border-box}
/* online menu and lobby */
.stepper{display:flex;align-items:center;justify-content:center;gap:14px;font-weight:700}
.stepper button{width:40px;height:40px;border-radius:50%;border:1px solid var(--line2);background:var(--surface2);color:var(--ink);font-size:1.3rem;font-weight:700;padding:0;cursor:pointer}
.stepper button:disabled{opacity:.35;cursor:default}
.stepper b{font-family:var(--display);font-size:1.2rem;min-width:5.5em;text-align:center}
.hint{text-align:center;color:var(--faint);font-size:.8rem;margin:0}
.lobby .panel{display:flex;flex-direction:column;gap:10px}
.lobby .count{font-family:var(--display);font-size:1.3rem;font-weight:800;text-align:center;margin:0}
.lobby .code{font-family:var(--display);font-weight:800;font-size:2.4rem;letter-spacing:.14em;color:var(--accent);text-align:center}
.table{position:relative;width:100%;aspect-ratio:1.35;margin:4px 0}
.table .felt{position:absolute;inset:16% 15%;border-radius:999px;background:radial-gradient(ellipse at 50% 40%,#36a862,#1f6b3d);box-shadow:inset 0 0 0 6px #f4f4f0,0 10px 30px rgba(0,0,0,.4)}
.seat{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:3px;min-width:64px}
.seat .av{width:40px;height:40px;border-radius:50%;display:grid;place-items:center;font-weight:800;background:var(--surface2);border:2px solid var(--line2);color:var(--ink);font-size:.95rem;overflow:hidden}
.seat .av .acct-av{width:100%;height:100%}
.seat small{font-size:.72rem;font-weight:700;color:var(--muted);background:var(--surface);padding:0 5px;border-radius:6px;max-width:84px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.seat.empty .av{border-style:dashed;background:none;color:var(--faint)}
.seat.you .av{border-color:var(--accent)}
'''

ONLINE_PANEL = r'''    <div class="panel">
      <h2>Play online</h2>
      <label class="field">Your name<input id="name" maxlength="16" autocomplete="nickname" placeholder="Guest"></label>
      <button class="btn" id="findmatch" type="button">Find a match</button>
      <p class="hint">Quick match: 2 to 4 players</p>
      <div class="stepper"><button type="button" id="roomminus" aria-label="Fewer players">−</button><b id="roomseats">4 players</b><button type="button" id="roomplus" aria-label="More players">+</button></div>
      <button class="btn ghost" id="makeroom" type="button">Create private room</button>
      <div class="joinrow">
        <input id="joincode" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Code" aria-label="Room code">
        <button class="btn ghost" id="joinroom" type="button">Join room</button>
      </div>
      <p class="note" id="note" aria-live="polite"></p>
    </div>
'''

# only what's unlocked shows up (owner's rule), so both panels are hidden for a new player
LOOK_PANEL = r'''    <div class="panel" id="ballpanel" hidden>
      <h2>Ball</h2>
      <div class="looks" id="ballpick" role="radiogroup" aria-label="Ball"></div>
    </div>
    <div class="panel" id="grasspanel" hidden>
      <h2>Grass</h2>
      <div class="looks" id="grasspick" role="radiogroup" aria-label="Grass"></div>
    </div>
'''

NET_JS = r'''// ---------- online: lobby (2 to 4 players; empty seats stay empty) ----------
function seatPos(k,n){const a=Math.PI/2+k*2*Math.PI/n;return [50+Math.cos(a)*41,50+Math.sin(a)*40]}
function drawTable(el,seats,rot){
  el.innerHTML='<div class="felt"></div>'+seats.map((s,k)=>{const [x,y]=seatPos((k-rot+seats.length)%seats.length,seats.length);
    const av=s.av!=null&&window.Acct?Acct.avatar(s.av,40):escT((s.label||s.name||'?').slice(0,1).toUpperCase());
    return `<div class="seat ${s.cls||''}" style="left:${x}%;top:${y}%"><span class="av">${av}</span><small${window.Acct&&Acct.nameStyle?Acct.nameStyle(s):''}>${escT(s.name)}</small></div>`}).join('')}
const escT=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let roomSeats=4;try{roomSeats=+localStorage.getItem('golf-roomseats')||4}catch(e){}if(!(roomSeats>=2&&roomSeats<=4))roomSeats=4;
function paintRoomSeats(){$('roomseats').textContent=roomSeats+' players';$('roomminus').disabled=roomSeats<=2;$('roomplus').disabled=roomSeats>=4}
$('roomminus').onclick=()=>{roomSeats=Math.max(2,roomSeats-1);try{localStorage.setItem('golf-roomseats',roomSeats)}catch(e){}paintRoomSeats()};
$('roomplus').onclick=()=>{roomSeats=Math.min(4,roomSeats+1);try{localStorage.setItem('golf-roomseats',roomSeats)}catch(e){}paintRoomSeats()};
paintRoomSeats();
let L=null;
function note(t){$('note').textContent=t||''}
function enterLobby(j){$('menu').hidden=true;$('lobby').hidden=false;document.body.classList.add('playing');
  L={tid:j.tid,kind:j.kind};paintLobby(j);clearInterval(L.timer);L.timer=setInterval(pollLobby,1000)}
async function pollLobby(){if(!L||L.busy)return;L.busy=true;const l=L;try{const j=await api('tpoll',{tid:l.tid});if(L!==l)return;
  if(j.status==='started'){clearInterval(l.timer);L=null;startNet(j);return}
  if(j.status==='closed'){clearInterval(l.timer);L=null;toMenu();note('The host closed the room.');return}
  paintLobby(j)}catch(e){if(L===l&&(e.status===404||e.status===403)){clearInterval(l.timer);L=null;toMenu();note('That room is gone.')}}finally{l.busy=false}}
function paintLobby(j){
  const quick=j.kind==='quick',n=j.seats,have=j.players.length;
  $('lobbytitle').textContent=quick?'Finding players':'Private room';$('lobbycode').hidden=quick;$('lobbycode').textContent=j.code||'';
  const left=j.deadline?Math.max(0,Math.ceil((j.deadline-j.now)/1000)):null;
  $('lobbycount').textContent=quick?(have<2?'Waiting for another player…':`${have} of ${n} players · starting in ${left}s`):`${have} of ${n} players here`;
  const seats=[];for(let k=0;k<n;k++){const p=j.players[k];
    if(p)seats.push({name:k===j.seat?'You':p.name,av:p.av,nc:p.nc,label:p.name,cls:k===j.seat?'you':''});else seats.push({name:'Open',label:'+',cls:'empty'})}
  drawTable($('lobbytable'),seats,Math.max(0,j.seat));
  $('lobbyhint').textContent=quick?'Up to 4 players. More can join until the timer runs out.':j.host?(have<2?'Share the code. You need at least one more player to start.':'Start when everyone is here. Empty spots stay empty.'):'Waiting for the host to start.';
  const canStart=quick?have>=2:j.host;$('startnow').hidden=!canStart;$('startnow').disabled=!quick&&have<2;$('startnow').textContent=quick?'Start now':'Start game'}
$('startnow').onclick=async()=>{if(!L)return;const l=L;try{const j=await api('start',{tid:l.tid});if(j.status==='started'&&L===l){clearInterval(l.timer);L=null;startNet(j)}}catch(e){}};
function leaveLobby(show){if(L){clearInterval(L.timer);api('leave',{tid:L.tid}).catch(()=>{});L=null}if(show!==false)toMenu()}
$('lobbyleave').onclick=()=>leaveLobby();
$('findmatch').onclick=async()=>{saveName();note('');try{enterLobby(await api('quick'))}catch(e){if(e.status===503)serverOK=false;note(e.message)}};
$('makeroom').onclick=async()=>{saveName();note('');try{enterLobby(await api('room',{seats:roomSeats}))}catch(e){if(e.status===503)serverOK=false;note(e.message)}};
$('joinroom').onclick=async()=>{saveName();note('');const code=$('joincode').value.trim().toUpperCase();if(code.length!==4){note('Room codes are 4 characters.');$('joincode').focus();return}
  try{enterLobby(await api('join',{code}))}catch(e){note(e.message)}};
$('joincode').addEventListener('keydown',e=>{if(e.key==='Enter')$('joinroom').click()});
function toMenu(){$('game').hidden=true;$('lobby').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');if(typeof paintSolo==='function')paintSolo();hello()}

// ---------- online: everyone's moves go through the table's message log ----------
// t.cur is how far into the table's log this page has handled; it's saved with the game so a reloaded page picks up there
function netLink(tid,from){const t={tid,out:[],next:from||0,cur:from||0,closed:false,busy:false,ages:[]};
  t.send=m=>{if(!t.closed)t.out.push({m})};
  t.tick=async()=>{if(t.closed||t.busy)return;t.busy=true;const msgs=t.out.splice(0);
    try{const j=await api('sync',{tid,since:t.next,msgs});t.next=j.next;t.ages=j.ages||[];
      if(!t.closed&&g&&g.link===t){for(const e of j.msgs||[]){t.cur=e.n+1;if(!(window.Emote&&Emote.take(e.m,g.ps[e.from]&&g.ps[e.from].name,e.from===g.seat,e.from)))onNet(e)}t.cur=j.next;golfSave()}}
    catch(e){if(!t.closed)t.out.unshift(...msgs);if(e.status===404||e.status===403)t.gone=true}
    t.busy=false};
  t.timer=setInterval(t.tick,350);t.tick();if(window.Emote)Emote.link(t,e=>({t:'emote',e}));
  t.close=()=>{if(t.closed)return;t.closed=true;clearInterval(t.timer)};
  return t}
// closing the page while waiting in the lobby leaves it; a game in progress is kept for a rejoin instead
addEventListener('pagehide',()=>{const tid=L&&L.tid;if(tid){try{navigator.sendBeacon(API,new Blob([JSON.stringify({op:'leave',pid:PID,tid})],{type:'application/json'}))}catch(e){}}});

'''

LOBBY_HTML = r'''  <!-- waiting for players -->
  <section id="lobby" class="lobby" hidden>
    <div class="panel">
      <h2 id="lobbytitle">Finding players</h2>
      <div class="code" id="lobbycode" hidden></div>
      <p class="count" id="lobbycount"></p>
      <div class="table" id="lobbytable"></div>
      <p class="hint" id="lobbyhint"></p>
      <button class="btn" id="startnow" type="button" hidden>Start now</button>
      <button class="btn ghost" id="lobbyleave" type="button">Leave</button>
    </div>
  </section>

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
    <div class="ppl" id="ppl" hidden></div>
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
  </section>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>Start by dragging your ball in the starting zone to choose where you play from. Drag anywhere on the course to show the power and ball direction, and release to hit the ball. Aiming works like a slingshot, pull back away from where you want the ball to go. Make the ball in as few shots as possible, while avoiding obstacles. White walls and barriers will bounce the ball off, sand will slow the ball down significantly, and water will send your ball back to where it was.</p>
  <p><b>Online:</b> Play up to 4 people in an online match of 5 random holes, lowest total shots wins.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
// Holes are drawn in course units: 300 wide, 520 tall. The ball has radius 7, the cup radius 11.
const CW=300,CH=520,BR=7,CUP=11;
// the course: 18 holes designed by Daniel (Dec 2026). Each hole: par, an outline the ball stays inside, solid walls, round bumpers [x,y,r], sand, water,
// the starting box [x1,y1,x2,y2] and the cup. Online games play 5 random holes (pickHoles).
const HOLES=[
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,95],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":3,"out":[[30,490],[30,265],[30,150],[30,95],[60,65],[90,40],[150,40],[270,40],[270,165],[210,165],[150,165],[150,490]],"start":[45,420,135,475],"cup":[215,105],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[[110,250,18],[190,250,18],[150,320,18]],"sand":[],"water":[]},
  {"par":3,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[50,430,250,475],"cup":[220,80],"walls":[[[30,330],[190,330],[190,345],[30,345]],[[110,190],[270,190],[270,205],[110,205]]],"bump":[],"sand":[],"water":[]},
  {"par":3,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,85],"walls":[[[110,129],[150,130],[190,129],[190,141],[110,141]]],"bump":[],"sand":[[[30,170],[270,170],[270,260],[30,260]]],"water":[]},
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[],"sand":[],"water":[[[30,230],[130,230],[130,300],[30,300]],[[170,230],[270,230],[270,300],[170,300]]]},
  {"par":2,"out":[[110,30],[190,30],[270,110],[245,260],[270,410],[190,490],[110,490],[30,410],[55,260],[30,110]],"start":[90,415,210,465],"cup":[150,85],"walls":[[[130,230],[150,210],[170,230],[190,250],[170,270],[150,290],[130,270],[110,250]]],"bump":[],"sand":[],"water":[]},
  {"par":4,"out":[[30,490],[30,280],[160,280],[160,200],[30,200],[30,30],[270,30],[270,130],[190,130],[190,340],[110,340],[110,490]],"start":[40,430,100,480],"cup":[230,80],"walls":[],"bump":[],"sand":[],"water":[[[30,30],[90,30],[90,60],[80,80],[65,90],[30,90]]]},
  {"par":3,"out":[[30,490],[30,445],[40,395],[30,300],[85,265],[70,225],[110,150],[110,30],[190,30],[190,150],[230,225],[220,265],[270,300],[260,395],[270,445],[270,490]],"start":[70,430,230,475],"cup":[150,70],"walls":[],"bump":[[150,300,20],[95,360,14],[205,360,14]],"sand":[[[120,180],[180,180],[180,215],[120,215]]],"water":[]},
  {"par":2,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,95],"walls":[],"bump":[],"sand":[],"water":[[[30,295],[145,295],[145,355],[30,355]],[[155,170],[270,170],[270,230],[155,230]]]},
  {"par":4,"out":[[150,490],[150,210],[190,210],[150,210],[150,140],[150,210],[30,210],[30,40],[150,40],[150,85],[150,40],[270,40],[270,210],[235,210],[270,210],[270,490]],"start":[165,420,255,475],"cup":[70,180],"walls":[],"bump":[[220,90,20]],"sand":[],"water":[]},
  {"par":2,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[[195,265,30],[105,265,30],[150,325,70],[130,305,10],[170,305,10],[150,340,20],[140,340,6]],"sand":[],"water":[]},
  {"par":6,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[50,430,250,475],"cup":[80,80],"walls":[],"bump":[[245,350,16],[205,350,16],[165,350,16],[125,350,16],[55,350,16],[55,260,16],[95,260,16],[135,260,16],[175,260,16],[245,260,16],[245,170,16],[205,170,16],[55,170,16],[95,170,16]],"sand":[[[185,30],[270,30],[270,105],[185,105]]],"water":[]},
  {"par":2,"out":[[30,330],[30,338],[30,346],[30,354],[30,358],[30,368],[32,378],[33,389],[36,399],[39,409],[43,418],[48,428],[54,437],[60,445],[66,453],[74,460],[82,467],[90,472],[99,478],[108,482],[118,485],[128,488],[138,489],[149,490],[159,490],[169,488],[179,486],[189,483],[198,479],[207,474],[216,468],[224,462],[231,455],[238,447],[245,439],[250,430],[255,421],[260,412],[263,402],[266,392],[268,381],[269,371],[270,361],[270,350],[269,340],[267,329],[265,319],[262,309],[258,299],[253,290],[248,281],[242,272],[236,264],[228,257],[221,250],[212,244],[203,239],[194,234],[185,231],[175,228],[165,226],[155,225],[151,225],[146,225],[143,224],[139,223],[135,222],[132,221],[128,219],[125,216],[121,214],[118,210],[115,207],[112,203],[109,199],[107,194],[105,190],[103,185],[102,180],[101,174],[100,169],[100,163],[100,158],[101,152],[102,147],[103,142],[105,137],[106,132],[109,127],[111,123],[114,119],[117,116],[120,112],[124,109],[127,107],[131,105],[134,103],[138,102],[142,101],[145,100],[149,100],[153,100],[156,101],[160,101],[164,102],[167,104],[171,106],[174,108],[178,111],[181,114],[184,117],[187,121],[190,125],[192,129],[194,134],[196,139],[198,144],[199,149],[200,155],[200,161],[200,163],[200,171],[200,179],[200,187],[270,187],[270,179],[270,171],[270,162],[270,157],[269,147],[268,137],[266,127],[263,117],[259,107],[255,98],[250,88],[244,80],[237,72],[230,64],[223,57],[215,51],[206,45],[197,40],[187,37],[178,34],[168,31],[157,30],[147,30],[137,31],[127,33],[117,35],[107,39],[98,43],[89,48],[81,54],[73,61],[65,68],[59,76],[53,85],[47,94],[43,103],[39,113],[36,123],[33,133],[31,143],[30,154],[30,164],[30,175],[32,185],[34,195],[36,205],[40,215],[44,225],[49,234],[54,243],[61,251],[68,259],[75,266],[83,272],[91,278],[100,283],[110,287],[120,291],[130,293],[140,295],[149,295],[151,295],[155,295],[159,296],[163,297],[166,298],[170,300],[173,302],[177,305],[180,308],[183,311],[186,315],[189,319],[192,323],[194,328],[196,332],[197,338],[199,343],[199,348],[200,354],[200,359],[200,365],[199,370],[198,375],[196,380],[195,385],[193,390],[190,395],[187,399],[185,402],[181,406],[178,409],[175,412],[171,414],[168,416],[164,417],[160,419],[157,419],[153,420],[149,420],[146,420],[142,419],[138,418],[135,417],[131,415],[128,413],[124,411],[121,408],[118,405],[115,401],[112,397],[109,393],[107,389],[105,384],[103,379],[102,374],[101,368],[100,363],[100,357],[100,354],[100,346],[100,338],[100,330]],"start":[40,335,90,385],"cup":[235,158],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":5,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[],"sand":[],"water":[[[98,384],[102,385],[106,387],[110,388],[115,390],[119,391],[124,392],[129,393],[134,395],[138,396],[143,396],[149,397],[154,398],[159,399],[164,399],[169,399],[174,400],[180,400],[185,400],[187,400],[193,400],[200,399],[206,398],[212,396],[218,394],[224,392],[230,389],[235,386],[241,382],[245,378],[250,374],[254,369],[258,364],[261,359],[264,353],[266,347],[268,341],[269,335],[270,329],[270,323],[270,317],[269,311],[268,305],[266,299],[263,293],[261,288],[257,283],[253,278],[249,273],[245,269],[240,265],[235,261],[229,258],[224,255],[218,252],[212,250],[206,249],[199,248],[193,247],[187,247],[182,247],[177,247],[177,273],[182,273],[187,273],[191,273],[196,274],[200,274],[205,275],[209,277],[213,279],[217,281],[221,283],[224,285],[228,288],[231,291],[233,294],[236,297],[238,301],[240,304],[241,308],[242,312],[243,316],[244,319],[244,323],[244,327],[243,331],[243,335],[241,339],[240,342],[238,346],[236,349],[234,353],[231,356],[228,359],[225,361],[221,364],[217,366],[213,368],[209,370],[205,371],[201,373],[196,373],[192,374],[187,374],[185,374],[180,374],[176,374],[171,373],[166,373],[162,373],[157,372],[152,371],[148,371],[143,370],[139,369],[135,368],[130,367],[126,366],[122,365],[118,364],[114,362],[110,361],[107,360]],[[127,247],[122,247],[117,247],[113,247],[108,247],[104,246],[99,246],[95,244],[91,243],[87,241],[83,239],[79,237],[75,234],[72,232],[69,229],[66,226],[64,222],[62,219],[60,215],[59,212],[57,208],[57,204],[56,200],[56,196],[56,192],[57,189],[58,185],[59,181],[60,177],[62,174],[64,170],[67,167],[69,164],[72,161],[76,158],[79,156],[83,154],[87,152],[91,150],[95,148],[100,147],[104,147],[109,146],[118,146],[123,146],[127,146],[132,147],[137,147],[141,148],[146,148],[150,149],[155,150],[159,151],[164,151],[168,152],[172,154],[176,155],[180,156],[184,157],[188,158],[192,160],[201,135],[197,134],[193,132],[188,131],[184,130],[179,128],[174,127],[169,126],[164,125],[160,124],[155,123],[149,122],[144,122],[139,121],[134,121],[129,120],[124,120],[118,120],[107,120],[101,121],[94,122],[88,123],[82,125],[76,128],[71,131],[65,134],[60,138],[55,142],[51,146],[47,151],[43,156],[39,161],[37,166],[34,172],[32,178],[31,184],[30,190],[30,196],[30,202],[31,208],[32,214],[34,220],[36,226],[39,232],[42,237],[46,242],[50,247],[55,251],[59,255],[65,259],[70,262],[76,265],[82,267],[88,269],[94,271],[100,272],[107,273],[113,273],[117,273],[122,273],[127,273]]]},
  {"par":4,"out":[[175,110],[270,410],[190,490],[110,490],[30,410],[130,110],[30,30],[150,15],[270,30]],"start":[90,420,210,470],"cup":[100,50],"walls":[[[180,375],[120,375],[90,345],[120,315],[180,315],[210,345]]],"bump":[],"sand":[],"water":[]},
  {"par":6,"out":[[190,490],[190,340],[25,340],[25,280],[25,245],[25,155],[90,155],[110,155],[200,155],[200,130],[30,130],[30,30],[105,30],[105,80],[150,80],[210,80],[210,30],[270,30],[270,70],[270,110],[270,130],[270,200],[140,200],[140,280],[270,280],[270,490]],"start":[200,430,260,480],"cup":[60,60],"walls":[[[90,200],[115,200],[115,280],[90,280]]],"bump":[],"sand":[[[210,30],[270,30],[270,80],[210,80]]],"water":[]},
  {"par":4,"out":[[30,490],[30,300],[30,30],[110,30],[190,30],[270,30],[270,300],[270,490]],"start":[50,430,250,475],"cup":[235,215],"walls":[[[190,249],[270,249],[270,261],[190,261]],[[205,185],[205,255],[190,255],[190,185]],[[125,184],[205,184],[205,196],[125,196]],[[100,184],[180,184],[180,196],[100,196]]],"bump":[[225,305,40],[65,65,30]],"sand":[[[125,130],[165,110],[205,130],[215,160],[205,190],[165,210],[125,190],[115,160]]],"water":[[[30,225],[80,255],[105,295],[95,355],[70,400],[30,445]],[[190,30],[270,30],[270,90],[190,90]]]}
];
function segsOf(h){const s=[];const add=poly=>{for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];s.push([a[0],a[1],b[0],b[1]])}};add(h.out);for(const w of h.walls||[])add(w);return s}
function inPoly(x,y,poly){let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [xi,yi]=poly[i],[xj,yj]=poly[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c}
// ---------- physics ----------
// Units are course units per second. Sand adds heavy rolling drag on top of the green's.
const FRICTION=170,SAND=1500,SAND_DRAG=3.5,WALL_E=.72,MAXV=820;
// The cup is a real hole: while the ball's centre is over it, the ball starts to fall (z grows).
// If it reaches the far side still near the surface, the rim kicks it back out (a lip-out).
// A rolling ball also feels the edge of the rim as it passes, so near misses curve. A ball at rest on the edge stays there.
const GRAV=1960,DROP=6.5,CATCH=3.2,CATCH_V=430,RIM=3,RIM_PULL=1500,IN_PULL=250;
function putt(h,x,y,ang,pw,rec){
  const segs=h._segs||(h._segs=segsOf(h));let vx=Math.cos(ang)*pw*MAXV,vy=Math.sin(ang)*pw*MAXV;const dt=1/240,frames=[];let res='rest',z=0,vz=0,bank=false;
  const [cx,cy]=h.cup;
  for(let st=0;st<240*20;st++){let v=Math.hypot(vx,vy);
    const cd0=Math.hypot(x-cx,y-cy);
    if(v<3){if(cd0<CUP){res='in';x=cx;y=cy}else res='rest';break}
    const sand=(h.sand||[]).some(p=>inPoly(x,y,p));
    let nv=Math.max(0,v-(sand?SAND:FRICTION)*dt);if(sand)nv*=Math.exp(-SAND_DRAG*dt);vx*=nv/v;vy*=nv/v;
    // the slope into the cup: a gentle pull along the rim, a stronger one once the ball is dropping
    if(cd0<CUP+RIM&&cd0>.01){const ux=(cx-x)/cd0,uy=(cy-y)/cd0,acc=cd0<CUP?IN_PULL*z:RIM_PULL*(1-(cd0-CUP)/RIM)*Math.min(1,v/200);vx+=ux*acc*dt;vy+=uy*acc*dt}
    x+=vx*dt;y+=vy*dt;
    for(const [x1,y1,x2,y2] of segs){const ex=x2-x1,ey=y2-y1,L=ex*ex+ey*ey;let u=((x-x1)*ex+(y-y1)*ey)/L;u=Math.max(0,Math.min(1,u));
      const px=x1+u*ex,py=y1+u*ey,dx=x-px,dy=y-py,d=Math.hypot(dx,dy);if(d<BR&&d>0){const nx=dx/d,ny=dy/d;x=px+nx*BR;y=py+ny*BR;const vn=vx*nx+vy*ny;if(vn<0){if(-vn>.25*v)bank=true;vx-=(1+WALL_E)*vn*nx;vy-=(1+WALL_E)*vn*ny}}}
    for(const [bx,by,r] of h.bump||[]){const dx=x-bx,dy=y-by,d=Math.hypot(dx,dy);if(d<r+BR&&d>0){const nx=dx/d,ny=dy/d;x=bx+nx*(r+BR);y=by+ny*(r+BR);const vn=vx*nx+vy*ny;if(vn<0){if(-vn>.25*v)bank=true;vx-=1.85*vn*nx;vy-=1.85*vn*ny}}}
    const cd=Math.hypot(x-cx,y-cy);
    if(cd<CUP){vz+=GRAV*dt;z+=vz*dt;
      if(z>=DROP){res='in';if(rec)frames.push([x,y]);x=cx;y=cy;break}}
    else if(z>0){// it crossed the hole without dropping all the way: it meets the far rim
      v=Math.hypot(vx,vy);
      if(z>=CATCH&&v<CATCH_V){res='in';if(rec)frames.push([x,y]);x=cx;y=cy;break}
      // lip-out: the rim pops it up and out, slower the deeper it had sunk, and knocked off line a little
      const nx=(x-cx)/cd,ny=(y-cy)/cd,keep=Math.max(.25,1-z/DROP*.9),vn=vx*nx+vy*ny;
      vx=(vx-vn*nx*.6)*keep;vy=(vy-vn*ny*.6)*keep;z=0;vz=0}
    if((h.water||[]).some(p=>inPoly(x,y,p))){res='water';if(rec)frames.push([x,y]);break}
    if(rec&&st%4===0)frames.push([x,y])}
  if(rec)frames.push([x,y]);return {x,y,res,frames,bank}}

// ---------- drawing ----------
const cv=$('course'),ctx=cv.getContext('2d');let S=1,dpr=1;
function size(){const w=Math.min(innerWidth-32,460),hgt=Math.max(380,innerHeight-300);S=Math.min(w/CW,hgt/CH);dpr=Math.min(3,window.devicePixelRatio||1);
  cv.style.width=CW*S+'px';cv.style.height=CH*S+'px';cv.width=Math.round(CW*S*dpr);cv.height=Math.round(CH*S*dpr)}
addEventListener('resize',()=>{if(g){size();draw()}});
const P=(x,y)=>[x*S*dpr,y*S*dpr];
function path(poly){ctx.beginPath();poly.forEach(([x,y],i)=>{const [a,b]=P(x,y);i?ctx.lineTo(a,b):ctx.moveTo(a,b)});ctx.closePath()}
function draw(){
  if(!g)return;const h=HOLES[g.order[g.hole]],k=S*dpr,G=GRASS[myGrass()];ctx.clearRect(0,0,cv.width,cv.height);
  // green with mowing stripes and a white border
  path(h.out);ctx.save();ctx.clip();ctx.fillStyle=G.c;ctx.fillRect(0,0,cv.width,cv.height);
  ctx.fillStyle=G.stripe;for(let y=0;y<CH;y+=40){const [a,b]=P(0,y);ctx.fillRect(a,b,cv.width,20*k)}
  // short blades, so gold still looks like grass
  if(G.blade){let q=11;const rn=()=>(q=(q*16807)%2147483647)/2147483647;ctx.lineWidth=.9*k;for(const c of G.blade){ctx.strokeStyle=c;ctx.beginPath();for(let i=0;i<1500;i++){const [a,b]=P(rn()*CW,rn()*CH);ctx.moveTo(a,b);ctx.lineTo(a+(rn()-.5)*2.4*k,b-(2.5+rn()*2.5)*k)}ctx.stroke()}}
  for(const s of h.sand||[]){path(s);ctx.fillStyle=G.sand;ctx.fill();
    // on gold grass the sand is pale, speckled and has a brown edge, so it can't be mistaken for the grass
    if(G.edge){ctx.save();ctx.clip();ctx.fillStyle=G.edge;let q=7;const xs=s.map(p=>p[0]),ys=s.map(p=>p[1]),x0=Math.min(...xs),y0=Math.min(...ys),w=Math.max(...xs)-x0,hh=Math.max(...ys)-y0;
      for(let i=0;i<w*hh/45;i++){q=(q*16807)%2147483647;const X=x0+q%1000/1000*w;q=(q*16807)%2147483647;const [a,b]=P(X,y0+q%1000/1000*hh);ctx.fillRect(a,b,1.3*k,1.3*k)}ctx.restore();
      path(s);ctx.strokeStyle=G.edge;ctx.lineWidth=2.5*k;ctx.stroke()}}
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
  // the other players' balls, then yours
  const ball=(x,y,seat,alpha)=>{const L=ballOf(seat),col=L.c;const [a,b]=P(x,y);ctx.globalAlpha=alpha;ctx.fillStyle='rgba(0,0,0,.3)';ctx.beginPath();ctx.arc(a+1.5*dpr,b+2*dpr,BR*k,0,7);ctx.fill();
    if(L.ring){ctx.fillStyle=L.ring;ctx.beginPath();ctx.arc(a,b,(BR+3)*k,0,7);ctx.fill()}
    const gr=ctx.createRadialGradient(a-2*k,b-2.5*k,1,a,b,BR*k);gr.addColorStop(0,'#fff');if(L.d){gr.addColorStop(.42,col);gr.addColorStop(1,L.d)}else gr.addColorStop(1,col);ctx.fillStyle=gr;ctx.beginPath();ctx.arc(a,b,BR*k,0,7);ctx.fill();
    if(L.d||G.edge){ctx.strokeStyle='rgba(0,0,0,.45)';ctx.lineWidth=.8*k;ctx.stroke()}
    // gold: a glint that sweeps across it
    if(L.shine&&!calm){const q=(performance.now()/1900)%1.7;if(q<1){ctx.save();ctx.beginPath();ctx.arc(a,b,BR*k,0,7);ctx.clip();const X=a+(q*3-1.5)*BR*k,s=ctx.createLinearGradient(X-4*k,b-2*k,X+4*k,b+2*k);s.addColorStop(0,'rgba(255,255,255,0)');s.addColorStop(.5,'rgba(255,255,255,.95)');s.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=s;ctx.fillRect(a-BR*k,b-BR*k,2*BR*k,2*BR*k);ctx.restore()}}
    ctx.globalAlpha=1};
  g.ps.forEach((p,k)=>{if(k!==g.seat&&!p.sunk&&!p.left)ball(p.x,p.y,k,.8)});
  if(!g.me.sunk)ball(g.me.x,g.me.y,g.seat,1);
  // the aiming line: straight, through walls, longer with more power
  if(aimNow){const [a,b]=P(g.me.x,g.me.y),L=(24+aimNow.p*190)*k,ca=Math.cos(aimNow.a),sa=Math.sin(aimNow.a);
    ctx.strokeStyle='rgba(255,255,255,.75)';ctx.lineWidth=3*dpr;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(a+ca*(BR+2)*k,b+sa*(BR+2)*k);ctx.lineTo(a+ca*L,b+sa*L);ctx.stroke();
    ctx.fillStyle=`hsl(${120-aimNow.p*120},85%,60%)`;ctx.beginPath();ctx.arc(a+ca*L,b+sa*L,4*dpr,0,7);ctx.fill()}}

// ---------- a round ----------
let g=null,aimNow=null,soloLen=9;
// ball colors by seat
const COLORS=['#d8d8d8','#ffd166','#7bdff2','#f497a9'];
// balls: only White is free; the rest come with achievements (UNLOCK in /ach.js). Online, a player on White gets their seat's color, and everyone sees each other's ball.
const BALLS=[{n:'White',c:'#d8d8d8'},{n:'Purple',c:'#9a55ea',d:'#5a249c'},{n:'Red',c:'#ee3f43',d:'#9c1519'},{n:'Green',c:'#7fe03a',d:'#3d9410'},{n:'Gold',c:'#ffc928',d:'#a86c00',shine:1}];
const GRASS=[{n:'Green',c:'#2f9e55',stripe:'rgba(255,255,255,.045)',sand:'#e6cf95'},{n:'Gold',c:'#dcae27',stripe:'rgba(255,248,200,.1)',sand:'#fbf3dc',edge:'#9a7a45',blade:['rgba(122,82,0,.34)','rgba(255,246,185,.5)']}];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const ACHU=kind=>window.ACH&&ACH.UNLOCK[kind];
const hasIt=(kind,i)=>i===0||!!(ACHU(kind)&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACHU(kind)[i]]);
let ballSaved=0,grassSaved=0;try{ballSaved=+localStorage.getItem('golf-ball')||0;grassSaved=+localStorage.getItem('golf-grass')||0}catch(e){}
const myBall=()=>BALLS[ballSaved]&&hasIt('ball',ballSaved)?ballSaved:0,myGrass=()=>GRASS[grassSaved]&&hasIt('grass',grassSaved)?grassSaved:0;
// two balls that look alike (the same pick, or gold beside the yellow seat) get a ring in their seat's color
function ballOf(k){const p=g.ps[k],b=p.ball||0;if(!b)return {c:COLORS[k]||COLORS[0]};
  const same=g.ps.some((o,j)=>j!==k&&!o.left&&(o.ball===b||(b===4&&!o.ball&&j===1)));return Object.assign({ring:same?COLORS[k]:null},BALLS[b])}
const dotOf=k=>{const L=ballOf(k);return (L.d?`radial-gradient(circle at 36% 30%,#fff,${L.c} 42%,${L.d})`:L.c)+(L.ring?`;box-shadow:0 0 0 2px ${L.ring}`:'')};
function paintLooks(){const b=myBall(),r=myGrass(),bs=BALLS.map((x,i)=>i).filter(i=>hasIt('ball',i)),rs=GRASS.map((x,i)=>i).filter(i=>hasIt('grass',i));
  $('ballpanel').hidden=bs.length<2;$('grasspanel').hidden=rs.length<2;
  $('ballpick').innerHTML=bs.map(i=>`<button type="button" role="radio" data-i="${i}" aria-checked="${i===b}"><i style="background:radial-gradient(circle at 36% 30%,#fff,${BALLS[i].c} ${i?42:100}%${i?','+BALLS[i].d:''})"></i><span>${BALLS[i].n}</span></button>`).join('');
  $('grasspick').innerHTML=rs.map(i=>`<button type="button" role="radio" data-i="${i}" aria-checked="${i===r}"><i style="background:repeating-linear-gradient(90deg,${GRASS[i].stripe} 0 12px,transparent 12px 24px),${GRASS[i].c}"></i><span>${GRASS[i].n}</span></button>`).join('')}
for(const [id,key] of [['ballpick','golf-ball'],['grasspick','golf-grass']])$(id).onclick=e=>{const b=e.target.closest('[data-i]');if(!b)return;const i=+b.dataset.i;if(id==='ballpick')ballSaved=i;else grassSaved=i;
  try{localStorage.setItem(key,i)}catch(x){}paintLooks();const n=$(id).querySelector(`[data-i="${i}"]`);if(n)n.focus()};
paintLooks();if(window.Acct&&Acct.on)Acct.on(()=>{paintLooks();if(g&&g.me)draw()});
// keeps the glint moving on a gold ball that's waiting
setInterval(()=>{if(!calm&&!document.hidden&&g&&g.me&&!g.busy&&!g.over&&g.ps.some(p=>p.ball===4&&!p.sunk&&!p.left))draw()},50);
// for achievements
function reach(k){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if(r[k])return;r[k]=1;Acct.best('golf',k,1)}
try{soloLen=+localStorage.getItem('golf-len')===18?18:9}catch(e){}
function paintSolo(){$('len9').setAttribute('aria-checked',soloLen===9?'true':'false');$('len18').setAttribute('aria-checked',soloLen===18?'true':'false');$('playsolo').textContent=`Play ${soloLen} holes`;
  let b=null;try{b=JSON.parse(localStorage.getItem('golf-best2-'+soloLen))}catch(e){}$('solobest').textContent=b?`Your best for ${soloLen} holes: ${b} strokes`:''}
for(const n of [9,18])$('len'+n).onclick=()=>{soloLen=n;try{localStorage.setItem('golf-len',n)}catch(e){}paintSolo()};
paintSolo();
$('sololb').onclick=()=>TimesLB.open('golf',soloLen===18?'h18':'h9');
function startSolo(){leaveLobby(false);saveName();g={mode:'solo',seat:0,round:1,ps:[{name:myName,av:null,wins:0,ball:myBall()}]};showGame();newRound()}
function startNet(j){const me=Math.max(0,j.seat);
  g={mode:'net',seat:me,tid:j.tid,round:1,ps:j.players.map((p,k)=>({name:k===me?myName:p.name,av:p.av,nc:p.nc,wins:0})),re:new Set()};
  g.ps[me].ball=myBall();g.link=netLink(j.tid);if(g.ps[me].ball)g.link.send({t:'look',b:g.ps[me].ball});showGame();newRound();golfTrack();blip(660,.12,'triangle')}
$('playsolo').onclick=startSolo;
function showGame(){$('menu').hidden=true;$('lobby').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('ppl').hidden=g.mode==='solo';size()}
function leaveGame(){if(window.Rejoin&&g&&g.mode==='net'){Rejoin.end();Rejoin.away(null)}if(g&&g.link){api('leave',{tid:g.tid}).catch(()=>{});g.link.close()}g=null;aimNow=null;toMenu()}
$('leave2').onclick=leaveGame;
const capOf=h=>g.mode==='solo'?10:h.par+3;
const active=()=>g.ps.map((p,k)=>k).filter(k=>!g.ps[k].left);
const nameOf=k=>k===g.seat?'You':g.ps[k].name;
function newRound(){
  // solo plays the course in order; online plays 5 random holes, picked the same way for everyone from the table id and round
  if(g.mode==='solo')g.order=[...Array(soloLen).keys()];else g.order=pickHoles(g.tid+':'+g.round,5);
  Object.assign(g,{hole:0,over:false,busy:false,re:new Set(),wet:false});
  g.ps.forEach(p=>{p.card=[];p.pending=null});
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('cardwrap').innerHTML='';
  startHole()}
function startHole(){const h=HOLES[g.order[g.hole]],sx=(h.start[0]+h.start[2])/2,sy=(h.start[1]+h.start[3])/2,n=g.ps.length;
  g.ps.forEach((p,k)=>{
    // spread the balls out a little across the starting box
    const x=Math.max(h.start[0]+BR,Math.min(h.start[2]-BR,sx+(k-(n-1)/2)*18));
    Object.assign(p,{x,y:sy,strokes:0,sunk:false,done:!!p.left});
    if(p.pending&&p.pending.h===g.hole)Object.assign(p,p.pending.s);p.pending=null});
  g.me=g.ps[g.seat];g.flagDown=false;g.closing=false;paint();draw();checkHole()}
// a tiny seeded shuffle, so everyone gets the same holes in the same order
function pickHoles(seed,n){let h=2166136261;for(const c of seed){h^=c.charCodeAt(0);h=Math.imul(h,16777619)>>>0}
  const rnd=()=>{h=(h+0x6D2B79F5)>>>0;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296};
  const a=[...HOLES.keys()];for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,n)}
function total(c){return c.reduce((a,b)=>a+(b||0),0)}
const scoreOf=p=>total(p.card)+(p.done?0:p.strokes);
function paintPlayers(){if(g.mode==='solo')return;
  $('ppl').innerHTML=g.ps.map((p,k)=>{const tag=p.left?'left':g.over?(p.wins?p.wins+(p.wins===1?' win':' wins'):''):p.done&&p.card.length===g.hole?(p.sunk?'in the cup':'done'):p.strokes?p.strokes+(p.strokes===1?' stroke':' strokes'):'';
    return `<div class="pp${k===g.seat?' me':''}${p.left?' gone':''}"><span class="ptop"><i style="background:${dotOf(k)}"></i><span class="nm"${window.Acct&&Acct.nameStyle?Acct.nameStyle(p):''}>${esc(nameOf(k))}</span></span><b>${scoreOf(p)}</b><small>${tag}</small></div>`}).join('')}
function paint(){const h=HOLES[g.order[g.hole]];
  $('holen').textContent=g.hole+1;$('holes').textContent=g.order.length;$('par').textContent=h.par;$('strokes').textContent=g.me.strokes;
  paintPlayers();
  const st=$('status');st.className='status';
  if(g.over)return;
  if(g.me.done){st.textContent=g.me.sunk?(g.me.strokes===1?'Hole in one!':g.me.strokes-h.par<0?'Under par!':'In the cup!'):'Out of strokes';
    const wait=active().filter(k=>!g.ps[k].done).map(k=>g.ps[k].name);
    $('substatus').textContent=wait.length?`Waiting for ${wait.length>2?wait.length+' players':wait.join(' and ')} to finish…`:''}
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
  if(g.mode==='net'){g.link.send({t:'move',r:g.round,m:{h:g.hole,a:s.a,p:s.p,fx:from.x,fy:from.y}});g.putt={h:g.hole,a:s.a,p:s.p,from};golfSave()}
  animate(r.frames,([x,y])=>{g.me.x=x;g.me.y=y},()=>puttDone(h,r,from))}
// where a putt ends up: the cup, the water (back where it was, plus a stroke) or somewhere on the green
function puttDone(h,r,from){{g.busy=false;g.putt=null;
    if(r.res==='water'){g.wet=true;g.me.strokes++;g.me.x=from.x;g.me.y=from.y;blip(160,.3,'sine',.06);toastMsg('Splash! One stroke penalty.')}
    if(r.res==='in'){if(g.me.strokes===1)reach('ace');if(r.bank)reach('bank');g.me.sunk=true;g.me.done=true;g.flagDown=true;blip(660,.12,'triangle',.08);setTimeout(()=>blip(990,.18,'triangle',.08),110)}
    else if(g.me.strokes>=capOf(h)){g.me.done=true;g.me.strokes=capOf(h)}
    if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{h:g.hole,st:{x:g.me.x,y:g.me.y,strokes:g.me.strokes,sunk:g.me.sunk,done:g.me.done}}});
    paint();draw();checkHole();golfSave()}}
function toastMsg(t){$('substatus').textContent=t}
// when everyone still playing is done with a hole, write the scores down and move on
function checkHole(){if(!g||g.over||g.closing||g.ps.some(p=>!p.done))return;g.closing=true;
  g.ps.forEach(p=>p.card.push(p.left?null:p.strokes));paintCard();paintPlayers();
  const gg=g;setTimeout(()=>{if(g!==gg)return;if(g.hole+1<g.order.length){g.hole++;startHole()}else finish()},1400)}
function paintCard(){const n=g.order.length,par=g.order.map(i=>HOLES[i].par);
  const cell=(v,p)=>v==null?'<td></td>':`<td class="${v<p?'under':v>p?'over':''}">${v}</td>`;
  // a compact scorecard, nine holes per table
  let h='';for(let s=0;s<n;s+=9){const idx=[...Array(Math.min(9,n-s)).keys()].map(i=>i+s);
    h+=`<table class="card"><tr><th>Hole</th>${idx.map(i=>`<th>${i+1}</th>`).join('')}</tr><tr><th>Par</th>${idx.map(i=>`<td>${par[i]}</td>`).join('')}</tr>`+
      g.ps.map((p,k)=>`<tr><th>${esc(k===g.seat?'You':p.name.split(' ')[0])}</th>${idx.map(i=>cell(p.card[i],par[i])).join('')}</tr>`).join('')+'</table>'}
  $('cardwrap').innerHTML=h}
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function finish(){g.over=true;const me=total(g.me.card),par=g.order.reduce((a,i)=>a+HOLES[i].par,0),st=$('status');
  $('actions').hidden=false;
  if(g.mode==='solo'){const d=me-par;st.textContent=`${me} strokes`;st.className='status win';
    let best=null;try{best=JSON.parse(localStorage.getItem('golf-best2-'+g.order.length))}catch(e){}const isBest=!best||me<best;if(isBest)try{localStorage.setItem('golf-best2-'+g.order.length,me)}catch(e){}
    $('substatus').textContent=(d===0?'Even par':d<0?`${-d} under par`:`${d} over par`)+(isBest?' · New personal best!':` · Your best: ${best}`);
    if(window.Acct&&Acct.profile){TimesLB.submit('golf',g.order.length===18?'h18':'h9',me).then(r=>{if(r&&r.rank)$('sub').textContent=`#${r.rank} on the ${g.order.length}-hole leaderboard`})}
    else $('sub').textContent='Sign in on the home screen to get on the leaderboard.';
    if(g.order.length===18&&!g.wet)reach('dry');
    if(window.Acct){Acct.best('golf','h'+g.order.length+'v2',me,true);Acct.record('golf','solo','p')}return}
  // fewest strokes among the players still here wins; a shared lowest score is a tie
  const here=active(),tot=k=>total(g.ps[k].card),best=Math.min(...here.map(tot)),top=here.filter(k=>tot(k)===best),win=top.length===1?top[0]:-1;
  const r=win===g.seat?'w':top.includes(g.seat)?'d':'l';
  if(window.Acct)Acct.record('golf','online',r);
  if(win>=0)g.ps[win].wins++;
  if(r==='w'){st.textContent='You win!';st.className='status win';blip(660,.15,'triangle',.08)}
  else if(r==='d'){st.textContent='Tie!'}
  else{st.textContent=(win>=0?g.ps[win].name+' wins':top.map(k=>g.ps[k].name).join(' and ')+' tie');st.className='status lose'}
  $('substatus').textContent=here.slice().sort((a,b)=>tot(a)-tot(b)).map(k=>`${nameOf(k)} ${tot(k)}`).join(' · ');
  // ratings: everyone signed in reports the winner; the server rates it once two players agree
  if(win>=0&&here.length>=2&&window.Acct&&Acct.signedIn){const rd=g.round,tid=g.tid;Acct.token().then(t=>{if(t)api('result',{tid,round:rd,winner:win,token:t}).catch(()=>{})})}
  paintPlayers();tryRematch()}
$('again').onclick=()=>{if(!g)return;if(g.mode!=='net'){g.round++;newRound();return}
  g.re.add(g.seat);g.link.send({t:'rematch',r:g.round});$('again').disabled=true;tryRematch()};
function tryRematch(){if(!g||!g.over||g.mode!=='net')return;const here=active();
  if(here.length<2){$('again').disabled=true;$('sub').textContent='Everyone else has left.';return}
  if(here.every(k=>g.re.has(k))){g.round++;newRound();return}
  const want=here.filter(k=>k!==g.seat&&g.re.has(k)).map(k=>g.ps[k].name),wait=here.filter(k=>!g.re.has(k)&&k!==g.seat).map(k=>g.ps[k].name);
  $('sub').textContent=g.re.has(g.seat)?`Waiting for ${wait.join(' and ')}…`:want.length?`${want.join(' and ')} ${want.length>1?'want':'wants'} a rematch!`:''}
// ---------- the other players ----------
function onNet(e){if(!g||g.mode!=='net')return;const k=e.from,m=e.m||{},p=g.ps[k];if(!p||k===g.seat)return;
  if(m.t==='left'){dropPlayer(k);return}
  if(m.t==='drop'){if(m.k===g.seat)awayTooLong();else dropPlayer(m.k);return}
  if(p.left)return;
  if(m.t==='look'){if(BALLS[m.b]){p.ball=m.b;paintPlayers();draw()}return}
  if(m.t==='move'&&m.r===g.round&&m.m){const v=m.m;
    if(v.st){const s={x:+v.st.x,y:+v.st.y,strokes:+v.st.strokes|0,sunk:!!v.st.sunk,done:!!v.st.done};
      if(v.h===g.hole){Object.assign(p,s);p.anim=null;paint();draw();checkHole()}else if(v.h>g.hole)p.pending={h:v.h,s};return}
    // their putt: play it out here so you can watch, then the final spot arrives
    if(v.h===g.hole&&Number.isFinite(v.a)&&v.p>0&&v.p<=1){const h=HOLES[g.order[g.hole]];p.x=+v.fx;p.y=+v.fy;p.strokes++;paintPlayers();const r=putt(h,p.x,p.y,v.a,v.p,true),tok={};p.anim=tok;
      animate(r.frames,([x,y])=>{if(p.anim===tok){p.x=x;p.y=y}},()=>{})}}
  else if(m.t==='rematch'&&m.r===g.round){g.re.add(k);tryRematch()}}
function dropPlayer(k){const p=g&&g.ps[k];if(!p||p.left||k===g.seat)return;p.left=true;p.done=true;
  if(!g.over){const here=active();
    if(here.length<2){g.over=true;if(window.Acct)Acct.record('golf','online','w');g.me.wins++;const st=$('status');st.textContent=(g.ps.length>2?'Everyone else left':p.name+' left')+': you win';st.className='status win';
      $('substatus').textContent='';$('actions').hidden=false;paintPlayers();tryRematch();return}
    toastMsg(p.name+' left the game.');paint();draw();checkHole()}
  else{paintPlayers();tryRematch()}}
// someone who goes quiet gets the grace period (2 minutes) to come back, with a countdown for everyone else; after that they've left
setInterval(()=>{if(!g||g.mode!=='net'||!g.link||g.gone)return;if(g.link.gone){for(const k of active())if(k!==g.seat)dropPlayer(k);if(window.Rejoin)Rejoin.away(null);return}
  let who=null;
  (g.link.ages||[]).forEach((ms,k)=>{if(k===g.seat||ms==null||!g.ps[k]||g.ps[k].left)return;
    if(ms>GRACE){g.link.send({t:'drop',k});dropPlayer(k)}else if(ms>15000&&!who)who={name:g.ps[k].name,left:GRACE-ms}});
  if(window.Rejoin)Rejoin.away(who&&!g.over?who.name:null,who&&who.left)},1000);
// you were gone longer than the grace period and the others carried on without you
function awayTooLong(){if(!g||g.gone)return;g.gone=true;g.over=true;if(window.Rejoin){Rejoin.end();Rejoin.away(null)}g.link.close();
  const st=$('status');st.textContent='You were away too long';st.className='status lose';$('substatus').textContent='The others carried on without you.';
  $('actions').hidden=false;$('again').disabled=true;$('sub').textContent=''}

// ---------- rejoin (see /rejoin.js) ----------
// Each player keeps their own ball, so the page saves the whole game with how far into the table's log it has read.
function golfSave(){if(!window.Rejoin||!g||g.mode!=='net'||!g.link||g.gone)return;
  const q=id=>document.getElementById(id);
  const st={tid:g.tid,seat:g.seat,round:g.round,order:g.order,hole:g.hole,over:g.over,closing:g.closing,flagDown:g.flagDown,re:[...(g.re||[])],putt:g.putt||null,
    ps:g.ps.map(p=>{const o=Object.assign({},p);delete o.anim;return o}),cur:g.link.cur,
    ui:{st:q('status').textContent,stc:q('status').className,ss:q('substatus').textContent,sub:q('sub').textContent,act:!q('actions').hidden,ad:q('again').disabled,card:q('cardwrap').innerHTML}};
  Rejoin.save(JSON.parse(JSON.stringify(st)))}
// local tests only
if(location.hostname==='localhost'&&/[?&]rjtest/.test(location.search))window.__golf={get g(){return g},myPutt:s=>myPutt(s),putt,HOLES,draw};
setInterval(golfSave,2000);addEventListener('pagehide',golfSave);document.addEventListener('visibilitychange',()=>{if(document.hidden)golfSave()});
function golfTrack(){if(window.Rejoin)Rejoin.track({game:'golf',page:location.pathname,title:'Mini Golf',mid:g.tid,pid:PID,seat:g.seat,
  oppName:(g.ps.find((p,k)=>k!==g.seat)||{}).name||'your friends',myName,grace:GRACE})}
// the back arrow during an online game asks first; leaving tells the table
document.querySelector('header a.iconbtn[href="/"]').addEventListener('click',async e=>{
  if(!g||g.mode!=='net'||!g.link)return;e.preventDefault();
  if(!g.over&&!g.gone&&active().length>1&&window.Rejoin&&!(await Rejoin.confirmLeave()))return;
  leaveGame();location.href='/'});
// opening the page with a game still going: straight back in
(()=>{if(!window.Rejoin)return;const R=Rejoin.load('golf');
  if(!R){if(Rejoin.expired)note('Your last game ended while you were away.');return}
  const S=R.state;PID=R.pid;try{sessionStorage.setItem('c4-pid',PID)}catch(e){}if(R.myName)myName=R.myName;
  g={mode:'net',seat:S.seat,tid:S.tid,round:S.round,order:S.order,hole:S.hole,over:S.over,closing:false,flagDown:S.flagDown,busy:false,re:new Set(S.re),ps:S.ps};
  g.me=g.ps[g.seat];showGame();golfTrack();
  const u=S.ui;$('status').textContent=u.st;$('status').className=u.stc;$('substatus').textContent=u.ss;$('sub').textContent=u.sub;$('actions').hidden=!u.act;$('again').disabled=u.ad;$('cardwrap').innerHTML=u.card;
  g.link=netLink(S.tid,S.cur);
  const h=HOLES[g.order[g.hole]];
  // a putt that was rolling when the page closed: finish it straight away
  if(S.putt&&S.putt.h===g.hole&&!g.over){const r=putt(h,S.putt.from.x,S.putt.from.y,S.putt.a,S.putt.p,true),f=r.frames[r.frames.length-1];if(f){g.me.x=f[0];g.me.y=f[1]}puttDone(h,r,S.putt.from)}
  // the hole had just finished: move on to the next one
  else if(S.closing&&!g.over){if(g.hole+1<g.order.length){g.hole++;startHole()}else finish()}
  else{if(!g.over)paint();paintPlayers();draw();checkHole()}})();
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><path d="M14 54V20L26 8H50V54Z" fill="#2f9e55" stroke="#f4f4f0" stroke-width="3" stroke-linejoin="round"/><circle cx="38" cy="22" r="4" fill="#101010"/><path d="M38 22V8" stroke="#ddd" stroke-width="1.6"/><path d="M38 8L46 10.5L38 13Z" fill="#e5484d"/><circle cx="26" cy="44" r="3.4" fill="#fff"/><path d="M27 41L35 27" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/></svg>'''

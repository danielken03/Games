CSS = r'''/* game */
.players{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;margin:2px 0 16px}
.pl{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:16px;background:var(--surface);border:2px solid var(--line);min-width:0;transition:border-color .2s,background .2s}
.pl.r{flex-direction:row-reverse;text-align:right}
.pl .mk{width:14px;height:14px;border-radius:50%;flex:none}
.pl .nm{font-weight:700;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pl .sc{font-family:var(--display);font-weight:800;font-size:1.5rem;margin-left:auto}
.pl.r .sc{margin-left:0;margin-right:auto}
.pl .who{min-width:0}
.pl small{display:block;color:var(--faint);font-size:.72rem;font-weight:600}
.pl.turn{border-color:var(--accent);background:var(--surface2)}
.vs{color:var(--faint);font-weight:700;font-size:.8rem}
.status{text-align:center;font-family:var(--display);font-weight:800;font-size:1.5rem;margin:0 0 12px;min-height:1.3em}
.status.win{color:var(--online)}.status.lose{color:var(--danger)}
.boardwrap{width:min(100%,420px);aspect-ratio:1;margin:0 auto;background:var(--surface);border:1px solid var(--line);border-radius:22px}
.boardwrap svg{width:100%;height:100%;display:block;touch-action:manipulation}
.dot{fill:#e9e6df}
.slot{stroke:#2f2f2f;stroke-width:4;stroke-linecap:round;stroke-dasharray:2 9}
.hit{fill:transparent;cursor:pointer;outline:none}
.hit:focus-visible+.preview,.mine .hitg:hover .preview{opacity:.5}
.preview{stroke-width:7;stroke-linecap:round;opacity:0;transition:opacity .1s;pointer-events:none}
.ln{stroke-width:7;stroke-linecap:round;stroke-dasharray:100;stroke-dashoffset:100;animation:draw .26s ease-out forwards}
.ln.last{filter:drop-shadow(0 0 5px currentColor)}
.box{opacity:0;animation:fill .35s ease-out .18s forwards;transform-box:fill-box;transform-origin:center}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fill{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:scale(1)}}
.actions{display:flex;gap:10px;margin-top:18px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}

'''
GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players">
      <div class="pl" id="plme"><span class="mk" id="mkme"></span><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><span class="mk" id="mkopp"></span><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <p class="status" id="status" aria-live="polite">Your turn</p>
    <div class="boardwrap"><svg id="board" viewBox="0 0 420 420" role="group" aria-label="Board"></svg></div>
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
  <ul>
    <li>Take turns drawing a line between two dots that sit next to each other.</li>
    <li>Draw the fourth side of a box and it's yours. Claiming a box gives you another turn.</li>
    <li>When every line is drawn, whoever owns the most boxes wins.</li>
    <li>Careful: drawing the third side of a box hands it to your opponent.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''
GAME_JS = r'''// ---------- the game ----------
// 7 x 7 dots make 6 x 6 boxes. The first HL lines are horizontal (row r, col c -> r*N+c),
// the rest are vertical (row r, col c -> HL+r*(N+1)+c).
const N=6,M=30,S=(420-2*M)/N,HL=N*(N+1),NL=2*HL,NB=N*N,COL={A:'#ff7a9a',B:'#5ac8ff'};
const ends=l=>{if(l<HL){const r=l/N|0,c=l%N;return [[c,r],[c+1,r]]}const v=l-HL,r=v/(N+1)|0,c=v%(N+1);return [[c,r],[c,r+1]]};   // [col,row] of each dot
const boxSides=k=>{const r=k/N|0,c=k%N;return [r*N+c,(r+1)*N+c,HL+r*(N+1)+c,HL+r*(N+1)+c+1]};
const lineBoxes=Array.from({length:NL},()=>[]);for(let k=0;k<NB;k++)for(const l of boxSides(k))lineBoxes[l].push(k);
const P=v=>M+v*S;
let g=null;   // {mode,level,link,seat,oppName,round,lines,boxes,turn,me,over,wins:{me,opp},last,myRe,oppRe,oppLeft}
const board=$('board');
function drawBoard(){
  let h='<g id="boxes"></g><g id="slots">';
  for(let l=0;l<NL;l++){const [[x1,y1],[x2,y2]]=ends(l);h+=`<line class="slot" x1="${P(x1)}" y1="${P(y1)}" x2="${P(x2)}" y2="${P(y2)}"/>`}
  h+='</g><g id="lines"></g><g id="hits">';
  for(let l=0;l<NL;l++){const [[x1,y1],[x2,y2]]=ends(l),hz=y1===y2,cx=(P(x1)+P(x2))/2,cy=(P(y1)+P(y2))/2;
    const w=hz?S-12:30,hh=hz?30:S-12,a1=`${hz?'Horizontal':'Vertical'} line, row ${y1+1}, column ${x1+1}`;
    h+=`<g class="hitg" data-l="${l}"><rect class="hit" tabindex="-1" role="button" aria-label="${a1}" data-l="${l}" x="${cx-w/2}" y="${cy-hh/2}" width="${w}" height="${hh}" rx="10"/>`+
       `<line class="preview" x1="${P(x1)}" y1="${P(y1)}" x2="${P(x2)}" y2="${P(y2)}"/></g>`}
  h+='</g><g id="dots">';
  for(let r=0;r<=N;r++)for(let c=0;c<=N;c++)h+=`<circle class="dot" cx="${P(c)}" cy="${P(r)}" r="6"/>`;
  board.innerHTML=h+'</g>'}
drawBoard();
board.addEventListener('click',e=>{const t=e.target.closest('[data-l]');if(t)tap(+t.dataset.l)});
board.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.dataset&&e.target.dataset.l!=null){e.preventDefault();tap(+e.target.dataset.l)}});
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;if(window.Acct)Acct.match(API,j.mid);g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();rjTrack(j);blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net')}}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave2').onclick=leaveGame;
// player A always moves first; online, seat a is A in odd rounds; against a bot you're A in odd rounds
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'A':'B'):((g.seat==='a')===aFirst?'A':'B');
  g.lines=Array(NL).fill('');g.boxes=Array(NB).fill('');g.turn='A';g.over=false;g.myRe=false;g.oppRe=false;g.last=-1;
  $('mkme').style.background=COL[g.me];$('mkopp').style.background=COL[g.me==='A'?'B':'A'];
  for(const id of ['lines','boxes'])$(id).innerHTML='';
  board.querySelectorAll('.preview').forEach(p=>p.style.stroke=COL[g.me]);
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;
  render();if(g.mode==='bot'&&g.turn!==g.me)botMove()}
const count=w=>g.boxes.filter(b=>b===w).length;
function render(){
  const mine=!g.over&&g.turn===g.me,opp=g.me==='A'?'B':'A';
  board.classList.toggle('mine',mine);
  board.querySelectorAll('.hitg').forEach(el=>{const l=+el.dataset.l,free=!g.lines[l];el.style.display=free?'':'none';el.firstChild.setAttribute('tabindex',mine&&free?'0':'-1')});
  $('scme').textContent=count(g.me);$('scopp').textContent=count(opp);
  $('smme').textContent=g.wins.me?g.wins.me+(g.wins.me===1?' win':' wins'):(g.me==='A'?'goes first':'');
  $('smopp').textContent=g.wins.opp?g.wins.opp+(g.wins.opp===1?' win':' wins'):(opp==='A'?'goes first':'');
  $('plme').classList.toggle('turn',mine);$('plopp').classList.toggle('turn',!g.over&&!mine);
  const st=$('status');st.className='status';
  if(!g.over)st.textContent=mine?'Your turn':(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn")}
function place(l,who){
  if(g.over||g.lines[l]||g.turn!==who)return false;
  g.lines[l]=who;const [[x1,y1],[x2,y2]]=ends(l);
  board.querySelectorAll('#lines .last').forEach(e=>e.classList.remove('last'));
  $('lines').insertAdjacentHTML('beforeend',`<line class="ln last" pathLength="100" x1="${P(x1)}" y1="${P(y1)}" x2="${P(x2)}" y2="${P(y2)}" stroke="${COL[who]}" style="color:${COL[who]}"/>`);
  let got=0;
  for(const k of lineBoxes[l])if(!g.boxes[k]&&boxSides(k).every(s=>g.lines[s])){g.boxes[k]=who;got++;
    const r=k/N|0,c=k%N;$('boxes').insertAdjacentHTML('beforeend',`<rect class="box" x="${P(c)+7}" y="${P(r)+7}" width="${S-14}" height="${S-14}" rx="9" fill="${COL[who]}" fill-opacity=".26" stroke="${COL[who]}" stroke-opacity=".5" stroke-width="2"/>`)}
  blip(got?700:(who===g.me?520:400),got?.14:.07,'triangle',.06);
  if(!got)g.turn=who==='A'?'B':'A';   // claiming a box earns another turn
  if(g.boxes.every(Boolean))endRound();
  render();return true}
function tap(l){if(!g||g.over||g.turn!==g.me||g.lines[l])return;
  if(place(l,g.me)&&g.mode==='net')g.link.send({t:'move',r:g.round,i:l});
  if(g.mode==='bot'&&!g.over&&g.turn!==g.me)botMove()}
function endRound(){
  g.over=true;const me=count(g.me),opp=NB-me,st=$('status');
  if(window.Acct)Acct.record('dab',g.mode==='bot'?'bot_'+g.level:'online',me===opp?'d':me>opp?'w':'l');
  if(me===opp){st.textContent=`Draw, ${me} to ${opp}`;blip(330,.25)}
  else if(me>opp){g.wins.me++;st.textContent=`You win, ${me} to ${opp}!`;st.classList.add('win');blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot wins, ':g.oppName+' wins, ')+`${opp} to ${me}`;st.classList.add('lose');blip(200,.4,'sawtooth',.06)}
  $('actions').hidden=false;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}
  setTimeout(()=>{if(g&&g.over)$('again').focus()},50)}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round&&Number.isInteger(m.i)&&m.i>=0&&m.i<NL)place(m.i,g.me==='A'?'B':'A');
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';render();$('actions').hidden=false;}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
// rejoin: every line and box redrawn as it was
function gameSnap(){if(!g)return null;return {round:g.round,wins:g.wins,me:g.me,lines:g.lines,boxes:g.boxes,turn:g.turn,over:g.over,myRe:g.myRe,oppRe:g.oppRe,oppLeft:!!g.oppLeft,last:g.last,ui:uiSnap()}}
function gameRestore(o){const ui=o.ui;Object.assign(g,o);delete g.ui;
  $('mkme').style.background=COL[g.me];$('mkopp').style.background=COL[g.me==='A'?'B':'A'];
  board.querySelectorAll('.preview').forEach(p=>p.style.stroke=COL[g.me]);
  $('lines').innerHTML=g.lines.map((w,l)=>{if(!w)return '';const [[x1,y1],[x2,y2]]=ends(l);return `<line class="ln" pathLength="100" x1="${P(x1)}" y1="${P(y1)}" x2="${P(x2)}" y2="${P(y2)}" stroke="${COL[w]}" style="color:${COL[w]};animation:none;stroke-dashoffset:0"/>`}).join('');
  $('boxes').innerHTML=g.boxes.map((w,k)=>{if(!w)return '';const r=k/N|0,c=k%N;return `<rect class="box" x="${P(c)+7}" y="${P(r)+7}" width="${S-14}" height="${S-14}" rx="9" fill="${COL[w]}" fill-opacity=".26" stroke="${COL[w]}" stroke-opacity=".5" stroke-width="2"/>`}).join('');
  render();uiRestore(ui)}
function gameReplayOwn(m){if(m.t==='move'&&m.r===g.round)place(m.i,g.me);else if(m.t==='rematch')rjRematch(m)}

// ---------- bots ----------
// Easy draws lines almost at random. Normal grabs free boxes and usually avoids drawing a box's third side.
// Hard always does both, and when it has to give something away it gives away as little as it can, with the odd slip.
let botTimer=null;
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over)return;const bm=g.me==='A'?'B':'A';
  if(place(pick(g.lines,bm,g.level),bm)&&!g.over&&g.turn===bm)botMove()},420+Math.random()*380)}
const sides=(L,k)=>boxSides(k).filter(s=>L[s]).length;
const completes=(L,l)=>lineBoxes[l].some(k=>sides(L,k)===3);
const gives=(L,l)=>lineBoxes[l].some(k=>sides(L,k)===2);   // drawing l would leave a box with 3 sides
// how many boxes the opponent could grab in a row after we draw l
function giveaway(L,l){const T=L.slice();T[l]='x';let n=0;for(;;){const f=T.findIndex((v,i)=>!v&&completes(T,i));if(f<0)return n;
  for(const k of lineBoxes[f])if(sides(T,k)===3)n++;T[f]='x'}}
function pick(L,who,level){
  const free=L.map((v,i)=>v?-1:i).filter(i=>i>=0),rand=a=>a[Math.random()*a.length|0];
  const take=free.filter(l=>completes(L,l));
  if(level==='easy'){if(take.length&&Math.random()<.5)return rand(take);return rand(free)}
  if(take.length)return rand(take);
  const safe=free.filter(l=>!gives(L,l));
  if(level==='normal')return safe.length&&Math.random()<.75?rand(safe):rand(free);
  if(safe.length)return Math.random()<.05?rand(free):rand(safe);
  let best=free[0],bn=1e9;for(const l of free){const n=giveaway(L,l)+Math.random()*.5;if(n<bn){bn=n;best=l}}return best}

// rejoin and bot refresh: let the bot move if it's its turn
function botKick(){if(!g.over&&g.turn!==g.me)botMove()}
'''

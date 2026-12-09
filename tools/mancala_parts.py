CSS = r'''/* game */
.players{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;margin:2px 0 16px}
.pl{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:16px;background:var(--surface);border:2px solid var(--line);min-width:0;transition:border-color .2s,background .2s}
.pl.r{flex-direction:row-reverse;text-align:right}
.pl .nm{font-weight:700;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pl .sc{font-family:var(--display);font-weight:800;font-size:1.5rem;margin-left:auto}
.pl.r .sc{margin-left:0;margin-right:auto}
.pl .who{min-width:0}
.pl small{display:block;color:var(--faint);font-size:.72rem;font-weight:600}
.pl.turn{border-color:var(--accent);background:var(--surface2)}
.vs{color:var(--faint);font-weight:700;font-size:.8rem}
.status{text-align:center;font-family:var(--display);font-weight:800;font-size:1.5rem;margin:0 0 14px;min-height:1.3em}
.status.win{color:var(--online)}.status.lose{color:var(--danger)}
.wood{position:relative;display:grid;grid-template-columns:.85fr repeat(6,1fr) .85fr;grid-template-rows:auto auto;gap:6px;padding:20px 8px;border-radius:26px;
  background:repeating-linear-gradient(91deg,rgba(60,30,10,.10) 0 2px,transparent 2px 7px,rgba(255,220,170,.05) 7px 8px,transparent 8px 13px),linear-gradient(180deg,#a8713f,#8a5529 55%,#7a4a23);
  box-shadow:inset 0 2px 0 rgba(255,230,190,.25),inset 0 -3px 0 rgba(0,0,0,.25),0 14px 34px rgba(0,0,0,.55)}
.pit{position:relative;border:0;padding:0;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 50% 38%,#4b2c14,#2b1708 75%);box-shadow:inset 0 4px 8px rgba(0,0,0,.65),0 1px 0 rgba(255,225,180,.18);cursor:default;transition:box-shadow .15s,transform .15s}
.pit.store{grid-row:1/span 2;aspect-ratio:auto;border-radius:999px}
.pit.can{cursor:pointer;box-shadow:inset 0 4px 8px rgba(0,0,0,.65),0 0 0 3px rgba(255,209,102,.55)}
.pit.can:hover{transform:translateY(-1px);box-shadow:inset 0 4px 8px rgba(0,0,0,.65),0 0 0 3px var(--accent)}
.pit.hl{box-shadow:inset 0 4px 8px rgba(0,0,0,.65),0 0 0 3px #fff}
.pit.cap{box-shadow:inset 0 4px 8px rgba(0,0,0,.65),0 0 0 3px #ff6b6b}
.stones{position:absolute;inset:0;pointer-events:none}
.mb{position:absolute;width:30%;aspect-ratio:1;border-radius:50%;transform:translate(-50%,-50%);box-shadow:0 1px 2px rgba(0,0,0,.6)}
.store .mb{width:40%}
.n{position:absolute;left:50%;transform:translateX(-50%);font-weight:800;font-size:.72rem;color:#f6e3c7;text-shadow:0 1px 2px #000;pointer-events:none}
.top .n{top:-17px}.bot .n{bottom:-17px}.n{font-size:.78rem}.store .n{top:7px;font-size:1rem;font-family:var(--display)}
.wood .lab{position:absolute;font-size:.62rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:rgba(255,235,205,.55)}
.actions{display:flex;gap:10px;margin-top:22px}
.actions .btn{flex:1}
.sub{text-align:center;color:var(--muted);font-size:.85rem;margin:10px 0 0;min-height:1.2em}
.hint{text-align:center;color:var(--faint);font-size:.8rem;margin:16px 0 0}

'''
GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players">
      <div class="pl" id="plme"><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><div class="who"><div class="nm" id="nmopp">Bot</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <p class="status" id="status" aria-live="polite">Your turn</p>
    <div class="wood" id="board" role="group" aria-label="Mancala board"></div>
    <p class="hint">Your pits are along the bottom. Your store is on the right.</p>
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
    <li>Tap one of your pits (bottom row). Its stones are dropped one at a time into the next pits, going counterclockwise into your store on the right, then along your opponent's side. You skip their store.</li>
    <li>If your last stone lands in your store, you go again.</li>
    <li>If your last stone lands in an empty pit on your side, you capture it plus every stone in the pit straight across.</li>
    <li>When one side runs out of stones, the other player keeps what's left on their side. Most stones in your store wins.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''
GAME_JS = r'''// ---------- the game ----------
// Kalah rules. Pits 0-5 are player A's (store 6), pits 7-12 are player B's (store 13).
// You always see your own pits along the bottom with your store on the right.
const SEEDS=4,MARBLE=['#7fd1c4','#f2a65a','#e56b8b','#8fb4ff','#c4e17f','#d9a7f5','#f5d76e','#9be3f0'];
const storeOf=w=>w==='A'?6:13,ownPit=(w,p)=>w==='A'?p>=0&&p<=5:p>=7&&p<=12,other=w=>w==='A'?'B':'A';
function play(board,i,who){
  const b=board.slice();let n=b[i],p=i;b[i]=0;const skip=storeOf(other(who)),path=[];
  while(n>0){p=(p+1)%14;if(p===skip)continue;b[p]++;n--;path.push(p)}
  const extra=p===storeOf(who);let cap=null;
  if(!extra&&ownPit(who,p)&&b[p]===1&&b[12-p]>0){cap={at:p,from:12-p};b[storeOf(who)]+=b[12-p]+1;b[p]=0;b[12-p]=0}
  const sa=b.slice(0,6).reduce((t,c)=>t+c,0),sb=b.slice(7,13).reduce((t,c)=>t+c,0);let over=false;
  if(sa===0||sb===0){b[6]+=sa;b[13]+=sb;for(let k=0;k<13;k++)if(k!==6)b[k]=0;over=true}
  return {b,extra,cap,path,over}}
const legal=(b,w)=>[0,1,2,3,4,5].map(k=>w==='A'?k:k+7).filter(p=>b[p]>0);
let g=null;
const boardEl=$('board');
function startBot(){stopWaiting(true);saveName();g={mode:'bot',level:botLevel,oppName:BOTN[botLevel]+' bot',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();blip(660,.12,'triangle')}
$('playbot').onclick=startBot;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}clearTimeout(botTimer);g=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');hello()}
$('leave').onclick=leaveGame;$('leave2').onclick=leaveGame;
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'A':'B'):((g.seat==='a')===aFirst?'A':'B');
  g.b=Array(14).fill(SEEDS);g.b[6]=0;g.b[13]=0;g.turn='A';g.over=false;g.busy=false;g.myRe=false;g.oppRe=false;
  buildBoard();$('actions').hidden=true;$('playactions').hidden=false;$('sub').textContent='';$('again').disabled=false;
  render();if(g.mode==='bot'&&g.turn!==g.me)botMove()}
// board layout from my side: their store, their pits right-to-left on top; my pits left-to-right on the bottom, my store
function buildBoard(){
  const me=g.me,mine=me==='A'?[0,1,2,3,4,5]:[7,8,9,10,11,12],theirs=mine.map(p=>12-p);
  let h=`<button class="pit store" data-p="${storeOf(other(me))}" style="grid-column:1" aria-label="${g.oppName}'s store" disabled><span class="stones"></span><span class="n"></span></button>`;
  theirs.forEach((p,k)=>h+=`<button class="pit top" data-p="${p}" style="grid-column:${k+2};grid-row:1" disabled><span class="stones"></span><span class="n"></span></button>`);
  h+=`<button class="pit store" data-p="${storeOf(me)}" style="grid-column:8" aria-label="Your store" disabled><span class="stones"></span><span class="n"></span></button>`;
  mine.forEach((p,k)=>h+=`<button class="pit bot" data-p="${p}" style="grid-column:${k+2};grid-row:2"><span class="stones"></span><span class="n"></span></button>`);
  boardEl.innerHTML=h;
  for(const b of boardEl.querySelectorAll('.pit.bot'))b.onclick=()=>tap(+b.dataset.p)}
// marbles sit in a loose spiral; each one keeps the same spot and colour so a pit doesn't jump around as it fills
function marbles(n,store){let h='';const max=store?36:20;for(let k=0;k<Math.min(n,max);k++){const a=k*2.39996,r=Math.min(store?38:30,Math.sqrt(k)*(store?7:9.5)),
  x=50+Math.cos(a)*r*(store?.55:1),y=(store?58:50)+Math.sin(a)*r*(store?.95:1);
  const c=MARBLE[(k*5+3)%MARBLE.length];h+=`<i class="mb" style="left:${x}%;top:${y}%;background:radial-gradient(circle at 35% 30%,#fff9 0 14%,${c} 46%,#0005 100%)"></i>`}return h}
function render(hl,cap){
  const my=!g.over&&!g.busy&&g.turn===g.me;
  for(const el of boardEl.children){const p=+el.dataset.p,n=g.b[p],st=el.classList.contains('store');
    if(el.dataset.c!==String(n)){el.querySelector('.stones').innerHTML=marbles(n,st);el.dataset.c=n}
    el.querySelector('.n').textContent=n;
    el.classList.toggle('hl',p===hl);el.classList.toggle('cap',!!cap&&(p===cap.at||p===cap.from));
    if(!st){const can=my&&ownPit(g.me,p)&&n>0;el.classList.toggle('can',can);el.disabled=!can;
      el.setAttribute('aria-label',`${ownPit(g.me,p)?'Your':'Their'} pit, ${n} stone${n===1?'':'s'}`)}}
  $('scme').textContent=g.b[storeOf(g.me)];$('scopp').textContent=g.b[storeOf(other(g.me))];
  $('smme').textContent=g.wins.me?g.wins.me+(g.wins.me===1?' win':' wins'):(g.me==='A'?'goes first':'');
  $('smopp').textContent=g.wins.opp?g.wins.opp+(g.wins.opp===1?' win':' wins'):(g.me==='B'?'goes first':'');
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  const st=$('status');st.className='status';
  if(!g.over&&!g.busy)st.textContent=g.turn===g.me?'Your turn':(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn")}
// drop the stones one at a time so you can follow the move
function move(i,who){
  if(g.over||g.busy||g.turn!==who||!ownPit(who,i)||!g.b[i])return false;
  const r=play(g.b,i,who),gg=g;g.busy=true;const b=g.b.slice();b[i]=0;let k=0;
  const step=()=>{if(g!==gg)return;
    if(k<r.path.length){const p=r.path[k++];b[p]++;g.b=b.slice();render(p);blip(380+p*14,.05,'sine',.05);setTimeout(step,k<4?170:120);return}
    g.b=r.b;g.busy=false;
    if(r.cap){render(null,r.cap);blip(700,.16,'triangle',.08);setTimeout(()=>{if(g===gg)render()},700)}
    if(r.over){endRound();return}
    if(!r.extra)g.turn=other(who);else blip(820,.1,'triangle',.06);
    render(null,r.cap);
    if(g.mode==='bot'&&g.turn!==g.me)botMove()};
  step();return true}
function tap(i){if(!g||g.over||g.busy||g.turn!==g.me)return;
  if(move(i,g.me)&&g.mode==='net')g.link.send({t:'move',r:g.round,i})}
function endRound(){
  g.over=true;render();const me=g.b[storeOf(g.me)],opp=g.b[storeOf(other(g.me))],st=$('status');
  if(me===opp)st.textContent=`Draw, ${me} to ${opp}`;
  else if(me>opp){g.wins.me++;st.textContent=`You win, ${me} to ${opp}!`;st.className='status win';blip(660,.15,'triangle',.08);setTimeout(()=>blip(990,.22,'triangle',.08),130)}
  else{g.wins.opp++;st.textContent=(g.mode==='bot'?'The bot wins, ':g.oppName+' wins, ')+`${opp} to ${me}`;st.className='status lose';blip(200,.4,'sawtooth',.06)}
  render();if(me!==opp)st.className=me>opp?'status win':'status lose';
  $('actions').hidden=false;$('playactions').hidden=true;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
$('again').onclick=()=>{if(!g)return;
  if(g.mode==='bot'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});
  if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
// moves from the other player can arrive while our animation is still running; queue them
const queue=[];
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round&&Number.isInteger(m.i)){queue.push(m.i);drain()}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';render();$('actions').hidden=false;$('playactions').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
function drain(){if(!g||!queue.length)return;if(g.busy){setTimeout(drain,150);return}const i=queue.shift();move(i,other(g.me));if(queue.length)setTimeout(drain,150)}
setInterval(()=>{if(g&&g.mode==='net'&&!g.oppLeft){const l=g.link;if(l.gone||(l.oppAge!=null&&l.oppAge>15000))onMessage({t:'leave'})}},1000);

// ---------- bots ----------
// Easy picks pits mostly at random. Hard looks several moves ahead (counting free turns),
// but now and then settles for its second-best move.
let botTimer=null;
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over)return;if(g.busy){botMove();return}
  const w=other(g.me);move(pick(g.b,w,g.level),w)},650+Math.random()*450)}
function search(b,w,me,depth,al,be){
  const ms=legal(b,w);if(!depth||!ms.length)return b[storeOf(me)]-b[storeOf(other(me))];
  let best=w===me?-1e9:1e9;
  for(const p of ms){const r=play(b,p,w),v=r.over?(r.b[storeOf(me)]-r.b[storeOf(other(me))])*100:search(r.b,r.extra?w:other(w),me,depth-1,al,be);
    if(w===me){best=Math.max(best,v);al=Math.max(al,v)}else{best=Math.min(best,v);be=Math.min(be,v)}if(be<=al)break}
  return best}
function pick(b,w,level){
  const ms=legal(b,w),rand=a=>a[Math.random()*a.length|0];
  if(level==='easy'){const ex=ms.filter(p=>play(b,p,w).extra);if(ex.length&&Math.random()<.4)return rand(ex);return rand(ms)}
  const scored=ms.map(p=>{const r=play(b,p,w);return {p,v:r.over?(r.b[storeOf(w)]-r.b[storeOf(other(w))])*100:search(r.b,r.extra?w:other(w),w,5,-1e9,1e9)+Math.random()*.1}}).sort((a,c)=>c.v-a.v);
  return scored.length>1&&Math.random()<.12?scored[1].p:scored[0].p}

'''
ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="6" y="16" width="52" height="32" rx="12" fill="#9a6235"/><ellipse cx="13" cy="32" rx="4.5" ry="11" fill="#3a2110"/><ellipse cx="51" cy="32" rx="4.5" ry="11" fill="#3a2110"/><g fill="#3a2110"><circle cx="24" cy="25" r="4.5"/><circle cx="34" cy="25" r="4.5"/><circle cx="44" cy="25" r="4.5" transform="translate(-2 0)"/><circle cx="24" cy="39" r="4.5"/><circle cx="34" cy="39" r="4.5"/><circle cx="42" cy="39" r="4.5"/></g><circle cx="23" cy="24" r="1.8" fill="#7fd1c4"/><circle cx="25.5" cy="26" r="1.8" fill="#f2a65a"/><circle cx="34" cy="39" r="1.8" fill="#e56b8b"/><circle cx="51" cy="30" r="1.8" fill="#8fb4ff"/><circle cx="51" cy="35" r="1.8" fill="#c4e17f"/></svg>'''

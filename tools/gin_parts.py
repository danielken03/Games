import os
import board_common as C
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = open(os.path.join(HERE, 'gin_core.js')).read()

CSS = C.CSS + r'''
.tbl{position:relative;width:100%;margin:6px auto 0;user-select:none;-webkit-user-select:none;touch-action:manipulation;--cw:56px;--ch:78px}
.gc{position:absolute;left:0;top:0;width:var(--cw);height:var(--ch);border-radius:calc(var(--cw)*.12);background:#f7f4ec;box-shadow:0 1px 2px rgba(0,0,0,.45),inset 0 0 0 1px rgba(0,0,0,.18);transform-origin:0 0;transition:transform .32s cubic-bezier(.2,.7,.3,1),box-shadow .2s;will-change:transform;cursor:pointer;overflow:hidden}
.gc[hidden]{display:none}
.gc.flat{box-shadow:none}
.tbl.noanim .gc{transition:none!important}
.gc .c{position:absolute;left:calc(var(--cw)*.08);top:calc(var(--cw)*.04);font-family:var(--display);font-weight:800;font-size:calc(var(--cw)*.34);line-height:1;letter-spacing:-.04em;white-space:nowrap}
.gc .c i{font-style:normal;font-family:system-ui,sans-serif;font-size:.85em;margin-left:.06em}
.gc .m{position:absolute;left:0;right:0;bottom:calc(var(--ch)*.12);text-align:center;font-family:system-ui,sans-serif;font-size:calc(var(--cw)*.58);line-height:1}
.gc.r{color:#d8392f}.gc.k{color:#222}
.gc.down{background-color:#a51f2a;background-image:repeating-linear-gradient(45deg,rgba(255,255,255,.16) 0 1.5px,transparent 1.5px 6px),repeating-linear-gradient(-45deg,rgba(255,255,255,.16) 0 1.5px,transparent 1.5px 6px);box-shadow:0 1px 2px rgba(0,0,0,.45),inset 0 0 0 1px rgba(0,0,0,.35),inset 0 0 0 calc(var(--cw)*.07) #f4efe4;cursor:default}
.gc.down .c,.gc.down .m{display:none}
/* cards from achievements: k1 red velvet back, k2 golden cards (faces and backs). Both players see each other's */
.gc.down.k1{background:#7a0d1e url(/gin/velvet.webp) center/100% 100%;box-shadow:0 1px 2px rgba(0,0,0,.45)}
.gc.k2{background:linear-gradient(145deg,#fffaea,#fbeab8);box-shadow:0 1px 2px rgba(0,0,0,.45),inset 0 0 0 calc(var(--cw)*.05) #dda520}
.gc.down.k2{background:linear-gradient(145deg,#ffe99a,#f5c030 45%,#d99a14);box-shadow:0 1px 2px rgba(0,0,0,.45),inset 0 0 0 calc(var(--cw)*.06) #b57a0c,inset 0 0 0 calc(var(--cw)*.14) #ffe28a,inset 0 0 0 calc(var(--cw)*.16) #b57a0c}
.gc.down.k2:not(.flat)::after{content:'';position:absolute;inset:-20% auto -20% 0;width:45%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);transform:translateX(-160%) skewX(-18deg);animation:tshine 4.2s ease-in-out infinite;pointer-events:none}
@keyframes tshine{0%,55%{transform:translateX(-160%) skewX(-18deg)}85%,100%{transform:translateX(330%) skewX(-18deg)}}
@media (prefers-reduced-motion:reduce){.gc.down.k2::after{animation:none!important}}
.gc.down.k1.flat{box-shadow:none}.gc.down.k2.flat{box-shadow:inset 0 0 0 calc(var(--cw)*.06) #b57a0c}
.gc.down.k1.tk,.gc.down.k2.tk{box-shadow:0 0 0 3px var(--accent),0 0 16px rgba(255,209,102,.55);cursor:pointer}
.looks{display:grid;grid-template-columns:repeat(auto-fit,minmax(90px,1fr));gap:8px}
.looks button{--cw:46px;--ch:64px;display:flex;flex-direction:column;align-items:center;gap:8px;padding:12px 4px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font-weight:700;font-size:.85rem;cursor:pointer}
.looks button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}
.looks .gc{position:relative;cursor:inherit;flex:none}.looks .pair{display:flex}.looks .pair .gc+.gc{margin-left:-20px}
.gc.sel{box-shadow:0 0 0 3px var(--accent),0 6px 14px rgba(0,0,0,.5)}
.gc.new:not(.sel){box-shadow:0 0 0 2px #7cc4ff,0 1px 2px rgba(0,0,0,.45)}
.gc.tk{box-shadow:0 0 0 3px var(--accent),0 0 16px rgba(255,209,102,.55);cursor:pointer}
.gc.h0::before,.gc.h1::before,.gc.h2::before{content:'';position:absolute;inset:0;pointer-events:none}
.gc.h0::before{background:rgba(59,130,246,.30)}.gc.h1::before{background:rgba(229,57,53,.26)}.gc.h2::before{background:rgba(250,204,21,.36)}
.gc.k2.h2::before{background:rgba(250,190,0,.50)}
.gc.dw::after{content:'';position:absolute;inset:0;background:rgba(25,25,25,.38)}
.gc.lo{box-shadow:0 0 0 3px #3fa45a,0 1px 2px rgba(0,0,0,.45)}
.slot{position:absolute;left:0;top:0;width:var(--cw);height:var(--ch);border-radius:calc(var(--cw)*.12);border:2px dashed var(--line2);box-sizing:border-box}
.slot.drop{border-color:var(--accent);cursor:pointer}
.lbl{position:absolute;left:0;top:0;width:var(--cw);text-align:center;font-size:.74rem;font-weight:700;color:var(--faint)}
.ctl{display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap}
.ctl .btn{width:auto;padding:10px 16px;font-size:.92rem}
.ctl[hidden],.ctl .btn[hidden]{display:none}
.res{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin-top:12px;display:flex;flex-direction:column;gap:10px}
.res[hidden]{display:none}
.res p{margin:0;color:var(--muted);font-size:.9rem;line-height:1.35}
.res p.big{color:var(--ink);font-weight:700;font-size:1rem}
.res table{border-collapse:collapse;width:100%;font-size:.9rem}
.res td{padding:3px 0;color:var(--muted)}.res td:last-child{text-align:right;font-family:var(--display);font-weight:800;color:var(--ink)}
.res .key{display:flex;gap:14px;font-size:.75rem;color:var(--faint)}
.res .key i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
@media (prefers-reduced-motion:reduce){.gc{transition:none}}
'''

# only what's unlocked shows up (owner's rule), so the panel is hidden for a new player
CARD_PANEL = r'''    <div class="panel" id="cardpanel" hidden>
      <h2>Card style</h2>
      <div class="looks" id="cardpick" role="radiogroup" aria-label="Card style"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="tbl" id="tbl"><div class="slot" id="slots"></div><div class="slot" id="slotp"></div><div class="lbl" id="stockn"></div></div>
    <div class="ctl" id="ctl">
      <button class="btn ghost" id="passbtn" type="button" hidden>Pass</button>
      <button class="btn" id="knockbtn" type="button" hidden>Knock</button>
      <button class="btn ghost" id="sortbtn" type="button">Sort: ranks</button>
    </div>
    <div class="res" id="res" hidden><div id="reslines"></div><button class="btn" id="nextbtn" type="button">Next hand</button></div>
''' + C.GAME_BOTTOM

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>The goal of Gin Rummy is to make matches or runs, either 3 or 4 of the same card, or 3+ cards of the same suit in sequential order. On your turn, draw from the deck or take the top card of the discard pile, then discard a card. Tap the card you want to draw, and tap the card you want to discard, and either press the card again or press the discard pile. You can't discard a card you took off the discard pile. To start the game, the first player can choose to take the top card or pass it to the next player. The next player can take it or pass, allowing the first player to draw a new card from the deck. To end a round, you can either knock, get Gin, or big Gin.</p>
  <ul>
    <li><p><b>Knock:</b> when you have 10 or less deadwood (value of the cards in your hand not part of a match or run), you can knock. If you have less deadwood than your opponent, you take the extra deadwood as your points for the round. For example, if you have 5 deadwood and your opponent has 10, 10-5=5 so you get 5 points for the round.</p><p>If you knock, but your opponent has less deadwood than you, your opponent gets 25 points + the extra deadwood from your hand.</p></li>
    <li><b>Gin:</b> if you get two matches or runs of 3 and one match or run of 4, you get Gin. This means you have 0 deadwood, or 0 cards in your hand not part of a match or run. You get 25 points + your opponent's deadwood as your score for the round.</li>
    <li><b>Big Gin:</b> to get big Gin, you need the same as Gin +1, or basically you do not have anything to discard as all 11 cards in your hand after drawing are all a part of a match or run. You get 50 points + your opponent's deadwood as your score for the round.</li>
  </ul>
  <p>Play rounds to earn points, and the first player to get 100 points wins!</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
''' + CORE + r'''
// ---------- the table ----------
// Seats are 'a' and 'b' (against a bot you are 'a'). g.hands[seat] are card ids; g.stock and g.pile end with their top card.
// Phases: first1 (the non-dealer may take the up card or pass), first2 (the dealer may), draw, disc, end.
// Online, both pages deal from the same seeded shuffle and apply the same moves, so they always agree.
const KEY='gin',GOAL=100,oth=s=>s==='a'?'b':'a';
const TBL=$('tbl'),els=[];
for(let id=0;id<52;id++){const e=document.createElement('div');e.className='gc notr '+(cs(id)===1||cs(id)===2?'r':'k');e.dataset.id=id;
  e.innerHTML=`<span class="c">${RKS[cr(id)]}<i>${SUITS[cs(id)]}</i></span><span class="m">${SUITS[cs(id)]}</span>`;TBL.appendChild(e);els.push(e)}
// cards: only Classic is free; the rest come with achievements (UNLOCK in /ach.js). g.look[seat] is each player's pick: {t:'look',c}, sent once when a match starts
const CARDS=['Classic','Red velvet','Gold'];
const cardOpen=i=>i===0||!!(window.ACH&&ACH.UNLOCK.gincard&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK.gincard[i]]);
let cardSaved=0;try{cardSaved=+localStorage.getItem('gin-cards')||0}catch(e){}
const myCards=()=>CARDS[cardSaved]&&cardOpen(cardSaved)?cardSaved:0,lookOf=s=>g&&g.look&&g.look[s]||0;
function paintCards(){const t=myCards(),have=CARDS.map((n,i)=>i).filter(cardOpen);$('cardpanel').hidden=have.length<2;
  $('cardpick').innerHTML=have.map(i=>`<button type="button" role="radio" data-i="${i}" aria-checked="${i===t}"><span class="pair notr"><span class="gc down k${i}"></span><span class="gc r k${i}"><span class="c">A<i>♥︎</i></span><span class="m">♥︎</span></span></span><span>${CARDS[i]}</span></button>`).join('')}
$('cardpick').onclick=e=>{const b=e.target.closest('[data-i]');if(!b)return;cardSaved=+b.dataset.i;try{localStorage.setItem('gin-cards',cardSaved)}catch(x){}paintCards();const n=$('cardpick').querySelector(`[data-i="${cardSaved}"]`);if(n)n.focus()};
paintCards();if(window.Acct&&Acct.on)Acct.on(paintCards);
function lookIn(m){if(g&&g.mode==='net'&&CARDS[m.c]){(g.look=g.look||{})[oth(g.seat)]=+m.c;if(g.hands){paintMark();layout()}}}
// the little card by each name
const BACKF=['#a51f2a','#7a0d1e','#eeb52c'],BACKS=['#f4efe4','#e9b949','#a8700a'];
function paintMark(){const k=lookOf(oth(g.me));$('mkopp').innerHTML=`<rect x="22" y="8" width="56" height="84" rx="9" fill="${BACKF[k]}" stroke="${BACKS[k]}" stroke-width="6"/>`}
// for achievements, at the end of every hand
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('gin',k,v)}
function feats(){const R=g.res,me=g.me;if(R.void||R.w!==me)return;if(R.gin)reach('gin',1);if(R.big)reach('big',1);if(R.under)reach('under',1);if(R.pts>=50)reach('hand',R.pts);if(R.fin&&R.fin.w===me&&R.fin.shut)reach('clean',1)}
let sortMode='rank';try{sortMode=localStorage.getItem('gin-sort')==='suit'?'suit':'rank'}catch(e){}
const SORTN={suit:'Sort: suits',rank:'Sort: ranks'};
const bySR=(x,y)=>cr(x)-cr(y)||cs(x)-cs(y);
// During play the table fills the screen down to the buttons: the other hand at the top, your hand at the bottom
// and the deck in the middle. At the end of a hand it stays compact so the results box fits below it.
function geo(){const W=TBL.clientWidth||360,cw=Math.max(40,Math.min(78,W/6.2)),ch=cw*1.4,so=.7,min=ch*so+ch*.32+ch+ch*.4+ch+6;
  let H=min;if(g&&g.phase!=='end'){const top=TBL.getBoundingClientRect().top+scrollY;H=Math.max(min,innerHeight-top-$('ctl').offsetHeight-44)}
  const yH=H-ch-6,yM=(ch*so+yH)/2-ch/2;
  return {W,cw,ch,so,yM,yH,H,sx:W/2-cw*1.18,px:W/2+cw*.18}}
// x of each card in a row made of groups, overlapped to fit, with a small gap between groups
function rowX(sizes,W,w){const n=sizes.reduce((a,b)=>a+b,0);if(!n)return [];let gaps=sizes.length-1,gw=w*.3;
  let step=n>1?Math.min(w*.62,(W-w-gaps*gw)/(n-1)):0;if(step<w*.22){gw=0;step=n>1?Math.min(w*.62,(W-w)/(n-1)):0}
  const tot=w+step*(n-1)+gaps*gw;let x=(W-tot)/2;const out=[];
  sizes.forEach((k,gi)=>{for(let i=0;i<k;i++){out.push(x);x+=step}x+=gw});return out}
// melds always sit on the left, in their tint order; Sort only changes how the leftover cards are laid out
function myGroups(h){const A=arrange(h),out=A.melds.map(m=>m.slice().sort(bySR));
  if(sortMode==='suit'){const by=[[],[],[],[]];for(const c of A.dead)by[cs(c)].push(c);return out.concat(by.filter(a=>a.length).map(a=>a.sort(bySR)))}
  return out.concat(A.dead.length?[A.dead.slice().sort(bySR)]:[])}
// the cards laid out at the end of a hand: melds, then laid-off cards, then deadwood
function endGroups(s){const R=g.res,gs=[],mk=[];
  if(R.void){const A=arrange(g.hands[s]);A.melds.forEach((m,i)=>{gs.push(m.slice().sort(bySR));mk.push('h'+i)});if(A.dead.length){gs.push(A.dead.slice().sort(bySR));mk.push('dw')}return [gs,mk]}
  const k=s===R.k,melds=k?R.kMelds:R.dMelds,dead=k?R.kDead:R.dDead;
  melds.forEach((m,i)=>{gs.push(m.slice().sort(bySR));mk.push('h'+i)})
  if(!k&&R.lay.length){gs.push(R.lay.slice().sort(bySR));mk.push('lo')}
  if(dead.length){gs.push(dead.slice().sort(bySR));mk.push('dw')}return [gs,mk]}
function layout(noanim,dealing){if(!g||!g.hands)return;const q=geo(),me=g.me,op=oth(me),end=g.phase==='end';
  TBL.style.height=q.H+'px';TBL.style.setProperty('--cw',q.cw+'px');TBL.style.setProperty('--ch',q.ch+'px');
  if(noanim)TBL.classList.add('noanim');
  const pos={},cls={};
  g.stock.forEach((c,i)=>pos[c]={x:q.sx,y:q.yM,s:1,z:10+i,down:true,flat:i<g.stock.length-2});
  g.pile.forEach((c,i)=>pos[c]={x:q.px,y:q.yM,s:1,z:100+i,down:c===g.knockC&&!end,flat:i<g.pile.length-2});
  const place=(seat,groups,marks,y,s,down)=>{const xs=rowX(groups.map(a=>a.length),q.W,q.cw*s);let k=0;
    groups.forEach((gr,gi)=>gr.forEach(c=>{pos[c]={x:xs[k],y,s,z:(seat===me?300:200)+k,down,o:k};if(marks&&marks[gi])cls[c]=marks[gi];k++}))};
  if(end){const [go,mo]=endGroups(op),[gm,mm]=endGroups(me);place(op,go,mo,0,q.so,false);place(me,gm,mm,q.yH,1,false)}
  else{place(op,[g.hands[op]],null,0,q.so,true);place(me,myGroups(g.hands[me]),null,q.yH,1,false);if(g.sel!=null&&pos[g.sel])pos[g.sel].y-=q.ch*.2}
  const my=!end&&!g.over&&g.turn===me,top=g.pile[g.pile.length-1],P=g.phase;
  const canTake=my&&top!=null&&(P==='first1'||P==='first2'||(P==='draw'&&!g.stockOnly)),canDraw=my&&P==='draw'&&g.stock.length,canDrop=my&&P==='disc'&&g.sel!=null&&g.sel!==g.drew;
  // melds are tinted: the first blue, the second red, the third yellow
  const hue={};if(!end)arrange(g.hands[me]).melds.forEach((m,i)=>m.forEach(c=>hue[c]=i));else for(const c in cls)if(/^h\d$/.test(cls[c]))hue[c]=+cls[c][1];
  for(let id=0;id<52;id++){const e=els[id],p=pos[id];if(!p){e.hidden=true;continue}e.hidden=false;
    e.style.transitionDelay=dealing&&p.o!=null?(p.o*45+(p.z<300?20:0))+'ms':'';
    e.style.transform=`translate(${p.x}px,${p.y}px) scale(${p.s})`;e.style.zIndex=p.z;e.classList.toggle('down',!!p.down);
    {const k=lookOf(g.hands[op].includes(id)?op:me);e.classList.toggle('k1',k===1);e.classList.toggle('k2',k===2)}
    e.classList.toggle('sel',!end&&id===g.sel);e.classList.toggle('new',!end&&id===g.newc&&g.hands[me].includes(id));
    e.classList.toggle('tk',((canTake||canDrop)&&id===top)||(canDraw&&id===g.stock[g.stock.length-1]));
    for(let i=0;i<3;i++)e.classList.toggle('h'+i,hue[id]===i);e.classList.toggle('flat',!!p.flat);e.classList.toggle('dw',cls[id]==='dw');e.classList.toggle('lo',cls[id]==='lo');
    e.setAttribute('aria-label',p.down?'Face-down card':cname(id))}
  if(dealing)setTimeout(()=>{for(const e of els)e.style.transitionDelay=''},1400);
  for(const [id,x] of [['slots',q.sx],['slotp',q.px]]){const s=$(id);s.style.transform=`translate(${x}px,${q.yM}px)`;s.hidden=end;if(id==='slotp')s.classList.toggle('drop',canDrop&&top==null)}
  const n=$('stockn');n.style.transform=`translate(${q.sx}px,${q.yM+q.ch+4}px)`;n.textContent=end?'':g.stock.length;
  if(noanim){TBL.getBoundingClientRect();TBL.classList.remove('noanim')}}
addEventListener('resize',()=>{if(g&&g.hands)layout(true)});
// every card back on the stock, without moving, ready to be dealt out
function gather(){const q=geo();TBL.classList.add('noanim');TBL.style.setProperty('--cw',q.cw+'px');TBL.style.setProperty('--ch',q.ch+'px');
  const lk=lookOf(g.me);for(const e of els){e.hidden=false;e.classList.toggle('k1',lk===1);e.classList.toggle('k2',lk===2);e.classList.add('down');e.style.transform=`translate(${q.sx}px,${q.yM}px) scale(1)`}
  TBL.getBoundingClientRect();TBL.classList.remove('noanim')}

// ---------- rounds (a round is a whole game to 100) ----------
function newRound(){
  g.me=g.mode==='bot'?'a':g.seat;
  Object.assign(g,{over:false,myRe:false,oppRe:false,score:{a:0,b:0},won:{a:0,b:0},dealNo:1,dealer:g.round%2?'b':'a',matchOver:false});
  $('mkme').innerHTML='<rect x="22" y="8" width="56" height="84" rx="9" fill="#f7f4ec"/><text x="50" y="66" text-anchor="middle" font-size="48" fill="#d8392f">♥︎</text>';
  g.look=g.look||{};if(g.look[g.me]==null){g.look[g.me]=myCards();if(g.mode==='net')g.link.send({t:'look',c:g.look[g.me]})}
  paintMark();
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  deal();gather();requestAnimationFrame(()=>after(true))}
function deal(){const d=g.mode==='net'?shuffled(seedOf(g.mid+'|'+g.round+'|'+g.dealNo)):shuffled(Math.random()*4294967296>>>0);
  const nd=oth(g.dealer);g.hands={a:[],b:[]};for(let i=0;i<10;i++){g.hands[nd].push(d.pop());g.hands[g.dealer].push(d.pop())}
  g.pile=[d.pop()];g.stock=d;g.turn=nd;g.phase='first1';
  Object.assign(g,{drew:null,newc:null,sel:null,stockOnly:false,knockC:null,res:null,pick:{a:[],b:[]},dis:{a:[],b:[]},rdy:{a:false,b:false}})}
function nextHand(){g.dealNo++;if(!g.res.void)g.dealer=oth(g.dealer);$('sub').textContent='';deal();gather();requestAnimationFrame(()=>after(true))}
function after(dealing){layout(false,dealing);render();if(g.mode==='bot'&&!g.over&&g.phase!=='end'&&g.turn!==g.me)botMove()}
// one move by either seat; false if it isn't allowed right now
function act(m,who){if(!g||!g.hands||!m)return false;const P=g.phase,h=g.hands[who];
  if(m.k==='next'){if(P!=='end'||g.matchOver||g.rdy[who]||m.h!==g.dealNo)return false;g.rdy[who]=true;if(g.rdy.a&&g.rdy.b)nextHand();else render();return true}
  if(g.over||P==='end'||g.turn!==who)return false;
  if(m.k==='pass'){if(P==='first1'){g.phase='first2';g.turn=oth(who)}else if(P==='first2'){g.phase='draw';g.turn=oth(who);g.stockOnly=true}else return false;blip(330,.05,'triangle',.04)}
  else if(m.k==='take'){if(!(P==='first1'||P==='first2'||(P==='draw'&&!g.stockOnly))||!g.pile.length)return false;
    const c=g.pile.pop();h.push(c);g.drew=c;g.newc=c;g.pick[who].push(c);g.phase='disc';g.stockOnly=false;blip(520,.05,'triangle',.05)}
  else if(m.k==='stock'){if(P!=='draw'||!g.stock.length)return false;const c=g.stock.pop();h.push(c);g.drew=null;g.newc=c;g.phase='disc';g.stockOnly=false;blip(460,.05,'triangle',.05)}
  else if(m.k==='big'){if(P!=='disc'||!bigGin(h))return false;g.sel=null;g.drew=null;g.newc=null;g.knockC=null;blip(380,.05,'triangle',.05);endHand(who);return true}
  else if(m.k==='disc'||m.k==='knock'){if(P!=='disc'||!h.includes(m.c)||m.c===g.drew)return false;const rest=h.filter(x=>x!==m.c);
    if(m.k==='knock'&&deadwood(rest)>10)return false;
    g.hands[who]=rest;g.pile.push(m.c);g.dis[who].push(m.c);g.sel=null;g.drew=null;g.newc=null;blip(380,.05,'triangle',.05);
    if(m.k==='knock'){g.knockC=m.c;endHand(who);return true}
    if(g.stock.length<=2){g.res={void:true};finishHand();return true}
    g.turn=oth(who);g.phase='draw'}
  else return false;
  after();return true}
function endHand(k){const d=oth(k),R=settle(g.hands[k],g.hands[d]);R.k=k;R.w=R.win==='k'?k:d;delete R.win;
  g.score[R.w]+=R.pts;g.won[R.w]++;g.res=R;finishHand()}
function finishHand(){g.phase='end';g.sel=null;g.rdy={a:false,b:false};
  const w=['a','b'].find(s=>g.score[s]>=GOAL);
  if(w){const l=oth(w),F={w,won:{a:g.won.a,b:g.won.b},shut:g.won[l]===0,tot:{}};F.tot[w]=g.score[w]+100+25*g.won[w];F.tot[l]=g.score[l]+25*g.won[l];if(F.shut)F.tot[w]*=2;g.res.fin=F;g.matchOver=true}
  feats();if(g.mode==='bot')g.rdy[oth(g.me)]=true;
  layout();render();
  if(!g.res.void){const mine=g.res.w===g.me;blip(mine?660:240,.18,'triangle',.07);if(mine)setTimeout(()=>blip(880,.2,'triangle',.07),120)}
  if(w)endRound(w,'')}
// ---------- what you see ----------
function render(){if(!g||!g.hands)return;const me=g.me,op=oth(me),end=g.phase==='end',P=g.phase;
  $('scme').textContent=g.score[me];$('scopp').textContent=g.score[op];
  const dw=deadwood(g.hands[me]);
  $('smme').textContent=end?'':'Deadwood '+dw;
  $('smopp').textContent=end?'':g.dealer===op?'Dealer':'';
  const myT=!g.over&&!end&&g.turn===me;
  $('plme').classList.toggle('turn',myT);$('plopp').classList.toggle('turn',!g.over&&!end&&g.turn!==me);
  if(!g.over){const st=$('status');st.className='status';
    if(end){const R=g.res;st.textContent=R.void?'No score':R.big?'Big Gin!':R.gin?'Gin!':R.under?'Undercut!':'Knock!';if(!R.void)st.className='status '+(R.w===me?'win':'lose')}
    else if(myT)st.textContent=P==='first1'||P==='first2'?'Take the up card or pass':P==='draw'?(g.stockOnly?'Draw from the stock':'Draw a card'):'Discard a card';
    else st.textContent=g.oppName+"'s turn";
    if(!myT||P!=='disc')$('substatus').textContent=''}
  $('ctl').hidden=end;$('passbtn').hidden=!(myT&&(P==='first1'||P==='first2'));
  let kc=null;if(myT&&P==='disc'){const h=g.hands[me];if(g.sel!=null&&g.sel!==g.drew&&deadwood(h.filter(x=>x!==g.sel))<=10)kc=g.sel;else{const b=bestDiscard(h,g.drew);if(b&&b.dw<=10)kc=b.c}}
  g.big=myT&&P==='disc'&&bigGin(g.hands[me]);
  g.kc=kc;const kb=$('knockbtn');kb.hidden=kc==null&&!g.big;if(g.big)kb.textContent='Big Gin';else if(kc!=null)kb.textContent=(deadwood(g.hands[me].filter(x=>x!==kc))?'Knock: discard ':'Gin: discard ')+cname(kc);
  $('sortbtn').textContent=SORTN[sortMode];
  $('res').hidden=!end;if(end){$('reslines').innerHTML=resHTML();const nb=$('nextbtn');nb.hidden=g.matchOver;nb.disabled=g.rdy[me];
    if(!g.matchOver&&g.mode==='net')$('sub').textContent=g.rdy[me]&&!g.rdy[op]?'Waiting for '+g.oppName+'…':!g.rdy[me]&&g.rdy[op]?g.oppName+' is ready for the next hand.':''}}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function resHTML(){const R=g.res,me=g.me,op=oth(me),on=esc(g.oppName),L=[],line=(s,yours,theirs,cls)=>L.push(`<p${cls?' class="'+cls+'"':''}>${s===me?yours:theirs}</p>`);
  if(R.void)L.push('<p class="big">The stock ran out. No one scores this hand.</p>');
  else{const k=R.k,d=oth(k);
    if(R.big)line(k,'You got Big Gin!',on+' got Big Gin!','big');else if(R.gin)line(k,'You went gin!',on+' went gin!','big');else line(k,'You knocked with '+R.kdw+' deadwood.',on+' knocked with '+R.kdw+' deadwood.','big');
    const n=R.lay.length;if(n)line(d,n===1?'You laid off 1 card.':'You laid off '+n+' cards.',n===1?on+' laid off 1 card.':on+' laid off '+n+' cards.');
    line(d,'You had '+R.ddw+' deadwood.',on+' had '+R.ddw+' deadwood.');
    if(R.gin)L.push(R.big?'<p>Big Gin bonus: +50</p>':'<p>Gin bonus: +25</p>');if(R.under)L.push('<p>Undercut bonus: +25</p>');
    line(R.w,'You score '+R.pts+'.',on+' scores '+R.pts+'.','big');
    L.push('<p class="key"><span><i style="background:#3fa45a"></i>Laid off</span><span><i style="background:#8a8780"></i>Deadwood</span></p>')}
  if(R.fin){const F=R.fin,w=F.w,l=oth(w);line(w,'You reached 100.',on+' reached 100.','big');
    const rows=[['Game bonus',`+100`]];
    for(const s of [w,l])if(F.won[s])rows.push([s===me?(F.won[s]===1?'You won 1 hand':'You won '+F.won[s]+' hands'):(F.won[s]===1?on+' won 1 hand':on+' won '+F.won[s]+' hands'),'+'+F.won[s]*25]);
    if(F.shut)rows.push(['Shutout: score doubled','×2']);
    rows.push(['<b>Final score</b>','']);rows.push(['You',F.tot[me]]);rows.push([on,F.tot[op]]);
    L.push('<table>'+rows.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')+'</table>')}
  return L.join('')}
// ---------- your moves ----------
// Like Ena: tap a card in your hand to pick it, then tap it again or tap the discard pile to discard it
function discardSel(id){if(id===g.drew){$('substatus').textContent="You can't throw back the card you just took.";blip(180,.1,'square',.03);return}commit({k:'disc',c:id})}
TBL.addEventListener('click',e=>{if(!g||!g.hands||g.over||g.turn!==g.me||g.phase==='end')return;
  const P=g.phase,top=g.pile[g.pile.length-1],el=e.target.closest('.gc');
  const onPile=el?(+el.dataset.id===top&&top!=null):e.target.id==='slotp';
  if(P==='disc'&&onPile){if(g.sel!=null&&g.hands[g.me].includes(g.sel))discardSel(g.sel);else $('substatus').textContent='Pick a card from your hand first.';return}
  if(!el)return;const id=+el.dataset.id;
  if(id===top&&(P==='first1'||P==='first2'||(P==='draw'&&!g.stockOnly))){commit({k:'take'});return}
  if(P==='draw'&&g.stock.includes(id)){commit({k:'stock'});return}
  if(P==='draw'&&g.stockOnly&&id===top){$('substatus').textContent='You both passed, so draw from the stock.';return}
  if((P==='first1'||P==='first2')&&g.stock.includes(id)){$('substatus').textContent='Take the up card or pass.';return}
  if(P==='disc'&&g.hands[g.me].includes(id)){
    if(g.sel===id){discardSel(id);return}
    g.sel=id;$('substatus').textContent=id===g.drew?"You can't throw back the card you just took.":'Tap it again or tap the pile to discard it.';blip(560,.03,'triangle',.03);layout();render()}});
$('passbtn').onclick=()=>{if(g&&g.turn===g.me&&(g.phase==='first1'||g.phase==='first2'))commit({k:'pass'})};
$('knockbtn').onclick=()=>{if(!g||g.turn!==g.me||g.phase!=='disc')return;if(g.big)commit({k:'big'});else if(g.kc!=null)commit({k:'knock',c:g.kc})};
$('sortbtn').onclick=()=>{sortMode=sortMode==='suit'?'rank':'suit';try{localStorage.setItem('gin-sort',sortMode)}catch(e){}if(g&&g.hands){layout();render()}};
$('nextbtn').onclick=()=>{if(g&&g.phase==='end'&&!g.matchOver&&!g.rdy[g.me])commit({k:'next',h:g.dealNo})};
function commit(m){if(g.mode==='net')g.link.send({t:'move',r:g.round,m});act(m,g.me)}
function theirMove(m){if(!g||!m||typeof m.k!=='string')return;act(m,oth(g.me))}
// rejoin: everything is in g; redraw it without moving cards, and redo your own moves
function restoreView(){paintMark();layout(true);render()}
function replayOwn(m){if(m&&typeof m.k==='string')act(m,g.me)}
function botKick(){if(!g.over&&g.phase!=='end'&&g.turn!==g.me)botMove()}
// ---------- bots (see the rules section) ----------
function botInfo(s){const o=oth(s);return {hand:g.hands[s],top:g.pile.length?g.pile[g.pile.length-1]:null,pile:g.pile,oppPick:g.pick[o].filter(c=>g.hands[o].includes(c)),oppDis:g.dis[o],stock:g.stock.length,level:g.level}}
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.phase==='end'||g.turn===g.me)return;
  const s=g.turn,I=botInfo(s),P=g.phase;let m;
  if(P==='first1'||P==='first2')m=botTakes(I)?{k:'take'}:{k:'pass'};
  else if(P==='draw')m=!g.stockOnly&&botTakes(I)?{k:'take'}:{k:'stock'};
  else{const kc=botKnock(I,g.drew);m=bigGin(I.hand)?{k:'big'}:kc!=null?{k:'knock',c:kc}:{k:'disc',c:botDiscard(I,g.drew)}}
  act(m,s)},g.phase==='disc'?1200+Math.random()*500:1400+Math.random()*700)}
// local tests: a look at the game
if(location.hostname==='localhost'&&/[?&]gintest/.test(location.search))window.__gin={g:()=>g,act,arrange,settle,layout,render};
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><g transform="rotate(-14 32 40)"><rect x="12" y="12" width="26" height="38" rx="4" fill="#a51f2a" stroke="#f4efe4" stroke-width="2.4"/></g><g transform="rotate(10 32 40)"><rect x="26" y="12" width="26" height="38" rx="4" fill="#f7f4ec"/><text x="30" y="25" font-family="Arial,sans-serif" font-weight="800" font-size="11" fill="#d8392f">A</text><text x="39" y="44" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" fill="#d8392f">♥</text></g></svg>'''

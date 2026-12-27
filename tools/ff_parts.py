import board_common as C
CSS = C.CSS + r'''
.ffboard{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;width:min(100%,600px);margin:0 auto;user-select:none;-webkit-user-select:none}
.card{position:relative;aspect-ratio:5/6.4;perspective:600px;border:0;padding:0;background:none;cursor:pointer;font:inherit;color:inherit}
.card .in{position:absolute;inset:0;transition:transform .45s cubic-bezier(.3,.7,.3,1);transform-style:preserve-3d}
.card .fr,.card .bk{position:absolute;inset:0;border-radius:9px;backface-visibility:hidden;-webkit-backface-visibility:hidden;overflow:hidden}
.card .fr{background:#ece6da;display:flex;flex-direction:column;box-shadow:inset 0 0 0 2px #d8d0bf}
.card .fr svg{display:block;width:100%;flex:1;min-height:0}
.card .fr span{display:block;text-align:center;font-weight:700;font-size:clamp(.56rem,2.3vw,.8rem);color:#2a2a2a;padding:0 2px 3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .bk{transform:rotateY(180deg);background:#2c2c2c;box-shadow:inset 0 0 0 2px #3a3a3a;display:grid;place-items:center;color:#4a4a4a;font-family:var(--display);font-weight:800;font-size:1.4rem}
.card.down .in{transform:rotateY(180deg)}
.picking .card:not(.down){cursor:pointer}
.picking .card:not(.down) .fr{box-shadow:inset 0 0 0 2px #ffd166}
.card.pick .fr{box-shadow:inset 0 0 0 4px #ffd166!important;transform:none}
.card.pick{transform:translateY(-3px)}
.card.hit .fr{box-shadow:inset 0 0 0 4px var(--online)!important}
.card.miss .fr{box-shadow:inset 0 0 0 4px var(--danger)!important}
.card.hit.down .in,.card.miss.down .in{transform:none}
.mine{display:flex;align-items:center;gap:10px;margin:12px auto 0;width:min(100%,600px)}
.mine .pic{width:46px;height:56px;border-radius:9px;background:#ece6da;overflow:hidden;flex:none;box-shadow:inset 0 0 0 2px #d8d0bf}
.mine .pic svg{display:block;width:100%;height:100%}
.mine small{display:block;color:var(--faint);font-size:.72rem;font-weight:600}
.mine b{font-size:1rem}
.mine .sp{flex:1}
.mine .btn{padding:10px 14px;font-size:.9rem}
.qpanel{width:min(100%,600px);margin:12px auto 0;padding:12px;border-radius:16px;background:var(--surface);border:1px solid var(--line)}
.qpanel h4{margin:0 0 8px;font-size:.78rem;color:var(--faint);font-weight:700;letter-spacing:.04em;text-transform:uppercase}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:0;border-radius:999px;padding:8px 12px;background:var(--surface2);color:var(--text);font:600 .86rem Inter,system-ui,sans-serif;cursor:pointer;box-shadow:inset 0 0 0 1px var(--line)}
.chip[aria-pressed="true"]{background:var(--accent);color:#191919;box-shadow:none}
.chip:disabled{opacity:.35;cursor:default}
.opts .chip{background:#ece6da;color:#222;box-shadow:none}
.opts .chip.back{background:var(--surface2);color:var(--text);box-shadow:inset 0 0 0 1px var(--line)}
.qnote{margin:0;color:var(--muted);font-size:.9rem}
.qnote+.chips:not(:empty){margin-top:10px}
.choosing .card .fr{box-shadow:inset 0 0 0 2px #ffd166}
.opts .chip:disabled{opacity:.3}
.qpanel.off .chip{pointer-events:none;opacity:.35}
.log{list-style:none;margin:12px auto 0;padding:0;width:min(100%,600px);display:flex;flex-direction:column;gap:4px;font-size:.84rem;color:var(--muted)}
.log li{display:flex;gap:8px}.log li b{margin-left:auto}.log .y{color:var(--online)}.log .n{color:var(--danger)}
.substatus b.y{color:var(--online)}.substatus b.n{color:var(--danger)}
/* gold frames, from an achievement: a shiny rim on every face. Highlights move outside it so they stay easy to see */
.gold .fr::after,.gold.pic::after{content:'';position:absolute;inset:0;border-radius:9px;padding:3px;pointer-events:none;background:linear-gradient(115deg,#c98f14 0 38%,#ffe48c 46%,#fffbe2 50%,#ffe48c 54%,#c98f14 62% 100%) 100% 0/300% 100%;
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0);animation:ffgold 4.5s ease-in-out infinite}
@keyframes ffgold{0%,35%{background-position:100% 0}85%,100%{background-position:0 0}}
.mine .pic{position:relative}
.gold.choosing .card .fr,.gold.picking .card:not(.down) .fr{box-shadow:0 0 0 2px #ffd166}
.gold .card.pick .fr{box-shadow:0 0 0 3px #fff!important}.gold .card.hit .fr{box-shadow:0 0 0 4px var(--online)!important}.gold .card.miss .fr{box-shadow:0 0 0 4px var(--danger)!important}
.looks{display:flex;gap:10px;justify-content:center}
.looks button{flex:1;max-width:150px;display:flex;flex-direction:column;align-items:center;gap:8px;padding:12px 4px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font-weight:700;font-size:.85rem;cursor:pointer}
.looks button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}.looks .card{width:58px;cursor:inherit;display:block}
@media (prefers-reduced-motion:reduce){.card .in{transition:none}.gold .fr::after,.gold.pic::after{animation:none}}
'''
# only what's unlocked shows up (owner's rule), so the panel is hidden for a new player
FRAME_PANEL = r'''    <div class="panel" id="framepanel" hidden>
      <h2>Face frames</h2>
      <div class="looks" id="framepick" role="radiogroup" aria-label="Face frames"></div>
    </div>
'''
GAME_HTML = C.GAME_TOP + r'''    <div class="ffboard" id="ffboard"></div>
    <div class="mine"><div class="pic" id="myface"></div><div><small>Your person</small><b id="myname"></b></div><span class="sp"></span><button class="btn ghost" id="guessbtn" type="button">Make a guess</button></div>
    <div class="qpanel" id="qpanel">
      <h4 id="qhead">Ask a question</h4>
      <p class="qnote" id="qnote" hidden></p>
      <div class="chips" id="cats"></div>
      <div class="opts chips" id="opts" hidden></div>
    </div>
    <ol class="log" id="log"></ol>
''' + C.GAME_BOTTOM
HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>The classic game of guessing who your opponent is! Start by tapping a face to choose your secret person, or tap <b>Pick for me</b> for a random person. Your opponent chooses theirs from the same 24 faces. Find theirs before they find yours. On your turn, tap a category, then a choice, to ask a yes-or-no question. After you guess and you get an answer, you can tap faces to flip them over and eliminate them as potential candidates. You can always flip them back if you think you flipped the wrong person. When you think you know your opponent's secret person, tap <b>Make a guess</b> and choose the person. If you're wrong, you automatically lose, so make sure you are confident in your guess. If you're right, you win!</p>
</div></dialog>'''
GAME_JS = r'''// ---------- the game ----------
// 24 fixed people. Fields: n name, g gender, s skin 0-4, hc hair color ('' when bald), hl long/short/bald,
// gl glasses, hat, fh facial hair (beard/mustache/''), ear earrings, sh shirt color.
const KEY='ff';
const P=[
 ['Alex','boy',1,'brown','short',0,0,'',0,'blue'],['Ben','boy',0,'blonde','short',1,0,'',0,'red'],
 ['Carlos','boy',2,'black','short',0,1,'mustache',0,'green'],['David','boy',3,'','bald',1,0,'beard',0,'yellow'],
 ['Eli','boy',0,'red','short',0,1,'',0,'purple'],['Frank','boy',1,'gray','short',1,0,'mustache',0,'blue'],
 ['Gus','boy',4,'black','short',0,0,'beard',1,'red'],['Hank','boy',0,'','bald',0,0,'beard',0,'green'],
 ['Ivan','boy',2,'brown','long',0,0,'beard',0,'purple'],['Jay','boy',3,'black','short',0,1,'',0,'yellow'],
 ['Leo','boy',1,'blonde','long',1,0,'',0,'green'],['Max','boy',4,'','bald',0,0,'mustache',0,'blue'],
 ['Amy','girl',0,'blonde','long',0,0,'',1,'purple'],['Bea','girl',2,'brown','long',1,0,'',0,'red'],
 ['Cleo','girl',4,'black','short',0,0,'',1,'yellow'],['Dana','girl',1,'red','long',0,1,'',0,'blue'],
 ['Eva','girl',3,'black','long',1,0,'',1,'green'],['Fay','girl',0,'gray','short',1,0,'',0,'purple'],
 ['Gia','girl',2,'brown','short',0,1,'',1,'red'],['Hana','girl',1,'black','long',0,0,'',0,'blue'],
 ['Iris','girl',0,'red','long',0,0,'',1,'green'],['June','girl',3,'brown','long',1,0,'',0,'yellow'],
 ['Kim','girl',1,'blonde','short',0,1,'',0,'purple'],['Lily','girl',4,'blonde','long',0,0,'',1,'red']
].map(a=>({n:a[0],g:a[1],s:a[2],hc:a[3],hl:a[4],gl:a[5],hat:a[6],fh:a[7],ear:a[8],sh:a[9]}));
// categories: [key, label, [[value, button, question]]]
const CATS=[
 ['g','Gender',[['boy','Boy','Is it a boy?'],['girl','Girl','Is it a girl?']]],
 ['hc','Hair color',[['blonde','Blonde','Do they have blonde hair?'],['brown','Brown','Do they have brown hair?'],['black','Black','Do they have black hair?'],['red','Red','Do they have red hair?'],['gray','Gray','Do they have gray hair?']]],
 ['hl','Hair length',[['long','Long','Do they have long hair?'],['short','Short','Do they have short hair?'],['bald','Bald','Are they bald?']]],
 ['gl','Glasses',[[1,'Wears glasses','Do they wear glasses?']]],
 ['hat','Hat',[[1,'Wears a hat','Do they wear a hat?']]],
 ['fh','Facial hair',[['beard','Beard','Do they have a beard?'],['mustache','Mustache','Do they have a mustache?'],['','None','Do they have no facial hair?']]],
 ['ear','Earrings',[[1,'Wears earrings','Do they wear earrings?']]],
 ['sh','Shirt',[['red','Red','Is their shirt red?'],['blue','Blue','Is their shirt blue?'],['green','Green','Is their shirt green?'],['yellow','Yellow','Is their shirt yellow?'],['purple','Purple','Is their shirt purple?']]]];
const CAT=Object.fromEntries(CATS.map(c=>[c[0],c]));
const opt=(c,v)=>CAT[c]&&CAT[c][2].find(o=>o[0]===v);
const has=(p,c,v)=>p[c]===v;
const qText=(c,v)=>opt(c,v)[2];
// ---------- faces ----------
const SKIN=['#f6d2b5','#e8b48f','#c98e63','#9a6440','#6b4329'];
const HAIR={blonde:'#e6bd55',brown:'#74461f',black:'#262321',red:'#c4532a',gray:'#c4c4c4'};
const SHIRT={red:'#e5484d',blue:'#3b82f6',green:'#2f9e55',yellow:'#f5c542',purple:'#8b5cf6'};
function face(p){
  const sk=SKIN[p.s],hr=HAIR[p.hc]||'#3a2a1c',sh=SHIRT[p.sh],girl=p.g==='girl',dk='rgba(0,0,0,.18)';
  let s='<svg viewBox="0 0 100 100" aria-hidden="true">';
  if(p.hl==='long')s+=`<path d="M23 50Q22 16 50 16Q78 16 77 50L81 ${girl?92:80}Q50 ${girl?98:86} 19 ${girl?92:80}Z" fill="${hr}"/>`;
  s+=`<path d="M12 101Q14 79 50 77Q86 79 88 101Z" fill="${sh}"/><path d="M40 77Q50 86 60 77" fill="none" stroke="${dk}" stroke-width="2"/>`;
  s+=`<rect x="43" y="62" width="14" height="17" rx="5" fill="${sk}"/>`;
  s+=`<circle cx="27" cy="50" r="6" fill="${sk}"/><circle cx="73" cy="50" r="6" fill="${sk}"/>`;
  if(p.ear)s+='<circle cx="27" cy="59" r="3.2" fill="#ffd166"/><circle cx="73" cy="59" r="3.2" fill="#ffd166"/>';
  s+=`<ellipse cx="50" cy="48" rx="23" ry="26" fill="${sk}"/>`;
  if(p.hl==='short')s+=girl?`<path d="M26 52Q22 18 50 18Q78 18 74 52Q72 34 62 29Q50 38 33 33Q28 40 26 52Z" fill="${hr}"/>`
    :`<path d="M27 44Q25 19 50 19Q75 19 73 44Q68 30 50 30Q32 30 27 44Z" fill="${hr}"/>`;
  else if(p.hl==='long')s+=`<path d="M27 52Q23 19 50 19Q77 19 73 52Q70 33 58 28Q45 38 27 52Z" fill="${hr}"/>`;
  else s+='<ellipse cx="42" cy="28" rx="7" ry="3.5" fill="#fff" opacity=".22"/>';
  if(p.hat)s+=`<path d="M28 30Q29 8 50 8Q71 8 72 30Z" fill="#3b3b44"/><rect x="26" y="26" width="48" height="6" rx="3" fill="${sh}"/><circle cx="50" cy="7" r="3.6" fill="${sh}"/>`;
  const br=p.hc?hr:'#4a3424';
  s+=`<path d="M36 42Q41 39 46 42M54 42Q59 39 64 42" fill="none" stroke="${br}" stroke-width="2.4" stroke-linecap="round"/>`;
  s+='<circle cx="41" cy="49" r="2.7" fill="#222"/><circle cx="59" cy="49" r="2.7" fill="#222"/>';
  if(girl)s+='<path d="M37.5 47L36 45.5M62.5 47L64 45.5" stroke="#222" stroke-width="1.4" stroke-linecap="round"/>';
  s+=`<path d="M50 52Q48 57 51 58" fill="none" stroke="${dk}" stroke-width="1.8" stroke-linecap="round"/>`;
  const fhc=p.hc==='gray'?HAIR.gray:p.hc?hr:'#3a2a1c';
  if(p.fh==='beard')s+=`<path d="M27 50Q27 78 50 80Q73 78 73 50Q70 64 60 64Q50 68 40 64Q30 64 27 50Z" fill="${fhc}"/>`;
  s+=girl?'<path d="M44 63Q50 68 56 63Q50 65 44 63Z" fill="#c4566a" stroke="#c4566a" stroke-width="1.6" stroke-linejoin="round"/>'
    :'<path d="M44 64Q50 68 56 64" fill="none" stroke="#7a3a2c" stroke-width="2" stroke-linecap="round"/>';
  if(p.fh==='mustache')s+=`<path d="M41 61Q45 56 50 59Q55 56 59 61Q55 60 50 61Q45 60 41 61Z" fill="${fhc}" stroke="${fhc}" stroke-width="1.5" stroke-linejoin="round"/>`;
  if(p.gl)s+='<g fill="rgba(255,255,255,.18)" stroke="#1d1d1d" stroke-width="2.2"><circle cx="41" cy="49" r="7"/><circle cx="59" cy="49" r="7"/></g><path d="M48 49H52M34 48L28 46M66 48L72 46" stroke="#1d1d1d" stroke-width="2"/>';
  return s+'</svg>'}
// ---------- board ----------
(function(){let h='';P.forEach((p,i)=>{h+=`<button class="card" type="button" data-i="${i}" aria-label="${p.n}"><div class="in"><div class="fr">${face(p)}<span>${p.n}</span></div><div class="bk">?</div></div></button>`});$('ffboard').innerHTML=h})();
const cards=[...document.querySelectorAll('#ffboard .card')];
// frames: only Classic is free, Gold comes with an achievement (UNLOCK in /ach.js). Each player sees their own
const FRAMES=['Classic','Gold'];
const frameOpen=i=>i===0||!!(window.ACH&&ACH.UNLOCK.ffframe&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK.ffframe[i]]);
let frameSaved=0;try{frameSaved=+localStorage.getItem('ff-frame')||0}catch(e){}
const myFrame=()=>FRAMES[frameSaved]&&frameOpen(frameSaved)?frameSaved:0;
function paintFrames(){const t=myFrame(),have=FRAMES.map((n,i)=>i).filter(frameOpen);$('framepanel').hidden=have.length<2;
  $('ffboard').classList.toggle('gold',t===1);$('myface').classList.toggle('gold',t===1);
  $('framepick').innerHTML=have.map(i=>`<button type="button" role="radio" data-f="${i}" aria-checked="${i===t}"><span class="${i?'gold':''}"><span class="card"><span class="fr">${face(P[20])}</span></span></span><span>${FRAMES[i]}</span></button>`).join('')}
$('framepick').onclick=e=>{const b=e.target.closest('[data-f]');if(!b)return;frameSaved=+b.dataset.f;try{localStorage.setItem('ff-frame',frameSaved)}catch(x){}paintFrames();const n=$('framepick').querySelector(`[data-f="${frameSaved}"]`);if(n)n.focus()};
paintFrames();if(window.Acct&&Acct.on)Acct.on(paintFrames);
// for achievements, when you win: q = questions you asked before a right guess (null when they lost by guessing wrong)
function reach(k){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if(r[k])return;r[k]=1;Acct.best('ff',k,1)}
function feats(q){if((g.mode==='bot'?g.oppCand.filter(Boolean).length:g.oppUp)===1)reach('clutch');if(q!=null){if(q<=3)reach('quick');if(q===0)reach('first')}}
const upList=a=>a.map((u,i)=>u?i:-1).filter(i=>i>=0);
const opp=()=>g.mode==='bot'?'Bot':g.oppName;
// every value a category can take, including "none" (bald for hair color, no facial hair, no glasses)
const VALS=Object.fromEntries(CATS.map(c=>[c[0],[...new Set(P.map(p=>String(p[c[0]])))]]));
const akey=(c,v)=>c+':'+v;
// a category stays until you get a Yes in it, or until at most one possible answer is left unasked
function catOpen(c){if(g.known[c])return false;return VALS[c].filter(v=>!g.asked[akey(c,v)]).length>1}
const optsLeft=c=>CAT[c][2].map((x,k)=>({x,k})).filter(o=>!g.asked[akey(c,o.x[0])]);
// shuffle the board so boys and girls are mixed: every row of 6 gets 2 to 4 of each
function shuffleBoard(){let o;
  for(let t=0;t<200;t++){o=[...Array(24).keys()];for(let i=23;i>0;i--){const j=Math.random()*(i+1)|0;[o[i],o[j]]=[o[j],o[i]]}
    let ok=true;for(let r=0;r<4&&ok;r++){const b=o.slice(r*6,r*6+6).filter(i=>P[i].g==='boy').length;if(b<2||b>4)ok=false}
    if(ok)break}
  g.order=o;const bd=$('ffboard');for(const i of o)bd.appendChild(cards[i])}
// ---------- rounds ----------
function newRound(){
  const aFirst=g.round%2===1;g.me='me';clearTimeout(botTimer);if(g.rdTimer)clearInterval(g.rdTimer);
  Object.assign(g,{myTurn:g.mode==='bot'?aFirst:(g.seat==='a')===aFirst,secret:null,up:Array(24).fill(true),oppCand:Array(24).fill(true),
    over:false,busy:false,waiting:false,myRe:false,oppRe:false,cat:null,picking:false,pick:null,pendQ:null,pendG:null,log:[],oppSecret:null,oppUp:24,
    choosing:true,ready:false,oppReady:g.mode==='bot',rdTimer:null,asked:{},known:{},marks:[]});
  if(g.mode==='bot')g.oppSecret=Math.random()*24|0;
  $('myface').innerHTML='';$('myname').textContent='Not chosen yet';
  $('mkme').innerHTML='';$('mkopp').innerHTML='';
  for(const c of cards){c.className='card'}
  shuffleBoard();
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;
  $('substatus').textContent='Tap a face to choose your secret person.';
  render()}
function chooseMe(i){if(!g||!g.choosing||g.ready)return;g.secret=i;g.ready=true;g.pick=null;
  $('myface').innerHTML=face(P[i]);$('myname').textContent=P[i].n;blip(620,.08,'triangle',.05);
  if(g.mode==='net'){const gg=g,send=()=>{if(g===gg&&g.choosing&&!g.oppReady)g.link.send({t:'move',r:g.round,m:{k:'rd'}})};send();g.rdTimer=setInterval(send,3000)}
  if(g.oppReady)startPlay();else{$('substatus').textContent='Waiting for '+opp()+' to choose…';render()}}
function startPlay(){g.choosing=false;if(g.rdTimer){clearInterval(g.rdTimer);g.rdTimer=null}
  $('substatus').textContent=g.myTurn?'You go first.':opp()+' goes first.';
  render();if(g.mode==='bot'&&!g.myTurn)botTurn(1300)}
function render(){
  if(!g)return;$('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  const mine=g.up.filter(Boolean).length,theirs=g.mode==='bot'?g.oppCand.filter(Boolean).length:g.oppUp;
  $('smme').textContent=mine+' left';$('smopp').textContent=theirs+' left';
  $('plme').classList.toggle('turn',!g.over&&!g.choosing&&g.myTurn);$('plopp').classList.toggle('turn',!g.over&&!g.choosing&&!g.myTurn);
  const st=$('status');
  if(!g.over){st.className='status';st.textContent=g.choosing?(g.ready?'Waiting for '+opp():'Choose your person'):g.myTurn?(g.waiting?'Asking…':g.picking?'Who is it?':'Your turn'):(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn")}
  const can=!g.over&&!g.choosing&&g.myTurn&&!g.waiting&&!g.busy;
  const choosing=!g.over&&g.choosing&&!g.ready;
  cards.forEach((c,i)=>{c.classList.toggle('down',!g.up[i]);c.classList.toggle('pick',(g.picking||choosing)&&g.pick===i)});
  $('ffboard').classList.toggle('picking',can&&g.picking);$('ffboard').classList.toggle('choosing',choosing);
  const qp=$('qpanel'),hd=$('qhead'),nt=$('qnote'),cs=$('cats'),o=$('opts');
  qp.classList.remove('off');o.hidden=true;cs.hidden=false;nt.hidden=true;cs.innerHTML='';
  if(g.over){qp.hidden=true}
  else{qp.hidden=false;
    if(g.choosing){hd.textContent='Choose your person';nt.hidden=false;
      if(g.ready){nt.textContent='Waiting for '+opp()+' to choose theirs…'}
      else{nt.textContent=g.pick!=null?'Tap Choose to lock in '+P[g.pick].n+', or tap another face.':'Tap any face on the board.';cs.innerHTML='<button class="chip" type="button" data-act="rand">Pick for me</button>'}}
    else if(!g.myTurn){hd.textContent='Their turn';nt.hidden=false;nt.textContent='Waiting for '+opp()+'…'}
    else if(g.waiting){hd.textContent='Your question';nt.hidden=false;nt.textContent='Waiting for '+opp()+' to answer…'}
    else if(g.picking){hd.textContent='Make a guess';nt.hidden=false;nt.textContent='Tap a face, then tap Guess. A wrong guess loses.'}
    else if(g.cat){hd.textContent=CAT[g.cat][1];cs.hidden=true;o.hidden=false;
      o.innerHTML=optsLeft(g.cat).map(({x,k})=>`<button class="chip" type="button" data-k="${k}">${x[1]}</button>`).join('')+'<button class="chip back" type="button" data-k="back">← Back</button>'}
    else{hd.textContent='Ask a question';const open=CATS.filter(c=>catOpen(c[0]));
      if(open.length)cs.innerHTML=open.map(c=>`<button class="chip" type="button" data-c="${c[0]}">${c[1]}</button>`).join('');
      else{nt.hidden=false;nt.textContent='No questions left. Make a guess!'}}}
  const gb=$('guessbtn');
  if(g.choosing){gb.disabled=g.ready||g.pick==null;gb.textContent=g.pick!=null&&!g.ready?'Choose '+P[g.pick].n:'Choose';gb.classList.toggle('ghost',gb.disabled)}
  else{gb.disabled=!can;gb.textContent=g.picking?(g.pick!=null?'Guess '+P[g.pick].n:'Cancel'):'Make a guess';gb.classList.toggle('ghost',!(g.picking&&g.pick!=null))}
  $('log').innerHTML=g.log.slice().reverse().map(e=>`<li><span><span>${e.who}</span>: <span>${e.q}</span></span><b class="${e.a?'y':'n'}">${e.a?'Yes':'No'}</b></li>`).join('')}
$('cats').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b||b.disabled||!g||g.over)return;
  if(b.dataset.act==='rand'){if(g.choosing&&!g.ready)chooseMe(Math.random()*24|0);return}
  if(!g.myTurn||g.waiting||g.choosing||g.picking)return;g.cat=b.dataset.c;blip(520,.03,'triangle',.03);render()});
$('opts').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b||b.disabled||!g||!g.myTurn||g.waiting||g.over||g.choosing||!g.cat)return;
  if(b.dataset.k==='back'){g.cat=null;blip(440,.03,'triangle',.03);render();return}
  const x=CAT[g.cat][2][+b.dataset.k];ask(g.cat,x[0])});
$('guessbtn').onclick=()=>{if(!g||g.over)return;
  if(g.choosing){if(!g.ready&&g.pick!=null)chooseMe(g.pick);return}
  if(!g.myTurn||g.waiting)return;
  if(!g.picking){g.picking=true;g.pick=null;g.cat=null}
  else if(g.pick==null){g.picking=false}
  else{makeGuess(g.pick);return}
  render()};
// tap a face to flip it down (or back up) whenever you like; while guessing or choosing, tapping picks a face instead
$('ffboard').addEventListener('click',e=>{const c=e.target.closest('.card');if(!c||!g||g.over)return;const i=+c.dataset.i;
  if(g.choosing){if(g.ready)return;g.pick=g.pick===i?null:i;blip(600,.03,'triangle',.03);render();return}
  if(g.picking){if(!g.myTurn||g.waiting||!g.up[i])return;g.pick=g.pick===i?null:i;blip(600,.03,'triangle',.03);render();return}
  g.up[i]=!g.up[i];blip(g.up[i]?560:380,.04,'triangle',.04);render();
  if(g.mode==='net'){clearTimeout(g.nTimer);const gg=g;g.nTimer=setTimeout(()=>{if(g===gg&&!g.over)g.link.send({t:'move',r:g.round,m:{k:'n',n:g.up.filter(Boolean).length}})},400)}});
// flip down everyone ruled out, a few at a time
function flipOut(arr,c,v,ans){const gone=[];for(let i=0;i<24;i++)if(arr[i]&&has(P[i],c,v)!==ans){arr[i]=false;gone.push(i)}return gone}
function showAnswer(who,c,v,ans){
  g.log.push({who,q:qText(c,v),a:ans});
  $('substatus').innerHTML=`<span>${who==='You'?'You asked':who+' asked'}</span>: <span>${qText(c,v)}</span> <b class="${ans?'y':'n'}">${ans?'Yes':'No'}</b>`;
  blip(ans?660:300,.12,'triangle',.06)}
// ---------- my turn ----------
function ask(c,v){g.cat=null;g.asked[akey(c,v)]=1;
  if(g.mode==='net'){g.waiting=true;g.pendQ={c,v};g.link.send({t:'move',r:g.round,m:{k:'q',c,v}});render();return}
  g.waiting=true;render();const gg=g;setTimeout(()=>{if(g===gg&&!g.over)gotAnswer(c,v,has(P[g.oppSecret],c,v))},450)}
function gotAnswer(c,v,ans){g.waiting=false;g.pendQ=null;if(ans)g.known[c]=1;showAnswer('You',c,v,ans);g.myTurn=false;
  $('substatus').innerHTML+=' <span style="color:var(--faint)">· <span>tap faces to flip them</span></span>';render();
  if(g.mode==='bot'&&!g.over)botTurn(3000)}
function makeGuess(i){g.picking=false;
  if(g.mode==='net'){g.waiting=true;g.pendG=i;g.link.send({t:'move',r:g.round,m:{k:'g',id:i,sec:g.secret}});render();return}
  myGuessResult(i,i===g.oppSecret,g.oppSecret)}
function myGuessResult(i,ok,sec){g.waiting=false;g.pendG=null;if(sec>=0&&sec<24)g.oppSecret=sec;
  if(ok)feats(Object.keys(g.asked).length);
  reveal(i,ok,sec);
  endRound(ok?'me':'opp',ok?`It was ${P[i].n}!`:`It was ${P[sec]?P[sec].n:'someone else'}, not ${P[i].n}.`)}
function reveal(i,ok,sec){g.marks=g.marks||[];if(ok){cards[i].classList.add('hit');g.marks.push([i,'hit'])}else{cards[i].classList.add('miss');g.marks.push([i,'miss']);if(P[sec]){cards[sec].classList.add('hit');g.marks.push([sec,'hit'])}}}
// ---------- their turn ----------
function theirQuestion(c,v){if(!opt(c,v))return;const ans=has(P[g.secret],c,v);
  if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{k:'a',ans}});
  flipOut(g.oppCand,c,v,ans);showAnswer(opp(),c,v,ans);g.myTurn=true;render()}
function theirGuess(i,sec){if(!(i>=0&&i<24))return;const ok=i===g.secret;
  if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{k:'gr',ok,sec:g.secret}});
  if(sec>=0&&sec<24)g.oppSecret=sec;
  if(!ok)feats(null);
  if(!ok&&P[g.oppSecret]){cards[g.oppSecret].classList.add('hit');g.marks=[[g.oppSecret,'hit']]}
  endRound(ok?'opp':'me',ok?`${opp()} guessed ${P[i].n}. That's your person!`:`${opp()} guessed ${P[i].n}, but yours is ${P[g.secret].n}.`)}
function theirMove(m){if(!g||g.over||!m)return;
  if(m.k==='rd'){if(!g.oppReady){g.oppReady=true;if(g.ready&&g.choosing)startPlay();else render()}if(g.ready)g.link.send({t:'move',r:g.round,m:{k:'rda'}});return}
  if(m.k==='rda'){if(!g.oppReady){g.oppReady=true;if(g.ready&&g.choosing)startPlay()}return}
  if(m.k==='q'&&g.choosing&&g.ready){g.oppReady=true;startPlay()}
  if(m.k==='q'&&!g.myTurn)theirQuestion(m.c,m.v);
  else if(m.k==='a'&&g.waiting&&g.pendQ)gotAnswer(g.pendQ.c,g.pendQ.v,!!m.ans);
  else if(m.k==='g'&&!g.myTurn)theirGuess(+m.id,+m.sec);
  else if(m.k==='gr'&&g.waiting&&g.pendG!=null)myGuessResult(g.pendG,!!m.ok,+m.sec);
  else if(m.k==='n'&&m.n>=0&&m.n<=24){g.oppUp=m.n|0;render()}}
// rejoin: put the board back in its shuffled order, with your person, the flipped faces and any reveal
const rjBusy=()=>false;
function restoreView(){const bd=$('ffboard');if(Array.isArray(g.order))for(const i of g.order)bd.appendChild(cards[i]);
  for(const c of cards)c.className='card';for(const [i,cl] of g.marks||[])if(cards[i])cards[i].classList.add(cl);
  if(g.secret!=null&&P[g.secret]){$('myface').innerHTML=face(P[g.secret]);$('myname').textContent=P[g.secret].n}else{$('myface').innerHTML='';$('myname').textContent='Not chosen yet'}
  $('mkme').innerHTML='';$('mkopp').innerHTML='';
  if(g.mode==='net'&&g.choosing&&g.ready&&!g.oppReady){const gg=g;g.rdTimer=setInterval(()=>{if(g===gg&&g.choosing&&!g.oppReady)g.link.send({t:'move',r:g.round,m:{k:'rd'}})},3000)}
  render()}
// your own questions and guesses are asked again locally (answers you gave are redone when their question is replayed)
function replayOwn(mv){if(!mv)return;if(mv.k==='q'&&g.myTurn&&!g.waiting)ask(mv.c,mv.v);else if(mv.k==='g'&&g.myTurn&&!g.waiting)makeGuess(+mv.id)}
// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(g.over)return;if(g.waiting){g.waiting=false;render()}if(!g.myTurn&&!g.choosing)botTurn(1300)}

// ---------- bots ----------
// The bot never guesses until only one person is left, so it never guesses wrong.
// Easy asks any question that helps. Normal picks one of the better ones.
// Hard always asks the question that splits the remaining people closest to half.
const useful=(cand,c,v)=>{let y=0;for(const i of cand)if(has(P[i],c,v))y++;return y>0&&y<cand.length};
function botTurn(wait){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.myTurn||g.choosing)return;
  const cand=upList(g.oppCand),L=g.level,rnd=a=>a[Math.random()*a.length|0];
  if(cand.length===1){theirGuess(cand[0],g.oppSecret);return}
  const qs=[];for(const c of CATS)for(const o of c[2])if(useful(cand,c[0],o[0])){let y=0;for(const i of cand)if(has(P[i],c[0],o[0]))y++;qs.push({c:c[0],v:o[0],d:Math.abs(y-cand.length/2)+Math.random()*.01})}
  if(!qs.length){theirGuess(cand[0],g.oppSecret);return}
  qs.sort((a,b)=>a.d-b.d);const q=L==='hard'?qs[0]:L==='normal'?rnd(qs.slice(0,3)):rnd(qs);
  theirQuestion(q.c,q.v)},wait||3000)}
// local tests only
if(location.hostname==='localhost'&&/[?&]fftest/.test(location.search))window.__ff={g:()=>g,P,ask,makeGuess,render};
'''
ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="7" y="12" width="22" height="28" rx="4" fill="#ece6da"/><rect x="35" y="12" width="22" height="28" rx="4" fill="#2c2c2c" stroke="#3a3a3a" stroke-width="1.5"/><circle cx="18" cy="25" r="7" fill="#e8b48f"/><path d="M11 24Q11 16 18 16Q25 16 25 24Q22 19 18 19Q14 19 11 24Z" fill="#74461f"/><path d="M9 40Q10 33 18 33Q26 33 27 40Z" fill="#3b82f6"/><text x="46" y="32" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="14" fill="#555">?</text><rect x="7" y="44" width="50" height="9" rx="4.5" fill="#ffd166"/></svg>'''

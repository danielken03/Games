// Best-time leaderboard for Sudoku and Minesweeper: a popup with Easy / Normal / Hard tabs.
// TimesLB.open(game, mode)                 show the board
// TimesLB.submit(game, mode, seconds[, more]) post a finished time (signed-in players only) -> {best, rank} or null
// TimesLB.fmt(game, seconds)               how times are written for that game
(function(){
const MODES={sudoku:[['easy','Easy'],['normal','Normal'],['hard','Hard']],ms:[['easy','Easy'],['normal','Normal'],['hard','Hard']],golf:[['h9','9 holes'],['h18','18 holes']],hf:[['normal','Normal'],['plus','High Five +']],sol:[['spider','Spider'],['klondike','Klondike']],blk:[['m6','6×6'],['m9','9×9']],jug:[['balls','Balls'],['clubs','Clubs'],['rings','Rings']]};
const TITLE={sudoku:'Sudoku',ms:'Minesweeper',golf:'Mini Golf',hf:'High Five Dice',sol:'Solitaire',blk:'Color Fit',jug:'Juggling'};
const fmt=(game,t,secs)=>{t=+t;if(game==='jug')return t.toLocaleString()+(secs!=null?` (${Math.floor(secs/60)}:${String(secs%60).padStart(2,'0')})`:'');if(game==='golf')return t+' strokes';if(game==='hf')return t.toLocaleString();const m=Math.floor(t/60),s=t-m*60;
  return game==='ms'||game==='sol'||game==='blk'?m+':'+(s<10?'0':'')+s.toFixed(1):m+':'+String(Math.round(s)).padStart(2,'0')};
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const css=document.createElement('style');css.textContent=`
.tlb .tabs{display:flex;background:var(--bg);border:1px solid var(--line);border-radius:999px;padding:3px}
.tlb .tabs button{flex:1;border:0;background:none;padding:8px 10px;border-radius:999px;font-weight:600;color:var(--muted)}
.tlb .tabs button[aria-selected="true"]{background:var(--accent);color:var(--accent-ink)}
.tlb ol{list-style:none;margin:0;padding:0;max-height:min(50vh,420px);overflow-y:auto;counter-reset:r}
.tlb li{display:grid;grid-template-columns:2em auto 1fr auto;align-items:center;gap:8px;padding:7px 10px;border-radius:10px;counter-increment:r}
.tlb li:nth-child(odd){background:rgba(255,255,255,.025)}
.tlb li.me{background:rgba(255,209,102,.12);outline:1px solid rgba(255,209,102,.35)}
.tlb li::before{content:counter(r);color:var(--faint);font-variant-numeric:tabular-nums}
.tlb li:nth-child(-n+3)::before{color:var(--accent);font-weight:700}
.tlb .n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.tlb .n.dev{justify-self:start;max-width:100%;font-weight:700;background:linear-gradient(90deg,#ff5a6a,#ffb35a,#ffe45a,#6ee87a,#5ac8ff,#a07bff,#ff5a6a);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:tlbrain 3s linear infinite}
@keyframes tlbrain{to{background-position:200% center}}
.tlb .s{font-variant-numeric:tabular-nums;font-weight:600}
.tlb .note{color:var(--muted);font-size:.9rem;margin:0;min-height:1.2em}`;
document.head.appendChild(css);
const d=document.createElement('dialog');d.className='tlb';d.setAttribute('aria-labelledby','tlbt');
d.innerHTML=`<div class="dlg"><button class="x" type="button" aria-label="Close">×</button><h3 id="tlbt">Leaderboard</h3>
<div class="tabs" role="tablist" aria-label="Difficulty"></div>
<ol></ol><p class="note" aria-live="polite"></p></div>`;
const add=()=>document.body.appendChild(d);if(document.body)add();else document.addEventListener('DOMContentLoaded',add);
d.querySelector('.x').onclick=()=>d.close();d.addEventListener('click',e=>{if(e.target===d)d.close()});
let cur={game:'sudoku',mode:'easy'};
async function load(){
  for(const b of d.querySelectorAll('[data-m]'))b.setAttribute('aria-selected',b.dataset.m===cur.mode?'true':'false');
  const list=d.querySelector('ol'),note=d.querySelector('.note');list.textContent='';note.textContent='Loading…';
  try{const r=await fetch(`/api/times?game=${cur.game}&mode=${cur.mode}`,{cache:'no-store'}),j=await r.json().catch(()=>({}));
    if(!r.ok)throw new Error(j.error);
    const me=window.Acct&&Acct.profile&&Acct.profile.name;
    list.innerHTML=(j.entries||[]).map(e=>`<li class="${e.name===me?'me':''}">${window.Acct?Acct.avatar(e.av,22):''}<span class="n${(window.Acct&&Acct.ncOf?Acct.ncOf(e).rainbow:e.dev)?' dev':''}" style="${window.Acct&&Acct.ncStyle?Acct.ncStyle(e):''}">${esc(e.name)}</span><span class="s">${fmt(cur.game,e.time,e.secs)}</span></li>`).join('');
    note.textContent=(j.entries||[]).length?(me?'':'Sign in on the home screen to get on the leaderboard.'):(cur.game==='golf'||cur.game==='hf'||cur.game==='jug'?'No scores yet. Be the first!':'No times yet. Be the first!')}
  catch(e){note.textContent=e.message||'The leaderboard could not be reached.'}}
async function submit(game,mode,time,more){   // more: {secs} for Juggling
  if(!window.Acct||!Acct.profile)return null;
  // no connection: keep the time and send it once back online
  if(!navigator.onLine){if(Acct.later)Acct.later('times',{game,mode,time,...more});return null}
  try{const token=await Acct.token();if(!token)return null;
    const r=await fetch('/api/times',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,game,mode,time,...more})});
    const j=await r.json().catch(()=>({}));return r.ok?j:null}catch(e){if(e instanceof TypeError&&Acct.later)Acct.later('times',{game,mode,time,...more});return null}}
window.TimesLB={open(game,mode){cur={game,mode:mode||MODES[game][0][0]};d.querySelector('#tlbt').textContent=TITLE[game]+' leaderboard';
  const tabs=d.querySelector('.tabs');tabs.innerHTML=MODES[game].map(([k,l])=>`<button type="button" role="tab" data-m="${k}">${l}</button>`).join('');
  for(const b of tabs.children)b.onclick=()=>{cur.mode=b.dataset.m;load()};d.showModal();load()},submit,fmt};
})();

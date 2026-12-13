import board_common as C

CSS = C.CSS + r'''
.board .frame{fill:#3b2414}
.board .lt{fill:#ecd9b6}.board .dk{fill:#a8774e}
/* piece colours reach the shared shapes through these variables */
.pw{--pf:#f6f1e6;--ps:#2a2a2a;--pd:#2a2a2a}.pb{--pf:#2b2b2b;--ps:#0e0e0e;--pd:#9a9a9a}
.coord{fill:#6b4a2e;font-size:15px}
.promo{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.promo button{aspect-ratio:1;border-radius:14px;border:1px solid var(--line2);background:#ecd9b6;padding:6px}
.promo svg{width:100%;height:100%}
.capt{display:flex;flex-wrap:wrap;gap:0;min-height:16px;justify-content:flex-start}
.pl.r .capt{justify-content:flex-end}
.capt svg{width:15px;height:15px;margin-right:-3px}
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
''' + C.GAME_BOTTOM + r'''
<dialog id="promo" aria-labelledby="promot"><div class="dlg">
  <h3 id="promot">Promote to</h3>
  <div class="promo" id="promobtns"></div>
</div></dialog>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <ul>
    <li>Tap one of your pieces to see where it can go, then tap a dot. Rings mark captures.</li>
    <li>Checkmate the other king to win: put it in check with no way out.</li>
    <li>All the usual rules apply: castling, en passant, and promotion (you choose the piece).</li>
    <li>It's a draw by stalemate, three repetitions, 50 moves without a capture or pawn move, or when neither side can checkmate.</li>
    <li>White moves first, and you swap colors every round.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
// b[0..63], row 0 is the 8th rank (Black's back row). White pieces are uppercase. White moves first.
const KEY='chess',SQ=100;
const colorOf=p=>!p?'':p===p.toUpperCase()?'w':'b',other=s=>s==='w'?'b':'w';
function newPos(){const b=Array(64).fill(''),back='rnbqkbnr';for(let c=0;c<8;c++){b[c]=back[c];b[8+c]='p';b[48+c]='P';b[56+c]=back[c].toUpperCase()}
  return {b,turn:'w',castle:{K:1,Q:1,k:1,q:1},ep:-1,half:0}}
const N8=[[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]],K8=[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]],
  DIAG=[[-1,-1],[-1,1],[1,-1],[1,1]],ORTH=[[-1,0],[1,0],[0,-1],[0,1]];
const on=(r,c)=>r>=0&&r<8&&c>=0&&c<8;
// is square i attacked by side s?
function attacked(b,i,s){const r=i>>3,c=i&7,up=s==='w'?1:-1;
  for(const dc of [-1,1]){const rr=r+up,cc=c+dc;if(on(rr,cc)&&b[rr*8+cc]===(s==='w'?'P':'p'))return true}
  for(const [dr,dc] of N8){const rr=r+dr,cc=c+dc;if(on(rr,cc)&&b[rr*8+cc]===(s==='w'?'N':'n'))return true}
  for(const [dr,dc] of K8){const rr=r+dr,cc=c+dc;if(on(rr,cc)&&b[rr*8+cc]===(s==='w'?'K':'k'))return true}
  for(const [dirs,set] of [[DIAG,'BQ'],[ORTH,'RQ']])for(const [dr,dc] of dirs){let rr=r+dr,cc=c+dc;
    while(on(rr,cc)){const p=b[rr*8+cc];if(p){if(colorOf(p)===s&&set.includes(p.toUpperCase()))return true;break}rr+=dr;cc+=dc}}
  return false}
const kingAt=(b,s)=>b.indexOf(s==='w'?'K':'k');
const inCheck=(P,s)=>attacked(P.b,kingAt(P.b,s),other(s));
function pseudo(P){const b=P.b,s=P.turn,out=[];
  for(let i=0;i<64;i++){const p=b[i];if(colorOf(p)!==s)continue;const r=i>>3,c=i&7,t=p.toUpperCase();
    const add=(to,extra)=>out.push(Object.assign({from:i,to},extra||{}));
    if(t==='P'){const d=s==='w'?-1:1,start=s==='w'?6:1,last=s==='w'?0:7,r1=r+d;
      const push=(to,ex)=>{if((to>>3)===last)for(const pr of 'QRBN')add(to,Object.assign({promo:pr},ex));else add(to,ex)};
      if(on(r1,c)&&!b[r1*8+c]){push(r1*8+c);if(r===start&&!b[(r+2*d)*8+c])add((r+2*d)*8+c,{dbl:1})}
      for(const dc of [-1,1]){const cc=c+dc;if(!on(r1,cc))continue;const to=r1*8+cc;
        if(b[to]&&colorOf(b[to])!==s)push(to);else if(to===P.ep)add(to,{ep:1})}}
    else if(t==='N'||t==='K'){for(const [dr,dc] of t==='N'?N8:K8){const rr=r+dr,cc=c+dc;if(on(rr,cc)&&colorOf(b[rr*8+cc])!==s)add(rr*8+cc)}
      if(t==='K'){const home=s==='w'?60:4;
        if(i===home&&!attacked(b,i,other(s))){
          if(P.castle[s==='w'?'K':'k']&&!b[i+1]&&!b[i+2]&&b[i+3]===(s==='w'?'R':'r')&&!attacked(b,i+1,other(s))&&!attacked(b,i+2,other(s)))add(i+2,{castle:'K'});
          if(P.castle[s==='w'?'Q':'q']&&!b[i-1]&&!b[i-2]&&!b[i-3]&&b[i-4]===(s==='w'?'R':'r')&&!attacked(b,i-1,other(s))&&!attacked(b,i-2,other(s)))add(i-2,{castle:'Q'})}}}
    else for(const [dr,dc] of t==='B'?DIAG:t==='R'?ORTH:DIAG.concat(ORTH)){let rr=r+dr,cc=c+dc;
      while(on(rr,cc)){const q=b[rr*8+cc];if(q){if(colorOf(q)!==s)add(rr*8+cc);break}add(rr*8+cc);rr+=dr;cc+=dc}}}
  return out}
function make(P,m){const b=P.b.slice(),s=P.turn,p=b[m.from];const cap=b[m.to]||(m.ep?b[m.to+(s==='w'?8:-8)]:'');
  b[m.to]=m.promo?(s==='w'?m.promo:m.promo.toLowerCase()):p;b[m.from]='';
  if(m.ep)b[m.to+(s==='w'?8:-8)]='';
  if(m.castle==='K'){b[m.to-1]=b[m.to+1];b[m.to+1]=''}else if(m.castle==='Q'){b[m.to+1]=b[m.to-2];b[m.to-2]=''}
  const cs=Object.assign({},P.castle);
  if(p==='K'){cs.K=0;cs.Q=0}if(p==='k'){cs.k=0;cs.q=0}
  for(const [sq,k] of [[63,'K'],[56,'Q'],[7,'k'],[0,'q']])if(m.from===sq||m.to===sq)cs[k]=0;
  return {b,turn:other(s),castle:cs,ep:m.dbl?(m.from+m.to)/2:-1,half:(p.toUpperCase()==='P'||cap)?0:P.half+1,cap}}
function legal(P){return pseudo(P).filter(m=>{const Q=make(P,m);return !attacked(Q.b,kingAt(Q.b,P.turn),Q.turn)})}
const keyOf=P=>P.b.map(p=>p||'.').join('')+P.turn+Object.values(P.castle).join('')+P.ep;
function insufficient(b){const rest=b.filter(p=>p&&p.toUpperCase()!=='K');return !rest.length||(rest.length===1&&'BN'.includes(rest[0].toUpperCase()))}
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

// ---------- rounds ----------
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'w':'b'):((g.seat==='a')===aFirst?'w':'b');
  Object.assign(g,{P:newPos(),over:false,busy:false,myRe:false,oppRe:false,last:null,sel:null,reps:{},taken:{w:[],b:[]}});
  $('mkme').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'K':'k')}</g>`;$('mkopp').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'k':'K')}</g>`;
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  paintSquares();startTurn();draw()}
function startTurn(){
  g.moves=legal(g.P);g.sel=null;const k=keyOf(g.P);g.reps[k]=(g.reps[k]||0)+1;
  const mover=g.P.turn;
  if(!g.moves.length){if(inCheck(g.P,mover))endRound(other(mover),'Checkmate.');else endRound(null,'Stalemate.');return}
  if(g.reps[k]>=3){endRound(null,'The same position came up three times.');return}
  if(g.P.half>=100){endRound(null,'50 moves without a capture or pawn move.');return}
  if(insufficient(g.P.b)){endRound(null,'Neither side has enough to checkmate.');return}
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
  g.P=make(before,m);g.last=m;g.sel=null;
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
function commit(m){if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{from:m.from,to:m.to,promo:m.promo||null}});play(m,g.me)}
function theirMove(mv){if(!g||g.over||g.P.turn===g.me||!mv)return;const m=g.moves.find(o=>o.from===mv.from&&o.to===mv.to&&(o.promo||null)===(mv.promo||null));if(m)play(m,g.P.turn)}

// rejoin: redraw the position from g; your own move is found in the legal moves and played again
function restoreView(){$('mkme').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'K':'k')}</g>`;$('mkopp').innerHTML=`<g transform="translate(50 52) scale(.95)">${pieceSVG(g.me==='w'?'k':'K')}</g>`;
  g.sel=null;g.moves=legal(g.P);paintSquares();draw();render()}
function replayOwn(mv){if(!mv||g.P.turn!==g.me)return;const m=legal(g.P).find(o=>o.from===mv.from&&o.to===mv.to&&(o.promo||null)===(mv.promo||null));if(m)play(m,g.me)}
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
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="8" y="8" width="48" height="48" rx="5" fill="#a8774e"/><g fill="#ecd9b6"><rect x="8" y="8" width="12" height="12"/><rect x="32" y="8" width="12" height="12"/><rect x="20" y="20" width="12" height="12"/><rect x="44" y="20" width="12" height="12"/><rect x="8" y="32" width="12" height="12"/><rect x="32" y="32" width="12" height="12"/><rect x="20" y="44" width="12" height="12"/><rect x="44" y="44" width="12" height="12"/></g><g transform="translate(32 33) scale(.42)" stroke="#2a2a2a" stroke-width="3" stroke-linejoin="round" fill="#f6f1e6"><path d="M-24 36H24V30Q24 25 18 25H-18Q-24 25-24 30Z"/><path d="M-16 25Q-15 6-20-10H20Q15 6 16 25Z"/><path d="M-20-10C-22-24-8-28 0-20C8-28 22-24 20-10Z"/><path d="M-3-42H3V-36H9V-30H3V-22H-3V-30H-9V-36H-3Z"/></g></svg>'''

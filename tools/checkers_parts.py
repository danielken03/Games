import board_common as C

CSS = C.CSS + r'''
.board .frame{fill:#4a2e18}
.board .lt{fill:#ecd9b6}.board .dk{fill:#7b4b2a}
/* Midnight: black with white lines, and a white rim on the dark pieces */
.board.mid .frame{fill:#000;stroke:#e9e9e9;stroke-width:3}.board.mid .lt{fill:#262626}.board.mid .dk{fill:#000}.mid .lt,.mid .dk{stroke:#e9e9e9;stroke-width:2}
.mid{--rim:#f1f1f1}.mid .dot{fill:rgba(255,255,255,.55)}.mid .sq-last{fill:rgba(255,209,102,.3)}
.boards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.boards button{display:flex;flex-direction:column;align-items:center;gap:8px;padding:12px;border-radius:14px;border:2px solid var(--line2);background:var(--bg);color:var(--muted);font-weight:700;cursor:pointer}
.boards button[aria-checked="true"]{border-color:var(--accent);color:var(--ink)}.boards svg{width:96px;height:96px;display:block}
.bmini .frame{fill:#4a2e18}.bmini .lt{fill:#ecd9b6}.bmini .dk{fill:#7b4b2a}.bmini.mid .frame{fill:#000}.bmini.mid .lt{fill:#262626}.bmini.mid .dk{fill:#000}
'''

# only what's unlocked shows up (owner's rule), so the panel is hidden for a new player
BOARD_PANEL = r'''    <div class="panel" id="boardpanel" hidden>
      <h2>Board</h2>
      <div class="boards" id="boardpick" role="radiogroup" aria-label="Board"></div>
    </div>
'''

GAME_HTML = C.GAME_TOP + r'''    <div class="board" id="boardwrap">
      <svg viewBox="-24 -24 848 848" id="svg">
        <defs>
          <g id="pd"><circle r="38" fill="#262626"/><circle r="32" fill="none" stroke="#454545" stroke-width="9" stroke-dasharray="3.2 3.2"/><circle r="24" fill="#333"/><circle r="24" fill="none" stroke="#4d4d4d" stroke-width="2"/><ellipse cx="-9" cy="-11" rx="10" ry="5" fill="#fff" opacity=".12"/><circle r="37" style="fill:none;stroke:var(--rim,transparent);stroke-width:2.6"/></g>
          <g id="pr"><circle r="38" fill="#c9343c"/><circle r="32" fill="none" stroke="#a5262d" stroke-width="9" stroke-dasharray="3.2 3.2"/><circle r="24" fill="#e5484d"/><circle r="24" fill="none" stroke="#f06b6f" stroke-width="2"/><ellipse cx="-9" cy="-11" rx="10" ry="5" fill="#fff" opacity=".2"/></g>
          <path id="crown" d="M-15 8 L-17 -8 L-8 0 L0 -12 L8 0 L17 -8 L15 8 Z" fill="#ffd166" stroke="#a87b14" stroke-width="2" stroke-linejoin="round"/>
        </defs>
        <rect class="frame" x="-24" y="-24" width="848" height="848" rx="22"/>
        <g id="squares"></g>
        <g id="marks"></g>
        <g id="pieces"></g>
        <g id="hints"></g>
        <rect id="hit" x="0" y="0" width="800" height="800" fill="transparent"/>
      </svg>
    </div>
''' + C.GAME_BOTTOM

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <p>Clear all of your opponent's checkers to win the game. Each checker moves diagonally and forward towards your opponent's side of the board. To move, tap the checker you want to move and the space you want to move it to. Jump over an opponent's piece into the empty square behind it to capture it. Jumping is optional, but once you jump you keep jumping while you can. Checkers can only move forward, but if you reach the back row of your opponent's zone, your piece is promoted to a king and can move forwards and backwards. Win by capturing every piece or leaving your opponent with no moves. Black moves first, and you swap colors every round.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
// 8x8, played on the dark squares. b[r*8+c]: 'd'/'D' black man/king, 'r'/'R' red man/king.
// Black starts on rows 0-2 and moves down the board; red starts on rows 5-7 and moves up. Black moves first.
const KEY='ck',SQ=100;
const side=p=>p?p.toLowerCase():'',other=s=>s==='d'?'r':'d',isKing=p=>p==='D'||p==='R';
function newBoard(){const b=Array(64).fill('');for(let r=0;r<8;r++)for(let c=0;c<8;c++)if((r+c)%2===1){if(r<3)b[r*8+c]='d';else if(r>4)b[r*8+c]='r'}return b}
const dirsOf=p=>isKing(p)?[[1,-1],[1,1],[-1,-1],[-1,1]]:p==='d'?[[1,-1],[1,1]]:[[-1,-1],[-1,1]];
const inb=(r,c)=>r>=0&&r<8&&c>=0&&c<8;
const crowns=(p,to)=>(p==='d'&&(to>>3)===7)||(p==='r'&&(to>>3)===0);
// every legal move for a side: jumps are optional, but a jump keeps going while it can (crowning ends it)
function legal(b,s){const jumps=[],steps=[];
  for(let i=0;i<64;i++){const p=b[i];if(side(p)!==s)continue;const r=i>>3,c=i&7;
    (function jump(at,piece,path,caps){let more=false;const ar=at>>3,ac=at&7;
      for(const [dr,dc] of dirsOf(piece)){const mr=ar+dr,mc=ac+dc,lr=ar+2*dr,lc=ac+2*dc;if(!inb(lr,lc))continue;const mid=mr*8+mc,land=lr*8+lc;
        if(side(b[mid])!==other(s)||caps.includes(mid))continue;if(b[land]&&land!==i)continue;
        more=true;const np=path.concat(land),nc=caps.concat(mid);
        if(!isKing(piece)&&crowns(piece,land))jumps.push({path:np,caps:nc});else jump(land,piece,np,nc)}
      if(!more&&caps.length)jumps.push({path,caps})})(i,p,[i],[]);
    for(const [dr,dc] of dirsOf(p)){const nr=r+dr,nc=c+dc;if(inb(nr,nc)&&!b[nr*8+nc])steps.push({path:[i,nr*8+nc],caps:[]})}}
  return jumps.concat(steps)}
function apply(b,m){const n=b.slice(),from=m.path[0],to=m.path[m.path.length-1];let p=n[from];n[from]='';for(const c of m.caps)n[c]='';
  if(!isKing(p)&&crowns(p,to))p=p.toUpperCase();n[to]=p;return n}
const sameMove=(a,b)=>a.path.join()===b.path.join();

// ---------- drawing (your side always at the bottom) ----------
const flip=()=>g&&g.me==='d';
const xy=i=>{let r=i>>3,c=i&7;if(flip()){r=7-r;c=7-c}return [c*SQ+50,r*SQ+50]};
(function(){let h='';for(let r=0;r<8;r++)for(let c=0;c<8;c++)h+=`<rect class="${(r+c)%2?'dk':'lt'}" x="${c*SQ}" y="${r*SQ}" width="${SQ}" height="${SQ}"/>`;$('squares').innerHTML=h})();
const pieceSVG=p=>`<use href="#p${side(p)}"/>${isKing(p)?'<use href="#crown"/>':''}`;
function draw(anim){
  let h='';for(let i=0;i<64;i++)if(g.b[i]){const [x,y]=xy(i);h+=`<g class="pc" data-i="${i}" style="transform:translate(${x}px,${y}px)">${pieceSVG(g.b[i])}</g>`}
  if(anim)for(const i of anim.caps||[]){const [x,y]=xy(i);h+=`<g class="pc cap" style="transform:translate(${x}px,${y}px)">${pieceSVG(anim.capPieces[i])}</g>`}
  $('pieces').innerHTML=h;
  if(anim){const el=$('pieces').querySelector(`[data-i="${anim.to}"]`);if(el){const [fx,fy]=xy(anim.from),[tx,ty]=xy(anim.to);
      el.classList.add('noanim');el.style.transform=`translate(${fx}px,${fy}px)`;el.getBoundingClientRect();el.classList.remove('noanim');requestAnimationFrame(()=>{el.style.transform=`translate(${tx}px,${ty}px)`})}
    requestAnimationFrame(()=>{for(const c of $('pieces').querySelectorAll('.cap'))c.classList.add('gone')});setTimeout(()=>{for(const c of $('pieces').querySelectorAll('.cap'))c.remove()},400)}
  marks()}
function marks(){
  let m='',hn='';
  if(g.last)for(const i of [g.last.path[0],g.last.path[g.last.path.length-1]]){const [x,y]=xy(i);m+=`<rect class="sq-last" x="${x-50}" y="${y-50}" width="${SQ}" height="${SQ}"/>`}
  const my=!g.over&&!g.busy&&g.turn===g.me;
  if(my){
    if(g.done.length){const at=g.done[g.done.length-1],[x,y]=xy(at);m+=`<rect class="sq-sel" x="${x-50}" y="${y-50}" width="${SQ}" height="${SQ}"/>`;
      for(const to of new Set(prefixed().map(o=>o.path[g.done.length]))){const [a,b]=xy(to);hn+=`<circle class="dot" cx="${a}" cy="${b}" r="16"/>`}}
    else for(const i of new Set(g.moves.map(o=>o.path[0]))){const [x,y]=xy(i);hn+=`<circle class="can" cx="${x}" cy="${y}" r="42"/>`}}
  $('marks').innerHTML=m;$('hints').innerHTML=hn}

// ---------- boards ----------
// Wood is free, Midnight comes with an achievement (UNLOCK in /ach.js) and only shows once unlocked. Each player sees their own
const BOARDS={wood:'Wood',midnight:'Midnight'};
const boardOpen=k=>k==='wood'||!!(window.ACH&&ACH.UNLOCK.ckboard&&window.Acct&&Acct.profile&&Acct.profile.ach&&Acct.profile.ach[ACH.UNLOCK.ckboard[k]]);
let boardSaved='wood';try{boardSaved=localStorage.getItem('ck-board')||'wood'}catch(e){}
function paintBoards(){const t=BOARDS[boardSaved]&&boardOpen(boardSaved)?boardSaved:'wood',have=Object.keys(BOARDS).filter(boardOpen);
  $('boardwrap').classList.toggle('mid',t==='midnight');$('boardpanel').hidden=have.length<2;if(have.length<2)return;
  let sq='';for(let i=0;i<16;i++)sq+=`<rect class="${((i>>2)+i)%2?'dk':'lt'}" x="${i%4*100}" y="${(i>>2)*100}" width="100" height="100"/>`;
  const pc=(p,c,r)=>`<g transform="translate(${c*100+50} ${r*100+50})">${pieceSVG(p)}</g>`;
  $('boardpick').innerHTML=have.map(k=>`<button type="button" role="radio" data-b="${k}" aria-checked="${k===t}"><svg class="bmini${k==='midnight'?' mid':''}" viewBox="-16 -16 432 432"><rect class="frame" x="-14" y="-14" width="428" height="428" rx="20"/>${sq}${pc('d',1,0)}${pc('d',3,0)}${pc('d',2,1)}${pc('r',1,2)}${pc('r',0,3)}${pc('R',2,3)}</svg><span>${BOARDS[k]}</span></button>`).join('')}
$('boardpick').onclick=e=>{const b=e.target.closest('[data-b]');if(!b)return;boardSaved=b.dataset.b;try{localStorage.setItem('ck-board',boardSaved)}catch(x){}paintBoards();const n=$('boardpick').querySelector(`[data-b="${boardSaved}"]`);if(n)n.focus()};

// ---------- for achievements ----------
function reach(k,v){if(!window.Acct||!g)return;const r=g.rep||(g.rep={});if((r[k]||0)>=v)return;r[k]=v;Acct.best('ck',k,v)}

// ---------- rounds ----------
function newRound(){
  const aFirst=g.round%2===1;
  g.me=g.mode==='bot'?(aFirst?'d':'r'):((g.seat==='a')===aFirst?'d':'r');
  Object.assign(g,{b:newBoard(),turn:'d',over:false,busy:false,myRe:false,oppRe:false,last:null,quiet:0,done:[],kings:0});
  $('mkme').innerHTML=`<g transform="translate(50 50) scale(1.25)"><use href="#p${g.me}"/></g>`;$('mkopp').innerHTML=`<g transform="translate(50 50) scale(1.25)"><use href="#p${other(g.me)}"/></g>`;
  $('actions').hidden=true;$('sub').textContent='';$('again').disabled=false;$('substatus').textContent='';
  startTurn();draw()}
function startTurn(){g.moves=legal(g.b,g.turn);g.done=[];
  if(!g.moves.length){if(g.turn!==g.me&&count(g.me)>=6)reach('left',count(g.me));endRound(other(g.turn),g.turn===g.me?'You have no moves left.':'They have no moves left.');return}
  if(g.quiet>=80){endRound(null,'40 moves each without a capture.');return}
  render();if(g.mode==='bot'&&g.turn!==g.me)botMove()}
function count(s){return g.b.filter(p=>side(p)===s).length}
function render(){
  if(!g)return;$('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  $('smme').textContent=count(g.me)+' pieces';$('smopp').textContent=count(other(g.me))+' pieces';
  $('plme').classList.toggle('turn',!g.over&&g.turn===g.me);$('plopp').classList.toggle('turn',!g.over&&g.turn!==g.me);
  if(!g.over){const st=$('status');st.className='status';st.textContent=g.turn===g.me?'Your turn':(g.mode==='bot'?'Bot is thinking…':g.oppName+"'s turn");
    if(g.turn===g.me)$('substatus').textContent=''}
  marks()}
// play a whole move (all its hops), animating hop by hop; the piece is crowned when it lands for good
function play(m,who){
  const gg=g,start=g.b.slice();let k=0,cur=start.slice();g.busy=true;g.sel=null;g.done=[];
  const hop=()=>{if(g!==gg)return;
    if(k>=m.path.length-1){const was=start[m.path[0]],to=m.path[m.path.length-1];g.b=apply(start,m);g.last=m;
      const crowned=!isKing(was)&&isKing(g.b[to]);g.quiet=m.caps.length||crowned?0:g.quiet+1;if(crowned)blip(880,.18,'triangle',.07);
      // your own: pieces jumped in this move, and pieces crowned this game (g.kings)
      if(who===g.me){if(m.caps.length>=3)reach('jump',m.caps.length);if(crowned){g.kings=(g.kings||0)+1;if(g.kings>=3)reach('kings',g.kings)}}
      g.busy=false;draw();g.turn=other(who);startTurn();return}
    const from=m.path[k],to=m.path[k+1],cap=m.caps[k],capPieces={};if(cap!=null)capPieces[cap]=cur[cap];
    const nb=cur.slice();nb[to]=nb[from];nb[from]='';if(cap!=null)nb[cap]='';cur=nb;g.b=nb;
    draw({from,to,caps:cap!=null?[cap]:[],capPieces});blip(cap!=null?260:420,.06,'triangle',.06);k++;setTimeout(hop,320)};
  hop()}
const prefixed=()=>g.moves.filter(o=>o.path.slice(0,g.done.length).join()===g.done.join());
$('hit').addEventListener('click',e=>{if(!g||g.over||g.busy||g.turn!==g.me)return;
  const p=$('svg').createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform($('svg').getScreenCTM().inverse());
  let c=Math.floor(q.x/SQ),r=Math.floor(q.y/SQ);if(c<0||r<0||c>7||r>7)return;if(flip()){r=7-r;c=7-c}const i=r*8+c;
  if(g.done.length){const nexts=new Set(prefixed().map(o=>o.path[g.done.length]));
    if(nexts.has(i)){g.done.push(i);const left=prefixed();
      // once only one way is left (or the path is complete), play it
      const whole=left.find(o=>o.path.length===g.done.length);
      if(left.length===1||whole){commit(whole||left[0]);return}
      blip(420,.04,'triangle',.04);marks();return}
    if(g.done.length>1)return;   // partway through a jump: keep going with this piece
  }
  if(g.moves.some(o=>o.path[0]===i)&&!(g.done.length===1&&g.done[0]===i)){g.done=[i];blip(520,.03,'triangle',.03)}else g.done=[];
  marks()});
function commit(m){if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{path:m.path}});play(m,g.me)}
function theirMove(mv){if(!g||g.over||g.turn===g.me||!mv||!Array.isArray(mv.path))return;const m=g.moves.find(o=>o.path.join()===mv.path.join());if(m)play(m,g.turn)}

// rejoin: redraw the board from g; your own move is found in the legal moves and played again
function restoreView(){$('mkme').innerHTML=`<g transform="translate(50 50) scale(1.25)"><use href="#p${g.me}"/></g>`;$('mkopp').innerHTML=`<g transform="translate(50 50) scale(1.25)"><use href="#p${other(g.me)}"/></g>`;
  g.sel=null;g.moves=legal(g.b,g.turn);draw();render()}
function replayOwn(mv){if(!mv||!Array.isArray(mv.path)||g.turn!==g.me)return;const m=legal(g.b,g.turn).find(o=>o.path.join()===mv.path.join());if(m)play(m,g.me)}
// bot games after a refresh: let the bot go on if it's its turn
function botKick(){if(!g.over&&g.turn!==g.me)botMove()}

// ---------- bots ----------
// Easy often plays any move. Normal looks 4 moves ahead, Hard 7 (and values kings, the back row and the centre).
function evalB(b,s){let v=0;for(let i=0;i<64;i++){const p=b[i];if(!p)continue;const r=i>>3,c=i&7;let x=isKing(p)?165:100;
    if(!isKing(p))x+=(side(p)==='d'?r:7-r)*3;if(c>=2&&c<=5&&r>=2&&r<=5)x+=4;if(!isKing(p)&&((side(p)==='d'&&r===0)||(side(p)==='r'&&r===7)))x+=6;
    v+=side(p)===s?x:-x}return v}
function negamax(b,s,d,al,be){const ms=legal(b,s);if(!ms.length)return -10000-d;if(!d)return evalB(b,s);
  ms.sort((a,c)=>c.caps.length-a.caps.length);let best=-1e9;
  for(const m of ms){const v=-negamax(apply(b,m),other(s),d-1,-be,-al);if(v>best)best=v;if(v>al)al=v;if(al>=be)break}return best}
function pick(b,s,level){const ms=legal(b,s);if(ms.length===1)return ms[0];const rnd=a=>a[Math.random()*a.length|0];
  if(level==='easy'&&Math.random()<.45)return rnd(ms);
  const d=level==='easy'?1:level==='normal'?4:7;
  const sc=ms.map(m=>({m,v:-negamax(apply(b,m),other(s),d-1,-1e9,1e9)+Math.random()*(level==='hard'?2:level==='normal'?12:30)})).sort((a,c)=>c.v-a.v);
  return sc[0].m}
function botMove(){clearTimeout(botTimer);const gg=g;botTimer=setTimeout(()=>{if(g!==gg||g.over||g.turn===g.me)return;if(g.busy){botMove();return}
  play(pick(g.b,g.turn,g.level),g.turn)},500+Math.random()*400)}
paintBoards();if(window.Acct&&Acct.on)Acct.on(paintBoards);
// local tests only
if(location.hostname==='localhost'&&/[?&]cktest/.test(location.search))window.__ck={g:()=>g,commit,startTurn,draw,stop:()=>clearTimeout(botTimer),play};
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><rect x="8" y="8" width="48" height="48" rx="5" fill="#4a2e18"/><g fill="#ecd9b6"><rect x="11" y="11" width="10.5" height="10.5"/><rect x="32" y="11" width="10.5" height="10.5"/><rect x="21.5" y="21.5" width="10.5" height="10.5"/><rect x="42.5" y="21.5" width="10.5" height="10.5"/><rect x="11" y="32" width="10.5" height="10.5"/><rect x="32" y="32" width="10.5" height="10.5"/><rect x="21.5" y="42.5" width="10.5" height="10.5"/><rect x="42.5" y="42.5" width="10.5" height="10.5"/></g><g fill="#7b4b2a"><rect x="21.5" y="11" width="10.5" height="10.5"/><rect x="42.5" y="11" width="10.5" height="10.5"/><rect x="11" y="21.5" width="10.5" height="10.5"/><rect x="32" y="21.5" width="10.5" height="10.5"/><rect x="21.5" y="32" width="10.5" height="10.5"/><rect x="42.5" y="32" width="10.5" height="10.5"/><rect x="11" y="42.5" width="10.5" height="10.5"/><rect x="32" y="42.5" width="10.5" height="10.5"/></g><circle cx="26.75" cy="16.25" r="4.3" fill="#262626"/><circle cx="37.25" cy="26.75" r="4.3" fill="#e5484d"/><circle cx="16.25" cy="47.75" r="4.3" fill="#e5484d"/><circle cx="47.75" cy="16.25" r="4.3" fill="#262626"/></svg>'''

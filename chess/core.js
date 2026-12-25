// Chess rules, shared by the page (window.ChessCore) and the server (lib/fn/chess.js checks private-room moves with it).
// b[0..63], row 0 is the 8th rank (Black's back row). White pieces are uppercase. White moves first.
(function(root){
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
const same=(o,mv)=>o.from===mv.from&&o.to===mv.to&&(o.promo||null)===(mv.promo||null);
const api={colorOf,other,newPos,attacked,kingAt,inCheck,make,legal,keyOf,insufficient,same};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ChessCore=api;
})(typeof window!=='undefined'?window:this);

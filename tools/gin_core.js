// ---------- Gin Rummy rules (shared by the page and the node tests in tools/test_gin.js) ----------
// Cards are ids 0-51: suit = id/13 (0 spades, 1 hearts, 2 diamonds, 3 clubs), rank = id%13+1 (Ace low, King 13).
const SUITS=['♠︎','♥︎','♦︎','♣︎'],RKS=['','A','2','3','4','5','6','7','8','9','10','J','Q','K'];
const cs=id=>id/13|0,cr=id=>id%13+1,cv=id=>Math.min(id%13+1,10),cid=(s,r)=>s*13+r-1;
const cname=id=>RKS[cr(id)]+SUITS[cs(id)];
const sum=a=>a.reduce((t,c)=>t+cv(c),0);
// every meld that can be made from these cards: sets of 3 or 4 of a rank, runs of 3+ in one suit
function allMelds(cards){
  const out=[],byR={},byS=[[],[],[],[]];
  for(const c of cards){(byR[cr(c)]=byR[cr(c)]||[]).push(c);byS[cs(c)].push(c)}
  for(const r in byR){const a=byR[r];if(a.length===4){out.push(a.slice());for(let i=0;i<4;i++)out.push(a.filter((_,j)=>j!==i))}else if(a.length===3)out.push(a.slice())}
  for(const s of byS){s.sort((x,y)=>cr(x)-cr(y));
    for(let i=0;i<s.length;i++){let j=i;while(j+1<s.length&&cr(s[j+1])===cr(s[j])+1)j++;for(let e=i+2;e<=j;e++)out.push(s.slice(i,e+1))}}
  return out}
// the arrangement with the least deadwood. extra: layoff groups {m:[ids],k} (at most one per knocker meld k)
function arrange(cards,extra){
  const idx=new Map(cards.map((c,i)=>[c,i]));
  const groups=allMelds(cards).map(m=>({m,k:-1})).concat(extra||[]);
  const masks=groups.map(gr=>gr.m.reduce((a,c)=>a|1<<idx.get(c),0)),vals=groups.map(gr=>sum(gr.m));
  // prefer more saved points, then fewer layoff cards (keep your own melds)
  let best={save:-1,lay:99,pick:[]};const cur=[];
  (function rec(start,used,km,save,lay){
    if(save>best.save||(save===best.save&&lay<best.lay))best={save,lay,pick:cur.slice()};
    for(let i=start;i<groups.length;i++){if(masks[i]&used)continue;const k=groups[i].k;if(k>=0&&(km>>k&1))continue;
      cur.push(i);rec(i+1,used|masks[i],k>=0?km|1<<k:km,save+vals[i],lay+(k>=0?groups[i].m.length:0));cur.pop()}
  })(0,0,0,0,0);
  const melds=best.pick.filter(i=>groups[i].k<0).map(i=>groups[i].m),lay=best.pick.filter(i=>groups[i].k>=0).flatMap(i=>groups[i].m);
  const used=new Set(best.pick.flatMap(i=>groups[i].m));
  return {dw:sum(cards)-best.save,melds,lay,dead:cards.filter(c=>!used.has(c))}}
const deadwood=cards=>arrange(cards).dw;
// cards the defender could lay off on each of the knocker's melds
function layGroups(melds,def){
  const has=new Set(def),out=[];
  melds.forEach((m,k)=>{
    if(cr(m[0])===cr(m[1])){if(m.length===3)for(let s=0;s<4;s++){const id=cid(s,cr(m[0]));if(!m.includes(id)&&has.has(id))out.push({m:[id],k})}return}
    const s=cs(m[0]),rs=m.map(cr),lo=Math.min(...rs),hi=Math.max(...rs),low=[],high=[];
    for(let r=lo-1;r>=1&&has.has(cid(s,r));r--)low.push(cid(s,r));
    for(let r=hi+1;r<=13&&has.has(cid(s,r));r++)high.push(cid(s,r));
    for(let a=0;a<=low.length;a++)for(let b=0;b<=high.length;b++)if(a+b)out.push({m:low.slice(0,a).concat(high.slice(0,b)),k})});
  return out}
// a knock: kHand is the knocker's 10 cards after the face-down discard, or all 11 for Big Gin (nothing left to discard)
function settle(kHand,dHand){
  const K=arrange(kHand),gin=K.dw===0,D=gin?arrange(dHand):arrange(dHand,layGroups(K.melds,dHand));
  const r={gin,kdw:K.dw,ddw:D.dw,kMelds:K.melds,kDead:K.dead,dMelds:D.melds,dDead:D.dead,lay:D.lay};
  if(gin){r.win='k';if(kHand.length===11)r.big=true;r.pts=(r.big?50:25)+D.dw}else if(D.dw>K.dw){r.win='k';r.pts=D.dw-K.dw}else{r.win='d';r.under=true;r.pts=K.dw-D.dw+25}
  return r}
// the least deadwood after discarding one of these cards (not the one just taken from the pile)
function bestDiscard(hand,not){let best=null;
  for(const c of hand){if(c===not)continue;const dw=deadwood(hand.filter(x=>x!==c));if(!best||dw<best.dw||(dw===best.dw&&cv(c)>cv(best.c)))best={c,dw}}
  return best}
// a seeded shuffle, so both players' pages deal the same cards
function seedOf(str){let h=1779033703^str.length;for(let i=0;i<str.length;i++){h=Math.imul(h^str.charCodeAt(i),3432918353);h=h<<13|h>>>19}return h>>>0}
function shuffled(seed){let a=seed>>>0;const rnd=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  const d=[...Array(52).keys()];for(let i=51;i>0;i--){const j=rnd()*(i+1)|0;[d[i],d[j]]=[d[j],d[i]]}return d}

// ---------- bots ----------
// A bot only sees what a player would: its own hand, the discard pile, and the cards the other player took from it.
// info: {hand, top (pile top or null), pile, oppPick (cards they took from the pile and still hold), oppDis, stock (count), level}
function unseenOf(info){const seen=new Set([...info.hand,...info.pile,...info.oppPick]);return [...Array(52).keys()].filter(c=>!seen.has(c))}
// how close the unmelded cards are to becoming melds: outs for pairs and near-runs among the deadwood
function potential(hand,U){const A=arrange(hand),d=A.dead;let p=0;
  for(let i=0;i<d.length;i++)for(let j=i+1;j<d.length;j++){const x=d[i],y=d[j];
    if(cr(x)===cr(y)){for(let s=0;s<4;s++){const id=cid(s,cr(x));if(id!==x&&id!==y&&U.has(id))p++}}
    else if(cs(x)===cs(y)){const lo=Math.min(cr(x),cr(y)),hi=Math.max(cr(x),cr(y)),s=cs(x);
      if(hi-lo===1){if(lo>1&&U.has(cid(s,lo-1)))p++;if(hi<13&&U.has(cid(s,hi+1)))p++}
      else if(hi-lo===2&&U.has(cid(s,lo+1)))p++}}
  // a card that extends one of our melds
  for(const m of A.melds){if(cr(m[0])===cr(m[1])){if(m.length===3)for(let s=0;s<4;s++){const id=cid(s,cr(m[0]));if(!m.includes(id)&&U.has(id))p+=.5}}
    else{const s=cs(m[0]),rs=m.map(cr),lo=Math.min(...rs),hi=Math.max(...rs);if(lo>1&&U.has(cid(s,lo-1)))p+=.5;if(hi<13&&U.has(cid(s,hi+1)))p+=.5}}
  return {dw:A.dw,p}}
// how likely the other player wants this card (Hard only): they took cards near it from the pile
function danger(c,info){let d=0;
  for(const p of info.oppPick){if(cr(p)===cr(c))d+=7;else if(cs(p)===cs(c)&&Math.abs(cr(p)-cr(c))<=2)d+=5}
  for(const p of info.oppDis){if(cr(p)===cr(c))d-=2}
  return Math.max(0,d)}
const W={easy:.3,normal:0,hard:.9,danger:.6};
function handValue(hand,U,level){const q=potential(hand,U);return q.dw-W[level]*q.p}
function botDiscard(info,not){const U=new Set(unseenOf(info)),lv=info.level,h=info.hand;
  if(lv==='easy'){const A=arrange(h),pool=(A.dead.length?A.dead:h).filter(c=>c!==not);
    if(Math.random()<.5)return pool.reduce((a,c)=>cv(c)>cv(a)?c:a,pool[0]);return pool[Math.random()*pool.length|0]}
  let best=null;for(const c of h){if(c===not)continue;let v=handValue(h.filter(x=>x!==c),U,lv);if(lv==='hard')v+=danger(c,info)*W.danger;v+=Math.random()*.01;
    if(!best||v<best.v)best={c,v}}
  return best.c}
// take the pile's top card?
function botTakes(info){const t=info.top;if(t==null)return false;const h=info.hand,lv=info.level;
  const now=deadwood(h),withT=h.concat([t]),after=bestDiscard(withT,t);
  const melds=arrange(withT).melds.some(m=>m.includes(t));
  if(lv==='easy')return melds&&Math.random()<.75;
  if(melds&&after.dw<now)return true;
  if(lv==='normal')return after.dw<=now-4;
  const U=new Set(unseenOf(info));
  return handValue(withT.filter(x=>x!==botDiscard({...info,hand:withT},t)),U,'hard')<handValue(h,U,'hard')-3}
// Big Gin: after drawing, all 11 cards are in melds
const bigGin=hand=>hand.length===11&&deadwood(hand)===0;
// after drawing: knock (and with which card), or discard
function botKnock(info,not){const b=bestDiscard(info.hand,not);if(!b)return null;
  if(b.dw===0)return b.c;if(b.dw>10)return null;
  if(info.level==='hard'){const lim=info.stock>22?10:info.stock>14?7:info.stock>8?5:3;return b.dw<=lim?b.c:null}
  return b.c}
if(typeof module!=='undefined')module.exports={SUITS,RKS,cs,cr,cv,cid,cname,allMelds,arrange,deadwood,layGroups,settle,bestDiscard,bigGin,seedOf,shuffled,unseenOf,botDiscard,botTakes,botKnock,W};

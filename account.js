// Accounts for every game on the site: sign in (Google or guest), username, avatar, stats.
// Load it in <head> with <script src="/firebase-config.js"></script><script src="/account.js"></script>.
// Games use window.Acct:
//   Acct.profile            {name, av, anon, dev} or null (cached, so it's there right away)
//   Acct.on(fn)             called whenever sign-in or the profile changes
//   Acct.record(game,key,r) r = 'w' | 'l' | 'd'       (does nothing when signed out)
//   Acct.best(game,key,v,low) -> Promise<{best,isBest}|null>
//   Acct.avatar(av,size)    SVG markup for an avatar
//   Acct.badge(el,av,show)  puts a small avatar in front of a name
//   Acct.later(kind,body)   keep a stat or leaderboard time made offline; it's sent once back online
(function(){
const CFG=window.FIREBASE_CONFIG||{};
const ofetch=window.fetch.bind(window);
const LS={get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
// local testing only: a pretend sign-in on localhost, so the site can be tried without Firebase
const FAKE=location.hostname==='localhost'&&(/[?&]fakeauth/.test(location.search)||LS.get('games-fakeauth'));
if(FAKE)LS.set('games-fakeauth',1);

// ---------- avatars (placeholders until the real art is ready) ----------
const AV=[
 ['#ff7a9a','M12 4l2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z'],
 ['#5ac8ff','M12 20s-7-4.4-7-9.6A3.9 3.9 0 0 1 12 8a3.9 3.9 0 0 1 7 2.4C19 15.6 12 20 12 20z'],
 ['#ffd166','M13 3L6 13h5l-1 8 7-10h-5z'],
 ['#8ab4ff','M15 4a8 8 0 1 0 5 13A7 7 0 0 1 15 4z'],
 ['#3ddc6a','M19 5c-8 0-14 4-14 11 0 1 .2 2 .5 3C7 13 11 10 16 9c-4 2-7 5-8.5 9.5C15 19 19 14 19 5z'],
 ['#f5c542','M4 17l1.5-9 4 4L12 6l2.5 6 4-4L20 17z'],
 ['#c792ff','M12 3l7 9-7 9-7-9z'],
 ['#ff9f43','M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4.5 2-7 2 1 3 3 3 4 1-2 1-5 1-8z'],
 ['#4dd4c6','M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z'],
 ['#e5484d','M9 18V6l10-2v12M9 18a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0zM19 16a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z'],
 ['#a3e36b','M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 9a4.5 4.5 0 0 1-.5 9z'],
 ['#ffb36b','M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM9 10h.01M15 10h.01M8.5 14a4 4 0 0 0 7 0'],
 ['#ff8fbf','M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6L19 19M5 19l1.4-1.4M17.6 6.4L19 5'],
 ['#7aa2ff','M6 20V10a6 6 0 0 1 12 0v10l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5zM10 11h.01M14 11h.01'],
 ['#d6d2c8','M5 12a7 7 0 0 1 14 0v1H5zM4 13h16M9 17h6'],
 ['#6be0a0','M4 20V5l4.5 4.5h7L20 5v15z'],
];
const STROKE=new Set([9,11,12,13,14]);
// avatar 99 is the developer's kenndoesdev K logo. Everyone sees it, but only the developer account can pick it (the server checks).
const DEV_AV=99,KLOGO='M164 192L164 18L108 18L52 18L52 25C52 28 52 36 51 42C51 48 51 56 52 61L52 70L73 70L94 70L94 81C95 87 95 142 95 203L94 314L73 314L52 314L52 322C52 326 52 337 52 347C52 357 52 365 52 365C52 366 77 366 108 366L164 366L164 192ZM322 340L322 314L314 314C299 314 291 309 285 297L282 291L281 261C280 234 280 230 278 224C274 212 265 201 255 196C252 195 249 193 249 193C249 193 251 192 254 191C259 188 268 181 272 174C274 172 276 166 278 162C280 154 280 153 280 129C280 115 280 101 281 97C282 89 285 83 290 78C296 72 300 71 312 70L322 70L322 44L322 18L304 18C284 18 273 19 261 23C238 31 223 46 216 70C215 74 215 82 214 110C213 144 213 146 211 151C207 163 197 170 182 174L174 176L174 194L174 212L182 213C195 215 204 220 209 229C213 237 214 242 214 271C214 301 215 311 219 321C228 346 248 360 283 365C284 366 294 366 304 366L322 366L322 340Z';
const isAv=av=>av===DEV_AV||!!AV[av];
function avatar(av,size){const s=size||40;
  if(av===DEV_AV)return `<svg class="acct-av" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#fff"/><path transform="translate(12 12) scale(0.0389) translate(-186.0 -191.5)" d="${KLOGO}" fill="#191919"/></svg>`;
  av=AV[av]?av:0;const [c,d]=AV[av];
  const glyph=STROKE.has(av)?`<path d="${d}" fill="none" stroke="#191919" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`:`<path d="${d}" fill="#191919"/>`;
  return `<svg class="acct-av" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="${c}"/><g transform="translate(4.2 4.2) scale(.65)">${glyph}</g></svg>`}
const st=document.createElement('style');
st.textContent='.acct-av{flex:none;display:inline-block;vertical-align:middle;border-radius:50%}.acct-badge{display:inline-flex;align-items:center;gap:6px;max-width:100%}.acct-badge>span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}';
document.head.appendChild(st);
function badge(el,av,show){if(!el)return;const name=el.textContent;
  if(show&&av!=null&&isAv(av)){el.innerHTML=`<span class="acct-badge">${avatar(av,18)}<span></span></span>`;el.querySelector('.acct-badge>span').textContent=name}}

// ---------- state ----------
const A={profile:LS.get('games-acct'),signedIn:!!LS.get('games-acct'),user:null,ready:null,enabled:!!(CFG.apiKey||FAKE),avatar,badge,AV_COUNT:AV.length,DEV_AV};
const subs=[];A.on=fn=>{subs.push(fn);try{fn(A)}catch(e){}};
const emit=()=>{for(const f of subs)try{f(A)}catch(e){}};
function setProfile(p){A.profile=p;LS.set('games-acct',p);
  // the games' own name boxes use these, so your username shows everywhere
  if(p&&p.name)try{localStorage.setItem('games-name',p.name);localStorage.setItem('gloop-name',p.name)}catch(e){}
  hideNameBoxes();emit()}
if(A.profile&&A.profile.name)try{localStorage.setItem('games-name',A.profile.name);localStorage.setItem('gloop-name',A.profile.name)}catch(e){}

let auth=null,fb=null,fakeUser=null;
async function token(){
  if(FAKE)return fakeUser?'fake:'+fakeUser.uid+(fakeUser.anon?':anon':''):null;
  if(!auth||!auth.currentUser)return null;
  try{return await auth.currentUser.getIdToken()}catch(e){return null}}
A.token=token;
async function api(op,body){const t=await token();if(!t)throw new Error('Please sign in first.');
  const r=await fetch('/api/account',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({op,token:t},body||{}))});
  const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||'Something went wrong. Try again.');return j}
A.api=api;

async function refresh(){
  const j=await api('me');A.stats=j.stats||{};A.elo=j.elo||{};A.elon=j.elon||{};setProfile(j.profile);
  // the developer link (?dev=...) from Gloop also turns on the rainbow name for this account
  const key=devKey();if(key&&j.profile&&!j.profile.dev){try{await api('dev',{key});const k=await api('me');A.stats=k.stats||{};A.elo=k.elo||{};A.elon=k.elon||{};setProfile(k.profile)}catch(e){}}
  return j}
A.refresh=refresh;
function devKey(){try{const u=new URL(location.href),k=u.searchParams.get('dev');if(k)localStorage.setItem('gloop-dev',k);return localStorage.getItem('gloop-dev')||''}catch(e){return ''}}

async function onUser(u){
  A.user=u;A.signedIn=!!u;
  if(!u){A.stats={};setProfile(null);return}
  try{await refresh()}catch(e){emit()}}

A.ready=(async()=>{
  if(!A.enabled){A.signedIn=false;emit();return}
  if(FAKE){fakeUser=LS.get('games-fakeuser');await onUser(fakeUser?{uid:fakeUser.uid,isAnonymous:!!fakeUser.anon}:null);return}
  try{
    const V='10.12.2',base='https://www.gstatic.com/firebasejs/'+V+'/';
    const [app,a]=await Promise.all([import(base+'firebase-app.js'),import(base+'firebase-auth.js')]);
    fb=a;auth=a.getAuth(app.initializeApp(CFG));
    await new Promise(res=>{let first=true;a.onAuthStateChanged(auth,async u=>{await onUser(u);if(first){first=false;res()}})});
  }catch(e){A.enabled=false;emit()}
})();

// ---------- sign in / out ----------
A.signInGoogle=async()=>{
  if(FAKE){fakeUser={uid:'g'+Math.random().toString(36).slice(2,10)};LS.set('games-fakeuser',fakeUser);await onUser({uid:fakeUser.uid});return}
  await fb.signInWithPopup(auth,new fb.GoogleAuthProvider())};
A.signInGuest=async()=>{
  if(FAKE){fakeUser={uid:'a'+Math.random().toString(36).slice(2,10),anon:1};LS.set('games-fakeuser',fakeUser);await onUser({uid:fakeUser.uid,isAnonymous:true});return}
  await fb.signInAnonymously(auth)};
// a guest adds Google and keeps the same account and stats
A.linkGoogle=async()=>{
  if(FAKE){fakeUser.anon=0;LS.set('games-fakeuser',fakeUser);await refresh();return 'linked'}
  try{await fb.linkWithPopup(auth.currentUser,new fb.GoogleAuthProvider());await auth.currentUser.getIdToken(true);await refresh();return 'linked'}
  catch(e){
    if(e&&e.code==='auth/credential-already-in-use')return 'exists';
    throw e}};
A.useExistingGoogle=async()=>{await A.signOut();await A.signInGoogle()};
A.signOut=async()=>{try{await A.push.forget()}catch(e){}if(FAKE){fakeUser=null;LS.set('games-fakeuser',null);await onUser(null);return}await fb.signOut(auth)};
A.setup=async(name,av)=>{const j=await api('setup',{name,av,dev:devKey()||undefined});await refresh();return j};
A.deleteAccount=async()=>{
  await api('delete');
  if(FAKE){await A.signOut();return}
  const u=auth.currentUser;
  try{await fb.deleteUser(u)}
  catch(e){if(e&&e.code==='auth/requires-recent-login'&&!u.isAnonymous){await fb.reauthenticateWithPopup(u,new fb.GoogleAuthProvider());await fb.deleteUser(u)}else{await A.signOut()}}
  await onUser(null)};

// ---------- online ratings ----------
// a game tells us which online match it's in; each finished game is reported to that game's server,
// which moves both players' ratings once their reports agree (bot games are never rated)
let cur=null;
const tabPid=()=>{try{return sessionStorage.getItem('games-pid')||''}catch(e){return ''}};
A.match=(api,mid,n)=>{cur={api,mid,n:n|0}};
A.matchN=()=>cur?cur.n:0;   // how many results this match has reported (kept across a rejoin)
async function report(body){if(!cur||!A.signedIn)return;const c=cur,t=await token();if(!t)return;
  try{await ofetch(c.api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({op:'result',pid:tabPid(),mid:c.mid,token:t},body))})}catch(e){}}
// the other player walked out: you win, once the server sees they're really gone (checked again a little later)
A.oppLeft=()=>{if(!cur)return;const n=cur.n;report({n,r:'w',left:1});setTimeout(()=>report({n,r:'w',left:1}),25000);setTimeout(()=>report({n,r:'w',left:1}),50000)};

// ---------- stats ----------
A.record=(game,key,r)=>{if(key==='online'&&cur){report({n:cur.n,r});cur.n++}if(!A.signedIn)return;const f=game+':'+key+':'+r;
  if(offline()){A.later('record',{game,key,r});if(A.stats)A.stats[f]=(+A.stats[f]||0)+1;return}
  api('record',{game,key,r}).then(()=>{if(A.stats)A.stats[f]=(+A.stats[f]||0)+1}).catch(e=>{if(offline(e))A.later('record',{game,key,r})})};
A.best=async(game,key,v,low)=>{if(!A.signedIn)return null;
  if(offline()){A.later('best',{game,key,v,low:!!low});return null}
  try{const j=await api('best',{game,key,v,low:!!low});if(A.stats)A.stats[game+':best_'+key]=j.best;return j}catch(e){if(offline(e))A.later('best',{game,key,v,low:!!low});return null}};

// ---------- offline ----------
// no connection: stats and leaderboard times wait here and go out once we're back online
const offline=e=>!navigator.onLine||(e instanceof TypeError);
A.offline=()=>!navigator.onLine;
A.later=(kind,body)=>{const q=LS.get('games-outbox')||[];q.push({kind,body});LS.set('games-outbox',q.slice(-200))};
let flushing=false;
async function flush(){
  const q=LS.get('games-outbox');if(flushing||!q||!q.length||!A.signedIn||!navigator.onLine)return;flushing=true;
  try{while(true){const list=LS.get('games-outbox')||[];if(!list.length)break;const it=list[0];
    try{if(it.kind==='times'){const t=await token();if(!t)break;const r=await ofetch('/api/times',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({token:t},it.body))});if(!r.ok&&r.status>=500)break}
      else await api(it.kind,it.body)}
    catch(e){if(offline(e))break}           // still no connection: try again later; any other error drops it
    LS.set('games-outbox',(LS.get('games-outbox')||[]).slice(1))}}
  finally{flushing=false}
  if(A.signedIn)refresh().catch(()=>{})}
addEventListener('online',()=>{A.ready.then(flush)});
A.ready.then(()=>setTimeout(flush,1500));
// the installed app keeps a copy of the site so it opens and plays offline (see /sw.js)
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))
  addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}));

// ---------- the games' name boxes ----------
// signed in with a username: the "Your name" box isn't needed, your username is used
function hideNameBoxes(){
  const p=A.profile,named=!!(p&&p.name);
  for(const id of ['name','mpname']){const inp=document.getElementById(id);if(!inp)continue;
    if(named)inp.value=p.name;const lab=inp.closest('label');if(lab)lab.hidden=named}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',hideNameBoxes);else hideNameBoxes();

// ---------- your username goes along when you look for a match or post a score ----------
// (the server checks the sign-in token and uses your username and avatar)
const MP=/\/api\/(mp|curl|gloopt|ttt|dab|bs|man|c4|bg|cards|gf|gin|ck|chess|cc|pool|golf|ff|carrom|ws|mj|wb|hf|leaderboard)$/,OPS=new Set(['queue','qpoll','room','join','quick']);

window.fetch=async(input,init)=>{
  try{const url=typeof input==='string'?input:input.url,path=new URL(url,location.href).pathname;
    if(A.signedIn&&init&&init.method==='POST'&&typeof init.body==='string'&&MP.test(path)){
      const b=JSON.parse(init.body);
      if(path==='/api/leaderboard'||OPS.has(b.op)){const t=await token();if(t){b.token=t;init=Object.assign({},init,{body:JSON.stringify(b)})}}}}
  catch(e){}
  return ofetch(input,init)};

// ---------- friends: who's online, game invites, joining from an invite ----------
const GAMES={gloop:['Gloop Gloop','/gloop/'],hf:['High Five Dice','/highfive/'],curl:['Curling','/curling/'],ttt:['Tic Tac Toe','/tictactoe/'],dab:['Dots and Boxes','/dots/'],bs:['Sea Battle','/battleship/'],man:['Mancala','/mancala/'],
  c4:['Four in a Row','/connect4/'],bg:['Backgammon','/backgammon/'],cards:['Ena','/cards/'],gf:['Go Fish','/gofish/'],gin:['Gin Rummy','/gin/'],ck:['Checkers','/checkers/'],chess:['Chess','/chess/'],cc:['Chinese Checkers','/chinesecheckers/'],pool:['Pool','/pool/'],
  golf:['Mini Golf','/golf/'],ff:['Face Finder','/facefinder/'],carrom:['Carrom','/carrom/'],wb:['WordBox','/wordbox/'],ws:['Wordsea','/wordsea/'],mj:['Mahjong','/mahjong/'],sudoku:['Sudoku','/sudoku/'],sol:['Solitaire','/solitaire/'],ms:['Minesweeper','/minesweeper/']};
A.GAMES=GAMES;
// ---------- phone notifications (Dec 2026): friend requests and game invites (server: lib/push.js) ----------
// state(): 'on' | 'off' | 'denied' (blocked in the phone's settings) | 'ios-install' (iPhone in Safari: add to Home Screen first) | 'unsupported'
const PUSH_OK=()=>'serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window;
const IOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
const STANDALONE=(()=>{try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch(e){return false}})();
const u8=s=>{const b=atob((s+'='.repeat((4-s.length%4)%4)).replace(/-/g,'+').replace(/_/g,'/'));return Uint8Array.from(b,ch=>ch.charCodeAt(0))};
const pushLang=()=>{try{return localStorage.getItem('hub-lang')==='zh'?'zh':'en'}catch(e){return 'en'}};
A.push={
  ios:IOS,standalone:STANDALONE,
  state(){if(!PUSH_OK())return IOS&&!STANDALONE?'ios-install':'unsupported';
    if(Notification.permission==='denied')return 'denied';
    return Notification.permission==='granted'&&LS.get('push-on')?'on':'off'},
  // call straight from a button tap (iPhones only allow the question then)
  async enable(){const perm=await Notification.requestPermission();
    if(perm!=='granted'){emit();return perm}
    const reg=await navigator.serviceWorker.ready,{key}=await api('pushkey');
    let sub=await reg.pushManager.getSubscription();
    if(sub){const k=sub.options&&sub.options.applicationServerKey;if(k&&btoa(String.fromCharCode(...new Uint8Array(k))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')!==key){await sub.unsubscribe();sub=null}}
    if(!sub)sub=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:u8(key)});
    await api('pushsub',{sub:sub.toJSON(),lang:pushLang()});LS.set('push-on',1);emit();return 'granted'},
  async disable(){await A.push.forget();LS.set('push-on',null);emit()},
  // this account stops getting this device's notifications (sign-out, or turning them off)
  async forget(){if(!PUSH_OK())return;const reg=await navigator.serviceWorker.getRegistration('/'),sub=reg&&await reg.pushManager.getSubscription();
    if(sub&&A.profile)try{await api('pushunsub',{endpoint:sub.endpoint})}catch(e){}},
  // after signing in (or a language change), link this device to the account again
  async relink(){if(A.push.state()!=='on'||!A.profile)return;try{const reg=await navigator.serviceWorker.getRegistration('/'),sub=reg&&await reg.pushManager.getSubscription();
    if(sub)await api('pushsub',{sub:sub.toJSON(),lang:pushLang()})}catch(e){}}
};
{let linked=null;A.on(()=>{const id=A.profile&&A.user&&A.user.uid;if(id&&id!==linked){linked=id;A.push.relink()}if(!A.profile)linked=null})}
const here=(()=>{const seg=location.pathname.split('/')[1]||'';for(const k in GAMES)if(GAMES[k][1]==='/'+seg+'/')return k;return ''})();
A.invites=[];A.requests=0;
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fst=document.createElement('style');fst.textContent=`
.acct-toast{position:fixed;left:50%;bottom:calc(16px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:90;width:min(420px,calc(100vw - 24px));display:flex;align-items:center;gap:10px;padding:12px;border-radius:16px;background:#2a2a2a;border:1px solid #3d3d3d;box-shadow:0 18px 50px rgba(0,0,0,.6);color:#f3f1ec;font:600 .9rem Inter,system-ui,sans-serif}
.acct-toast .acct-av{width:34px;height:34px}.acct-toast span{flex:1;min-width:0}.acct-toast small{display:block;color:#a6a39c;font-weight:500}
.acct-toast button{border:0;border-radius:999px;padding:9px 14px;font:700 .85rem Inter,system-ui,sans-serif;cursor:pointer}
.acct-toast .go{background:#ffd166;color:#2a2003}.acct-toast .no{background:none;color:#a6a39c;padding:9px}
.acct-pick{position:fixed;inset:0;z-index:95;display:grid;place-items:center;background:rgba(0,0,0,.6)}
.acct-pick>div{width:min(380px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:#222;border:1px solid #333;border-radius:20px;padding:18px;color:#f3f1ec;font-family:Inter,system-ui,sans-serif}
.acct-pick h3{margin:0 0 10px;font-size:1.2rem}.acct-pick p{color:#a6a39c;margin:6px 0}
.acct-pick .f{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid #333}.acct-pick .f span{flex:1}.acct-pick .f small{display:block;color:#77746e}
.acct-pick button{border:0;border-radius:999px;padding:8px 14px;font:700 .85rem Inter,system-ui,sans-serif;background:#ffd166;color:#2a2003;cursor:pointer}
.acct-pick button:disabled{background:#3d3d3d;color:#a6a39c}.acct-pick .close{display:block;width:100%;margin-top:12px;background:#2a2a2a;color:#f3f1ec;border:1px solid #3d3d3d}
.acct-invbtn{margin-top:10px;border:1px solid #3d3d3d;background:#2a2a2a;color:#f3f1ec;border-radius:999px;padding:10px 16px;font:700 .9rem Inter,system-ui,sans-serif;cursor:pointer}
.acct-on{display:inline-block;width:8px;height:8px;border-radius:50%;background:#3ddc6a;margin-right:5px}`;
document.head.appendChild(fst);
const dismissed=new Set(LS.get('games-inv-seen')||[]);
async function ping(){if(!A.signedIn||!A.profile||document.hidden)return;
  try{const j=await api('ping',{game:here,busy:busyNow()});A.requests=j.requests||0;A.reqs=j.reqs||[];A.invites=(j.invites||[]).filter(v=>!dismissed.has(v.id));emit();showInvite();showRequest()}catch(e){}}
// in a game right now (a match or a bot game, not just a game's menu): friends see "In a game"
function busyNow(){const c=document.body&&document.body.classList;if(!here||!c)return 0;return c.contains('playing')||(here==='gloop'&&!c.contains('inlobby'))?1:0}
{let was=null,t=null;const look=()=>{const b=busyNow();if(was!==null&&b!==was){clearTimeout(t);t=setTimeout(()=>{ping();if(!b)showRequest()},1500)}was=b};
  const go=()=>{was=busyNow();new MutationObserver(look).observe(document.body,{attributes:true,attributeFilter:['class']})};
  if(document.body)go();else document.addEventListener('DOMContentLoaded',go)}
setInterval(ping,30000);A.on(()=>{if(A.profile&&!A._pinged){A._pinged=1;ping()}});document.addEventListener('visibilitychange',()=>{if(!document.hidden)ping()});
A.ping=ping;
let toastEl=null;
// friend requests: a pop-up on any page (Accept, or ✕ to leave it for the Friends tab).
// Never during a game (owner's choice): it waits until the game is over.
const reqSeen=new Set(LS.get('games-req-seen')||[]);let reqEl=null;
function showRequest(){
  const isHub=location.pathname==='/'||location.pathname==='/index.html';
  if(busyNow()){if(reqEl){reqEl.remove();reqEl=null}return}
  const r=(A.reqs||[]).find(x=>!reqSeen.has(x.name.toLowerCase()));
  if(!r||toastEl){if(!r&&reqEl){reqEl.remove();reqEl=null}return}
  if(reqEl&&reqEl.dataset.n===r.name)return;if(reqEl)reqEl.remove();
  const el=reqEl=document.createElement('div');el.className='acct-toast';el.dataset.n=r.name;el.setAttribute('role','status');
  el.innerHTML=`${avatar(r.av,34)}<span>${esc(r.name)} ${esc(T_('wants to be friends'))}</span><button class="go" type="button">${esc(T_('Accept'))}</button><button class="no" type="button" aria-label="${esc(T_('Later'))}">✕</button>`;
  const seen=()=>{reqSeen.add(r.name.toLowerCase());LS.set('games-req-seen',[...reqSeen].slice(-50));if(reqEl===el)reqEl=null;el.remove()};
  el.querySelector('.go').onclick=async()=>{el.querySelector('.go').disabled=true;
    try{await api('faccept',{name:r.name});A.reqs=A.reqs.filter(x=>x!==r);A.requests=Math.max(0,A.requests-1);seen();emit();
      if(isHub&&location.hash==='#friends')dispatchEvent(new HashChangeEvent('hashchange'))}
    catch(e){el.querySelector('span').textContent=e.message}};
  el.querySelector('.no').onclick=seen;
  document.body.appendChild(el)}
const T_=s=>window.Lang&&Lang.t?Lang.t(s):s;
function showInvite(){const v=A.invites[0];if(!v){if(toastEl){toastEl.remove();toastEl=null}return}
  // don't interrupt a game that's already going
  if(document.body.classList.contains('playing')&&here)return;
  if(toastEl&&toastEl.dataset.id===v.id)return;if(toastEl)toastEl.remove();
  const gm=GAMES[v.game]||['a game','/'];toastEl=document.createElement('div');toastEl.className='acct-toast';toastEl.dataset.id=v.id;toastEl.setAttribute('role','alert');
  toastEl.innerHTML=`${avatar(v.av,34)}<span>${esc(v.from)} invited you<small>${esc(gm[0])}</small></span><button class="go" type="button">Join</button><button class="no" type="button" aria-label="Dismiss">✕</button>`;
  const seen=()=>{dismissed.add(v.id);LS.set('games-inv-seen',[...dismissed].slice(-50));A.invites=A.invites.filter(x=>x.id!==v.id);emit()};
  toastEl.querySelector('.go').onclick=()=>{seen();location.href=gm[1]+'?join='+encodeURIComponent(v.code)};
  toastEl.querySelector('.no').onclick=()=>{seen();toastEl.remove();toastEl=null;showInvite()};
  document.body.appendChild(toastEl)}
// the friends screen lists invites too: joining or dismissing one there also clears its pop-up
A.dismissInvite=id=>{dismissed.add(id);LS.set('games-inv-seen',[...dismissed].slice(-50));A.invites=A.invites.filter(x=>x.id!==id);
  if(toastEl&&toastEl.dataset.id===id){toastEl.remove();toastEl=null}emit();showInvite()};
A.joinInvite=v=>{const gm=GAMES[v.game];if(!gm)return;A.dismissInvite(v.id);location.href=gm[1]+'?join='+encodeURIComponent(v.code)};
// arriving from an invite: fill in the room code and join
function autoJoin(){const code=new URLSearchParams(location.search).get('join');if(!code||!/^[A-Za-z0-9]{4}$/.test(code))return;
  const inv=new URLSearchParams(location.search).get('inv');if(inv)A.ready.then(()=>{if(A.profile)A.dismissInvite(inv)});
  const go=()=>{const inp=document.getElementById('joincode'),btn=document.getElementById('joinroom');if(!inp||!btn)return;
    const multi=document.getElementById('tomulti');if(multi&&btn.offsetParent===null)multi.click();
    inp.value=code.toUpperCase();inp.dispatchEvent(new Event('input'));setTimeout(()=>btn.click(),150);
    history.replaceState(null,'',location.pathname)};
  // a How to play card that opened by itself is read first (howto.js)
  setTimeout(()=>window.HowTo?HowTo.ready.then(go):go(),900)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',autoJoin);else autoJoin();
// arriving from the hub's Friends tab (?invite=<name>): make a private room, then invite that friend to it
function inviteNote(msg,ok){const n=document.createElement('div');n.className='acct-toast';n.setAttribute('role','status');
  n.innerHTML=`<span>${msg}</span><button class="${ok?'go':'no'}" type="button">OK</button>`;n.querySelector('button').onclick=()=>n.remove();
  document.body.appendChild(n);if(ok)setTimeout(()=>n.remove(),10000)}
// arriving from the hub's Friends tab (?invite=<name>): show an Invite button; tapping it makes a private room and invites that friend
async function sendInvite(to){
  await A.ready;
  if(!A.profile){inviteNote(Lang_t('Sign in on the home screen to invite friends.'));return}
  const mk=document.getElementById('makeroom');if(!mk){inviteNote(Lang_t('This game can\'t make a private room right now.'));return}
  const multi=document.getElementById('tomulti');if(multi&&mk.offsetParent===null)multi.click();
  mk.click();
  // wait for the room code to show, then send the invite
  for(let i=0;i<60;i++){await new Promise(r=>setTimeout(r,250));
    for(const id of ['roomcode','lobbycode']){const el=document.getElementById(id),code=el&&(el.textContent||'').trim();
      if(el&&el.offsetParent!==null&&/^[A-Z0-9]{4}$/.test(code)){
        try{await api('invite',{name:to,game:here,code});inviteNote(Lang_t('Invite sent to {0}. They\'ll get a pop-up to join your room.').replace('{0}',esc(to))+(id==='lobbycode'?' '+Lang_t('To add more players, tap Invite a friend under the room code.'):''),true)}
        catch(e){inviteNote(esc(e.message||Lang_t('The invite didn\'t send. Try again.')))}
        return}}}
  inviteNote(Lang_t('Couldn\'t make a room. Tap Create private room, then Invite a friend.'))}
function autoInvite(){const to=new URLSearchParams(location.search).get('invite');if(!to||!here)return;
  history.replaceState(null,'',location.pathname);
  const bar=document.createElement('div');bar.className='acct-toast';bar.setAttribute('role','status');
  bar.innerHTML=`<span>${esc(Lang_t('Invite {0} to a private room').replace('{0}',to))}<small>${esc(Lang_t('Tap Invite to open a private room and send the invite.'))}</small></span><button class="go" type="button">${esc(Lang_t('Invite'))}</button><button class="no" type="button" aria-label="${esc(Lang_t('Dismiss'))}">✕</button>`;
  bar.querySelector('.no').onclick=()=>bar.remove();
  bar.querySelector('.go').onclick=()=>{bar.remove();sendInvite(to)};
  // goes away once a game starts some other way
  const watch=setInterval(()=>{if(!bar.isConnected){clearInterval(watch);return}if(document.body.classList.contains('playing')){bar.remove();clearInterval(watch)}},500);
  document.body.appendChild(bar)}
const Lang_t=s=>window.Lang&&Lang.t?Lang.t(s):s;
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',autoInvite);else autoInvite();
// on a private room screen: an "Invite a friend" button under the code
A.friendsList=async()=>api('friends');
async function invitePicker(code){
  const wrap=document.createElement('div');wrap.className='acct-pick';wrap.innerHTML='<div><h3>Invite a friend</h3><p>Loading…</p></div>';document.body.appendChild(wrap);
  wrap.addEventListener('click',e=>{if(e.target===wrap)wrap.remove()});
  const box=wrap.firstChild;
  try{const j=await api('friends');const fs=j.friends||[];
    box.innerHTML='<h3>Invite a friend</h3>'+(fs.length?fs.map((f,i)=>`<div class="f">${avatar(f.av,30)}<span>${esc(f.name)}<small>${f.online?'<i class="acct-on"></i>Online':'Offline'}</small></span><button type="button" data-i="${i}">Invite</button></div>`).join(''):'<p>No friends yet. Add friends on the Friends tab of the home screen.</p>')+'<button class="close" type="button">Done</button>';
    box.querySelector('.close').onclick=()=>wrap.remove();
    for(const b of box.querySelectorAll('[data-i]'))b.onclick=async()=>{b.disabled=true;b.textContent='Sending…';
      try{await api('invite',{name:fs[+b.dataset.i].name,game:here,code});b.textContent='Invited'}catch(e){b.textContent='Failed';b.disabled=false}}}
  catch(e){box.innerHTML='<h3>Invite a friend</h3><p>Sign in on the home screen to invite friends.</p><button class="close" type="button">Done</button>';box.querySelector('.close').onclick=()=>wrap.remove()}}
setInterval(()=>{if(!here||!A.profile)return;
  for(const id of ['roomcode','lobbycode']){const el=document.getElementById(id);if(!el)continue;const code=(el.textContent||'').trim();
    const show=el.offsetParent!==null&&!el.hidden&&/^[A-Z0-9]{4}$/.test(code);let b=el.nextElementSibling&&el.nextElementSibling.classList.contains('acct-invbtn')?el.nextElementSibling:null;
    if(show&&!b){b=document.createElement('button');b.type='button';b.className='acct-invbtn';b.textContent='Invite a friend';el.after(b)}
    if(b){b.hidden=!show;b.onclick=()=>invitePicker(code)}}},800);

window.Acct=A;
})();

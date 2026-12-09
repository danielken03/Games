// Accounts for every game on the site: sign in (Google or guest), username, avatar, stats.
// Load it in <head> with <script src="/firebase-config.js"></script><script src="/account.js"></script>.
// Games use window.Acct:
//   Acct.profile            {name, av, anon, dev} or null (cached, so it's there right away)
//   Acct.on(fn)             called whenever sign-in or the profile changes
//   Acct.record(game,key,r) r = 'w' | 'l' | 'd'       (does nothing when signed out)
//   Acct.best(game,key,v,low) -> Promise<{best,isBest}|null>
//   Acct.avatar(av,size)    SVG markup for an avatar
//   Acct.badge(el,av,show)  puts a small avatar in front of a name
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
function avatar(av,size){av=AV[av]?av:0;const [c,d]=AV[av],s=size||40;
  const glyph=STROKE.has(av)?`<path d="${d}" fill="none" stroke="#191919" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`:`<path d="${d}" fill="#191919"/>`;
  return `<svg class="acct-av" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="${c}"/><g transform="translate(4.2 4.2) scale(.65)">${glyph}</g></svg>`}
const st=document.createElement('style');
st.textContent='.acct-av{flex:none;display:inline-block;vertical-align:middle;border-radius:50%}.acct-badge{display:inline-flex;align-items:center;gap:6px;max-width:100%}.acct-badge>span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}';
document.head.appendChild(st);
function badge(el,av,show){if(!el)return;const name=el.textContent;
  if(show&&av!=null&&AV[av]){el.innerHTML=`<span class="acct-badge">${avatar(av,18)}<span></span></span>`;el.querySelector('.acct-badge>span').textContent=name}}

// ---------- state ----------
const A={profile:LS.get('games-acct'),signedIn:!!LS.get('games-acct'),user:null,ready:null,enabled:!!(CFG.apiKey||FAKE),avatar,badge,AV_COUNT:AV.length};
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
A.signOut=async()=>{if(FAKE){fakeUser=null;LS.set('games-fakeuser',null);await onUser(null);return}await fb.signOut(auth)};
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
A.match=(api,mid)=>{cur={api,mid,n:0}};
async function report(body){if(!cur||!A.signedIn)return;const c=cur,t=await token();if(!t)return;
  try{await ofetch(c.api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({op:'result',pid:tabPid(),mid:c.mid,token:t},body))})}catch(e){}}
// the other player walked out: you win, once the server sees they're really gone (checked again a little later)
A.oppLeft=()=>{if(!cur)return;const n=cur.n;report({n,r:'w',left:1});setTimeout(()=>report({n,r:'w',left:1}),25000);setTimeout(()=>report({n,r:'w',left:1}),50000)};

// ---------- stats ----------
A.record=(game,key,r)=>{if(key==='online'&&cur){report({n:cur.n,r});cur.n++}if(!A.signedIn)return;api('record',{game,key,r}).then(()=>{const f=game+':'+key+':'+r;if(A.stats)A.stats[f]=(+A.stats[f]||0)+1}).catch(()=>{})};
A.best=async(game,key,v,low)=>{if(!A.signedIn)return null;try{const j=await api('best',{game,key,v,low:!!low});if(A.stats)A.stats[game+':best_'+key]=j.best;return j}catch(e){return null}};

// ---------- the games' name boxes ----------
// signed in with a username: the "Your name" box isn't needed, your username is used
function hideNameBoxes(){
  const p=A.profile,named=!!(p&&p.name);
  for(const id of ['name','mpname']){const inp=document.getElementById(id);if(!inp)continue;
    if(named)inp.value=p.name;const lab=inp.closest('label');if(lab)lab.hidden=named}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',hideNameBoxes);else hideNameBoxes();

// ---------- your username goes along when you look for a match or post a score ----------
// (the server checks the sign-in token and uses your username and avatar)
const MP=/\/api\/(mp|ttt|dab|bs|man|c4|bg|cards|ck|chess|pool|golf|leaderboard)$/,OPS=new Set(['queue','qpoll','room','join','quick']);

window.fetch=async(input,init)=>{
  try{const url=typeof input==='string'?input:input.url,path=new URL(url,location.href).pathname;
    if(A.signedIn&&init&&init.method==='POST'&&typeof init.body==='string'&&MP.test(path)){
      const b=JSON.parse(init.body);
      if(path==='/api/leaderboard'||OPS.has(b.op)){const t=await token();if(t){b.token=t;init=Object.assign({},init,{body:JSON.stringify(b)})}}}}
  catch(e){}
  return ofetch(input,init)};

window.Acct=A;
})();

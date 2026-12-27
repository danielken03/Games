// Accounts for every game on the site: sign in (Google or guest), username, avatar, stats.
// Load it in <head> with <script src="/firebase-config.js"></script><script src="/account.js"></script>.
// Games use window.Acct:
//   Acct.profile            {name, av, anon, dev} or null (cached, so it's there right away)
//   Acct.on(fn)             called whenever sign-in or the profile changes
//   Acct.record(game,key,r) r = 'w' | 'l' | 'd', or 'p' for a finished solo game with no winner (does nothing when signed out)
//   Acct.best(game,key,v,low) -> Promise<{best,isBest}|null>
//   Acct.avatar(av,size)    SVG markup for an avatar (the picture fills in a moment later the first time)
//   Acct.badge(el,av,show)  puts a small avatar in front of a name
//   Acct.later(kind,body)   keep a stat or leaderboard time made offline; it's sent once back online
(function(){
const CFG=window.FIREBASE_CONFIG||{};
const ofetch=window.fetch.bind(window);
const LS={get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
// local testing only: a pretend sign-in on localhost, so the site can be tried without Firebase
const FAKE=location.hostname==='localhost'&&(/[?&]fakeauth/.test(location.search)||LS.get('games-fakeauth'));
if(FAKE)LS.set('games-fakeauth',1);

// ---------- avatars ----------
// An avatar is one number. 99 is the developer's kenndoesdev K logo (everyone sees it, only the developer
// account can pick it; the server checks). Avatars from the builder are AVB + packed choices:
//   bits 0-3 expression, 4-7 background, 8-10 skin, 11-14 hair colour, 15-17 hairstyle, 21-24 shirt colour, 25-26 more of the background
// The art is in /av/<style>-<expression>.webp (made by tools/build_avatars.py): the top half is the picture,
// the bottom half says which pixels are hair (red), skin (green) and shirt (blue), so those are recoloured here.
// Old avatars 0-15 (the placeholder icons) show as a builder avatar picked from the number.
const DEV_AV=99,KLOGO='M164 192L164 18L108 18L52 18L52 25C52 28 52 36 51 42C51 48 51 56 52 61L52 70L73 70L94 70L94 81C95 87 95 142 95 203L94 314L73 314L52 314L52 322C52 326 52 337 52 347C52 357 52 365 52 365C52 366 77 366 108 366L164 366L164 192ZM322 340L322 314L314 314C299 314 291 309 285 297L282 291L281 261C280 234 280 230 278 224C274 212 265 201 255 196C252 195 249 193 249 193C249 193 251 192 254 191C259 188 268 181 272 174C274 172 276 166 278 162C280 154 280 153 280 129C280 115 280 101 281 97C282 89 285 83 290 78C296 72 300 71 312 70L322 70L322 44L322 18L304 18C284 18 273 19 261 23C238 31 223 46 216 70C215 74 215 82 214 110C213 144 213 146 211 151C207 163 197 170 182 174L174 176L174 194L174 212L182 213C195 215 204 220 209 229C213 237 214 242 214 271C214 301 215 311 219 321C228 346 248 360 283 365C284 366 294 366 304 366L322 366L322 340Z';
// 98 is the developer's own picture (av/dev-me.webp, shown as drawn, no recolouring); developer account only, like 99
const DEV_ME=98,AVB=1<<20;
// 97 is the picture made for the developer's girlfriend (av/gf-pic.webp, shown as drawn); only accounts the developer allows (acct:gf)
const GF_AV=97,ASIS=av=>av===DEV_ME||av===GF_AV;
const AVX={
  STYLES:[['boy-messy','Messy'],['boy-short','Short'],['girl-long','Long'],['girl-pigtails','Pigtails']],
  EMOS:[['general','Default'],['happy','Happy'],['confused','Confused'],['crying','Crying'],['cool','Cool'],['love','Love'],
        ['disappointed','Disappointed'],['shocked','Shocked'],['angry','Angry'],['clapping','Clapping'],['thumbsup','Thumbs up']],
  // [name, swatch, [shadow, base, shine]]; brown is the art's own colour
  HAIR:[['Brown','#7f4f39',null],['Black','#34343f',[[30,30,40],[50,50,64],[98,102,124]]],['Blonde','#f0c870',[[205,155,72],[240,200,112],[255,238,175]]],
        ['Red','#c8522f',[[160,52,32],[200,82,48],[240,140,95]]],['Grey','#a0a0aa',[[125,125,135],[160,160,170],[212,212,220]]],
        ['White','#eceef4',[[200,205,218],[234,236,243],[255,255,255]]],['Blue','#4e7cd4',[[48,88,170],[78,124,212],[150,190,246]]],
        ['Green','#48a462',[[42,122,72],[72,164,98],[146,216,150]]]],
  SKIN:[[255,228,220],[250,218,192],[236,188,150],[204,152,108],[158,104,70],[104,66,46]],
  BG:[['Sky','#d8eaf8'],['Peach','#ffd6a5'],['Mint','#bee6c8'],['Pink','#fac8dc'],['Lavender','#dcd0f5'],['Lemon','#fff0aa'],
      ['Blue','#9ad0f5'],['Coral','#ff9e8a'],['White','#ffffff'],['Night','#3c3c50'],
      // these need an achievement (UNLOCK in ach.js)
      ['Emerald green','#1fa866'],['Diamond blue','#a5ecff'],['Ruby red','#c2183f'],['Gold','#f0b92e'],['Silver','#b9bfc9'],
      ['Neon red','#ff1f3d'],['Neon green','#39ff14'],['Neon blue','#1f5bff'],
      // Gloop Gloop's Original colours: gloops 1, 2, 4 ... 32768
      ['Gloop 1','#c7bedb'],['Gloop 2','#ff8fb0'],['Gloop 4','#ffa86b'],['Gloop 8','#ffe066'],['Gloop 16','#9fe36b'],['Gloop 32','#56d6c2'],['Gloop 64','#6bb4ff'],['Gloop 128','#9c8cff'],['Gloop 256','#e07bff'],['Gloop 512','#ff6b6b'],['Gloop 1024','#fff4d6'],['Gloop 2048','#f47171'],['Gloop 4096','#f0cd4c'],['Gloop 8192','#aaf471'],['Gloop 16384','#4cf085'],['Gloop 32768','#71e2f4'],
      // Snowy: a picture over the colour (the third part)
      ['Snowy','#bfe2f8','/snow.svg'],['Green felt','#2a925c','/felt.webp'],['Grass','#2f9e55','/grass.webp'],['Wave','#37a0d0','/wave.svg'],['Ena','#3b7cf0','/ena.svg'],['Poker','#c4202f','/poker.svg'],['Bubbles','#7cc0ef','/bubbles.svg'],['Question marks','#7443d8','/question.svg'],['Chess','#cfae7f','/chess/bg.svg'],['Mahjong','#2f9468','/mahjong/bg.svg']],
  // shirt colours (Play 50 games): white is the art's own
  SHIRT:[['White','#ffffff',null],['Red','#e0483f',[224,72,63]],['Blue','#3f78dc',[63,120,220]],['Yellow','#ffd23f',[255,210,63]],
         ['Green','#3fae5a',[63,174,90]],['Black','#3a3a44',[58,58,68]],['Purple','#8a55d6',[138,85,214]],['Orange','#f58a2e',[245,138,46]],['Pink','#f586bb',[245,134,187]]]
};
function avDecode(av){av=+av||0;
  if(av>=AVB&&av<AVB+(1<<27)){const n=av-AVB,o={em:n&15,bg:n>>4&15|(n>>25&3)<<4,sk:n>>8&7,hc:n>>11&15,st:n>>15&7,sh:n>>21&15};
    if(o.em<AVX.EMOS.length&&o.bg<AVX.BG.length&&o.sk<AVX.SKIN.length&&o.hc<AVX.HAIR.length&&o.st<AVX.STYLES.length&&o.sh<AVX.SHIRT.length)return o}
  const k=av>=0&&av<16?av:0;return {st:(k>>1)%4,hc:k%8,sk:0,bg:(k*3)%10,em:0,sh:0}}
const avEncode=o=>AVB+((o.em|0)|(o.bg&15)<<4|(o.bg>>4&3)<<25|(o.sk|0)<<8|(o.hc|0)<<11|(o.st|0)<<15|(o.sh|0)<<21);
const isAv=av=>av===DEV_AV||av===DEV_ME||av===GF_AV||(Number.isInteger(av)&&av>=0&&av<16)||(av>=AVB&&avEncode(avDecode(av))===av);
// one sheet per hairstyle+expression, loaded once
const sheets={};
function sheet(st,em){const k=st+'-'+em;
  return sheets[k]||(sheets[k]=new Promise((ok,bad)=>{const im=new Image();im.decoding='async';
    im.onload=()=>{try{const c=document.createElement('canvas');c.width=512;c.height=1024;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0);
      ok({top:x.getImageData(0,0,512,512),mask:x.getImageData(0,512,512,512).data})}catch(e){bad(e)}};
    im.onerror=()=>{delete sheets[k];bad(new Error('avatar art missing'))};im.src='/av/'+k+'.webp'}))}
const luts={};
function hairLut(i){if(luts[i])return luts[i];const s=AVX.HAIR[i][2],L=new Uint8ClampedArray(768);
  const xs=[0,60,95,128,180,215,256],ys=[s[0].map(v=>v*.45),s[0].map(v=>v*.8),s[0],s[1],s[2],s[2],s[2]];
  for(let v=0;v<256;v++){let j=0;while(v>=xs[j+1])j++;const t=(v-xs[j])/(xs[j+1]-xs[j]);
    for(let c=0;c<3;c++)L[v*3+c]=ys[j][c]+(ys[j+1][c]-ys[j][c])*t}
  return luts[i]=L}
// draw an avatar (without its background colour) at px pixels; resolves to an image URL
const drawn={},drawing={};
function avDraw(av,px){const k=av+'@'+px;if(drawn[k])return Promise.resolve(drawn[k]);if(drawing[k])return drawing[k];
  const me=ASIS(av),o=me?{hc:0,sk:0,sh:0}:avDecode(av);
  return drawing[k]=(me?(av===GF_AV?sheet('gf','pic'):sheet('dev','me')):sheet(AVX.STYLES[o.st][0],AVX.EMOS[o.em][0])).then(sh=>{
    const t=sh.top.data,m=sh.mask,out=new ImageData(512,512),d=out.data;d.set(t);
    const L=AVX.HAIR[o.hc][2]?hairLut(o.hc):null,S=o.sk?AVX.SKIN[o.sk]:null,W=AVX.SHIRT[o.sh][2];
    const k0=S?S[0]/255:1,k1=S?S[1]/228:1,k2=S?S[2]/220:1;
    if(L||S||W)for(let i=0;i<d.length;i+=4){const al=t[i+3];if(!al)continue;
      let h=L?m[i]/al:0,s=S?m[i+1]/al:0,w=W?m[i+2]/al:0;if(!h&&!s&&!w)continue;if(h>1)h=1;if(s>1)s=1;if(w>1)w=1;
      let r=t[i],g=t[i+1],b=t[i+2];
      if(h){const v=(r>g?(r>b?r:b):(g>b?g:b))*3;r+=(L[v]-r)*h;g+=(L[v+1]-g)*h;b+=(L[v+2]-b)*h}
      if(s){r+=(r*k0-r)*s;g+=(g*k1-g)*s;b+=(b*k2-b)*s}
      if(w){r+=(r*W[0]/255-r)*w;g+=(g*W[1]/255-g)*w;b+=(b*W[2]/255-b)*w}
      d[i]=r;d[i+1]=g;d[i+2]=b}
    let c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').putImageData(out,0,0);
    // shrink in halves so small avatars stay smooth
    while(c.width>px){const n=Math.max(px,c.width>>1),c2=document.createElement('canvas');c2.width=c2.height=n;
      const x=c2.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(c,0,0,n,n);c=c2}
    const url=c.toDataURL('image/png');drawn[k]=url;delete drawing[k];
    for(const el of document.querySelectorAll('svg[data-avk="'+k+'"] image:last-child'))el.setAttribute('href',url);
    return url}).catch(e=>{delete drawing[k];throw e})}
function avatar(av,size){const s=size||40;
  if(av===DEV_AV)return `<svg class="acct-av" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#fff"/><path transform="translate(12 12) scale(0.0389) translate(-186.0 -191.5)" d="${KLOGO}" fill="#191919"/></svg>`;
  av=isAv(av)?av:0;const bg=ASIS(av)?['','#d8eaf8']:AVX.BG[avDecode(av).bg];
  // picture size: the shown size times the screen's pixel density, rounded up to 64/128/256/512
  let px=64;const want=s*Math.min(3,window.devicePixelRatio||1);while(px<want&&px<512)px*=2;
  const k=av+'@'+px,url=drawn[k];if(!url)avDraw(av,px).catch(()=>{});
  return `<svg class="acct-av" data-avk="${k}" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="${bg[1]}"/>${bg[2]?`<image width="24" height="24" href="${bg[2]}"/>`:''}<image width="24" height="24"${url?` href="${url}"`:''}/></svg>`}
const st=document.createElement('style');
st.textContent='.acct-av{flex:none;display:inline-block;vertical-align:middle;border-radius:50%}.acct-badge{display:inline-flex;align-items:center;gap:6px;max-width:100%}.acct-badge>span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}@keyframes acct-rb{to{background-position:200% center}}@font-face{font-family:Limelight;src:url(/fonts/limelight.woff2) format("woff2");font-display:swap;size-adjust:86%}@font-face{font-family:ComicName;src:url(/fonts/comic.woff2) format("woff2");font-display:swap}@font-face{font-family:TimesName;src:url(/fonts/times.woff2) format("woff2");font-display:swap}@font-face{font-family:ElegantName;src:url(/fonts/elegant.woff2) format("woff2");font-display:swap}@font-face{font-family:GloopName;src:url(/fonts/gloop.woff2) format("woff2");font-display:swap}@keyframes acct-gl{0%{background-position:100% center}70%,100%{background-position:0% center}}';
document.head.appendChild(st);
// who (optional): {nc, dev} for the player's username colour (Dec 2026); null or a missing nc leaves the name plain
function badge(el,av,show,who){if(!el)return;const name=el.textContent,css=who?nameCss(who):'';
  if(show&&av!=null&&isAv(av)){el.innerHTML=`<span class="acct-badge">${avatar(av,18)}<span></span></span>`;const n=el.querySelector('.acct-badge>span');n.textContent=name;n.style.cssText=css}
  else if(css){el.innerHTML='<span></span>';el.firstChild.textContent=name;el.firstChild.style.cssText=css}}
// username colour as inline CSS, for any page (games build their own markup): '' for white or unknown
const NC_HEX=['#f3f1ec','#ff5a6a','#ffb35a','#ffe45a','#6ee87a','#5ac8ff','#a07bff'];NC_HEX[21]='#b03a48';NC_HEX[22]='#b9bec7';   // Maroon (light enough to read on the dark pages) and Silver, not shiny
// neon colours glow
const NC_NEON={10:'#ff2f4f',11:'#39ff14',12:'#3f7bff'};
// nc = font * 100 + colour (lib/nc.js), so the font goes everywhere the colour does
const NF=[['Default',''],['Broadway','font-family:Limelight,serif;font-weight:400'],['Gloop Gloop','font-family:GloopName,sans-serif;font-weight:400'],['Elegant','font-family:ElegantName,serif;font-weight:400;font-variant-numeric:lining-nums'],['Times New Roman','font-family:TimesName,Times New Roman,serif;font-weight:700'],['Comic Sans','font-family:ComicName,Comic Sans MS,cursive;font-weight:700']];
const ncCol=v=>v%100,ncFont=v=>(NF[Math.floor((+v||0)/100)]||NF[0])[1];
// shiny colours: [the metal, the glint that moves left to right]
const NC_SHINE={8:['#e8b530','#fffbe6'],9:['#a9b4c4','#ffffff'],13:['#c07a3e','#ffe9d2'],14:['#74cdf5','#ffffff'],15:['#25b873','#dcffec'],16:['#ea2150','#ffd3de'],18:['#ff9208','#fff0c9'],19:['#c3cdfb','#ffffff',['#98eadb','#a4d0ff','#cdb6ff','#ffb9dc']],
  20:['#0c0a12','#ffffff','#0c0a12 0 36%,#6f62a8 46%,#fff 50%,#6f62a8 54%,#0c0a12 64%']};
// Obsidian is black glass, so a thin pale edge keeps it readable on the dark pages
const NC_EDGE={20:'.035em #cfc8e6'};
// Opal has several soft colours instead of one metal: its stops, repeated reps times (the glint sits in the middle)
const shineStops=(n,reps)=>{const [,b,cs]=NC_SHINE[n];if(!cs||typeof cs==='string')return cs||null;const m=cs.length*reps,out=[];for(let k=0;k<=m;k++)out.push((k*2===m?b:cs[k%cs.length])+' '+(k*100/m).toFixed(1)+'%');return out.join(',')};
// still gradients that repeat along the name (Clownfish: orange and white; the owner wants it not to move, and smooth, not letter by letter)
const NC_GRAD={17:'repeating-linear-gradient(90deg,#ff7414 0,#fff 1.6em,#ff7414 3.2em)'};
function nameCss(e){if(!e)return'';return [ncFont(e.nc),colCss(e)].filter(Boolean).join(';')}
function colCss(e){const n=e.nc!=null&&e.nc!==''?ncCol(+e.nc):(e.dev?7:-1);
  if(n===7)return'background:linear-gradient(90deg,#ff5a6a,#ffb35a,#ffe45a,#6ee87a,#5ac8ff,#a07bff,#ff5a6a);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:acct-rb 3s linear infinite';
  if(NC_SHINE[n]){const [a,b]=NC_SHINE[n];return`background:linear-gradient(100deg,${shineStops(n,3)||`${a} 0 44%,${b} 50%,${a} 56%`}) 100% center/300% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:acct-gl 3.2s linear infinite${NC_EDGE[n]?';-webkit-text-stroke:'+NC_EDGE[n]:''}`}
  if(NC_GRAD[n])return`background:${NC_GRAD[n]};-webkit-background-clip:text;background-clip:text;color:transparent`;
  if(NC_NEON[n])return`color:${NC_NEON[n]};text-shadow:0 0 .5em ${NC_NEON[n]}99`;
  return n>0&&NC_HEX[n]?'color:'+NC_HEX[n]:''}
const nameStyle=e=>{const c=nameCss(e);return c?` style="${c}"`:''};

// ---------- state ----------
const A={profile:LS.get('games-acct'),signedIn:!!LS.get('games-acct'),user:null,ready:null,enabled:!!(CFG.apiKey||FAKE),avatar,badge,nameCss,nameStyle,DEV_AV,
  AVX,avDecode,avEncode,avDraw,isAv,DEV_ME,GF_AV};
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
  const j=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(j.error||'Something went wrong. Try again.'),{status:r.status});if(j.fresh&&j.fresh.length)achNew(j.fresh,op);return j}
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
  if(!u){LS.set('games-ach-q',null);A.stats={};setProfile(null);return}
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
A.setup=async(name,av,nc)=>{const j=await api('setup',{name,av,nc,dev:devKey()||undefined});await refresh();return j};
// username colours (Dec 2026, owner's request): 7 rainbow is the developer's; most others need an achievement (UNLOCK in ach.js)
A.NC=[['White','#f3f1ec'],['Red','#ff5a6a'],['Orange','#ffb35a'],['Yellow','#ffe45a'],['Green','#6ee87a'],['Blue','#5ac8ff'],['Purple','#a07bff'],['Rainbow',''],['Gold','#e8b530'],['Platinum','#a9b4c4'],['Neon red',NC_NEON[10]],['Neon green',NC_NEON[11]],['Neon blue',NC_NEON[12]],['Bronze','#c07a3e'],['Ice blue','#74cdf5'],['Emerald','#25b873'],['Ruby','#ea2150'],['Clownfish','linear-gradient(90deg,#ff7414 8%,#fff 50%,#ff7414 92%)'],['Amber','#ff9208'],['Opal','linear-gradient(135deg,#98eadb 8%,#a4d0ff 36%,#cdb6ff 64%,#ffb9dc 92%)'],['Obsidian','linear-gradient(135deg,#0c0a12 32%,#8f82cc 50%,#0c0a12 68%)'],['Maroon','#b03a48'],['Silver','#b9bec7']];
A.NF=NF;A.NC_SHINE=NC_SHINE;A.shineStops=shineStops;A.NC_EDGE=NC_EDGE;A.NC_NEON=NC_NEON;A.NC_GRAD=NC_GRAD;
// colour for a name from an entry {nc, dev}: {rainbow:true} for the developer's rainbow, else {color}
// free colours; the server sends the rest a player has unlocked (profile.ncok)
A.NC_FREE=[0,1,3,4,5];
A.ncOf=e=>{const n=e&&e.nc!=null?ncCol(+e.nc):(e&&e.dev?7:0);return n===7?{rainbow:true}:{color:(A.NC[n]&&A.NC[n][1])||''}};
A.ncStyle=e=>A.ncOf(e).rainbow?ncFont(e&&e.nc):nameCss(e);   // rainbow's colours come from the page's .dev class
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
// it also counts as an online win in your stats (Gloop Gloop, on /api/mp, records its own)
A.oppLeft=()=>{if(!cur)return;const n=cur.n,gk=(cur.api.match(/\/api\/([a-z0-9]+)/)||[])[1];
  if(gk&&gk!=='mp'&&A.signedIn){const f=gk+':online:w';api('record',{game:gk,key:'online',r:'w'}).then(()=>{if(A.stats)A.stats[f]=(+A.stats[f]||0)+1}).catch(()=>{})}
  report({n,r:'w',left:1});setTimeout(()=>report({n,r:'w',left:1}),25000);setTimeout(()=>report({n,r:'w',left:1}),50000)};

// ---------- stats ----------
A.record=(game,key,r)=>{if(key==='online'&&cur){report({n:cur.n,r});cur.n++}if(!A.signedIn)return;const f=game+':'+key+':'+r;
  if(offline()){A.later('record',{game,key,r});if(A.stats)A.stats[f]=(+A.stats[f]||0)+1;return}
  api('record',{game,key,r}).then(()=>{if(A.stats)A.stats[f]=(+A.stats[f]||0)+1}).catch(e=>{if(again(e))A.later('record',{game,key,r})})};
A.best=async(game,key,v,low)=>{if(!A.signedIn)return null;
  if(offline()){A.later('best',{game,key,v,low:!!low});return null}
  try{const j=await api('best',{game,key,v,low:!!low});if(A.stats)A.stats[game+':best_'+key]=j.best;return j}catch(e){if(again(e))A.later('best',{game,key,v,low:!!low});return null}};

// ---------- offline ----------
// no connection: stats and leaderboard times wait here and go out once we're back online
const offline=e=>!navigator.onLine||(e instanceof TypeError);
A.offline=()=>!navigator.onLine;
// worth sending again: no connection, no answer, or the server or the sign-in had a hiccup (a refusal like "bad stat" isn't)
const again=e=>offline(e)||!e.status||e.status>=500||e.status===401||e.status===408||e.status===429;
let retryT=0;const retrySoon=ms=>{clearTimeout(retryT);retryT=setTimeout(flush,ms)};
A.later=(kind,body)=>{const q=LS.get('games-outbox')||[];q.push({kind,body});LS.set('games-outbox',q.slice(-200));retrySoon(4000)};
let flushing=false;
async function flush(){
  const q=LS.get('games-outbox');if(flushing||!q||!q.length||!A.signedIn||!navigator.onLine)return;flushing=true;
  try{while(true){const list=LS.get('games-outbox')||[];if(!list.length)break;const it=list[0];
    try{if(it.kind==='times'){const t=await token();if(!t)break;const r=await ofetch('/api/times',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({token:t},it.body))});if(!r.ok&&r.status>=500)break}
      else await api(it.kind,it.body)}
    catch(e){if(again(e)){if(navigator.onLine)retrySoon(20000);break}}   // try again later; a refusal drops it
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
const GAMES={hue:['Hue Knew?','/hueknew/'],gloop:['Gloop Gloop','/gloop/'],hf:['High Five Dice','/highfive/'],curl:['Curling','/curling/'],ttt:['Tic Tac Toe','/tictactoe/'],dab:['Dots and Boxes','/dots/'],bs:['Sea Battle','/battleship/'],man:['Mancala','/mancala/'],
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
    await api('pushsub',{sub:sub.toJSON(),lang:pushLang()});LS.set('push-on',1);emit();refresh().catch(()=>{});return 'granted'},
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
.acct-drop{position:fixed;left:50%;bottom:0;z-index:95;width:min(440px,calc(100vw - 20px));transform:translate(-50%,125%);transition:transform .38s cubic-bezier(.2,.9,.25,1.1);margin-bottom:calc(12px + env(safe-area-inset-bottom));padding:14px;border-radius:20px;background:#262626;border:2px solid #ffd166;box-shadow:0 18px 50px rgba(0,0,0,.65);color:#f3f1ec;font:600 .95rem Inter,system-ui,sans-serif}.acct-drop.in{transform:translate(-50%,0)}.acct-drop .ad-lbl{display:block;font-size:.72rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#ffd166;margin:0 0 8px}.acct-drop .ad-main{display:flex;align-items:center;gap:12px}.acct-drop .acct-av{width:52px;height:52px}.acct-drop .ad-txt{flex:1;min-width:0;line-height:1.3}.acct-drop .ad-who{display:block;font-size:1.08rem;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.acct-drop .ad-says{display:block;color:#bdbab3;font-weight:500;font-size:.88rem}.acct-drop .ad-game{display:flex;align-items:center;gap:7px;margin-top:3px;font-weight:800;font-size:1.02rem}.acct-drop .ad-game img{width:24px;height:24px;border-radius:6px}.acct-drop .ad-btns{display:flex;gap:8px;margin-top:12px}.acct-drop button{flex:1;border:0;border-radius:999px;padding:11px 14px;font:800 .92rem Inter,system-ui,sans-serif;cursor:pointer}.acct-drop .go{background:#ffd166;color:#1d1d1d}.acct-drop .no{background:#3a3a3a;color:#f3f1ec}.acct-toast .acct-av{width:34px;height:34px}.acct-toast span{flex:1;min-width:0}.acct-toast small{display:block;color:#a6a39c;font-weight:500}
.acct-toast button{border:0;border-radius:999px;padding:9px 14px;font:700 .85rem Inter,system-ui,sans-serif;cursor:pointer}
.acct-toast .go{display:inline-block;flex:none;width:auto;height:auto;background:#ffd166;color:#2a2003}.acct-toast .no{background:none;color:#a6a39c;padding:9px}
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
  try{const j=await api('ping',{game:here,busy:busyNow()});A._pinged=1;A.requests=j.requests||0;A.reqs=j.reqs||[];A.turns=j.turns||[];A.invites=(j.invites||[]).filter(v=>!dismissed.has(v.id));emit();showInvite();showRequest();showTurn()}catch(e){}}
// in a game right now (a match or a bot game, not just a game's menu): friends see "In a game"
function busyNow(){const c=document.body&&document.body.classList;if(!here||!c)return 0;return c.contains('playing')||(here==='gloop'&&!c.contains('inlobby'))?1:0}
{let was=null,t=null;const look=()=>{const b=busyNow();if(was!==null&&b!==was){clearTimeout(t);t=setTimeout(()=>{ping();if(!b){showRequest();showTurn()}},1500)}was=b};
  const go=()=>{was=busyNow();new MutationObserver(look).observe(document.body,{attributes:true,attributeFilter:['class']})};
  if(document.body)go();else document.addEventListener('DOMContentLoaded',go)}
setInterval(ping,30000);
// invites shouldn't wait for the 30-second ping: a quick invite-only check every 8 seconds while the page is open
// (not hidden, not mid-game), and at once when a phone notification arrives (sw.js tells open pages)
async function invCheck(){if(!A.signedIn||!A.profile||document.hidden||busyNow())return;
  try{const j=await api('inv',{});A.invites=(j.invites||[]).filter(v=>!dismissed.has(v.id));emit();showInvite()}catch(e){}}
setInterval(invCheck,8000);
try{navigator.serviceWorker&&navigator.serviceWorker.addEventListener('message',e=>{if(e.data&&e.data.t==='acct-ping')ping()})}catch(e){}// first check as soon as sign-in is ready (a check before then has no token and fails, so keep trying until one works)
A.on(()=>{if(A.profile&&!A._pinged)ping()});Promise.resolve(A.ready).then(()=>{if(!A._pinged)ping()});document.addEventListener('visibilitychange',()=>{if(!document.hidden)ping()});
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
// saved games (Chess private rooms, 1 day a move): "Your turn" pops up on the other games' pages, never mid-game.
// The hub has its own bar for these, and the game's own menu lists them.
A.turns=[];const turnSeen=new Set(LS.get('games-turn-seen')||[]);let turnEl=null;
function showTurn(){const drop=()=>{if(turnEl){turnEl.remove();turnEl=null}};
  const v=here&&!busyNow()&&(A.turns||[]).find(x=>x.g!==here&&GAMES[x.g]&&!turnSeen.has(x.id+x.n));
  if(!v||toastEl||reqEl){drop();return}
  const k=v.id+v.n;if(turnEl&&turnEl.dataset.k===k)return;drop();
  const el=turnEl=document.createElement('div');el.className='acct-toast';el.dataset.k=k;el.setAttribute('role','status');
  el.innerHTML='<span></span><button class="go" type="button">Play</button><button class="no" type="button" aria-label="Dismiss">✕</button>';
  el.querySelector('span').textContent='Your turn in '+GAMES[v.g][0]+' against '+v.who+'.';
  const seen=()=>{turnSeen.add(k);LS.set('games-turn-seen',[...turnSeen].slice(-50));drop()};
  el.querySelector('.go').onclick=()=>{seen();location.href=GAMES[v.g][1]+'?game='+v.id};el.querySelector('.no').onclick=seen;
  document.body.appendChild(el)}
// ---------- achievements (list: ach.js; the server gives them out, lib/ach.js) ----------
// Newly earned ones wait here and pop up one at a time, never during a game (like invites).
// The very first one, Make an account, waits for the hub, which introduces achievements (A.achIntro).
function achNew(ids,op){const q=LS.get('games-ach-q')||[];for(const id of ids)if(!q.includes(id))q.push(id);LS.set('games-ach-q',q);
  if(op!=='me')refresh().catch(()=>{})}   // unlocked colours show up right away
const ACH_NAMES=()=>window.ACH?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement('script');s.src='/ach.js';s.onload=ok;s.onerror=()=>{s.remove();no()};document.head.appendChild(s)});
let achBusy=false;
async function showAch(){
  let q=LS.get('games-ach-q')||[];if(achBusy||!q.length||!A.profile||document.hidden||busyNow()||document.body.classList.contains('playing'))return;
  if(document.querySelector('.acct-toast,.acct-drop,.acct-pick,dialog[open]'))return;
  if(q.includes('account')){if(!A.achIntro){q=q.filter(x=>x!=='account');if(!q.length)return}
    else{LS.set('games-ach-q',q.filter(x=>x!=='account'));A.achIntro();return}}
  achBusy=true;try{await ACH_NAMES()}catch(e){achBusy=false;return}
  achBusy=false;
  const many=q.length>2,show=many?q:q.slice(0,1);LS.set('games-ach-q',(LS.get('games-ach-q')||[]).filter(x=>!show.includes(x)));
  const names=show.map(id=>ACH.byId(id)).filter(Boolean);if(!names.length)return;
  const el=document.createElement('div');el.className='acct-toast';el.setAttribute('role','status');
  el.innerHTML=`<img src="/badge.svg" width="46" height="46" alt=""><span>${esc(many?T_('{0} achievements unlocked').replace('{0}',names.length):T_(names[0].name))}${many?'':`<small>${esc(T_('Achievement unlocked'))}</small>`}</span>${A.openAch?`<button class="go" type="button">${esc(T_('View'))}</button>`:''}<button class="no" type="button" aria-label="${esc(T_('Dismiss'))}">✕</button>`;
  el.querySelector('.no').onclick=()=>el.remove();if(A.openAch)el.querySelector('.go').onclick=()=>{el.remove();A.openAch()};
  document.body.appendChild(el);const t0=Date.now(),iv=setInterval(()=>{   // gone after 7 seconds, or as soon as a game starts
    if(Date.now()-t0>7000||document.body.classList.contains('playing')||busyNow()){clearInterval(iv);el.remove()}},200)}
setInterval(showAch,1200);
const T_=s=>window.Lang&&Lang.t?Lang.t(s):s;
// game invites (Dec 2026, owner's request): a bold card that slides up from the bottom (owner prefers the bottom): "<friend> is inviting you to play <game>"
// with Join and Not now. Not during a game that's already going: it shows as soon as the game is over.
function showInvite(){const v=A.invites[0];
  const drop=()=>{const el=toastEl;toastEl=null;if(!el)return;el.classList.remove('in');setTimeout(()=>el.remove(),400)};
  if(!v){drop();return}
  if(document.body.classList.contains('playing')&&here)return;
  if(toastEl&&toastEl.dataset.id===v.id)return;if(toastEl){toastEl.remove();toastEl=null}
  const gm=GAMES[v.game]||['a game','/'],el=toastEl=document.createElement('div');el.className='acct-drop';el.dataset.id=v.id;el.setAttribute('role','alert');
  el.innerHTML=`<span class="ad-lbl">${esc(T_('Game invite'))}</span><div class="ad-main">${avatar(v.av,52)}<div class="ad-txt"><span class="ad-who notr"></span><span class="ad-says">${esc(T_('is inviting you to play'))}</span>`
    +`<span class="ad-game">${gm[1]!=='/'?`<img src="${gm[1]}icon.svg" alt="">`:''}<span>${esc(gm[0])}</span></span></div></div>`
    +`<div class="ad-btns"><button class="no" type="button">${esc(T_('Not now'))}</button><button class="go" type="button">${esc(T_('Join'))}</button></div>`;
  el.querySelector('.ad-who').textContent=v.from;
  const seen=()=>{dismissed.add(v.id);LS.set('games-inv-seen',[...dismissed].slice(-50));A.invites=A.invites.filter(x=>x.id!==v.id);emit()};
  el.querySelector('.go').onclick=()=>{seen();location.href=gm[1]+'?join='+encodeURIComponent(v.code)+'&inv='+encodeURIComponent(v.id)};
  el.querySelector('.no').onclick=()=>{seen();drop();setTimeout(showInvite,450)};
  document.body.appendChild(el);requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('in')));
  try{navigator.vibrate&&navigator.vibrate([60,40,60])}catch(e){}}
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

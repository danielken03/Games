// Offline support for the installed app. Made by tools/build_sw.py: edit that, not this.
//
// Online, every page and file still comes fresh from the network (so updates show at once), and
// each good response is saved. With no connection, the saved copies are used, so the hub opens
// and the solo and bot games play. /api/ calls are never saved or faked: games already treat a
// failed call as "online play unavailable".
const CACHE = 'games-offline-v1';
const FILES = ["/","/account.js","/ach-view.js","/ach.js","/badge.svg","/bubbles.svg","/emote.js","/ena.svg","/felt.webp","/fire.svg","/firebase-config.js","/grass.webp","/howto-view.js","/howto.js","/icon-180.png","/icon-192.png","/icon-512.png","/icon.svg","/lang.js","/manifest.webmanifest","/poker.svg","/question.svg","/rejoin.js","/snow.svg","/times-lb.js","/wave.svg","/backgammon/","/backgammon/icon.svg","/battleship/","/battleship/icon.svg","/blocks/","/blocks/core.js","/blocks/icon.svg","/cards/","/cards/back-galaxy.webp","/cards/back-swirl.webp","/cards/icon.svg","/carrom/","/carrom/icon.svg","/checkers/","/checkers/icon.svg","/chess/","/chess/bg.svg","/chess/core.js","/chess/icon.svg","/chinesecheckers/","/chinesecheckers/core.js","/chinesecheckers/icon.svg","/connect4/","/connect4/icon.svg","/curling/","/curling/icon.svg","/dots/","/dots/icon.svg","/facefinder/","/facefinder/icon.svg","/fonts/comic.woff2","/fonts/elegant.woff2","/fonts/gloop.woff2","/fonts/limelight.woff2","/fonts/times.woff2","/gin/","/gin/icon.svg","/gin/velvet.webp","/gloop/","/gloop/icon-180.png","/gloop/icon-192.png","/gloop/icon-512.png","/gloop/icon.svg","/gofish/","/gofish/goldfish.svg","/gofish/icon.svg","/golf/","/golf/icon.svg","/highfive/","/highfive/dice1.webp","/highfive/dice2.webp","/highfive/dice3.webp","/highfive/dice4.webp","/highfive/dice5.webp","/highfive/icon.svg","/hueknew/","/hueknew/card.webp","/hueknew/colors.js","/hueknew/icon.svg","/i18n/zh.js","/juggling/","/juggling/clubs.svg","/juggling/hands.js","/juggling/icon.svg","/mahjong/","/mahjong/bg.svg","/mahjong/core.js","/mahjong/icon.svg","/mahjong/rules-hk.js","/mahjong/tiles.js","/mahjong/velvet.webp","/mancala/","/mancala/icon.svg","/minesweeper/","/minesweeper/icon.svg","/pool/","/pool/icon.svg","/solitaire/","/solitaire/icon.svg","/sudoku/","/sudoku/icon.svg","/tictactoe/","/tictactoe/icon.svg","/unl/ball-1.webp","/unl/ball-2.webp","/unl/ball-3.webp","/unl/ball-4.webp","/unl/blkcol-gold.webp","/unl/blkcol-green.webp","/unl/blkcol-pink.webp","/unl/board-midnight.webp","/unl/board-ocean.webp","/unl/c4board-midnight.webp","/unl/carboard-midnight.webp","/unl/ccboard-midnight.webp","/unl/chboard-midnight.webp","/unl/ckboard-midnight.webp","/unl/cue-1.webp","/unl/cue-2.webp","/unl/curlc-1.webp","/unl/curlc-2.webp","/unl/curls-1.webp","/unl/curls-2.webp","/unl/dice-2.webp","/unl/dice-3.webp","/unl/dice-4.webp","/unl/dice-5.webp","/unl/eback-1.webp","/unl/eback-2.webp","/unl/eback-3.webp","/unl/eback-4.webp","/unl/felt-black.webp","/unl/felt-blue.webp","/unl/felt-purple.webp","/unl/felt-red.webp","/unl/ffframe-1.webp","/unl/gback-1.webp","/unl/gincard-1.webp","/unl/gincard-2.webp","/unl/grass-1.webp","/unl/jughand-bear.webp","/unl/jughand-robot.webp","/unl/look-pastel.webp","/unl/manboard-midnight.webp","/unl/mjset-blue.webp","/unl/mjset-red.webp","/unl/solback-galaxy.webp","/unl/suboard-neon.webp","/unl/tile-1.webp","/unl/tile-2.webp","/unl/tile-3.webp","/unl/tile-4.webp","/unl/tile-5.webp","/unl/wtile-1.webp","/unl/wtile-2.webp","/wordbox/","/wordbox/icon.svg","/wordbox/wood.webp","/words/blocked.txt","/words/easy.txt","/words/enable.txt","/words/normal.txt","/wordsea/","/wordsea/icon.svg","/wordsea/marble.webp"];
// shared code from other sites that pages load: Google sign-in and fonts
const CDN = /^https:\/\/(www\.gstatic\.com\/firebasejs\/|fonts\.googleapis\.com\/|fonts\.gstatic\.com\/)/;

self.addEventListener('install', e => {
  self.skipWaiting();
  // save whatever isn't saved yet (a failed file doesn't stop the rest)
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(FILES.map(u =>
    c.match(u).then(hit => hit || fetch(u, { cache: 'reload' }).then(r => r.ok ? c.put(u, r) : null).catch(() => null))))));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('games-offline-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function saveCopy(key, res) {
  if (res && (res.ok || res.type === 'opaque')) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(key, copy)).catch(() => {}); }
  return res;
}
// network first; if there's no connection (or it hangs), the saved copy
function netFirst(req, key) {
  return new Promise(resolve => {
    let done = false;
    const fallback = () => caches.match(key, { ignoreSearch: true }).then(hit => {
      if (done) return; if (hit) { done = true; resolve(hit); } });
    const timer = setTimeout(fallback, 6000);
    fetch(req).then(res => { clearTimeout(timer); if (!done) { done = true; resolve(saveCopy(key, res)); } else saveCopy(key, res); })
      .catch(() => { clearTimeout(timer); caches.match(key, { ignoreSearch: true }).then(hit => {
        if (done) return; done = true;
        resolve(hit || (req.mode === 'navigate' ? caches.match('/') : Response.error())); }); });
  });
}

// phone notifications (Dec 2026): friend requests and game invites, sent by lib/push.js
self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = { body: e.data ? e.data.text() : '' }; }
  e.waitUntil(Promise.all([self.registration.showNotification(d.title || 'Games', {
    body: d.body || '', icon: '/icon-192.png', tag: d.tag || undefined, renotify: !!d.tag, data: { url: d.url || '/' } }),
    // open pages check for the new invite or request right away
    self.clients.matchAll({ type: 'window' }).then(list => list.forEach(c => c.postMessage({ t: 'acct-ping' })))]));
});
// tapping one opens the right page: the game's room for an invite, the Friends tab for a request
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || '/', self.location.origin).href;
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
    for (const c of list) if (c.url.startsWith(self.location.origin) && 'navigate' in c)
      return c.navigate(url).then(w => (w || c).focus()).catch(() => self.clients.openWindow(url));
    return self.clients.openWindow(url);
  }));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/__/') || url.pathname.startsWith('/_vercel/')) return;   // live only (/_vercel/ is Vercel Analytics)
    const key = url.pathname.endsWith('/index.html') ? url.pathname.slice(0, -10) : url.pathname;
    e.respondWith(netFirst(req, key));
  } else if (CDN.test(req.url)) {
    // these versioned files never change: saved copy first
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => saveCopy(req, res))));
  }
});

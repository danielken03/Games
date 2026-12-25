// Phone notifications (Web Push), Dec 2026: friend requests, accepted requests and game invites.
// No outside service: the browser's own push service (Google, Apple, Mozilla, Microsoft) delivers them.
// Everything is done with Node's crypto, following the standards:
//   VAPID (RFC 8292): the server signs each request with its own key pair. The pair is made on first use
//     and kept in Redis at hub:push:vapid ({ pub, jwk }); the public half goes to browsers via the pushkey op.
//   Message encryption (RFC 8291, aes128gcm): only the player's browser can read a notification.
// Subscriptions: acct:push:<uid>  hash  sha1(endpoint) -> JSON { endpoint, keys: { p256dh, auth }, lang, t }
const crypto = require('crypto');

const b64u = b => Buffer.from(b).toString('base64url');
const unb = s => Buffer.from(String(s || ''), 'base64url');
const hmac = (key, data) => crypto.createHmac('sha256', key).update(data).digest();
const KEY = 'hub:push:vapid';
const SUBJECT = 'https://games.kenndoesdev.com';
const MAX_SUBS = 8;   // devices per account

// only the browsers' real push services, never any other address
const PUSH_HOSTS = [/\.googleapis\.com$/, /\.push\.apple\.com$/, /\.push\.services\.mozilla\.com$/, /\.notify\.windows\.com$/];
function goodEndpoint(e) {
  try { const u = new URL(e); return u.protocol === 'https:' && PUSH_HOSTS.some(r => r.test(u.hostname)); } catch { return false; }
}

async function vapid(redis, c) {
  const [have] = await redis(c, [['GET', KEY]]);
  if (have) return JSON.parse(have);
  const { publicKey, privateKey } = crypto.generateKeyPairSync('ec', { namedCurve: 'prime256v1' });
  const k = { pub: b64u(publicKey.export({ format: 'der', type: 'spki' }).subarray(-65)), jwk: privateKey.export({ format: 'jwk' }) };
  // two servers making keys at once: the first one wins
  const [ok] = await redis(c, [['SET', KEY, JSON.stringify(k), 'NX']]);
  if (ok === 'OK') return k;
  const [now] = await redis(c, [['GET', KEY]]);
  return JSON.parse(now);
}

function jwt(k, endpoint) {
  const head = b64u(JSON.stringify({ typ: 'JWT', alg: 'ES256' }));
  const body = b64u(JSON.stringify({ aud: new URL(endpoint).origin, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: SUBJECT }));
  const key = crypto.createPrivateKey({ key: k.jwk, format: 'jwk' });
  const sig = crypto.sign('sha256', Buffer.from(head + '.' + body), { key, dsaEncoding: 'ieee-p1363' });
  return head + '.' + body + '.' + b64u(sig);
}

// RFC 8291: encrypt the message for one browser
function encrypt(sub, text) {
  const uaPub = unb(sub.keys.p256dh), auth = unb(sub.keys.auth);
  const ecdh = crypto.createECDH('prime256v1'); ecdh.generateKeys();
  const asPub = ecdh.getPublicKey(), shared = ecdh.computeSecret(uaPub);
  const ikm = hmac(hmac(auth, shared), Buffer.concat([Buffer.from('WebPush: info\0'), uaPub, asPub, Buffer.from([1])]));
  const salt = crypto.randomBytes(16), prk = hmac(salt, ikm);
  const cek = hmac(prk, Buffer.concat([Buffer.from('Content-Encoding: aes128gcm\0'), Buffer.from([1])])).subarray(0, 16);
  const nonce = hmac(prk, Buffer.concat([Buffer.from('Content-Encoding: nonce\0'), Buffer.from([1])])).subarray(0, 12);
  const gcm = crypto.createCipheriv('aes-128-gcm', cek, nonce);
  const ct = Buffer.concat([gcm.update(Buffer.concat([Buffer.from(text), Buffer.from([2])])), gcm.final(), gcm.getAuthTag()]);
  const head = Buffer.alloc(21); salt.copy(head, 0); head.writeUInt32BE(4096, 16); head[20] = asPub.length;
  return Buffer.concat([head, asPub, ct]);
}

async function sendOne(k, sub, msg, ttl) {
  // local test server (ACCOUNT_FAKE): encrypt as usual, but record the message instead of sending it
  if (process.env.ACCOUNT_FAKE && sendOne.test) { encrypt(sub, JSON.stringify(msg)); await sendOne.test(sub, msg, ttl); return 201; }
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 4000);
  try {
    const r = await fetch(sub.endpoint, { method: 'POST', signal: ctl.signal, body: encrypt(sub, JSON.stringify(msg)), headers: {
      'Content-Encoding': 'aes128gcm', 'Content-Type': 'application/octet-stream', TTL: String(ttl || 600), Urgency: 'high',
      Authorization: `vapid t=${jwt(k, sub.endpoint)}, k=${k.pub}` } });
    return r.status;
  } catch { return 0; } finally { clearTimeout(timer); }
}

// the few notification texts, in English and Chinese
const ZH = {
  'Friend request': '好友请求', '{0} wants to be friends': '{0} 想加你为好友',
  'New friend': '新好友', '{0} accepted your friend request': '{0} 接受了你的好友请求',
  '{0} invited you to {1}': '{0} 邀请你玩{1}', 'Tap to join their room.': '点一下加入对方的房间。',
  'Your turn in {1}': '{1}：轮到你了', '{0} made a move. You have 1 day to make yours.': '{0} 走了一步。你有 1 天时间走棋。',
  'A new game with {0} has started. You have 1 day to move.': '你和 {0} 的新一局开始了。你有 1 天时间走棋。',
  '{0} joined your {1} room': '{0} 加入了你的{1}房间', '{0} moves first.': '{0} 先走。',
  'You won in {1}!': '{1}：你赢了！', '{0} won in {1}': '{1}：{0} 赢了', 'Draw in {1}': '{1}：平局', 'Your game with {0} is over.': '你和 {0} 的对局结束了。',
  'Checkmate.': '将死。', '{0} resigned.': '{0} 认输了。', '{0} ran out of time.': '{0} 超时了。', 'You ran out of time.': '你超时了。',
  '{0} wants a rematch in {1}': '{0} 想和你再下一局{1}', 'Tap to play again.': '点一下再来一局。',
};
const ZH_GAMES = { 'Tic Tac Toe': '井字棋', 'Dots and Boxes': '点格棋', 'Sea Battle': '海战棋', Mancala: '播棋', 'Four in a Row': '四子棋', Backgammon: '双陆棋',
  'Go Fish': '钓鱼', 'Gin Rummy': '金拉米', Checkers: '西洋跳棋', Chess: '国际象棋', 'Chinese Checkers': '跳棋', Pool: '台球', 'Mini Golf': '迷你高尔夫',
  'Face Finder': '猜脸', Carrom: '克朗棋', Mahjong: '麻将' };
const say = (lang, s, a = [], game) => {
  const t = lang === 'zh' ? (ZH[s] || s) : s;
  return t.replace('{0}', a[0] || '').replace('{1}', game ? (lang === 'zh' ? ZH_GAMES[game] || game : game) : (a[1] || ''));
};

// notify(redis, c, uid, { title: [text, args, game], body: [text, args, game], url, tag }, ttl)
// Waits for every send (a server function can stop once it has answered). Drops subscriptions that are gone.
async function notify(redis, c, uid, m, ttl) {
  try {
    if (process.env.ACCOUNT_FAKE) sendOne.test = (s, msg, ttl) => redis(c, [['RPUSH', 'test:push', JSON.stringify({ uid, endpoint: s.endpoint, lang: s.lang, ttl, ...msg })]]);
    const [h] = await redis(c, [['HGETALL', 'acct:push:' + uid]]);
    const subs = [];
    for (let i = 0; h && i < h.length; i += 2) { try { subs.push([h[i], JSON.parse(h[i + 1])]); } catch {} }
    if (!subs.length) return 0;
    const k = await vapid(redis, c);
    const res = await Promise.all(subs.map(([f, s]) => {
      const lang = s.lang === 'zh' ? 'zh' : 'en';
      const msg = { title: say(lang, ...m.title), body: m.body ? say(lang, ...m.body) : '', url: m.url || '/', tag: m.tag || '' };
      return sendOne(k, s, msg, ttl).then(st => [f, st]);
    }));
    const gone = res.filter(([, st]) => st === 404 || st === 410).map(([f]) => f);
    if (gone.length) await redis(c, [['HDEL', 'acct:push:' + uid, ...gone]]);
    return res.filter(([, st]) => st >= 200 && st < 300).length;
  } catch { return 0; }
}

async function subscribe(redis, c, uid, sub, lang) {
  if (!sub || !goodEndpoint(sub.endpoint) || !sub.keys || unb(sub.keys.p256dh).length !== 65 || unb(sub.keys.auth).length < 16) return false;
  const f = crypto.createHash('sha1').update(sub.endpoint).digest('hex');
  const rec = { endpoint: sub.endpoint, keys: { p256dh: sub.keys.p256dh, auth: sub.keys.auth }, lang: lang === 'zh' ? 'zh' : 'en', t: Date.now() };
  // one device belongs to one account: take it off any other account it was on
  const [prev] = await redis(c, [['GET', 'acct:pushown:' + f]]);
  const cmds = [];
  if (prev && prev !== uid) cmds.push(['HDEL', 'acct:push:' + prev, f]);
  cmds.push(['HSET', 'acct:push:' + uid, f, JSON.stringify(rec)], ['SET', 'acct:pushown:' + f, uid, 'EX', String(400 * 86400)]);
  await redis(c, cmds);
  // keep the newest few devices
  const [h] = await redis(c, [['HGETALL', 'acct:push:' + uid]]);
  const all = [];
  for (let i = 0; h && i < h.length; i += 2) { try { all.push([h[i], JSON.parse(h[i + 1]).t || 0]); } catch { all.push([h[i], 0]); } }
  if (all.length > MAX_SUBS) await redis(c, [['HDEL', 'acct:push:' + uid, ...all.sort((a, b) => a[1] - b[1]).slice(0, all.length - MAX_SUBS).map(x => x[0])]]);
  return true;
}

async function unsubscribe(redis, c, uid, endpoint) {
  const f = crypto.createHash('sha1').update(String(endpoint || '')).digest('hex');
  await redis(c, [['HDEL', 'acct:push:' + uid, f], ['DEL', 'acct:pushown:' + f]]);
}

module.exports = { vapid, notify, subscribe, unsubscribe, encrypt, jwt, goodEndpoint };

// Shared multiplayer relay for every game on the site. Each game gets its own endpoint
// (api/mp.js for Gloop, api/ttt.js for Tic Tac Toe) and its own key prefix, so queues and counts are separate.
// The game polls this endpoint a few times a second; everything lives in the same
// Upstash Redis the leaderboard uses, so there's no extra service to set up.
//
// POST /api/mp  { op, pid, ... }
//   count  {}                    -> { online, queue }                 read-only count for the games hub
//   hello  {pid,name}            -> { online, queue }                 heartbeat + counts for the menu
//   queue  {pid,name}            -> { mid, opp } | { waiting:true }   join the global queue (pairs right away if someone is waiting)
//   qpoll  {pid,name}            -> { mid, opp } | { waiting, online, queue }
//   room   {pid,name}            -> { code }                          make a private room
//   rpoll  {pid,code}            -> { mid, opp } | { waiting:true }
//   join   {pid,name,code}       -> { mid, opp }                      join a friend's room
//   cancel {pid,code?}           -> { ok }                            leave the queue / close a room
//   sync   {pid,mid,msgs,snap,since} -> { msgs, snap, oppAge }        in-match relay: moves, game over, opponent's pit picture.
//          Numbered messages (q) are also kept for 15 minutes; a page that reloads mid-game asks for everything
//          after the last number it handled (since), so a move whose reply was cut off by the reload isn't lost.
//
// pid is a random id each browser makes for itself; nothing here is a login.

const { ncOf } = require('./nc.js');
const { verify } = require('./auth.js');
const elo = require('./elo.js');
const ach = require('./ach.js');
const ONLINE_MS = 15000;     // a player counts as online for 15 s after their last call
const QUEUE_MS = 8000;       // a queued player who stops polling drops out after 8 s
const ALPHA = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';

function creds() {
  const url = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  return url && token ? { url: url.replace(/\/$/, ''), token } : null;
}
async function redis(c, commands) {
  const r = await fetch(c.url + '/pipeline', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + c.token, 'Content-Type': 'application/json' },
    body: JSON.stringify(commands),
  });
  if (!r.ok) throw new Error('redis ' + r.status);
  const out = await r.json();
  for (const step of out) if (step && step.error) throw new Error(step.error);
  return out.map(s => s.result);
}
function cleanName(n) {
  if (typeof n !== 'string') return '';
  n = n.normalize('NFKC').replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e<>]/g, '');
  return [...n.replace(/\s+/g, ' ').trim()].slice(0, 16).join('');
}
const okId = s => typeof s === 'string' && /^[A-Za-z0-9_-]{6,40}$/.test(s);
const rand = (n, set = 'abcdefghijkmnopqrstuvwxyz0123456789') => Array.from({ length: n }, () => set[Math.floor(Math.random() * set.length)]).join('');
async function readBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') { try { return JSON.parse(req.body); } catch { return {}; } }
  let raw = '';
  for await (const chunk of req) { raw += chunk; if (raw.length > 20000) break; }
  try { return JSON.parse(raw); } catch { return {}; }
}

// opts.join(c, joiner, host): the game runs its private rooms itself (chess: saved games, 1 day a move, see lib/day.js).
// It gets both players and returns what the joiner's page needs; the host's page picks up its ticket as usual.
module.exports = (P, opts = {}) => {
// online count: a sorted set of pid -> last seen
const beat = (pid, now) => [['ZADD', P + 'online', String(now), pid], ['ZREMRANGEBYSCORE', P + 'online', '-inf', String(now - ONLINE_MS)], ['ZCARD', P + 'online']];
const qCount = (now, QK = P + 'q') => [['ZREMRANGEBYSCORE', QK, '-inf', String(now - QUEUE_MS)], ['ZCARD', QK]];

// a match record plus a "ticket" for each player telling them who they're playing
async function makeMatch(c, a, b, ticketBoth) {
  const mid = rand(12);
  const cmds = [['SET', P + 'match:' + mid, JSON.stringify({ a, b }), 'EX', '3600'],
                ['SET', P + 'ticket:' + b.pid, JSON.stringify({ mid, seat: 'b', opp: { name: a.name, meta: a.meta || '', av: a.av, nc: a.nc || 0 } }), 'EX', '60']];
  if (ticketBoth) cmds.push(['SET', P + 'ticket:' + a.pid, JSON.stringify({ mid, seat: 'a', opp: { name: b.name, meta: b.meta || '', av: b.av, nc: b.nc || 0 } }), 'EX', '60']);
  // both signed in: remember each other as recent players (for adding friends)
  if (a.uid && b.uid && a.uid !== b.uid) { const g = P.replace(/^hub:/, '').split(':')[0], t = Date.now();
    cmds.push(['LPUSH', 'acct:recent:' + a.uid, JSON.stringify({ uid: b.uid, g, t })], ['LTRIM', 'acct:recent:' + a.uid, '0', '29'],
      ['LPUSH', 'acct:recent:' + b.uid, JSON.stringify({ uid: a.uid, g, t })], ['LTRIM', 'acct:recent:' + b.uid, '0', '29'],
      ['HSET', 'acct:last:' + a.uid, b.uid, String(t)], ['HSET', 'acct:last:' + b.uid, a.uid, String(t)]); }
  await redis(c, cmds);
  return { mid, seat: 'a', opp: { name: b.name, meta: b.meta || '', av: b.av, nc: b.nc || 0 } };
}

// pair up everyone in the queue, oldest first. Only one request at a time does this
// (a short lock), so nobody can ever be put in two matches.
async function pairQueue(c, now, QK) {
  const [got] = await redis(c, [['SET', QK + ':lock', '1', 'NX', 'PX', '3000']]);
  if (!got) return;
  try {
    const [, list] = await redis(c, [['ZREMRANGEBYSCORE', QK, '-inf', String(now - QUEUE_MS)], ['ZRANGE', QK, '0', '49']]);
    if (!list || list.length < 2) return;
    // skip anyone who already has a match waiting to be picked up
    const info = await redis(c, list.flatMap(pid => [['EXISTS', P + 'ticket:' + pid], ['GET', P + 'qname:' + pid]]));
    const who = raw => { try { const o = JSON.parse(raw); if (o && o.name) return o; } catch {} return { name: raw || 'Guest' }; };
    const free = list.map((pid, i) => ({ ...who(info[2 * i + 1]), pid, busy: info[2 * i] === 1 })).filter(x => !x.busy).map(({ busy, ...p }) => p);
    for (let i = 0; i + 1 < free.length; i += 2) {
      await redis(c, [['ZREM', QK, free[i].pid, free[i + 1].pid]]);
      await makeMatch(c, free[i], free[i + 1], true);
    }
  } finally {
    await redis(c, [['DEL', QK + ':lock']]);
  }
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function ticket(c, pid) {
  const [t] = await redis(c, [['GETDEL', P + 'ticket:' + pid]]);
  if (!t) return null;
  try { return JSON.parse(t); } catch { return null; }
}

return async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); res.status(405).json({ error: 'Method not allowed' }); return; }
  const c = creds();
  if (!c) { res.status(503).json({ error: 'Multiplayer is not set up on the server yet.' }); return; }
  const body = await readBody(req);
  const op = body.op, pid = body.pid, now = Date.now();
  if (op === 'count') {
    // read-only: how many people are on Gloop right now (for the games hub); doesn't count the caller
    try {
      // the hub sends its tab id, so someone who just left a game doesn't see themselves counted
      const self = okId(body.pid) ? body.pid : 'none';
      const r = await redis(c, [['ZREMRANGEBYSCORE', P + 'online', '-inf', String(now - ONLINE_MS)], ['ZCARD', P + 'online'], ['ZSCORE', P + 'online', self], ...qCount(now)]);
      res.status(200).json({ online: Math.max(0, r[1] - (r[2] != null ? 1 : 0)), queue: r[4] });
    } catch (e) { res.status(502).json({ error: 'unavailable' }); }
    return;
  }
  if (!okId(pid)) { res.status(400).json({ error: 'bad id' }); return; }
  if (op === 'bye') {
    // closing or leaving a game page: stop counting this player as online
    try { await redis(c, [['ZREM', P + 'online', pid]]); } catch {}
    res.status(200).json({ ok: true }); return;
  }
  const name = cleanName(body.name) || 'Guest';
  // optional: a separate queue per game mode, and a short tag (like the mode) passed on to the opponent
  const QK = P + 'q' + (/^[a-z]{1,10}$/.test(body.q || '') ? ':' + body.q : '');
  const meta = typeof body.meta === 'string' && /^[a-z0-9-]{1,24}$/.test(body.meta) ? body.meta : '';
  const me = { pid, name, meta };
  // signed-in players play under their username and avatar; nobody else can use an account's name
  if (['queue', 'qpoll', 'room', 'join'].includes(op)) {
    try {
      const who = body.token ? await verify(body.token) : null;
      const [p, owner, dv] = await redis(c, [who ? ['HGETALL', 'acct:u:' + who.uid] : ['GET', 'acct:none'], ['GET', 'acct:n:' + name.toLowerCase()], who ? ['SISMEMBER', 'acct:dev', who.uid] : ['GET', 'acct:none']]);
      const prof = {}; if (Array.isArray(p)) for (let i = 0; i < p.length; i += 2) prof[p[i]] = p[i + 1];
      if (who && prof.name) { me.name = prof.name; me.av = +prof.av || 0; me.uid = who.uid; me.nc = ncOf(prof.nc, dv === 1); }
      else if (owner && (!who || owner !== who.uid)) me.name = 'Guest';
    } catch {}
  }
  try {
    if (op === 'hello') {
      const r = await redis(c, [...beat(pid, now), ...qCount(now, QK)]);
      res.status(200).json({ online: r[2], queue: r[4] }); return;
    }
    if (op === 'queue' || op === 'qpoll') {
      let t = await ticket(c, pid);
      if (t) { await redis(c, [['ZREM', QK, pid]]); res.status(200).json(t); return; }
      const r = await redis(c, [['ZADD', QK, String(now), pid], ['SET', P + 'qname:' + pid, JSON.stringify(me), 'EX', '60'], ...beat(pid, now), ...qCount(now, QK)]);
      await pairQueue(c, now, QK);
      t = await ticket(c, pid);
      if (t) { await redis(c, [['ZREM', QK, pid]]); res.status(200).json(t); return; }
      res.status(200).json({ waiting: true, online: r[4], queue: r[6] }); return;
    }
    if (op === 'room') {
      for (let k = 0; k < 6; k++) {
        const code = rand(4, ALPHA);
        const [ok] = await redis(c, [['SET', P + 'room:' + code, JSON.stringify(me), 'NX', 'EX', '900']]);
        if (ok) { res.status(200).json({ code }); return; }
      }
      res.status(503).json({ error: 'Could not make a room. Try again.' }); return;
    }
    if (op === 'rpoll') {
      const t = await ticket(c, pid);
      if (t) { res.status(200).json(t); return; }
      const code = String(body.code || '').toUpperCase();
      const r = await redis(c, [['EXPIRE', P + 'room:' + code, '900'], ...beat(pid, now)]);
      res.status(200).json({ waiting: true, open: r[0] === 1, online: r[3] }); return;
    }
    if (op === 'join') {
      const code = String(body.code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
      const [raw] = await redis(c, [['GETDEL', P + 'room:' + code]]);
      if (!raw) { res.status(404).json({ error: 'No room with that code. Check it and try again.' }); return; }
      const host = JSON.parse(raw);
      if (host.pid === pid) { res.status(400).json({ error: "That's your own room." }); return; }
      if (opts.join) {
        if (me.uid && me.uid === host.uid) {   // the same account in another tab: put the room back
          await redis(c, [['SET', P + 'room:' + code, raw, 'NX', 'EX', '900']]);
          res.status(400).json({ error: "That's your own room." }); return;
        }
        res.status(200).json(await opts.join(c, me, host)); return;
      }
      res.status(200).json(await makeMatch(c, me, host)); return;
    }
    if (op === 'cancel') {
      const cmds = [['ZREM', QK, pid]];
      const code = String(body.code || '').toUpperCase();
      if (code) {
        const [raw] = await redis(c, [['GET', P + 'room:' + code]]);
        try { if (raw && JSON.parse(raw).pid === pid) cmds.push(['DEL', P + 'room:' + code]); } catch {}
      }
      await redis(c, cmds);
      res.status(200).json({ ok: true }); return;
    }
    if (op === 'result') {
      // online ratings: both players report how a game ended; when the reports agree, both ratings move.
      // If the other player left, a winner's report counts once their heartbeat has gone quiet.
      const mid = body.mid, n = Math.floor(+body.n), r = body.r;
      if (!okId(mid) || !(n >= 0 && n < 1000) || !['w', 'l', 'd'].includes(r)) { res.status(400).json({ error: 'bad result' }); return; }
      const who = body.token ? await verify(body.token) : null;
      if (!who) { res.status(200).json({ rated: false }); return; }
      const [raw] = await redis(c, [['GET', P + 'match:' + mid]]);
      if (!raw) { res.status(200).json({ rated: false }); return; }
      const m = JSON.parse(raw), side = m.a.pid === pid ? 'a' : m.b.pid === pid ? 'b' : null;
      if (!side || m[side].uid !== who.uid) { res.status(200).json({ rated: false }); return; }
      const oside = side === 'a' ? 'b' : 'a', ua = m.a.uid, ub = m.b.uid;
      if (!ua || !ub || ua === ub) { res.status(200).json({ rated: false }); return; }   // both need accounts
      const key = P + 'res:' + mid + ':' + n, done = P + 'resdone:' + mid + ':' + n;
      const [, , got] = await redis(c, [['HSET', key, side, r], ['EXPIRE', key, '3600'], ['HGETALL', key]]);
      const rep = {}; for (let i = 0; got && i < got.length; i += 2) rep[got[i]] = got[i + 1];
      let score = null, leaver = null;
      if (rep.a && rep.b) {
        if (rep.a === 'w' && rep.b === 'l') score = 1; else if (rep.a === 'l' && rep.b === 'w') score = 0; else if (rep.a === 'd' && rep.b === 'd') score = .5;
      } else if (body.left && r === 'w') {
        // the other player left: counts at once if they tapped leave, otherwise once their heartbeat has gone quiet
        const [snap, gone] = await redis(c, [['GET', P + 'snap:' + mid + ':' + m[oside].pid], ['GET', P + 'left:' + mid + ':' + m[oside].pid]]);
        const seen = snap ? Number(snap.slice(0, snap.indexOf('|'))) : 0;
        if (gone || !seen || now - seen > 20000) { score = side === 'a' ? 1 : 0; leaver = m[oside].uid; }
      }
      if (score == null) { res.status(200).json({ rated: false, waiting: true }); return; }
      const [first] = await redis(c, [['SET', done, '1', 'NX', 'EX', '3600']]);
      if (first !== 'OK') { res.status(200).json({ rated: true }); return; }
      const game = P.replace(/^hub:/, '').split(':')[0];
      // whoever left gets the loss in their stats too (their page is gone, so it can't record it)
      if (leaver) { await redis(c, [['HINCRBY', 'acct:s:' + leaver, game + ':online:l', '1']]); await ach.winRow(redis, c, leaver, game, 'l'); }
      const out = await elo.rate2(redis, c, game, ua, ub, score);
      res.status(200).json({ rated: true, rating: out && (side === 'a' ? out.a : out.b) }); return;
    }
    if (op === 'sync') {
      const mid = body.mid;
      if (!okId(mid)) { res.status(400).json({ error: 'bad match' }); return; }
      const [raw] = await redis(c, [['GET', P + 'match:' + mid]]);
      if (!raw) { res.status(404).json({ error: 'gone' }); return; }
      const m = JSON.parse(raw);
      const opp = m.a.pid === pid ? m.b.pid : m.b.pid === pid ? m.a.pid : null;
      if (!opp) { res.status(403).json({ error: 'not in this match' }); return; }
      const msgs = Array.isArray(body.msgs) ? body.msgs.slice(0, 20).map(x => JSON.stringify(x)).filter(s => s.length < 6000) : [];
      const inbox = P + 'in:' + mid + ':';
      const cmds = [];
      const recent = P + 'recent:' + mid + ':';
      // a player who taps leave is out for good: noted so the other player's win is rated at once
      if (msgs.some(x => /"t":"leave"/.test(x))) cmds.push(['SET', P + 'left:' + mid + ':' + pid, '1', 'EX', '3600']);
      if (msgs.length) {
        cmds.push(['RPUSH', inbox + opp, ...msgs], ['EXPIRE', inbox + opp, '900']);
        const numbered = msgs.filter(x => /"q":\d/.test(x));
        if (numbered.length) cmds.push(['RPUSH', recent + opp, ...numbered], ['LTRIM', recent + opp, '-30', '-1'], ['EXPIRE', recent + opp, '900']);
      }
      const since = Number.isInteger(body.since) && body.since >= 0 ? body.since : null;
      const iRecent = cmds.length; if (since != null) cmds.push(['LRANGE', recent + pid, '0', '-1']);
      const iPop = cmds.length; cmds.push(['LPOP', inbox + pid, '50']);
      // the pit picture doubles as a heartbeat: it's stored with the time it arrived
      if (typeof body.snap === 'string' && body.snap.length < 6000) cmds.push(['SET', P + 'snap:' + mid + ':' + pid, now + '|' + body.snap, 'EX', '900']);   // kept long enough to cover the rejoin grace period
      const iSnap = cmds.length; cmds.push(['GET', P + 'snap:' + mid + ':' + opp]);
      if (body.hb) cmds.push(...beat(pid, now));
      const r = await redis(c, cmds);
      const parse = s => { try { return JSON.parse(s); } catch { return null; } };
      let got = (r[iPop] || []).map(parse).filter(Boolean);
      if (since != null) {
        const back = (r[iRecent] || []).map(parse).filter(m => m && Number.isInteger(m.q) && m.q > since);
        const have = new Set(got.filter(m => m.q != null).map(m => m.q));
        got = back.filter(m => !have.has(m.q)).concat(got);
      }
      const raw2 = r[iSnap] || '', bar = raw2.indexOf('|'), seen = bar > 0 ? Number(raw2.slice(0, bar)) : 0;
      res.status(200).json({ msgs: got, snap: bar > 0 ? raw2.slice(bar + 1) : null, oppAge: seen ? now - seen : null }); return;
    }
    res.status(400).json({ error: 'unknown op' });
  } catch (e) {
    res.status(502).json({ error: 'The game server could not be reached. Try again in a moment.' });
  }
};
};

// Game tables for 2 or more seats, shared by Ena (cards) and Wordsea (ws).
// The first player at a table (the host) runs the game in their browser and sends each player what they
// may see; this endpoint only keeps the lobby and passes messages along. Stored in Upstash Redis under opt.prefix:
//   t:<id> table, open (the quick-match table filling up), code:<C>, log:<id> (messages), hb:<id> (check-ins)
// POST {op, pid, ...}: count / hello / bye, quick, room {seats}, join {code}, tpoll, start, sync {since, msgs, snap?, snaps?}, leave, result
// opt: { prefix, game (stats/Elo key), quickMax, roomMax, minStart (players needed before a room host can start),
//        open (key of the quick-match table filling up; default 'open', so one game can run several queues on one prefix) }
const { ncOf } = require('./nc.js');
const { creds, redis, readBody } = require('./store.js');
const { verify } = require('./auth.js');
const elo = require('./elo.js');

const ONLINE_MS = 15000, QUICK_WAIT = 30000, TTL = 3 * 3600;
const okId = s => typeof s === 'string' && /^[a-z0-9]{8,24}$/.test(s);
const cleanName = n => (typeof n === 'string' ? n.replace(/[<>]/g, '').replace(/[^\x20-\x7e\u00a0-\uffff]/g, '').replace(/\s+/g, ' ').trim().slice(0, 16) : '') || 'Guest';
const CODE_CH = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const newId = () => Array.from({ length: 12 }, () => 'abcdefghijkmnopqrstuvwxyz0123456789'[Math.random() * 35 | 0]).join('');

module.exports = function makeTables(opt) {
const P = opt.prefix, OPEN = opt.open || 'open', GAME = opt.game, QUICK_MAX = opt.quickMax || 4, ROOM_MAX = opt.roomMax || 8, MIN_START = opt.minStart || 1;
async function lock(c, key) {
  for (let i = 0; i < 25; i++) {
    const [r] = await redis(c, [['SET', P + 'lock:' + key, '1', 'NX', 'PX', '3000']]);
    if (r === 'OK') return true;
    await new Promise(r => setTimeout(r, 60));
  }
  return false;
}
const unlock = (c, key) => redis(c, [['DEL', P + 'lock:' + key]]).catch(() => {});
async function getTable(c, tid) {
  const [h] = await redis(c, [['HGETALL', P + 't:' + tid]]);
  if (!h || !h.length) return null;
  const t = {}; for (let i = 0; i < h.length; i += 2) t[h[i]] = h[i + 1];
  t.players = JSON.parse(t.players || '[]'); t.seats = +t.seats; t.deadline = +t.deadline || 0;
  return t;
}
const saveTable = (c, tid, t) => redis(c, [['HSET', P + 't:' + tid, 'status', t.status, 'seats', String(t.seats), 'code', t.code || '', 'kind', t.kind,
  'players', JSON.stringify(t.players), 'deadline', String(t.deadline || 0)], ['EXPIRE', P + 't:' + tid, String(TTL)]]);
function view(t, tid, pid, now) {
  const me = t.players.findIndex(p => p.pid === pid);
  return { tid, status: t.status, kind: t.kind, seats: t.seats, code: t.code || null, deadline: t.deadline || null, now,
    players: t.players.map(p => ({ name: p.name, av: p.av, nc: p.nc || 0 })), seat: me, host: me === 0 };
}
// who is playing: signed-in players use their username, and nobody else can borrow one
async function identify(c, body) {
  let name = cleanName(body.name), av, uid, nc = 0;
  try {
    const who = body.token ? await verify(body.token) : null;
    const [p, owner, dv] = await redis(c, [who ? ['HGETALL', 'acct:u:' + who.uid] : ['GET', 'acct:none'], ['GET', 'acct:n:' + name.toLowerCase()], who ? ['SISMEMBER', 'acct:dev', who.uid] : ['GET', 'acct:none']]);
    const prof = {}; if (Array.isArray(p)) for (let i = 0; i < p.length; i += 2) prof[p[i]] = p[i + 1];
    if (who && prof.name) { name = prof.name; av = +prof.av || 0; uid = who.uid; nc = ncOf(prof.nc, dv === 1); }
    else if (owner && (!who || owner !== who.uid)) name = 'Guest';
  } catch {}
  return uid ? { name, av, uid, nc } : { name, av };
}

return async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); res.status(405).json({ error: 'Method not allowed' }); return; }
  const c = creds();
  if (!c) { res.status(503).json({ error: 'Online play is not set up yet.' }); return; }
  const body = await readBody(req, 20000), op = body.op, pid = body.pid, now = Date.now();
  if (!okId(pid) && op !== 'count') { res.status(400).json({ error: 'bad id' }); return; }
  try {
    if (op === 'bye') { await redis(c, [['ZREM', P + 'online', pid]]); res.status(200).json({ ok: true }); return; }
    if (op === 'count' || op === 'hello') {
      const cmds = [['ZREMRANGEBYSCORE', P + 'online', '-inf', String(now - ONLINE_MS)]];
      if (op === 'hello') cmds.push(['ZADD', P + 'online', String(now), pid]);
      cmds.push(['ZCARD', P + 'online'], ['ZSCORE', P + 'online', op === 'count' && okId(pid) ? pid : 'none']);
      const r = await redis(c, cmds), n = r[r.length - 2], self = r[r.length - 1];
      res.status(200).json({ online: Math.max(0, n - (op === 'count' && self != null ? 1 : 0)) }); return;
    }
    if (op === 'quick') {
      const me = { pid, ...(await identify(c, body)) };
      if (!(await lock(c, OPEN))) { res.status(503).json({ error: 'Busy, try again.' }); return; }
      try {
        const [openId] = await redis(c, [['GET', P + OPEN]]);
        let t = openId ? await getTable(c, openId) : null, tid = openId;
        if (t && t.status === 'forming' && t.players.length < t.seats && !(t.deadline && now > t.deadline) && !t.players.some(p => p.pid === pid)) {
          t.players.push(me);
          if (t.players.length === 2) t.deadline = now + QUICK_WAIT;   // 30 seconds for anyone else to join
        } else if (t && t.players.some(p => p.pid === pid) && t.status === 'forming') {
          // already waiting there
        } else {
          tid = newId(); t = { status: 'forming', kind: 'quick', seats: QUICK_MAX, code: '', players: [me], deadline: 0 };
          await redis(c, [['SET', P + OPEN, tid, 'EX', String(TTL)]]);
        }
        if (t.players.length >= t.seats) { t.status = 'started'; await redis(c, [['DEL', P + OPEN]]); }
        await saveTable(c, tid, t);
        await redis(c, [['HSET', P + 'hb:' + tid, pid, String(now)], ['EXPIRE', P + 'hb:' + tid, String(TTL)]]);
        res.status(200).json(view(t, tid, pid, now)); return;
      } finally { await unlock(c, OPEN); }
    }
    if (op === 'room') {
      const me = { pid, ...(await identify(c, body)) };
      const seats = Math.max(2, Math.min(ROOM_MAX, Math.floor(+body.seats) || Math.min(4, ROOM_MAX)));
      let code = '';
      for (let i = 0; i < 20 && !code; i++) {
        const k = Array.from({ length: 4 }, () => CODE_CH[Math.random() * CODE_CH.length | 0]).join('');
        const tid0 = newId();
        const [ok] = await redis(c, [['SET', P + 'code:' + k, tid0, 'NX', 'EX', String(TTL)]]);
        if (ok === 'OK') { code = k; const t = { status: 'forming', kind: 'room', seats, code, players: [me], deadline: 0 }; await saveTable(c, tid0, t);
          await redis(c, [['HSET', P + 'hb:' + tid0, pid, String(now)], ['EXPIRE', P + 'hb:' + tid0, String(TTL)]]);
          res.status(200).json(view(t, tid0, pid, now)); return; }
      }
      res.status(503).json({ error: 'Could not make a room. Try again.' }); return;
    }
    if (op === 'join') {
      const code = String(body.code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
      const [tid] = await redis(c, [['GET', P + 'code:' + code]]);
      if (!tid) { res.status(404).json({ error: 'No room with that code.' }); return; }
      const me = { pid, ...(await identify(c, body)) };
      if (!(await lock(c, tid))) { res.status(503).json({ error: 'Busy, try again.' }); return; }
      try {
        const t = await getTable(c, tid);
        if (!t || t.status === 'closed') { res.status(404).json({ error: 'That room has closed.' }); return; }
        if (!t.players.some(p => p.pid === pid)) {
          if (t.status !== 'forming') { res.status(409).json({ error: 'That game has already started.' }); return; }
          if (t.players.length >= t.seats) { res.status(409).json({ error: 'That room is full.' }); return; }
          t.players.push(me); await saveTable(c, tid, t);
        }
        await redis(c, [['HSET', P + 'hb:' + tid, pid, String(now)]]);
        res.status(200).json(view(t, tid, pid, now)); return;
      } finally { await unlock(c, tid); }
    }
    const tid = body.tid;
    if (!okId(tid)) { res.status(400).json({ error: 'bad table' }); return; }
    if (op === 'tpoll' || op === 'start' || op === 'leave') {
      if (!(await lock(c, tid))) { res.status(503).json({ error: 'Busy, try again.' }); return; }
      try {
        const t = await getTable(c, tid);
        if (!t) { res.status(404).json({ error: 'That table is gone.' }); return; }
        const me = t.players.findIndex(p => p.pid === pid);
        if (me < 0) { res.status(403).json({ error: 'You are not at this table.' }); return; }
        let changed = false;
        if (op === 'leave') {
          if (t.status === 'forming') {
            if (t.kind === 'room' && me === 0) { t.status = 'closed'; await redis(c, [['DEL', P + 'code:' + t.code]]); }
            else { t.players.splice(me, 1); if (t.kind === 'quick' && t.players.length < 2) t.deadline = 0; if (!t.players.length) t.status = 'closed'; }
            changed = true;
          } else if (t.status === 'started') {
            await redis(c, [['RPUSH', P + 'log:' + tid, JSON.stringify({ from: me, m: { t: 'left', seat: me } })], ['EXPIRE', P + 'log:' + tid, String(TTL)]]);
          }
        } else {
          await redis(c, [['HSET', P + 'hb:' + tid, pid, String(now)]]);
          if (t.status === 'forming') {
            // drop players who stopped checking in while waiting
            const [hb] = await redis(c, [['HGETALL', P + 'hb:' + tid]]);
            const seen = {}; for (let i = 0; hb && i < hb.length; i += 2) seen[hb[i]] = +hb[i + 1];
            const before = t.players.length;
            t.players = t.players.filter((p, i) => (i === 0 && t.kind === 'room') || p.pid === pid || now - (seen[p.pid] || 0) < 12000);
            if (t.players.length !== before) { changed = true; if (t.kind === 'quick' && t.players.length < 2) t.deadline = 0; }
            const full = t.players.length >= t.seats, late = t.kind === 'quick' && t.deadline && now > t.deadline && t.players.length >= 2;
            const startNow = op === 'start' && (t.kind === 'room' ? t.players.findIndex(p => p.pid === pid) === 0 && t.players.length >= MIN_START : t.players.length >= 2);
            if ((t.kind === 'quick' && (full || late)) || startNow) { t.status = 'started'; changed = true; }
          }
        }
        if (changed && t.status === 'started') {
          // signed-in players at the table remember each other as recent players
          const us = t.players.filter(p => p.uid), cm = [], tm = Date.now();
          for (const p of us) for (const q of us) if (p.uid !== q.uid) cm.push(['LPUSH', 'acct:recent:' + p.uid, JSON.stringify({ uid: q.uid, g: GAME, t: tm })], ['LTRIM', 'acct:recent:' + p.uid, '0', '29'], ['HSET', 'acct:last:' + p.uid, q.uid, String(tm)]);
          if (cm.length) await redis(c, cm);
        }
        if (changed) {
          await saveTable(c, tid, t);
          if (t.kind === 'quick' && t.status !== 'forming') {
            const [openId] = await redis(c, [['GET', P + OPEN]]);
            if (openId === tid) await redis(c, [['DEL', P + OPEN]]);
          }
        }
        res.status(200).json(view(t, tid, pid, now)); return;
      } finally { await unlock(c, tid); }
    }
    if (op === 'result') {
      // online ratings: players report who won a round; once two of them agree (one not the winner), the winner
      // gains against every other signed-in player at the table. Rounds won by a bot don't count.
      const round = Math.floor(+body.round), win = Math.floor(+body.winner);
      const who = body.token ? await verify(body.token) : null;
      const t = await getTable(c, tid);
      if (!who || !t || t.status !== 'started' || !(round >= 1 && round < 1000)) { res.status(200).json({ rated: false }); return; }
      const me = t.players.findIndex(p => p.pid === pid);
      if (me < 0 || t.players[me].uid !== who.uid || !t.players[win] || !t.players[win].uid) { res.status(200).json({ rated: false }); return; }
      const key = P + 'res:' + tid + ':' + round;
      const [, , got] = await redis(c, [['HSET', key, String(me), String(win)], ['EXPIRE', key, '3600'], ['HGETALL', key]]);
      const agree = []; for (let i = 0; got && i < got.length; i += 2) if (+got[i + 1] === win) agree.push(+got[i]);
      if (agree.length < 2 || !agree.some(s => s !== win)) { res.status(200).json({ rated: false, waiting: true }); return; }
      const [first] = await redis(c, [['SET', P + 'resdone:' + tid + ':' + round, '1', 'NX', 'EX', '3600']]);
      if (first === 'OK') await elo.rateMany(redis, c, GAME, t.players[win].uid, t.players.filter((p, i) => i !== win && p.uid).map(p => p.uid));
      res.status(200).json({ rated: true }); return;
    }
    if (op === 'sync') {
      const t = await getTable(c, tid);
      if (!t || t.status !== 'started') { res.status(404).json({ error: 'That game is not running.' }); return; }
      const me = t.players.findIndex(p => p.pid === pid);
      if (me < 0) { res.status(403).json({ error: 'You are not at this table.' }); return; }
      const msgs = Array.isArray(body.msgs) ? body.msgs.slice(0, 40) : [];
      const cmds = [['HSET', P + 'hb:' + tid, pid, String(now)]];
      if (msgs.length) cmds.push(['RPUSH', P + 'log:' + tid, ...msgs.map(m => JSON.stringify({ from: me, to: Number.isInteger(m && m.to) ? m.to : undefined, m: m && m.m }))], ['EXPIRE', P + 'log:' + tid, String(TTL)]);
      const since = Math.max(0, Math.floor(+body.since) || 0);
      // optional live pictures (Gloop Gloop: each player's pit, about twice a second): one slot per seat, not logged
      if (typeof body.snap === 'string' && body.snap.length <= 8000) cmds.push(['HSET', P + 'snap:' + tid, String(me), body.snap], ['EXPIRE', P + 'snap:' + tid, String(TTL)]);
      cmds.push(['LRANGE', P + 'log:' + tid, String(since), '-1'], ['HGETALL', P + 'hb:' + tid]);
      if (body.snaps) cmds.push(['HGETALL', P + 'snap:' + tid]);
      const r = await redis(c, cmds), off = body.snaps ? 1 : 0, list = r[r.length - 2 - off] || [], hb = r[r.length - 1 - off] || [];
      let snaps; if (body.snaps) { snaps = {}; const sv = r[r.length - 1] || []; for (let i = 0; i < sv.length; i += 2) if (+sv[i] !== me) snaps[sv[i]] = sv[i + 1]; }
      const seen = {}; for (let i = 0; i < hb.length; i += 2) seen[hb[i]] = +hb[i + 1];
      const out = [];
      list.forEach((raw, k) => { try { const e = JSON.parse(raw); if (e.to === undefined || e.to === null || e.to === me) out.push({ n: since + k, from: e.from, m: e.m }); } catch {} });
      res.status(200).json({ next: since + list.length, msgs: out, ages: t.players.map(p => seen[p.pid] ? now - seen[p.pid] : null), snaps }); return;
    }
    res.status(400).json({ error: 'Unknown request.' });
  } catch (e) {
    res.status(502).json({ error: 'Could not reach the game server. Try again.' });
  }
};
};

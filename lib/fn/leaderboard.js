// Gloop Gloop global leaderboard.
// GET  /api/leaderboard?mode=easy|normal|hard   -> { entries: [{ name, score }, ...] }  (top 50, highest first)
// POST /api/leaderboard {name, score, mode} -> { ok: true }
// Each difficulty has its own board; a missing or unknown mode means Normal.
// Scores live in an Upstash Redis sorted set. Connect "Upstash for Redis" to this
// Vercel project and it adds the URL/token environment variables read below.

const crypto = require('crypto');
const { verify } = require('../auth.js');
const KEY = 'hub:gloop:leaderboard';        // kept apart from the main Gloop site's boards (they can share one database)
// Hard was replaced in Dec 2026 (the old watery Hard is now Water, the developer's own mode with no board),
// so the new Hard has a fresh board (':hard3', the merge-button Hard; ':hard' and ':hard2' hold old scores, unused).
const keyFor = mode => (mode === 'easy' ? KEY + ':easy' : mode === 'hard' ? KEY + ':hard3' : KEY);
const BOARDS = new Set(['easy', 'normal', 'hard']);
const KEEP = 500;      // how many scores to keep in total
const SHOW = 50;       // how many to send back
// The developer's names show in rainbow. Only someone holding the developer key can claim a name
// (the key itself isn't in this file, only its SHA-256), and nobody else can post under a claimed name.
const DEV = 'gloop:devnames';
const DEV_HASH = 'f32292b341442d2d0f473d54e2a51503847cde5c60105748126e65793d4e226d';
const isDev = k => typeof k === 'string' && k.length < 200 && crypto.createHash('sha256').update(k).digest('hex') === DEV_HASH;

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
  return out;
}

// Any name is fine, but keep it short, on one line, and free of control characters.
function cleanName(n) {
  if (typeof n !== 'string') return '';
  n = n.normalize('NFKC').replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e<>]/g, '');
  n = n.replace(/\s+/g, ' ').trim();
  return [...n].slice(0, 16).join('');
}

async function readBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') { try { return JSON.parse(req.body); } catch { return {}; } }
  let raw = '';
  for await (const chunk of req) { raw += chunk; if (raw.length > 2000) break; }
  try { return JSON.parse(raw); } catch { return {}; }
}


// One-time import (Dec 2026, owner's request): copy the old Gloop site's boards (gloop.kenndoesdev.com,
// same database, keys without "hub:") into the hub's. Names are merged without caring about upper/lower
// case, so each player ends up with one entry holding their best score. A name that matches a hub
// username takes that account's spelling, and the account's Gloop best for that mode is raised if the
// old score is higher. Runs once, on the first leaderboard read after deploy (guarded by IMPORTED).
const OLD = 'gloop:leaderboard';
const IMPORTED = 'hub:gloop:lb-imported';
const pairs = a => { const o = []; for (let i = 0; i < (a || []).length; i += 2) o.push([a[i], Number(a[i + 1])]); return o; };
async function importOld(c) {
  const [lock] = await redis(c, [['SET', IMPORTED, new Date().toISOString(), 'NX']]);
  if (lock.result !== 'OK') return;
  try {
    for (const mode of ['normal', 'easy']) {   // the old site's Hard was the watery one: not copied
      const hubKey = keyFor(mode), oldKey = mode === 'normal' ? OLD : OLD + ':' + mode;
      const [o, h] = await redis(c, [['ZRANGE', oldKey, '0', '-1', 'WITHSCORES'], ['ZRANGE', hubKey, '0', '-1', 'WITHSCORES']]);
      const groups = new Map();   // lowercase name -> {score, hubNames, oldName, hubName}
      const g = low => { if (!groups.has(low)) groups.set(low, { score: 0, hubNames: [], oldName: null, oldScore: 0 }); return groups.get(low); };
      for (const [n, sc] of pairs(h.result)) { const e = g(n.toLowerCase()); e.hubNames.push(n); e.score = Math.max(e.score, sc); }
      for (const [n, sc] of pairs(o.result)) { const e = g(n.toLowerCase()); if (sc > e.oldScore) { e.oldScore = sc; e.oldName = n; } e.score = Math.max(e.score, sc); }
      const lows = [...groups.keys()];
      if (!lows.length) continue;
      const owners = await redis(c, lows.map(l => ['GET', 'acct:n:' + l]));
      const uids = owners.map(x => x.result);
      const own = lows.map((l, i) => [l, uids[i]]).filter(x => x[1]);
      const names = own.length ? await redis(c, own.flatMap(([, u]) => [['HGET', 'acct:u:' + u, 'name'], ['HGET', 'acct:s:' + u, 'gloop:best_' + mode]])) : [];
      const acct = new Map();
      own.forEach(([l, u], i) => acct.set(l, { uid: u, name: names[2 * i].result, best: Number(names[2 * i + 1].result) || 0 }));
      const cmds = [];
      for (const [low, e] of groups) {
        if (!e.oldName && e.hubNames.length < 2 && !(acct.get(low) && acct.get(low).name && e.hubNames[0] !== acct.get(low).name)) continue;   // nothing to change
        const a = acct.get(low);
        const name = (a && a.name) || e.hubNames[0] || e.oldName;
        const drop = e.hubNames.filter(n => n !== name);
        if (drop.length) cmds.push(['ZREM', hubKey, ...drop]);
        cmds.push(['ZADD', hubKey, 'GT', String(e.score), name]);
        if (a && e.oldScore > a.best) cmds.push(['HSET', 'acct:s:' + a.uid, 'gloop:best_' + mode, String(e.oldScore)]);
      }
      cmds.push(['ZREMRANGEBYRANK', hubKey, '0', String(-KEEP - 1)]);
      await redis(c, cmds);
    }
  } catch (e) { await redis(c, [['DEL', IMPORTED]]).catch(() => {}); throw e; }
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const c = creds();
  if (!c) { res.status(503).json({ error: 'The leaderboard is not set up yet.' }); return; }
  try {
    if (req.method === 'GET') {
      await importOld(c).catch(() => {});
      const mode = (req.query && req.query.mode) || new URL(req.url || '/', 'http://x').searchParams.get('mode');
      const [r, d] = await redis(c, [['ZREVRANGE', keyFor(mode), '0', String(SHOW - 1), 'WITHSCORES'], ['SMEMBERS', DEV]]);
      const a = r.result || [], devs = new Set(d.result || []);
      const entries = [];
      for (let i = 0; i < a.length; i += 2) {
        const e = { name: a[i], score: Number(a[i + 1]) };
        if (devs.has(a[i].toLowerCase())) e.dev = true;
        entries.push(e);
      }
      // username colours: names that belong to an account show in that account's colour (see ncOf in account.js)
      if (entries.length) {
        const owners = await redis(c, entries.map(e => ['GET', 'acct:n:' + e.name.toLowerCase()]));
        const has = entries.map((e, i) => owners[i] && owners[i].result).map((u, i) => u ? i : -1).filter(i => i >= 0);
        const ncs = has.length ? await redis(c, has.map(i => ['HGET', 'acct:u:' + owners[i].result, 'nc'])) : [];
        entries.forEach(e => { e.nc = e.dev ? 7 : 0; });
        has.forEach((i, k) => { const raw = ncs[k] && ncs[k].result, n = Number(raw);
          if (raw != null && Number.isInteger(n) && n >= 0 && n <= 7 && (n < 7 || entries[i].dev)) entries[i].nc = n; });
      }
      res.status(200).json({ entries });
      return;
    }
    if (req.method === 'POST') {
      const body = await readBody(req);
      let name = cleanName(body && body.name);
      const score = Math.floor(Number(body && body.score));
      // signed in: the score goes under your username, and your account decides the rainbow name
      const who = body && body.token ? await verify(body.token) : null;
      let acctDev = false;
      if (who) {
        const [p, d] = await redis(c, [['HGET', 'acct:u:' + who.uid, 'name'], ['SISMEMBER', 'acct:dev', who.uid]]);
        if (p.result) name = p.result;
        acctDev = d.result === 1;
      }
      if (!name) { res.status(400).json({ error: 'Type a name first.' }); return; }
      const dev = acctDev || isDev(body && body.dev), low = name.toLowerCase();
      const [taken, owner] = await redis(c, [['SISMEMBER', DEV, low], ['GET', 'acct:n:' + low]]);
      if (!dev && taken.result === 1) { res.status(403).json({ error: 'That name is taken. Pick another one.' }); return; }
      if (owner.result && (!who || owner.result !== who.uid)) { res.status(403).json({ error: 'That name belongs to an account. Sign in to use it, or pick another one.' }); return; }
      if (body && body.claim) {
        if (!dev) { res.status(403).json({ error: 'Not allowed.' }); return; }
        await redis(c, [['SADD', DEV, low]]);
        res.status(200).json({ ok: true, name }); return;
      }
      if (!Number.isFinite(score) || score < 1 || score > 1e12) { res.status(400).json({ error: 'That score is not valid.' }); return; }
      // GT: a name only ever moves up, so a lower score never replaces a higher one
      if (body && body.mode != null && !BOARDS.has(body.mode)) { res.status(400).json({ error: 'This mode has no leaderboard.' }); return; }
      const key = keyFor(body && body.mode);
      const cmds = [['ZADD', key, 'GT', String(score), name], ['ZREMRANGEBYRANK', key, '0', String(-KEEP - 1)]];
      if (dev) cmds.push(['SADD', DEV, low]);
      await redis(c, cmds);
      res.status(200).json({ ok: true, name });
      return;
    }
    res.setHeader('Allow', 'GET, POST');
    res.status(405).json({ error: 'Method not allowed' });
  } catch (e) {
    res.status(502).json({ error: 'The leaderboard could not be reached. Try again in a moment.' });
  }
};

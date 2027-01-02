// Best-result leaderboards for the single player games: fastest times (Sudoku, Minesweeper, Solitaire, Color Fit), fewest strokes (Mini Golf),
// and highest scores (High Five Dice, Juggling, see HIGH).
// Juggling also keeps how long the best game lasted: its score is stored as throws + seconds / 100000 (WITH_SECS),
// so equal throws are ordered by the longer time. The time is sent and given back as 'secs'.
// Only signed-in players are listed, under their username, so nobody can post as someone else.
// GET  /api/times?game=sudoku&mode=easy  -> { entries: [{ name, time, av, dev, nc }] }   fastest first, top 50
// POST /api/times {token, game, mode, time} -> { ok, best, rank }                  keeps each player's fastest time
// Stored as one sorted set per game and difficulty: member = account id, score = seconds.
const { creds, redis, readBody } = require('../store.js');
const { verify } = require('../auth.js');
const { ncOf } = require('../nc.js');

// the best believable result per game and mode: seconds for the puzzles, strokes for mini golf
const MIN = { sudoku: { easy: 20, normal: 20, hard: 20 }, ms: { easy: 1, normal: 1, hard: 1 }, sol: { spider: 60, klondike: 40 }, blk: { m6: 4, m9: 12 }, golf: { h9: 9, h18: 18 } };
// games where the highest score wins: the lowest and highest believable score per mode (kept in the same 'time' field)
const HIGH = { hf: { normal: [5, 1575], plus: [5, 1575] }, jug: { balls: [1, 100000], clubs: [1, 100000], rings: [1, 100000] } };
const WITH_SECS = { jug: 1 }, SECS = 100000;
for (const g in HIGH) MIN[g] = Object.fromEntries(Object.entries(HIGH[g]).map(([m, r]) => [m, r[0]]));
const SHOW = 50, KEEP = 1000;
// Mini Golf boards restarted in Dec 2026 when the real course replaced the placeholder holes (the old scores stay under the old keys)
const key = (g, m) => 'hub:times:' + g + ':' + m + (g === 'golf' ? ':v2' : '');

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const c = creds();
  if (!c) { res.status(503).json({ error: 'Leaderboards are not set up yet.' }); return; }
  try {
    if (req.method === 'GET') {
      const q = new URL(req.url || '/', 'http://x').searchParams;
      const g = (req.query && req.query.game) || q.get('game'), m = (req.query && req.query.mode) || q.get('mode');
      if (!MIN[g] || !(m in MIN[g])) { res.status(400).json({ error: 'Unknown leaderboard.' }); return; }
      const [list] = await redis(c, [[HIGH[g] ? 'ZREVRANGE' : 'ZRANGE', key(g, m), '0', String(SHOW - 1), 'WITHSCORES']]);
      const rows = [];
      for (let i = 0; list && i < list.length; i += 2) { const v = Number(list[i + 1]), n = WITH_SECS[g] ? Math.floor(v) : v; rows.push({ uid: list[i], time: n, secs: WITH_SECS[g] ? Math.round((v - n) * SECS) : undefined }); }
      const info = rows.length ? await redis(c, rows.flatMap(r => [['HGET', 'acct:u:' + r.uid, 'name'], ['HGET', 'acct:u:' + r.uid, 'av'], ['SISMEMBER', 'acct:dev', r.uid], ['HGET', 'acct:u:' + r.uid, 'nc']])) : [];
      const entries = [];
      rows.forEach((r, k) => {
        const name = info[k * 4];
        if (!name) return;                     // deleted accounts drop off
        const e = { name, time: r.time, secs: r.secs, av: +info[k * 4 + 1] || 0 };
        if (info[k * 4 + 2] === 1) e.dev = true;
        // username colour (see ncOf in account.js): 0-6 for everyone, 7 rainbow for the developer (and their default)
        const raw = info[k * 4 + 3], n = raw == null ? (e.dev ? 7 : 0) : Number(raw);
        e.nc = ncOf(n, e.dev);
        entries.push(e);
      });
      res.status(200).json({ entries }); return;
    }
    if (req.method === 'POST') {
      const b = await readBody(req);
      const who = await verify(b.token);
      if (!who) { res.status(401).json({ error: 'Sign in to get on the leaderboard.' }); return; }
      const g = b.game, m = b.mode, t = Math.round(Number(b.time) * 10) / 10;
      if (!MIN[g] || !(m in MIN[g]) || !Number.isFinite(t) || t < MIN[g][m] || t > (HIGH[g] ? HIGH[g][m][1] : 86400) || (HIGH[g] && t % 1)) { res.status(400).json({ error: 'That result is not valid.' }); return; }
      const secs = Math.round(Number(b.secs));
      if (WITH_SECS[g] && !(secs >= 0 && secs < 86400 && t <= 10 + secs * 12)) { res.status(400).json({ error: 'That result is not valid.' }); return; }
      const score = WITH_SECS[g] ? (t + secs / SECS).toFixed(5) : String(t);
      const [name] = await redis(c, [['HGET', 'acct:u:' + who.uid, 'name']]);
      if (!name) { res.status(400).json({ error: 'Pick a username first.' }); return; }
      const k = key(g, m);
      // LT / GT: a player's time only ever gets faster, a score only higher
      const hi = !!HIGH[g];
      const r = await redis(c, [['ZADD', k, hi ? 'GT' : 'LT', score, who.uid], ['ZSCORE', k, who.uid], [hi ? 'ZREVRANK' : 'ZRANK', k, who.uid],
        hi ? ['ZREMRANGEBYRANK', k, '0', String(-KEEP - 1)] : ['ZREMRANGEBYRANK', k, String(KEEP), '-1']]);
      res.status(200).json({ ok: true, best: WITH_SECS[g] ? Math.floor(Number(r[1])) : Number(r[1]), rank: r[2] == null ? null : r[2] + 1 }); return;
    }
    res.setHeader('Allow', 'GET, POST');
    res.status(405).json({ error: 'Method not allowed' });
  } catch (e) {
    res.status(502).json({ error: 'The leaderboard could not be reached. Try again in a moment.' });
  }
};

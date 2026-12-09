// Accounts: usernames, avatars and stats for every game.
// Sign-in itself is Firebase (Google or guest); this endpoint checks the Firebase token and keeps
// everything else in Upstash Redis:
//   acct:u:<uid>    hash  name, av, anon, created     the profile
//   acct:n:<name>   uid                                who owns a username (lowercase), so names are unique
//   acct:s:<uid>    hash  "<game>:<key>:<w|l|d>" counts, "<game>:best_<x>" bests
//   acct:dev        set of developer uids (rainbow name)
// POST {op, token, ...}
//   me                       -> { profile|null, stats }
//   setup  {name, av}        -> { profile }            pick or change username / avatar
//   record {game, key, r}    -> { ok }                 r = w | l | d
//   best   {game, key, v, low} -> { best, isBest }     keeps the best (lowest when low)
//   dev    {key}             -> { ok }                 developer key turns on the rainbow name
//   delete                   -> { ok }                 removes the profile, stats and username
const crypto = require('crypto');
const { creds, redis, readBody } = require('../lib/store.js');
const { verify } = require('../lib/auth.js');

const GAMES = ['gloop', 'ttt', 'dab', 'bs', 'man', 'c4', 'bg', 'cards', 'ck', 'chess', 'pool', 'golf', 'sudoku', 'ms'];
const DEV_HASH = 'f32292b341442d2d0f473d54e2a51503847cde5c60105748126e65793d4e226d';
const DEVNAMES = 'gloop:devnames';   // the leaderboard's rainbow names
const isDevKey = k => typeof k === 'string' && k.length < 200 && crypto.createHash('sha256').update(k).digest('hex') === DEV_HASH;
const AV_COUNT = 16;
// only the developer's account can use these
const DEV_ONLY = new Set(['daniel']);
const RESERVED = new Set(['guest', 'you', 'opponent', 'bot', 'admin', 'kenndoesdev', 'moderator', 'claude']);

function cleanName(n) {
  if (typeof n !== 'string') return '';
  return n.normalize('NFKC').replace(/\s+/g, ' ').trim();
}
function nameProblem(n) {
  if ([...n].length < 3) return 'Usernames need at least 3 characters.';
  if ([...n].length > 16) return 'Usernames can be 16 characters at most.';
  // plain letters only, so nobody can fake a name with look-alike letters from other alphabets
  if (!/^[A-Za-z0-9][A-Za-z0-9 _.-]*$/.test(n)) return 'Use letters, numbers, spaces, dots, dashes or underscores.';
  const low = n.toLowerCase();
  if (RESERVED.has(low) || / bot$/.test(low)) return 'That username is reserved. Pick another one.';
  return '';
}
const toObj = a => { const o = {}; for (let i = 0; a && i < a.length; i += 2) o[a[i]] = a[i + 1]; return o; };
function profileOut(p, isDev) {
  if (!p || !p.name) return null;
  return { name: p.name, av: +p.av || 0, anon: p.anon === '1', dev: !!isDev };
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); res.status(405).json({ error: 'Method not allowed' }); return; }
  const c = creds();
  if (!c) { res.status(503).json({ error: 'Accounts are not set up on the server yet.' }); return; }
  const b = await readBody(req);
  const who = await verify(b.token);
  if (!who) { res.status(401).json({ error: 'Please sign in again.' }); return; }
  const U = 'acct:u:' + who.uid, S = 'acct:s:' + who.uid;
  try {
    if (b.op === 'me') {
      const [p, s, dev, el, en] = await redis(c, [['HGETALL', U], ['HGETALL', S], ['SISMEMBER', 'acct:dev', who.uid], ['HGETALL', 'acct:elo:' + who.uid], ['HGETALL', 'acct:elon:' + who.uid]]);
      const prof = toObj(p);
      // a guest who linked Google keeps the same account; note that it's no longer a guest
      if (prof.name && prof.anon === '1' && !who.anon) { prof.anon = '0'; await redis(c, [['HSET', U, 'anon', '0']]); }
      res.status(200).json({ profile: profileOut(prof, dev === 1), stats: toObj(s), elo: toObj(el), elon: toObj(en) }); return;
    }
    if (b.op === 'setup') {
      const name = cleanName(b.name), low = name.toLowerCase();
      const av = Number.isInteger(b.av) && b.av >= 0 && b.av < AV_COUNT ? b.av : 0;
      const bad = nameProblem(name);
      if (bad) { res.status(400).json({ error: bad }); return; }
      // the developer key can come along with the first setup, so the developer can take a reserved name right away
      if (isDevKey(b.dev)) await redis(c, [['SADD', 'acct:dev', who.uid]]);
      const [p, dev, devName] = await redis(c, [['HGETALL', U], ['SISMEMBER', 'acct:dev', who.uid], ['SISMEMBER', DEVNAMES, low]]);
      const prof = toObj(p), old = (prof.name || '').toLowerCase();
      // the developer's leaderboard names are kept for the developer
      if ((devName === 1 || DEV_ONLY.has(low)) && dev !== 1) { res.status(409).json({ error: 'That username is taken. Pick another one.' }); return; }
      if (low !== old) {
        const [got, owner] = await redis(c, [['SET', 'acct:n:' + low, who.uid, 'NX'], ['GET', 'acct:n:' + low]]);
        if (got !== 'OK' && owner !== who.uid) { res.status(409).json({ error: 'That username is taken. Pick another one.' }); return; }
        if (old) await redis(c, [['DEL', 'acct:n:' + old]]);
      }
      const cmds = [['HSET', U, 'name', name, 'av', String(av), 'anon', who.anon ? '1' : '0']];
      if (!prof.created) cmds.push(['HSET', U, 'created', String(Date.now())]);
      if (dev === 1) { cmds.push(['SADD', DEVNAMES, low]); if (old && old !== low) cmds.push(['SREM', DEVNAMES, old]); }
      await redis(c, cmds);
      res.status(200).json({ profile: profileOut({ name, av, anon: who.anon ? '1' : '0' }, dev === 1) }); return;
    }
    if (b.op === 'record') {
      if (!GAMES.includes(b.game) || !/^[a-z0-9_]{1,24}$/.test(b.key || '') || !['w', 'l', 'd'].includes(b.r)) { res.status(400).json({ error: 'bad stat' }); return; }
      await redis(c, [['HINCRBY', S, b.game + ':' + b.key + ':' + b.r, '1']]);
      res.status(200).json({ ok: true }); return;
    }
    if (b.op === 'best') {
      const v = Number(b.v);
      if (!GAMES.includes(b.game) || !/^[a-z0-9_]{1,24}$/.test(b.key || '') || !Number.isFinite(v) || v < 0 || v > 1e12) { res.status(400).json({ error: 'bad stat' }); return; }
      const f = b.game + ':best_' + b.key;
      const [cur] = await redis(c, [['HGET', S, f]]);
      const isBest = cur == null || (b.low ? v < +cur : v > +cur);
      if (isBest) await redis(c, [['HSET', S, f, String(v)]]);
      res.status(200).json({ best: isBest ? v : +cur, isBest }); return;
    }
    if (b.op === 'dev') {
      if (!isDevKey(b.key)) { res.status(403).json({ error: 'Not allowed.' }); return; }
      const [name] = await redis(c, [['HGET', U, 'name']]);
      const cmds = [['SADD', 'acct:dev', who.uid]];
      if (name) cmds.push(['SADD', DEVNAMES, name.toLowerCase()]);
      await redis(c, cmds);
      res.status(200).json({ ok: true }); return;
    }
    if (b.op === 'delete') {
      const [name] = await redis(c, [['HGET', U, 'name']]);
      const cmds = [['DEL', U], ['DEL', S], ['DEL', 'acct:elo:' + who.uid], ['DEL', 'acct:elon:' + who.uid], ['SREM', 'acct:dev', who.uid]];
      if (name) {
        const low = name.toLowerCase();
        const [o] = await redis(c, [['GET', 'acct:n:' + low]]);
        if (o === who.uid) cmds.push(['DEL', 'acct:n:' + low]);
      }
      await redis(c, cmds);
      res.status(200).json({ ok: true }); return;
    }
    res.status(400).json({ error: 'Unknown request.' });
  } catch (e) {
    res.status(502).json({ error: 'Accounts could not be reached. Try again in a moment.' });
  }
};

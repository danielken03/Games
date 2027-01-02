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
//   record {game, key, r}    -> { ok, fresh }          r = w | l | d, or p = a solo game played (no winner)
//   ach    {id}              -> { ok, fresh }          an achievement the page reports (only 'fav')
//   fresh (also on me, friend ops and invite): achievements earned just now (lib/ach.js, saved in acct:ach:<uid>)
//   dfind {name}             -> { profile, ach, gift }  developer only: a player's achievements, and which were given
//   dgive {name, id, on}     -> { ach, gift }          developer only: give an achievement, or take back a given one
//   best   {game, key, v, low} -> { best, isBest }     keeps the best (lowest when low)
//   dev    {key}             -> { ok }                 developer key turns on the rainbow name
//   ping also returns turns: saved games where it's your turn (acct:turns:<uid>, kept by lib/day.js)
//   delete                   -> { ok }                 removes the profile, stats and username
//   pushkey / pushsub {sub, lang} / pushunsub {endpoint}   phone notifications (lib/push.js)
//   fprofile {name}          -> { profile, stats, elo, elon, online, game }   a friend's stats (friends only)
const crypto = require('crypto');
const { creds, redis, readBody } = require('../store.js');
const { verify } = require('../auth.js');
const push = require('../push.js');
const ach = require('../ach.js');

const GAMES = ['hue', 'gloop', 'hf', 'blk', 'jug', 'curl', 'ttt', 'dab', 'bs', 'man', 'c4', 'bg', 'cards', 'gf', 'gin', 'ck', 'chess', 'cc', 'pool', 'golf', 'ff', 'carrom', 'wb', 'ws', 'mj', 'sudoku', 'sol', 'ms'];
const DEV_HASH = 'f32292b341442d2d0f473d54e2a51503847cde5c60105748126e65793d4e226d';
const DEVNAMES = 'gloop:devnames';   // the leaderboard's rainbow names
const isDevKey = k => typeof k === 'string' && k.length < 200 && crypto.createHash('sha256').update(k).digest('hex') === DEV_HASH;
const AV_COUNT = 16;    // the old placeholder icons 0-15 (still allowed)
// builder avatars: AV_BASE + packed choices (see account.js): expression, background, skin, hair colour, hairstyle, shirt colour (bits 21-24), background again (bits 25-26: it outgrew its first 4)
const AV_BASE = 1 << 20, AV_PARTS = [[0, 4, 11], [4, 4, 16], [8, 3, 6], [11, 4, 8], [15, 3, 4], [21, 4, 9], [25, 2, 3]];  // [shift, bits, how many]
function avOk(av) {
  if (!Number.isInteger(av)) return false;
  if (av >= 0 && av < AV_COUNT) return true;
  if (av < AV_BASE || av >= AV_BASE + (1 << 27)) return false;
  const n = av - AV_BASE; let back = 0;
  for (const [sh, bits, cnt] of AV_PARTS) { const v = (n >> sh) & ((1 << bits) - 1); if (v >= cnt) return false; back |= v << sh; }
  return back === n && bgOf(av) < BG_COUNT;
}
// the developer's picture (98) and her picture (97) with a background: SP_BASE + picture*64 + background (0 = 98, 1 = 97; owner's request, Dec 31, 2026)
const SP_BASE = 1 << 28;
const spOf = av => { if (av === 98 || av === 97) return { pic: av, bg: 0 }; const n = av - SP_BASE; return Number.isInteger(av) && n >= 0 && n < 128 ? { pic: n >> 6 ? 97 : 98, bg: n & 63 } : null; };
const BG_COUNT = 46, bgOf = av => ((av - AV_BASE) >> 4 & 15) | ((av - AV_BASE) >> 25 & 3) << 4;
// backgrounds and shirts that need an achievement (UNLOCK in /ach.js) go back to the plain one, unless the saved avatar already has them
function avEarned(av, old, got) {
  if (av < AV_BASE) return av;
  const shOf = a => (a - AV_BASE) >> 21 & 15, ok = (k, get) => { const id = ach.UNLOCK[k][get(av)]; return !id || got[id] || (old >= AV_BASE && get(old) === get(av)); };
  let n = av - AV_BASE;
  if (!ok('bg', bgOf)) n &= ~(15 << 4 | 3 << 25);
  if (!ok('sh', shOf)) n &= ~(15 << 21);
  return AV_BASE + n;
}
// for notifications: game key -> [name, page]
const GAME_PAGES = { gloop: ['Gloop Gloop', '/gloop/'], hf: ['High Five Dice', '/highfive/'], blk: ['Color Fit', '/blocks/'], jug: ['Juggling', '/juggling/'], curl: ['Curling', '/curling/'], ttt: ['Tic Tac Toe', '/tictactoe/'], dab: ['Dots and Boxes', '/dots/'], bs: ['Sea Battle', '/battleship/'], man: ['Mancala', '/mancala/'],
  c4: ['Four in a Row', '/connect4/'], bg: ['Backgammon', '/backgammon/'], cards: ['Ena', '/cards/'], gf: ['Go Fish', '/gofish/'], gin: ['Gin Rummy', '/gin/'], ck: ['Checkers', '/checkers/'],
  chess: ['Chess', '/chess/'], cc: ['Chinese Checkers', '/chinesecheckers/'], pool: ['Pool', '/pool/'], golf: ['Mini Golf', '/golf/'], ff: ['Face Finder', '/facefinder/'],
  carrom: ['Carrom', '/carrom/'], wb: ['WordBox', '/wordbox/'], ws: ['Wordsea', '/wordsea/'], mj: ['Mahjong', '/mahjong/'] };
// only the developer's account can use these
const DEV_ONLY = new Set(['daniel']);
const DEV_AV = 99, DEV_ME = 98, GF_AV = 97;   // 97 = the picture made for the developer's girlfriend: only accounts in acct:gf (set by the developer from her friend card)   // the kenndoesdev logo avatar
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
// username colours (Dec 2026, owner's request): 0 white, 1 red, 2 orange, 3 yellow, 4 green, 5 blue, 6 purple are open to
// 7 rainbow is the developer's alone (and the developer's default), 8 gold and 9 platinum. Which need an achievement: lib/nc.js
const { ncOf, ncAllowed, ncPick } = require('../nc.js');
function profileOut(p, isDev, isGf) {
  if (!p || !p.name) return null;
  const o = { name: p.name, av: +p.av || 0, anon: p.anon === '1', dev: !!isDev, nc: ncOf(p.nc, !!isDev) };
  if (isGf) o.gf = true;   // may pick avatar 97 (the "Developer's 小公主" row in the editor)
  return o;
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
      const [p, s, dev, el, en, gf] = await redis(c, [['HGETALL', U], ['HGETALL', S], ['SISMEMBER', 'acct:dev', who.uid], ['HGETALL', 'acct:elo:' + who.uid], ['HGETALL', 'acct:elon:' + who.uid], ['SISMEMBER', 'acct:gf', who.uid]]);
      const prof = toObj(p);
      // a guest who linked Google keeps the same account; note that it's no longer a guest
      if (prof.name && prof.anon === '1' && !who.anon) { prof.anon = '0'; await redis(c, [['HSET', U, 'anon', '0']]); }
      const st = toObj(s), po = profileOut(prof, dev === 1, gf === 1);
      let fresh = [];
      if (po) { const a = await ach.sync(redis, c, who.uid); fresh = a.fresh; po.ach = a.ach; po.ncok = ncAllowed(a.ach, dev === 1); po.ncp = a.n; }   // achievements, the name colours this player may pick, and how far along they are
      res.status(200).json({ fresh, profile: po, stats: st, elo: toObj(el), elon: toObj(en) }); return;
    }
    if (b.op === 'setup') {
      const name = cleanName(b.name), low = name.toLowerCase();
      let av = avOk(b.av) ? b.av : 0;
      const bad = nameProblem(name);
      if (bad) { res.status(400).json({ error: bad }); return; }
      // the developer key can come along with the first setup, so the developer can take a reserved name right away
      if (isDevKey(b.dev)) await redis(c, [['SADD', 'acct:dev', who.uid]]);
      const [p, dev, devName, gf, got] = await redis(c, [['HGETALL', U], ['SISMEMBER', 'acct:dev', who.uid], ['SISMEMBER', DEVNAMES, low], ['SISMEMBER', 'acct:gf', who.uid], ['HGETALL', 'acct:ach:' + who.uid]]);
      const prof = toObj(p), old = (prof.name || '').toLowerCase(), mine = toObj(got);
      av = avEarned(av, +prof.av || 0, mine);
      // avatar 99 (the kenndoesdev logo) is the developer's alone
      if (b.av === DEV_AV && dev === 1) av = b.av;
      // 98 = the developer's own picture, 97 = her picture (her account only), each with a background
      const sp = spOf(b.av);
      if (sp && sp.bg < BG_COUNT && (sp.pic === DEV_ME ? dev === 1 : gf === 1)) {
        const oldSp = spOf(+prof.av || 0), oldBg = oldSp ? oldSp.bg : (+prof.av >= AV_BASE ? bgOf(+prof.av) : -1), id = ach.UNLOCK.bg[sp.bg];
        av = !id || mine[id] || oldBg === sp.bg ? b.av : sp.pic;   // a background they haven't earned falls back to Sky
      }
      // the developer's leaderboard names are kept for the developer
      if ((devName === 1 || DEV_ONLY.has(low)) && dev !== 1) { res.status(409).json({ error: 'That username is taken. Pick another one.' }); return; }
      if (low !== old) {
        const [got, owner] = await redis(c, [['SET', 'acct:n:' + low, who.uid, 'NX'], ['GET', 'acct:n:' + low]]);
        if (got !== 'OK' && owner !== who.uid) { res.status(409).json({ error: 'That username is taken. Pick another one.' }); return; }
        if (old) await redis(c, [['DEL', 'acct:n:' + old]]);
      }
      const cmds = [['HSET', U, 'name', name, 'av', String(av), 'anon', who.anon ? '1' : '0']];
      // name colour: a basic one, or rainbow for the developer (anything else keeps what was saved)
      let nc = prof.nc;
      if (Number.isInteger(b.nc)) { const v = ncPick(b.nc, prof.nc, mine, dev === 1); if (v !== ncOf(prof.nc, dev === 1)) { nc = String(v); cmds.push(['HSET', U, 'nc', nc]); } }
      if (!prof.created) cmds.push(['HSET', U, 'created', String(Date.now())]);
      if (dev === 1) { cmds.push(['SADD', DEVNAMES, low]); if (old && old !== low) cmds.push(['SREM', DEVNAMES, old]); }
      await redis(c, cmds);
      res.status(200).json({ profile: profileOut({ name, av, anon: who.anon ? '1' : '0', nc }, dev === 1, gf === 1) }); return;
    }
    if (b.op === 'record') {
      if (!GAMES.includes(b.game) || b.game === 'hue' || !/^[a-z0-9_]{1,24}$/.test(b.key || '') || !['w', 'l', 'd', 'p'].includes(b.r)) { res.status(400).json({ error: 'bad stat' }); return; }
      await redis(c, [['HINCRBY', S, b.game + ':' + b.key + ':' + b.r, '1']]);
      // it's saved now, so never answer with an error: the page would send it again and count it twice
      let fresh = []; try { await ach.winRow(redis, c, who.uid, b.game, b.r); fresh = (await ach.sync(redis, c, who.uid)).fresh; } catch {}
      res.status(200).json({ ok: true, fresh }); return;
    }
    // something only the page knows about (favorites are kept on the device)
    if (b.op === 'ach') {
      if (b.id !== 'fav') { res.status(400).json({ error: 'bad achievement' }); return; }
      res.status(200).json({ ok: true, fresh: (await ach.sync(redis, c, who.uid, ['fav'])).fresh }); return;
    }
    if (b.op === 'best') {
      const v = Number(b.v);
      if (!GAMES.includes(b.game) || b.game === 'hue' || b.key === 'row' || !/^[a-z0-9_]{1,24}$/.test(b.key || '') || !Number.isFinite(v) || v < 0 || v > 1e12) { res.status(400).json({ error: 'bad stat' }); return; }
      const f = b.game + ':best_' + b.key;
      const [cur] = await redis(c, [['HGET', S, f]]);
      const isBest = cur == null || (b.low ? v < +cur : v > +cur);
      if (isBest) await redis(c, [['HSET', S, f, String(v)]]);
      res.status(200).json({ best: isBest ? v : +cur, isBest, fresh: isBest ? (await ach.sync(redis, c, who.uid)).fresh : [] }); return;
    }
    if (b.op === 'dev') {
      if (!isDevKey(b.key)) { res.status(403).json({ error: 'Not allowed.' }); return; }
      const [name] = await redis(c, [['HGET', U, 'name']]);
      const cmds = [['SADD', 'acct:dev', who.uid]];
      if (name) cmds.push(['SADD', DEVNAMES, name.toLowerCase()]);
      await redis(c, cmds);
      res.status(200).json({ ok: true }); return;
    }
    // ---------- friends (no chat: just requests, a friends list, who's online, and game invites) ----------
    //   acct:fr:<uid>  set of friends     acct:fin:<uid> / acct:fout:<uid>  requests in / out
    //   acct:recent:<uid>  list of recent online opponents     acct:pres:<uid>  last seen and which game
    //   acct:inv:<uid>  list of game invites from friends (short-lived)
    //   acct:best:<uid>  set of best friends     acct:last:<uid>  hash  other uid -> when you last played together (ms)
    const op = b.op;
    // ---------- phone notifications (lib/push.js) ----------
    if (op === 'pushkey') { const k = await push.vapid(redis, c); res.status(200).json({ key: k.pub }); return; }
    if (op === 'pushsub') { const ok = await push.subscribe(redis, c, who.uid, b.sub, b.lang); res.status(ok ? 200 : 400).json(ok ? { ok: true } : { error: 'Notifications aren\'t available on this device.' }); return; }
    if (op === 'pushunsub') { await push.unsubscribe(redis, c, who.uid, b.endpoint); res.status(200).json({ ok: true }); return; }
    if (op === 'ping') {
      const game = typeof b.game === 'string' && /^[a-z0-9]{1,12}$/.test(b.game) ? b.game : '';
      const [, , inv, nin, th] = await redis(c, [['HSET', 'acct:pres:' + who.uid, 't', String(Date.now()), 'g', game, 'b', b.busy ? '1' : '0'], ['EXPIRE', 'acct:pres:' + who.uid, '600'],
        ['LRANGE', 'acct:inv:' + who.uid, '0', '9'], ['SCARD', 'acct:fin:' + who.uid], ['HGETALL', 'acct:turns:' + who.uid]]);
      // saved games (1 day a move, lib/day.js) where it's your turn, most urgent first
      const turns = Object.entries(toObj(th)).map(([id, x]) => { try { return { id, ...JSON.parse(x) }; } catch { return null; } })
        .filter(x => x && x.dl > Date.now()).sort((x, y) => x.dl - y.dl).slice(0, 10).map(x => ({ ...x, left: x.dl - Date.now() }));
      const fresh = (inv || []).map(x => { try { return JSON.parse(x); } catch { return null; } }).filter(x => x && Date.now() - x.t < 10 * 60e3);
      // friend requests waiting: names too, so any page can show a pop-up (only looked up when there are some)
      let reqs = [];
      if (nin) {
        const [ids] = await redis(c, [['SMEMBERS', 'acct:fin:' + who.uid]]);
        const few = (ids || []).slice(0, 5);
        const nm = few.length ? await redis(c, few.flatMap(u => [['HGET', 'acct:u:' + u, 'name'], ['HGET', 'acct:u:' + u, 'av']])) : [];
        reqs = few.map((u, i) => ({ name: nm[2 * i], av: +nm[2 * i + 1] || 0 })).filter(r => r.name);
      }
      res.status(200).json({ invites: fresh, requests: nin || 0, reqs, turns }); return;
    }
    // quick check for game invites only (one Redis read), every few seconds while a page is open
    if (op === 'inv') {
      const [inv] = await redis(c, [['LRANGE', 'acct:inv:' + who.uid, '0', '9']]);
      const fresh = (inv || []).map(x => { try { return JSON.parse(x); } catch { return null; } }).filter(x => x && Date.now() - x.t < 10 * 60e3);
      res.status(200).json({ invites: fresh }); return;
    }
    if (op === 'friends') {
      const [fr, fin, fout, rec, bestL, lastH] = await redis(c, [['SMEMBERS', 'acct:fr:' + who.uid], ['SMEMBERS', 'acct:fin:' + who.uid], ['SMEMBERS', 'acct:fout:' + who.uid], ['LRANGE', 'acct:recent:' + who.uid, '0', '29'], ['SMEMBERS', 'acct:best:' + who.uid], ['HGETALL', 'acct:last:' + who.uid]]);
      const recent = []; const seenR = new Set();
      for (const x of rec || []) { try { const o = JSON.parse(x); if (o.uid && !seenR.has(o.uid) && o.uid !== who.uid) { seenR.add(o.uid); recent.push(o); } } catch {} }
      const uids = [...new Set([...(fr || []), ...(fin || []), ...(fout || []), ...recent.slice(0, 12).map(r => r.uid)])];
      const info = uids.length ? await redis(c, uids.flatMap(u => [['HGET', 'acct:u:' + u, 'name'], ['HGET', 'acct:u:' + u, 'av'], ['HGETALL', 'acct:pres:' + u], ['HGET', 'acct:u:' + u, 'nc'], ['SISMEMBER', 'acct:dev', u]])) : [];
      const card = {};
      uids.forEach((u, i) => { const pr = toObj(info[5 * i + 2]), t = +pr.t || 0, on = Date.now() - t < 90e3;
        card[u] = { name: info[5 * i], av: +info[5 * i + 1] || 0, nc: ncOf(info[5 * i + 3], info[5 * i + 4] === 1), online: on, game: on ? (pr.g || '') : '', busy: on && pr.b === '1' }; });
      const list = a => (a || []).map(u => card[u]).filter(x => x && x.name);
      const frs = new Set(fr || []), outs = new Set(fout || []), ins = new Set(fin || []);
      // friends order: best friends first, then whoever you played with most recently, then the rest by name
      const best = new Set(bestL || []), last = toObj(lastH);
      for (const r of recent) if (!last[r.uid] || +last[r.uid] < r.t) last[r.uid] = r.t;   // games from before acct:last existed
      for (const u of fr || []) if (card[u]) { card[u].best = best.has(u); card[u].last = +last[u] || 0; }
      res.status(200).json({ friends: list(fr).sort((x, y) => (y.best - x.best) || (y.last - x.last) || x.name.localeCompare(y.name)), incoming: list(fin), outgoing: list(fout),
        recent: recent.slice(0, 12).filter(r => card[r.uid] && card[r.uid].name).map(r => ({ ...card[r.uid], g: r.g, t: r.t, friend: frs.has(r.uid), pending: outs.has(r.uid) || ins.has(r.uid) })) }); return;
    }
    if (op === 'dfind' || op === 'dgive') {
      const [isDev, them] = await redis(c, [['SISMEMBER', 'acct:dev', who.uid], ['GET', 'acct:n:' + cleanName(b.name).toLowerCase()]]);
      if (isDev !== 1) { res.status(403).json({ error: 'Not allowed.' }); return; }
      if (!them) { res.status(404).json({ error: 'No player with that username.' }); return; }
      if (op === 'dgive' && !(await ach.give(redis, c, them, String(b.id || ''), !!b.on))) { res.status(400).json({ error: b.on ? 'No such achievement.' : 'They earned that one, so it stays.' }); return; }
      const [p, dv, g] = await redis(c, [['HGETALL', 'acct:u:' + them], ['SISMEMBER', 'acct:dev', them], ['HGETALL', 'acct:gift:' + them]]);
      const prof = profileOut(toObj(p), dv === 1);
      res.status(200).json({ profile: { name: prof.name, av: prof.av, dev: prof.dev, nc: prof.nc }, ach: await ach.peek(redis, c, them), gift: Object.keys(toObj(g)) }); return;
    }
    if (['freq', 'faccept', 'fdecline', 'fremove', 'fcancel', 'invite', 'fprofile', 'fbest', 'fgf'].includes(op)) {
      const name = cleanName(b.name).toLowerCase();
      const [them] = await redis(c, [['GET', 'acct:n:' + name]]);
      if (!them) { res.status(404).json({ error: 'No player with that username.' }); return; }
      if (them === who.uid) { res.status(400).json({ error: "That's you!" }); return; }
      const me = who.uid;
      if (op === 'freq') {
        const [mine] = await redis(c, [['HGET', U, 'name']]);
        if (!mine) { res.status(400).json({ error: 'Pick a username first.' }); return; }
        const [already, theyAsked, nin] = await redis(c, [['SISMEMBER', 'acct:fr:' + me, them], ['SISMEMBER', 'acct:fin:' + me, them], ['SCARD', 'acct:fin:' + them]]);
        if (already === 1) { res.status(200).json({ ok: true, friends: true }); return; }
        if (theyAsked === 1) {   // they already asked you, so you're friends now
          await redis(c, [['SADD', 'acct:fr:' + me, them], ['SADD', 'acct:fr:' + them, me], ['SREM', 'acct:fin:' + me, them], ['SREM', 'acct:fout:' + them, me]]);
          await push.notify(redis, c, them, { title: ['New friend'], body: ['{0} accepted your friend request', [mine]], url: '/#friends', tag: 'fok-' + me }, 86400);
          res.status(200).json({ ok: true, friends: true, fresh: (await ach.sync(redis, c, me)).fresh }); return;
        }
        if (nin >= 50) { res.status(429).json({ error: 'That player has too many requests waiting.' }); return; }
        await redis(c, [['SADD', 'acct:fin:' + them, me], ['SADD', 'acct:fout:' + me, them]]);
        await push.notify(redis, c, them, { title: ['Friend request'], body: ['{0} wants to be friends', [mine]], url: '/#friends', tag: 'freq-' + me }, 86400);
        res.status(200).json({ ok: true, sent: true }); return;
      }
      if (op === 'faccept') {
        const [asked] = await redis(c, [['SISMEMBER', 'acct:fin:' + me, them]]);
        if (asked !== 1) { res.status(400).json({ error: 'That request is gone.' }); return; }
        await redis(c, [['SADD', 'acct:fr:' + me, them], ['SADD', 'acct:fr:' + them, me], ['SREM', 'acct:fin:' + me, them], ['SREM', 'acct:fout:' + them, me]]);
        const [mine] = await redis(c, [['HGET', U, 'name']]);
        await push.notify(redis, c, them, { title: ['New friend'], body: ['{0} accepted your friend request', [mine]], url: '/#friends', tag: 'fok-' + me }, 86400);
        res.status(200).json({ ok: true, fresh: (await ach.sync(redis, c, me)).fresh }); return;
      }
      if (op === 'fdecline') { await redis(c, [['SREM', 'acct:fin:' + me, them], ['SREM', 'acct:fout:' + them, me]]); res.status(200).json({ ok: true }); return; }
      if (op === 'fcancel') { await redis(c, [['SREM', 'acct:fout:' + me, them], ['SREM', 'acct:fin:' + them, me]]); res.status(200).json({ ok: true }); return; }
      if (op === 'fremove') { await redis(c, [['SREM', 'acct:fr:' + me, them], ['SREM', 'acct:fr:' + them, me], ['SREM', 'acct:best:' + me, them], ['SREM', 'acct:best:' + them, me]]); res.status(200).json({ ok: true }); return; }
      if (op === 'fbest') {
        // best friends: only you see your list; they go first in your friends list
        const [fr] = await redis(c, [['SISMEMBER', 'acct:fr:' + me, them]]);
        if (fr !== 1) { res.status(403).json({ error: 'Only friends can be best friends.' }); return; }
        await redis(c, [[b.on ? 'SADD' : 'SREM', 'acct:best:' + me, them]]);
        res.status(200).json({ ok: true, best: !!b.on, fresh: b.on ? (await ach.sync(redis, c, me)).fresh : [] }); return;
      }
      if (op === 'fgf') {
        // developer only: let a friend use avatar 97 (made for the developer's girlfriend), or take it back
        const [fr, isDev] = await redis(c, [['SISMEMBER', 'acct:fr:' + me, them], ['SISMEMBER', 'acct:dev', me]]);
        if (isDev !== 1 || fr !== 1) { res.status(403).json({ error: 'Not allowed.' }); return; }
        const cmds = [[b.on ? 'SADD' : 'SREM', 'acct:gf', them]];
        if (b.on) cmds.push(['HSET', 'acct:u:' + them, 'av', String(GF_AV)]);   // owner's request: turning it on makes it her avatar right away (she can still change it)
        if (!b.on) { const [av] = await redis(c, [['HGET', 'acct:u:' + them, 'av']]); if (spOf(+av) && spOf(+av).pic === GF_AV) cmds.push(['HSET', 'acct:u:' + them, 'av', '0']); }
        await redis(c, cmds);
        res.status(200).json({ ok: true, gf: !!b.on }); return;
      }
      if (op === 'fprofile') {
        // a friend's stats, ratings and bests (only friends can see them)
        const [fr] = await redis(c, [['SISMEMBER', 'acct:fr:' + me, them]]);
        if (fr !== 1) { res.status(403).json({ error: 'You can only see your friends\' stats.' }); return; }
        const [p, s, dev, el, en, pr, hh, iDev, gf] = await redis(c, [['HGETALL', 'acct:u:' + them], ['HGETALL', 'acct:s:' + them], ['SISMEMBER', 'acct:dev', them],
          ['HGETALL', 'acct:elo:' + them], ['HGETALL', 'acct:elon:' + them], ['HGETALL', 'acct:pres:' + them], ['HGETALL', 'acct:h2h:' + me], ['SISMEMBER', 'acct:dev', me], ['SISMEMBER', 'acct:gf', them]]);
        // your record against this friend, by game: { c4: { w, l, d } }
        const h2h = {};
        for (const [k, v] of Object.entries(toObj(hh))) { const [u, g, r] = k.split('|'); if (u !== them || !g || !'wld'.includes(r)) continue; (h2h[g] = h2h[g] || { w: 0, l: 0, d: 0 })[r] = +v || 0; }
        const pres = toObj(pr), on = Date.now() - (+pres.t || 0) < 90e3, prof = profileOut(toObj(p), dev === 1);
        if (!prof) { res.status(404).json({ error: 'No player with that username.' }); return; }
        let hue = null;   // their Hue Knew? day; a problem there shouldn't hide the rest
        try { hue = await require('./hue.js').friendDay(c, me, them, b.hdev); } catch (e) {}
        res.status(200).json({ hue, profile: { name: prof.name, av: prof.av, dev: prof.dev, nc: prof.nc }, ach: await ach.peek(redis, c, them), gf: iDev === 1 ? gf === 1 : undefined, stats: toObj(s), elo: toObj(el), elon: toObj(en), online: on, game: on ? (pres.g || '') : '', busy: on && pres.b === '1', h2h }); return;
      }
      if (op === 'invite') {
        const game = typeof b.game === 'string' && /^[a-z0-9]{1,12}$/.test(b.game) ? b.game : '', code = String(b.code || '').toUpperCase();
        if (!game || !/^[A-Z0-9]{4}$/.test(code)) { res.status(400).json({ error: 'bad invite' }); return; }
        const [fr, mine] = await redis(c, [['SISMEMBER', 'acct:fr:' + me, them], ['HGETALL', U]]);
        if (fr !== 1) { res.status(403).json({ error: 'You can only invite friends.' }); return; }
        const p = toObj(mine);
        const id = Math.random().toString(36).slice(2, 10);
        await redis(c, [['LPUSH', 'acct:inv:' + them, JSON.stringify({ id, from: p.name, av: +p.av || 0, game, code, t: Date.now() })], ['LTRIM', 'acct:inv:' + them, '0', '19'], ['EXPIRE', 'acct:inv:' + them, '900']]);
        // tapping the notification joins the room; it's only kept for the invite's 10 minutes
        const gp = GAME_PAGES[game];
        if (gp) await push.notify(redis, c, them, { title: ['{0} invited you to {1}', [p.name], gp[0]], body: ['Tap to join their room.'], url: gp[1] + '?join=' + code + '&inv=' + id, tag: 'inv-' + me }, 600);
        res.status(200).json({ ok: true, fresh: (await ach.sync(redis, c, me, ['invite'])).fresh }); return;
      }
    }
    if (b.op === 'delete') {
      const [name] = await redis(c, [['HGET', U, 'name']]);
      const [frs, outs, ins] = await redis(c, [['SMEMBERS', 'acct:fr:' + who.uid], ['SMEMBERS', 'acct:fout:' + who.uid], ['SMEMBERS', 'acct:fin:' + who.uid]]);
      const cmds = [['DEL', U], ['DEL', S], ['DEL', 'acct:ach:' + who.uid], ['DEL', 'acct:gift:' + who.uid], ['DEL', 'acct:achnew:' + who.uid], ['DEL', 'acct:elo:' + who.uid], ['DEL', 'acct:elon:' + who.uid], ['SREM', 'acct:dev', who.uid],
        ['DEL', 'acct:fr:' + who.uid], ['SREM', 'acct:gf', who.uid], ['DEL', 'acct:fout:' + who.uid], ['DEL', 'acct:fin:' + who.uid], ['DEL', 'acct:recent:' + who.uid], ['DEL', 'acct:pres:' + who.uid], ['DEL', 'acct:inv:' + who.uid], ['DEL', 'acct:h2h:' + who.uid], ['DEL', 'hub:hue:s:u:' + who.uid], ['DEL', 'acct:best:' + who.uid], ['DEL', 'acct:last:' + who.uid], ['DEL', 'acct:push:' + who.uid],
        ['DEL', 'acct:turns:' + who.uid], ['DEL', 'chess:day:u:' + who.uid]];
      for (const u of frs || []) cmds.push(['SREM', 'acct:fr:' + u, who.uid]);
      for (const u of outs || []) cmds.push(['SREM', 'acct:fin:' + u, who.uid]);
      for (const u of ins || []) cmds.push(['SREM', 'acct:fout:' + u, who.uid]);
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

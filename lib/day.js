// Saved games: private rooms where each player has 1 day for each move (Dec 2026, first used by Chess).
// The game lives in Redis, not in the players' pages, so both can close the page and come back later, on any device
// they're signed in on. The server checks every move, keeps the clock, and scores the game (stats and ratings).
//
//   <P>day:g:<id>     JSON, the game: { id, a, b, r, s, moves, dl, over, wins, again, left }   kept 8 days after the last change
//                     a / b = { name, av, uid, k }; k is that seat's secret key, r the round, s the rules' own state,
//                     dl when the player to move runs out of time, over = { win: 'a'|'b'|null, why }
//   <P>day:live:<id>  hash  seen_a, seen_b (last time that player had the game open), em_a, em_b (last emote)
//   <P>day:u:<uid>    set of the player's game ids
//   acct:turns:<uid>  hash  id -> { g, who, dl, n }  games waiting for this player (the account ping sends them to every page)
//
// Ops (all POST to the game's own endpoint). A seat is proved by its key k, or by the account's token.
//   dlist  { token, mine:[{id,k}] }  -> { games, now }   mine = games started signed out; signed in now, they join the account
//   dstate { id, k|token, r, n }     -> the game; only the moves after n when the round r matches
//   dmove  { id, k, r, n, m }        -> the game         n = moves already played, so sending a move twice is harmless
//   dresign, dagain (rematch), dleave (off your list, once it's over), daway (page closed), demote { e }
// Nobody watches the clock: a game that ran out of time is settled the next time either player's page asks for it.
//
// rules: { same(m1, m2), start(), turn(s, round) -> 'a'|'b', move(s, m, round) -> null | { s, m, over: null | { win, why } } }
const crypto = require('crypto');
const { redis } = require('./store.js');
const { verify } = require('./auth.js');
const elo = require('./elo.js');
const ach = require('./ach.js');
const push = require('./push.js');

const DAY = 86400e3, SLACK = 3000;   // a move that was on its way when the clock ran out still counts
const HERE = 12000;                  // had the game open this recently: no notification needed
const KEEP = String(8 * 86400), MAX_GAMES = 40;
// local tests can shorten the day
const limit = () => (process.env.ACCOUNT_FAKE === '1' && +process.env.DAY_MS) || DAY;
const other = x => (x === 'a' ? 'b' : 'a');
const okId = s => typeof s === 'string' && /^[a-z0-9]{12}$/.test(s);
const key = n => crypto.randomBytes(n).toString('hex');
const parse = s => { try { return JSON.parse(s); } catch { return null; } };
const toObj = a => { const o = {}; for (let i = 0; a && i < a.length; i += 2) o[a[i]] = a[i + 1]; return o; };
const sleep = ms => new Promise(r => setTimeout(r, ms));
class Bad extends Error { constructor(status, msg) { super(msg); this.status = status; } }

module.exports = ({ P, game, title, page, rules }) => {
  const G = id => P + 'day:g:' + id, LIVE = id => P + 'day:live:' + id, LIST = uid => P + 'day:u:' + uid;
  const turnOf = g => (g.over ? null : rules.turn(g.s, g.r));
  const url = g => page + '?game=' + g.id;

  function finish(g, win, why) { g.over = { win, why }; g.again = {}; if (win) g.wins[win]++; g.scored = false; }
  function late(g) { if (!g.over && Date.now() > g.dl + SLACK) { finish(g, other(turnOf(g)), 'time'); return true; } return false; }

  // save the game, and keep each player's "your turn" list in step
  function saveCmds(g) {
    const cmds = [['SET', G(g.id), JSON.stringify(g), 'EX', KEEP]], t = turnOf(g);
    for (const x of ['a', 'b']) if (g[x].uid) {
      if (t === x) cmds.push(['HSET', 'acct:turns:' + g[x].uid, g.id, JSON.stringify({ g: game, who: g[other(x)].name, dl: g.dl, n: g.r + '-' + g.moves.length })], ['EXPIRE', 'acct:turns:' + g[x].uid, KEEP]);
      else cmds.push(['HDEL', 'acct:turns:' + g[x].uid, g.id]);
    }
    return cmds;
  }

  // the result goes on both accounts, whether or not the players are looking
  async function score(c, g) {
    const { win } = g.over, ids = ['a', 'b'].filter(x => g[x].uid);
    if (!ids.length) return;
    const names = await redis(c, ids.map(x => ['HGET', 'acct:u:' + g[x].uid, 'name']));   // skip deleted accounts
    const real = ids.filter((x, i) => names[i]);
    if (real.length) await redis(c, real.map(x => ['HINCRBY', 'acct:s:' + g[x].uid, game + ':online:' + (!win ? 'd' : win === x ? 'w' : 'l'), '1']));
    for (const x of real) await ach.winRow(redis, c, g[x].uid, game, !win ? 'd' : win === x ? 'w' : 'l');
    if (real.length === 2) await elo.rate2(redis, c, game, g.a.uid, g.b.uid, !win ? .5 : win === 'a' ? 1 : 0);
  }

  function overNote(g, x) {   // what player x is told when the game ends while they're away
    const opp = g[other(x)].name, { win, why } = g.over;
    const t = !win ? ['Draw in {1}', [], title] : win === x ? ['You won in {1}!', [], title] : ['{0} won in {1}', [opp], title];
    const b = why === 'time' ? (win === x ? ['{0} ran out of time.', [opp]] : ['You ran out of time.']) : why === 'resign' ? ['{0} resigned.', [opp]]
      : why === 'mate' ? ['Checkmate.'] : ['Your game with {0} is over.', [opp]];
    return { title: t, body: b };
  }

  // change a game: one request at a time, so two at once can't undo each other. fn(g) edits it and returns notes to send:
  // [{ to: 'a'|'b', title, body }]. x is the seat asking. Players who have the game open aren't notified.
  async function change(c, id, x, fn) {
    const lock = G(id) + ':lock';
    let got = null;
    for (let i = 0; i < 40 && !got; i++) { [got] = await redis(c, [['SET', lock, '1', 'NX', 'PX', '5000']]); if (!got) await sleep(80); }
    if (!got) throw new Bad(503, 'The game is busy. Try again in a moment.');
    let g, notes = [];
    try {
      const [raw] = await redis(c, [['GET', G(id)]]); g = parse(raw);
      if (!g) throw new Bad(404, 'That game is no longer here.');
      const was = JSON.stringify(g);
      if (late(g)) notes = ['a', 'b'].map(x => ({ to: x, ...overNote(g, x) }));
      let err = null;
      try { notes = notes.concat((fn && fn(g)) || []); } catch (e) { err = e; }
      const settle = g.over && g.scored === false; if (settle) g.scored = true;
      if (JSON.stringify(g) !== was) await redis(c, g.left.a && g.left.b ? [['DEL', G(id)], ['DEL', LIVE(id)]] : saveCmds(g));
      if (settle) await score(c, g);
      if (err && !notes.length) throw err;
    } finally { await redis(c, [['DEL', lock]]); }
    notes = notes.filter(n => n.to !== x && g[n.to].uid && !g.left[n.to]);
    if (notes.length) {
      const [lv] = await redis(c, [['HGETALL', LIVE(id)]]), seen = toObj(lv);
      await Promise.all(notes.filter(n => Date.now() - (+seen['seen_' + n.to] || 0) > HERE).map(n =>
        push.notify(redis, c, g[n.to].uid, { title: n.title, body: n.body, url: url(g), tag: 'day-' + id }, 86400)));
    }
    return g;
  }

  const seatOf = (g, b, who) => (['a', 'b'].find(x => typeof b.k === 'string' && b.k && g[x].k === b.k) || (who && ['a', 'b'].find(x => g[x].uid === who.uid)) || null);
  function view(g, x, b, lv) {
    const o = other(x), seen = toObj(lv), now = Date.now(), em = parse(seen['em_' + o] || '');
    const from = b.r === g.r && Number.isInteger(b.n) && b.n >= 0 && b.n <= g.moves.length ? b.n : 0;
    return { id: g.id, seat: x, k: g[x].k, acct: !!g[x].uid, me: g[x].name, opp: { name: g[o].name, av: g[o].av, nc: g[o].nc || 0 }, r: g.r, n: g.moves.length, from, moves: g.moves.slice(from),
      turn: turnOf(g) === x, dl: g.dl, now, over: g.over && { me: !g.over.win ? 'd' : g.over.win === x ? 'w' : 'l', why: g.over.why }, wins: { me: g.wins[x], opp: g.wins[o] },
      again: { me: !!g.again[x], opp: !!g.again[o] }, left: !!g.left[o], here: now - (+seen['seen_' + o] || 0) < HERE, em: em && now - em.t < 15000 ? em : null };
  }

  // two players met in a private room: a = the one who joined, b = the host (same seats as the live games)
  async function start(c, joiner, host) {
    const id = key(6), now = Date.now(), seat = p => ({ name: p.name, av: p.av, nc: p.nc || 0, uid: p.uid, k: key(12) });
    const g = { id, a: seat(joiner), b: seat(host), r: 1, s: rules.start(), moves: [], dl: now + limit(), over: null, wins: { a: 0, b: 0 }, again: {}, left: {} };
    const tk = x => ({ day: 1, mid: id, seat: x, k: g[x].k, opp: { name: g[other(x)].name, av: g[other(x)].av, nc: g[other(x)].nc || 0 } });
    // the host's phone may be asleep right now, so its ticket waits a day
    const cmds = [...saveCmds(g), ['SET', P + 'ticket:' + host.pid, JSON.stringify(tk('b')), 'EX', '86400'], ['ZSCORE', P + 'online', host.pid]];
    const iSeen = cmds.length - 1;
    for (const x of ['a', 'b']) if (g[x].uid) cmds.push(['SADD', LIST(g[x].uid), id], ['EXPIRE', LIST(g[x].uid), String(60 * 86400)]);
    if (g.a.uid && g.b.uid) for (const [x, y] of [['a', 'b'], ['b', 'a']])
      cmds.push(['LPUSH', 'acct:recent:' + g[x].uid, JSON.stringify({ uid: g[y].uid, g: game, t: now })], ['LTRIM', 'acct:recent:' + g[x].uid, '0', '29'], ['HSET', 'acct:last:' + g[x].uid, g[y].uid, String(now)]);
    const out = await redis(c, cmds);
    if (g.b.uid && now - (+out[iSeen] || 0) > 5000)
      await push.notify(redis, c, g.b.uid, { title: ['{0} joined your {1} room', [g.a.name], title], body: turnOf(g) === 'b' ? ['A new game with {0} has started. You have 1 day to move.', [g.a.name]] : ['{0} moves first.', [g.a.name]], url: url(g), tag: 'day-' + id }, 86400);
    return tk('a');
  }

  async function run(c, b) {
    const op = b.op, who = b.token ? await verify(b.token) : null;
    if (op === 'dlist') {
      const mine = (Array.isArray(b.mine) ? b.mine : []).filter(m => m && okId(m.id) && typeof m.k === 'string').slice(0, MAX_GAMES);
      const [set] = who ? await redis(c, [['SMEMBERS', LIST(who.uid)]]) : [[]];
      const ids = [...new Set([...(set || []), ...mine.map(m => m.id)])].slice(0, MAX_GAMES * 2);
      if (!ids.length) return { games: [], now: Date.now() };
      const raw = await redis(c, ids.flatMap(id => [['GET', G(id)], ['HGETALL', LIVE(id)]])), games = [], gone = [];
      const prof = who ? toObj((await redis(c, [['HGETALL', 'acct:u:' + who.uid]]))[0]) : {};
      for (let i = 0; i < ids.length; i++) {
        let g = parse(raw[2 * i]); const m = mine.find(z => z.id === ids[i]) || {};
        if (!g) { gone.push(ids[i]); continue; }
        let x = seatOf(g, m, who); if (!x || g.left[x]) { gone.push(ids[i]); continue; }
        // started signed out, signed in now: the game moves to the account
        if (prof.name && !g[x].uid && g[other(x)].uid !== who.uid) {
          g = await change(c, g.id, x, h => { if (!h[x].uid) Object.assign(h[x], { uid: who.uid, name: prof.name, av: +prof.av || 0 }); });
          await redis(c, [['SADD', LIST(who.uid), g.id], ['EXPIRE', LIST(who.uid), String(60 * 86400)]]);
        } else if (!g.over && Date.now() > g.dl + SLACK) g = await change(c, g.id, x);
        const v = view(g, x, { r: g.r, n: g.moves.length }, raw[2 * i + 1]); delete v.moves; games.push(v);
      }
      if (who && gone.length) await redis(c, [['SREM', LIST(who.uid), ...gone]]);
      const rank = v => (v.over ? 2 : v.turn ? 0 : 1);
      return { games: games.sort((x, y) => rank(x) - rank(y) || x.dl - y.dl).slice(0, MAX_GAMES), now: Date.now() };
    }

    const id = b.id; if (!okId(id)) throw new Bad(400, 'bad game');
    const [raw] = await redis(c, [['GET', G(id)]]); let g = parse(raw);
    if (!g) throw new Bad(404, 'That game is no longer here.');
    const x = seatOf(g, b, who), o = other(x);
    if (!x) throw new Bad(403, 'Sign in on the home screen to open this game.');
    if (op === 'daway') { await redis(c, [['HSET', LIVE(id), 'seen_' + x, '0']]); return { ok: true }; }
    if (op === 'demote') {
      if (!Number.isInteger(b.e) || b.e < 0 || b.e > 4) throw new Bad(400, 'bad emote');
      await redis(c, [['HSET', LIVE(id), 'em_' + x, JSON.stringify({ e: b.e, t: Date.now() })], ['EXPIRE', LIVE(id), KEEP]]); return { ok: true };
    }
    if (op === 'dmove') {
      if (!b.m || typeof b.m !== 'object') throw new Bad(400, 'bad move');
      g = await change(c, id, x, h => {
        // the same move sent twice (its answer got lost): nothing to do
        if (b.r < h.r) return;
        const had = b.r === h.r && h.moves[b.n]; if (had && rules.same(had, b.m)) return;
        if (h.over) return;   // too late: the answer shows how it ended
        if (b.r !== h.r || b.n !== h.moves.length || turnOf(h) !== x) throw new Bad(409, 'That move came at the wrong time.');
        const y = rules.move(h.s, b.m, h.r); if (!y) throw new Bad(409, 'That move isn\'t allowed.');
        h.s = y.s; h.moves.push(y.m); h.dl = Date.now() + limit();
        if (y.over) { finish(h, y.over.win, y.over.why); return [{ to: o, ...overNote(h, o) }]; }
        if (turnOf(h) === o) return [{ to: o, title: ['Your turn in {1}', [], title], body: ['{0} made a move. You have 1 day to make yours.', [h[x].name]] }];
      });
    } else if (op === 'dresign') {
      g = await change(c, id, x, h => { if (h.over) return; finish(h, o, 'resign'); return [{ to: o, ...overNote(h, o) }]; });
    } else if (op === 'dagain') {
      g = await change(c, id, x, h => {
        if (!h.over || h.left[o] || h.again[x]) return;
        h.again[x] = 1;
        if (!h.again[o]) return [{ to: o, title: ['{0} wants a rematch in {1}', [h[x].name], title], body: ['Tap to play again.'] }];
        Object.assign(h, { r: h.r + 1, s: rules.start(), moves: [], dl: Date.now() + limit(), over: null, again: {} }); delete h.scored;
        if (turnOf(h) === o) return [{ to: o, title: ['Your turn in {1}', [], title], body: ['A new game with {0} has started. You have 1 day to move.', [h[x].name]] }];
      });
    } else if (op === 'dleave') {
      g = await change(c, id, x, h => { if (!h.over) throw new Bad(409, 'This game isn\'t over yet.'); h.left[x] = 1; });
      if (g[x].uid) await redis(c, [['SREM', LIST(g[x].uid), id]]);
      return { ok: true };
    } else if (op === 'dstate') {
      if (!g.over && Date.now() > g.dl + SLACK) g = await change(c, id, x);
    } else throw new Bad(400, 'unknown op');
    const [, , lv] = await redis(c, [b.here === 0 ? ['EXISTS', LIVE(id)] : ['HSET', LIVE(id), 'seen_' + x, String(Date.now())], ['EXPIRE', LIVE(id), KEEP], ['HGETALL', LIVE(id)]]);
    return view(g, x, b, lv);
  }

  return {
    start,
    async handle(c, b, res) {
      res.setHeader('Cache-Control', 'no-store');
      try { res.status(200).json(await run(c, b)); }
      catch (e) { if (e instanceof Bad) res.status(e.status).json({ error: e.message }); else res.status(502).json({ error: 'The game server could not be reached. Try again in a moment.' }); }
    },
  };
};

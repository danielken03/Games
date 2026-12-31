// Hue Knew?: the daily color game. Three colors a day, the same for everyone, new at midnight Eastern time.
// POST /api/hue {op:'today', dev, token}                 -> the day's state for this player
// POST /api/hue {op:'guess', dev, token, day, i, hex}    -> the same, with the new result in it
// Developer account only (state.dev = true), for the calendar in hueknew/colors.js:
//   {op:'cal', month:'2027-02'}                          -> { today, picks: {day: [hex or null, x3]}, past: {day: [hex x3]} }
//   {op:'names', hexes:[...]}                            -> { names: [...] }
//   {op:'pick', day, colors:[hex or null, x3]}           -> { colors }   a later day only; null = random. All null clears the day
//   state: { day, no, next (ms to the next colors), color (hex to guess now, or null), results: [{hex, name, guess, off, score}],
//            graph: { total, n (players), better (% of the other players you beat, null if you're the only one), bars[15] },
//            stats: { streak, best, avg, n (days finished) } once all 3 are in }
// The page only ever gets the color being guessed, and the server scores it, so later colors and names can't be read ahead.
//
// Redis: hub:hue:secret        random, made once; the colors come from it and the date (never delete it mid-day)
//        hub:hue:picks         hash day -> 'rrggbb,,rrggbb': colors the owner chose (empty = random)
//        hub:hue:p:<day>:<id>  hash 0,1,2 = guesses, f = finished. id = u:<account> or d:<device>. Kept 3 days
//                              (s = already in this player's stats)
//        hub:hue:s:<id>        hash n, sum, best, streak, last (day): one player's stats. Devices: 400 days after the last game
//        hub:hue:h:<day>       hash total score -> how many players. Kept 40 days
const crypto = require('crypto');
const { creds, redis, readBody } = require('../store.js');
const { verify } = require('../auth.js');

const COLORS = 3, FULL = 25, ZERO = 175;   // off by FULL or less = 100 points, ZERO or more = 0, evenly in between
const FIRST = '2026-12-25';                // game no. 1
const APART = 90;                          // the day's colors are at least this far from each other
const GRACE = 2 * 3600e3;                  // yesterday's game can still be finished this long after midnight
const BARS = 15, STEP = 20;

const ET = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
function eastern(ms) {
  const p = Object.fromEntries(ET.formatToParts(ms).map(x => [x.type, x.value]));
  return { day: p.year + '-' + p.month + '-' + p.day, s: +p.hour * 3600 + +p.minute * 60 + +p.second };
}
function msToNext(now) {
  let t = now + (86400 - eastern(now).s) * 1000 - now % 1000;
  const s = eastern(t).s;                  // off by an hour on the two clock-change days
  if (s > 43200) t += (86400 - s) * 1000; else t -= s * 1000;
  return t - now;
}
const rgb = h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
const dist = (a, b) => { const x = rgb(a), y = rgb(b); return Math.sqrt(x.reduce((s, v, i) => s + (v - y[i]) ** 2, 0)); };
const offOf = (a, b) => Math.round(dist(a, b));
const scoreOf = off => off <= FULL ? 100 : off >= ZERO ? 0 : Math.max(1, Math.min(99, Math.round(100 * (ZERO - off) / (ZERO - FULL))));

const HEX = /^[0-9a-f]{6}$/;
const parsePicks = s => { const a = String(s || '').split(','); return Array.from({ length: COLORS }, (_, i) => HEX.test(a[i]) ? a[i] : null); };
// the day's colors: the owner's picks where there are any, random ones (from the secret and the date) in the other places
function colorsOf(secret, day, picks = []) {
  const out = Array.from({ length: COLORS }, (_, i) => picks[i] || null);
  for (let i = 0, n = 0; i < COLORS; n++) {
    if (out[i]) { i++; n--; continue; }
    const h = crypto.createHmac('sha256', secret).update(day + ':' + n).digest('hex').slice(0, 6);
    if (out.every(o => !o || dist(o, h) >= APART)) { out[i] = h; i++; }
  }
  return out;
}

// the nearest name by how colors look (CIELAB), not by raw numbers
function lab(h) {
  const [r, g, b] = rgb(h).map(v => { v /= 255; return v > .04045 ? ((v + .055) / 1.055) ** 2.4 : v / 12.92; });
  const f = t => t > .008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116;
  const x = f((.4124 * r + .3576 * g + .1805 * b) / .95047), y = f(.2126 * r + .7152 * g + .0722 * b), z = f((.0193 * r + .1192 * g + .9505 * b) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
let NAMES = null; const named = new Map();
// names the owner gave to exact colors
const OWN = { '01796f': 'Pine Green', dc143c: 'Crimson' };
function nameOf(h) {
  if (OWN[h]) return OWN[h];
  if (named.has(h)) return named.get(h);
  if (!NAMES) NAMES = require('../color-names.js').split('|').map(s => [lab(s.slice(0, 6)), s.slice(6)]);
  const [L, A, B] = lab(h); let best = Infinity, name = '';
  for (const [c, n] of NAMES) { const d = (c[0] - L) ** 2 + (c[1] - A) ** 2 + (c[2] - B) ** 2; if (d < best) { best = d; name = n; } }
  if (named.size > 50) named.clear();
  named.set(h, name); return name;
}

let SECRET = null;
async function secret(c) {
  if (SECRET) return SECRET;
  const r = await redis(c, [['SET', 'hub:hue:secret', crypto.randomBytes(24).toString('hex'), 'NX'], ['GET', 'hub:hue:secret']]);
  return SECRET = r[1];
}
// days started over (owner's request): the day's guesses and scores go under new keys, so everyone plays it fresh
const RESTART = { '2026-12-25': '.2' };
const kDay = day => day + (RESTART[day] || '');
const pKey = (day, id) => 'hub:hue:p:' + kDay(day) + ':' + id, hKey = day => 'hub:hue:h:' + kDay(day);
// colors set here instead of on the calendar (which can't change a day that has started): Christmas 2026
const PRESET = { '2026-12-25': '01796f,dc143c,f4c430' };
const toObj = a => { const o = {}; for (let i = 0; a && i < a.length; i += 2) o[a[i]] = a[i + 1]; return o; };

const realDay = d => /^\d{4}-\d{2}-\d{2}$/.test(d) && !isNaN(Date.parse(d)) && new Date(d).toISOString().slice(0, 10) === d;
async function calendar(c, b, today, res) {
  const bad = error => { res.status(400).json({ error }); };
  if (b.op === 'names') {
    const hs = Array.isArray(b.hexes) ? b.hexes.slice(0, COLORS).map(h => String(h).toLowerCase()) : [];
    if (!hs.length || !hs.every(h => HEX.test(h))) return bad('That color code is not valid.');
    res.status(200).json({ names: hs.map(nameOf) }); return;
  }
  if (b.op === 'pick') {
    if (!realDay(b.day || '')) return bad('That day is not valid.');
    if (b.day <= today) return bad('Colors can only be changed for later days.');
    const cs = Array.isArray(b.colors) ? b.colors.map(h => h == null || h === '' ? null : String(h).toLowerCase()) : [];
    if (cs.length !== COLORS || !cs.every(h => h === null || HEX.test(h))) return bad('That color code is not valid.');
    await redis(c, [cs.some(Boolean) ? ['HSET', 'hub:hue:picks', b.day, cs.map(h => h || '').join(',')] : ['HDEL', 'hub:hue:picks', b.day]]);
    res.status(200).json({ colors: cs }); return;
  }
  if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(b.month || '')) return bad('That day is not valid.');
  const all = toObj((await redis(c, [['HGETALL', 'hub:hue:picks']]))[0]), sec = await secret(c), picks = {}, past = {};
  for (let d = 1; d <= 31; d++) {
    const day = b.month + '-' + String(d).padStart(2, '0');
    if (!realDay(day)) break;
    const set = PRESET[day] || all[day];
    if (set) picks[day] = parsePicks(set);
    // finished days show what they were; today and later random colors stay a surprise
    if (day >= FIRST && day < today) past[day] = colorsOf(sec, day, picks[day]);
  }
  res.status(200).json({ today, picks, past });
}

// one player's streak, best and average, brought up to date with this day's total (once)
const dayBefore = day => new Date(Date.parse(day) - 864e5).toISOString().slice(0, 10);
async function statsOf(c, day, key, who, dev, total) {
  const dk = 'hub:hue:s:d:' + dev, sk = who ? 'hub:hue:s:u:' + who.uid : dk;
  const got = await redis(c, who ? [['HGETALL', sk], ['HGETALL', dk]] : [['HGETALL', sk]]);
  let s = toObj(got[0]);
  // an account's first game: bring along what was played on this device before signing in (one account only)
  if (who && !s.n) {
    const d = toObj(got[1]);
    if (d.n && !d.moved && (await redis(c, [['HSETNX', dk, 'moved', '1']]))[0]) {
      s = d; await redis(c, [['HSET', sk, 'n', d.n, 'sum', d.sum, 'best', d.best, 'streak', d.streak, 'last', d.last]]);
    }
  }
  if (s.last !== day && (await redis(c, [['HSETNX', key, 's', '1']]))[0]) {
    const late = s.last > day;   // yesterday's game finished after today's: it counts, but doesn't touch the streak
    s = { n: (+s.n || 0) + 1, sum: (+s.sum || 0) + total, best: Math.max(+s.best || 0, total),
      streak: late ? +s.streak : s.last === dayBefore(day) ? +s.streak + 1 : 1, last: late ? s.last : day };
    await redis(c, [['HSET', sk, ...Object.entries(s).flat().map(String)], ...(who ? [] : [['EXPIRE', sk, '34560000']])]);
  }
  return s.n ? { streak: +s.streak, best: +s.best, avg: Math.round(s.sum / s.n), n: +s.n } : null;
}

// for achievements: the best single color, total and streak, kept in the account's stats
async function bests(c, uid, day, sec, results, stats) {
  const S = 'acct:s:' + uid, K = ['one', 'total', 'streak'], had = await redis(c, K.map(k => ['HGET', S, 'hue:best_' + k]));
  const now = [Math.max(...results.map(r => r.score)), stats ? stats.best : 0, stats ? stats.streak : 0];
  // the first time: also look at the last days' guesses, which are still kept (this began a day after the game did)
  if (had[0] == null) for (let i = 0, d = dayBefore(day); i < 2 && d >= FIRST; i++, d = dayBefore(d)) {
    const [h, picked] = await redis(c, [['HGETALL', pKey(d, 'u:' + uid)], ['HGET', 'hub:hue:picks', d]]), g = toObj(h);
    colorsOf(sec, d, parsePicks(PRESET[d] || picked)).forEach((x, j) => { if (g[j]) now[0] = Math.max(now[0], scoreOf(offOf(x, g[j]))); });
  }
  const up = K.flatMap((k, i) => now[i] > (+had[i] || 0) || had[i] == null ? ['hue:best_' + k, String(now[i])] : []);
  if (up.length) await redis(c, [['HSET', S, ...up]]);
}

// a friend's day, for their card on the hub (fprofile in account.js, which has checked that they're friends).
// Their colors, guesses and scores are only sent once the asker has finished today's game (signed in, or on this
// device before signing in); until then just { locked: true } and the stats, which give nothing away.
async function friendDay(c, me, them, dev, now) {
  const day = eastern(now || Date.now()).day, ok = /^[a-z0-9]{16,40}$/.test(dev || '');
  const [a, t, s, picked, d] = await redis(c, [['HGETALL', pKey(day, 'u:' + me)], ['HGETALL', pKey(day, 'u:' + them)], ['HGETALL', 'hub:hue:s:u:' + them], ['HGET', 'hub:hue:picks', day], ...(ok ? [['HGETALL', pKey(day, 'd:' + dev)]] : [])]);
  const all = o => [0, 1, 2].every(i => o[i]), g = toObj(t), st = toObj(s);
  if (!st.n && !g[0]) return null;   // never played
  const out = { stats: st.n ? { streak: st.last >= dayBefore(day) ? +st.streak : 0, best: +st.best, avg: Math.round(st.sum / st.n), n: +st.n } : null };
  if (!all(toObj(a)) && !all(toObj(d))) { out.locked = true; return out; }
  if (all(g)) {
    out.results = colorsOf(await secret(c), day, parsePicks(PRESET[day] || picked)).map((h, i) => { const off = offOf(h, g[i]); return { hex: h, name: nameOf(h), guess: g[i], off, score: scoreOf(off) }; });
    out.total = out.results.reduce((n, r) => n + r.score, 0);
  }
  return out;
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const c = creds();
  if (!c) { res.status(503).json({ error: 'The daily game is not set up yet.' }); return; }
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); res.status(405).json({ error: 'Method not allowed' }); return; }
  try {
    const b = await readBody(req);
    if (!/^[a-z0-9]{16,40}$/.test(b.dev || '')) { res.status(400).json({ error: 'bad device' }); return; }
    // local testing only: move the clock
    const now = Date.now() + (process.env.ACCOUNT_FAKE === '1' && Number.isFinite(b.shift) ? b.shift : 0);
    const today = eastern(now).day;
    let day = today;
    if (b.op === 'guess' && b.day !== today) {
      if (b.day !== eastern(now - GRACE).day) { res.status(409).json({ error: 'newday' }); return; }
      day = b.day;
    }
    const who = b.token ? await verify(b.token) : null;
    const isDev = !!who && (await redis(c, [['SISMEMBER', 'acct:dev', who.uid]]))[0] === 1;
    if (['cal', 'names', 'pick'].includes(b.op)) {
      if (!isDev) { res.status(403).json({ error: 'Only the developer account can do that.' }); return; }
      await calendar(c, b, today, res); return;
    }
    const dk = pKey(day, 'd:' + b.dev), key = who ? pKey(day, 'u:' + who.uid) : dk;
    const got = await redis(c, who ? [['HGETALL', key], ['HGETALL', dk]] : [['HGETALL', key]]);
    let g = toObj(got[0]);
    // played as a guest first, then signed in: keep that game (it's already counted)
    if (who && !g[0]) {
      const d = toObj(got[1]);
      delete d.s;   // the account's own stats still need it
      if (d[0]) { g = d; await redis(c, [['HSET', key, ...Object.entries(d).flat()], ['EXPIRE', key, '259200']]); }
    }
    const [picked] = await redis(c, [['HGET', 'hub:hue:picks', day]]);
    const sec = await secret(c), list = colorsOf(sec, day, parsePicks(PRESET[day] || picked));
    let done = [0, 1, 2].filter(i => g[i]).length;

    if (b.op === 'guess') {
      const hex = String(b.hex || '').toLowerCase();
      if (!/^[0-9a-f]{6}$/.test(hex) || ![0, 1, 2].includes(b.i)) { res.status(400).json({ error: 'That color code is not valid.' }); return; }
      // one guess per color: a repeat (a resend, or a second tab) just returns the first one
      if (b.i === done) {
        await redis(c, [['HSETNX', key, String(b.i), hex], ['EXPIRE', key, '259200']]);
        g = toObj((await redis(c, [['HGETALL', key]]))[0]);
        done = [0, 1, 2].filter(i => g[i]).length;
      }
    } else if (b.op !== 'today') { res.status(400).json({ error: 'bad op' }); return; }

    const results = list.slice(0, done).map((h, i) => { const off = offOf(h, g[i]); return { hex: h, name: nameOf(h), guess: g[i], off, score: scoreOf(off) }; });
    const out = { day, no: Math.round((Date.parse(day) - Date.parse(FIRST)) / 864e5) + 1, next: msToNext(now), color: done < COLORS ? list[done] : null, results };
    if (isDev) out.dev = true;
    if (done === COLORS) {
      const total = results.reduce((s, r) => s + r.score, 0), hk = hKey(day);
      if (!g.f) {
        const [first] = await redis(c, [['HSETNX', key, 'f', '1']]);
        if (first) await redis(c, [['HINCRBY', hk, String(total), '1'], ['EXPIRE', hk, '3456000']]);
      }
      const h = toObj((await redis(c, [['HGETALL', hk]]))[0]);
      const bars = Array(BARS).fill(0); let n = 0, less = 0;
      for (const k in h) { const v = +h[k]; n += v; if (+k < total) less += v; bars[Math.min(BARS - 1, Math.floor(+k / STEP))] += v; }
      out.graph = { total, n, better: n > 1 ? Math.floor(100 * less / (n - 1)) : null, bars };
      out.stats = await statsOf(c, day, key, who, b.dev, total);
      // days played also count as games on the account, for achievements
      if (who && out.stats) await redis(c, [['HSET', 'acct:s:' + who.uid, 'hue:daily:p', String(out.stats.n)]]);
    }
    if (who && results.length) await bests(c, who.uid, day, sec, results, out.stats);
    res.status(200).json(out);
  } catch (e) {
    res.status(502).json({ error: 'The daily game could not be reached. Try again in a moment.' });
  }
};
module.exports.friendDay = friendDay;
module.exports.test = { msToNext, eastern, colorsOf, nameOf, scoreOf, offOf };

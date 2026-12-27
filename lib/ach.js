// Gives out achievements (the list is in /ach.js). Earned ones are kept in Redis for good:
//   acct:ach:<uid>  hash  achievement id -> when (ms)
//   acct:gift:<uid>  hash  the ones the developer gave them, id -> when (these can be taken back)
//   acct:achnew:<uid>  set  given ones they haven't been told about yet
const ACH = require('../ach.js');
const toObj = a => { const o = {}; for (let i = 0; a && i < a.length; i += 2) o[a[i]] = a[i + 1]; return o; };
const reads = uid => [['HGETALL', 'acct:s:' + uid], ['SCARD', 'acct:fr:' + uid], ['SCARD', 'acct:best:' + uid], ['HLEN', 'acct:push:' + uid], ['HGETALL', 'acct:ach:' + uid], ['HGET', 'acct:u:' + uid, 'name'], ['SMEMBERS', 'acct:achnew:' + uid]];
function earned([s, fr, best, push, ach, name], claim) {
  const stats = toObj(s), sum = re => Object.keys(stats).reduce((t, f) => t + (re.test(f) ? +stats[f] || 0 : 0), 0),
    top = re => Object.keys(stats).reduce((t, f) => re.test(f) ? Math.max(t, +stats[f] || 0) : t, 0),
    val = (k, max) => k instanceof RegExp ? (max ? top(k) : sum(k)) : k.includes(':') ? +stats[k] || 0 : n[k],
    met = ([k, at, how]) => how === 'low' ? +stats[k] > 0 && +stats[k] <= at : val(k, how === 'max') >= at;
  const have = toObj(ach), n = { ...ACH.counts(stats), account: name ? 1 : 0, friends: +fr || 0, best: +best || 0, push: +push || 0 };
  const now = name ? ACH.LIST.filter(a => !have[a.id] && (a.once ? (claim || []).includes(a.id) : met(a.need))).map(a => a.id) : [];
  return { have, now, n };
}
// check this player and save anything new: { ach: {id: ms}, fresh: [ids earned just now], n: counts }
async function sync(redis, c, uid, claim) {
  const rows = await redis(c, reads(uid)), { have, now, n } = earned(rows, claim), given = rows[6] || [];
  let fresh = [];
  if (now.length) {
    const t = String(Date.now()), r = await redis(c, now.map(id => ['HSETNX', 'acct:ach:' + uid, id, t]));
    fresh = now.filter((id, i) => +r[i] === 1);   // two pages at once: only one of them announces it
    for (const id of now) have[id] = have[id] || t;
  }
  // given by the developer since their last visit: announced once, by whichever page takes them off the list
  if (given.length) { const r = await redis(c, given.map(id => ['SREM', 'acct:achnew:' + uid, id])); fresh = fresh.concat(given.filter((id, i) => +r[i] === 1 && have[id] && !fresh.includes(id))); }
  return { ach: have, fresh, n };
}
// look only (a friend's achievements): what they have, counting anything they'd get on their next visit
async function peek(redis, c, uid) {
  const { have, now } = earned(await redis(c, reads(uid)));
  for (const id of now) have[id] = '0';
  return have;
}
// wins in a row, bots and online together: a loss or a draw starts over. Kept in the account's stats as
// "<game>:now_row" and "<game>:best_row", only for the games listed here
const ROW = ['ck', 'chess', 'ttt', 'ms'];
async function winRow(redis, c, uid, game, r) {
  if (!ROW.includes(game) || !['w', 'l', 'd'].includes(r)) return;
  const S = 'acct:s:' + uid;
  if (r !== 'w') { await redis(c, [['HSET', S, game + ':now_row', '0']]); return; }
  const [n, best] = await redis(c, [['HINCRBY', S, game + ':now_row', '1'], ['HGET', S, game + ':best_row']]);
  if (+n > (+best || 0)) await redis(c, [['HSET', S, game + ':best_row', String(n)]]);
}
// the developer gives a player an achievement they missed, or takes back one that was given
async function give(redis, c, uid, id, on) {
  if (!ACH.byId(id)) return false;
  if (on) {
    const t = String(Date.now()), [r] = await redis(c, [['HSETNX', 'acct:ach:' + uid, id, t]]);
    if (+r === 1) await redis(c, [['HSET', 'acct:gift:' + uid, id, t], ['SADD', 'acct:achnew:' + uid, id]]);
    return true;
  }
  const [g] = await redis(c, [['HGET', 'acct:gift:' + uid, id]]);
  if (!g) return false;   // earned ones stay
  await redis(c, [['HDEL', 'acct:ach:' + uid, id], ['HDEL', 'acct:gift:' + uid, id], ['SREM', 'acct:achnew:' + uid, id]]);
  return true;
}
module.exports = { ...ACH, sync, peek, winRow, give };

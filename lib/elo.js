// Ratings for online games against real players (never bots). Everyone starts at 1200, one rating per game.
//   acct:elo:<uid>   hash  game -> rating
//   acct:elon:<uid>  hash  game -> rated games played
//   acct:h2h:<uid>   hash  '<other uid>|<game>|w' (or l, d) -> count: head-to-head record for the Friends tab
const START = 1200;
const kOf = n => (n < 20 ? 40 : 24);   // new players settle faster
async function load(redis, c, game, uids) {
  const r = await redis(c, uids.flatMap(u => [['HGET', 'acct:elo:' + u, game], ['HGET', 'acct:elon:' + u, game]]));
  return uids.map((u, i) => ({ uid: u, r: r[2 * i] == null ? START : +r[2 * i], n: +r[2 * i + 1] || 0 }));
}
async function save(redis, c, game, list) {
  await redis(c, list.flatMap(p => [['HSET', 'acct:elo:' + p.uid, game, String(Math.round(p.r))], ['HINCRBY', 'acct:elon:' + p.uid, game, '1']]));
}
// head to head: count each rated result for both players (from Dec 2026)
const h2h = (a, b, game, r) => {
  const back = r === 'w' ? 'l' : r === 'l' ? 'w' : 'd';
  return [['HINCRBY', 'acct:h2h:' + a, b + '|' + game + '|' + r, '1'], ['HINCRBY', 'acct:h2h:' + b, a + '|' + game + '|' + back, '1']];
};
const expect = (a, b) => 1 / (1 + Math.pow(10, (b - a) / 400));
// two players: score 1 = a won, 0 = b won, 0.5 = draw
async function rate2(redis, c, game, ua, ub, score) {
  if (!ua || !ub || ua === ub) return null;
  const [A, B] = await load(redis, c, game, [ua, ub]);
  const ea = expect(A.r, B.r);
  A.r += kOf(A.n) * (score - ea); B.r += kOf(B.n) * ((1 - score) - (1 - ea));
  await save(redis, c, game, [A, B]);
  try { await redis(c, h2h(ua, ub, game, score === 1 ? 'w' : score === 0 ? 'l' : 'd')); } catch {}
  return { a: Math.round(A.r), b: Math.round(B.r) };
}
// a winner against several losers (card games): the swing is shared out across the table
async function rateMany(redis, c, game, winner, losers) {
  losers = [...new Set(losers)].filter(u => u && u !== winner);
  if (!winner || !losers.length) return null;
  const all = await load(redis, c, game, [winner, ...losers]), W = all[0], n = losers.length;
  for (const L of all.slice(1)) {
    const ew = expect(W.r, L.r), k = Math.max(kOf(W.n), kOf(L.n)) / n;
    W.r += k * (1 - ew); L.r -= k * (1 - ew);
  }
  await save(redis, c, game, all);
  try { await redis(c, losers.flatMap(l => h2h(winner, l, game, 'w'))); } catch {}
  return true;
}
module.exports = { rate2, rateMany, START };

// Username colours (Dec 2026): 0-6 White, Red, Orange, Yellow, Green, Blue, Purple for everyone;
// 7 Rainbow for the developer only (and the developer's default). Achievement colours go after 7, listed in NC_UNLOCK.
const NC_BASIC = 7, NC_RAINBOW = 7, NC_UNLOCK = {};
function ncOf(raw, isDev) {
  let n = raw == null || raw === '' ? (isDev ? NC_RAINBOW : 0) : Number(raw);
  if (!Number.isInteger(n) || n < 0) n = 0;
  if (n === NC_RAINBOW && !isDev) n = 0;
  if (n > NC_RAINBOW && !NC_UNLOCK[n]) n = 0;
  return n;
}
// Free colours (owner's choice, Dec 2026): White (the plain default), Red, Yellow, Green, Blue.
// The rest unlock by playing (counted from account stats, any game, solo, bots or online):
//   2 Orange: 10 games played    6 Purple: 10 wins
// More unlocks: add a rule here (and the colour to Acct.NC in account.js, with its hint in NC_HINT there).
const NC_FREE = [0, 1, 3, 4, 5];
const NC_RULES = { 2: { k: 'played', n: 10 }, 6: { k: 'wins', n: 10 } };
function playCounts(stats) {
  let played = 0, wins = 0;
  for (const [key, v] of Object.entries(stats || {})) {
    const r = key.slice(-2); if (r !== ':w' && r !== ':l' && r !== ':d') continue;
    const n = +v || 0; played += n; if (r === ':w') wins += n;
  }
  return { played, wins };
}
// the colours this player may pick
function ncAllowed(stats, isDev) {
  const c = playCounts(stats), out = NC_FREE.slice();
  for (const [i, r] of Object.entries(NC_RULES)) if (c[r.k] >= r.n) out.push(+i);
  if (isDev) out.push(NC_RAINBOW);
  return out.sort((a, b) => a - b);
}
module.exports = { NC_BASIC, NC_RAINBOW, NC_UNLOCK, NC_FREE, NC_RULES, ncOf, ncAllowed, playCounts };

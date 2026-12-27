// Username colours (Dec 2026): 0-6 White, Red, Orange, Yellow, Green, Blue, Purple; 7 Rainbow for the developer only
// (and the developer's default); 8 Gold and 9 Platinum are shiny (a glint moves left to right).
const NC_RAINBOW = 7, NC_MAX = 9;
function ncOf(raw, isDev) {
  let n = raw == null || raw === '' ? (isDev ? NC_RAINBOW : 0) : Number(raw);
  if (!Number.isInteger(n) || n < 0 || n > NC_MAX) n = 0;
  if (n === NC_RAINBOW && !isDev) n = 0;
  return n;
}
// Free colours (owner's choice): White (the plain default), Red, Yellow, Green, Blue.
// The rest come with an achievement (colour -> achievement id in /ach.js). setup checks them when a colour is picked.
// A new colour also goes in Acct.NC and nameCss in account.js.
const NC_FREE = [0, 1, 3, 4, 5];
const NC_RULES = { 2: 'play10', 6: 'play10', 8: 'uniq25', 9: 'play500' };
function ncAllowed(ach, isDev) {
  const out = NC_FREE.slice();
  for (const [i, id] of Object.entries(NC_RULES)) if (ach[id]) out.push(+i);
  if (isDev) out.push(NC_RAINBOW);
  return out.sort((a, b) => a - b);
}
module.exports = { NC_RAINBOW, NC_MAX, NC_FREE, NC_RULES, ncOf, ncAllowed };

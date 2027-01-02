// How a username looks is one number, nc = font * 100 + colour, so every page and game passes both around together.
// Fonts: 0 the site's own, 1 Broadway (the free look-alike Limelight), 2 Gloop Gloop (Bagel Fat One), 3 Elegant (Playfair Display), 4 Times New Roman (its free match Tinos), 5 Comic Sans (its free match Comic Relief); files in /fonts.
// Colours (Dec 2026): 0-6 White, Red, Orange, Yellow, Green, Blue, Purple; 7 Rainbow for the developer only
// (and the developer's default); 8 Gold, 9 Platinum, 13 Bronze, 14 Ice blue, 15 Emerald, 16 Ruby, 18 Amber, 19 Opal, 20 Obsidian and 23 Sapphire are shiny (a glint moves left to right);
// 10-12 Neon red, green and blue; 17 Clownfish, a still orange and white gradient that repeats along the name; 21 Maroon and 22 Silver, plain; 24 RGB, a still red, green and blue gradient.
const { UNLOCK } = require('../ach.js');
const NC_RAINBOW = 7, NC_MAX = 24, NF_MAX = 5;
function ncOf(raw, isDev) {
  let n = raw == null || raw === '' ? (isDev ? NC_RAINBOW : 0) : Number(raw);
  if (!Number.isInteger(n) || n < 0) return 0;
  let f = Math.floor(n / 100); n %= 100;
  if (f > NF_MAX) f = 0;
  if (n > NC_MAX || (n === NC_RAINBOW && !isDev)) n = 0;
  return f * 100 + n;
}
// Free colours (owner's choice): White (the plain default), Red, Yellow, Green, Blue.
// The rest come with an achievement (UNLOCK.nc and UNLOCK.nf in /ach.js). setup checks them when a colour is picked.
// A new colour also goes in Acct.NC and nameCss in account.js.
const NC_FREE = [0, 1, 3, 4, 5];
const NC_RULES = UNLOCK.nc, NF_RULES = UNLOCK.nf;
function ncAllowed(ach, isDev) {
  const out = NC_FREE.slice();
  for (const [i, id] of Object.entries(NC_RULES)) if (ach[id]) out.push(+i);
  if (isDev) out.push(NC_RAINBOW);
  return out.sort((a, b) => a - b);
}
// what gets saved when a player picks v: a colour or font they haven't earned stays as it was
function ncPick(v, old, ach, isDev) {
  const was = ncOf(old, isDev); if (!Number.isInteger(v) || v < 0) return was;
  const c = v % 100, f = Math.floor(v / 100), oc = was % 100, of = Math.floor(was / 100);
  return (f === 0 || f === of || (NF_RULES[f] && ach[NF_RULES[f]]) ? f : of) * 100 + (c === oc || ncAllowed(ach, isDev).includes(c) ? c : oc);
}
module.exports = { ncPick, NC_RAINBOW, NC_MAX, NC_FREE, NC_RULES, ncOf, ncAllowed };

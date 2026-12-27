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
module.exports = { NC_BASIC, NC_RAINBOW, NC_UNLOCK, ncOf };

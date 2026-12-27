// Achievements (Dec 2026, owner's list and wording: only a category and a name, no descriptions; none are hidden).
// Shared by the server (lib/ach.js) and the hub. Every achievement gives the gold badge (/badge.svg).
// To add one: a line in LIST. Its name also needs a line in i18n/zh.js. What it unlocks goes in lib/nc.js (name colors)
// or UNLOCK below (avatar parts). An id is saved on accounts, so never change or reuse one.
//   need: [count, at least]  counts: played, unique, online (from account stats), friends, best, push,
//         or a field of the account's stats, like 'hue:best_streak'
//   once: true               something that happens once; the server or page reports it
(function (root) {
  const LIST = [
    { id: 'account', cat: 'Misc', name: 'Make an account', need: ['account', 1] },
    { id: 'play10', cat: 'Misc', name: 'Play 10 games', need: ['played', 10] },
    { id: 'play25', cat: 'Misc', name: 'Play 25 games', need: ['played', 25] },
    { id: 'play50', cat: 'Misc', name: 'Play 50 games', need: ['played', 50] },
    { id: 'play100', cat: 'Misc', name: 'Play 100 games', need: ['played', 100] },
    { id: 'play250', cat: 'Misc', name: 'Play 250 games', need: ['played', 250] },
    { id: 'play500', cat: 'Misc', name: 'Play 500 games', need: ['played', 500] },
    { id: 'uniq5', cat: 'Misc', name: 'Play 5 unique games', need: ['unique', 5] },
    { id: 'uniq10', cat: 'Misc', name: 'Play 10 unique games', need: ['unique', 10] },
    { id: 'uniq25', cat: 'Misc', name: 'Play 25 unique games', need: ['unique', 25] },
    { id: 'friend', cat: 'Misc', name: 'Add a friend', need: ['friends', 1] },
    { id: 'best', cat: 'Misc', name: 'Make someone a best friend', need: ['best', 1] },
    { id: 'invite', cat: 'Misc', name: 'Invite a friend to play a game', once: true },
    { id: 'notif', cat: 'Misc', name: 'Turn on notifications', need: ['push', 1] },
    { id: 'fav', cat: 'Misc', name: 'Favorite a game', once: true },
    { id: 'online1', cat: 'Misc', name: 'Play an online game', need: ['online', 1] },
    { id: 'online10', cat: 'Misc', name: 'Play 10 online games', need: ['online', 10] },
    { id: 'online25', cat: 'Misc', name: 'Play 25 online games', need: ['online', 25] },   // later: a new expression
    // Hue Knew? (its server keeps these three bests in the account's stats, lib/fn/hue.js)
    { id: 'hue3', cat: 'Hue Knew?', name: 'Get a 3 day streak', need: ['hue:best_streak', 3] },
    { id: 'hue10', cat: 'Hue Knew?', name: 'Get a 10 day streak', need: ['hue:best_streak', 10] },
    { id: 'hue25', cat: 'Hue Knew?', name: 'Get a 25 day streak', need: ['hue:best_streak', 25] },
    { id: 'hue75', cat: 'Hue Knew?', name: 'Get a 75+/100 score', need: ['hue:best_one', 75] },
    { id: 'hue100', cat: 'Hue Knew?', name: 'Get a 100/100 score', need: ['hue:best_one', 100] },
    { id: 'hue200', cat: 'Hue Knew?', name: 'Get 200+ total score', need: ['hue:best_total', 200] },
    { id: 'hue250', cat: 'Hue Knew?', name: 'Get 250+ total score', need: ['hue:best_total', 250] }
  ];
  // avatar parts that need an achievement: { part: { number in AVX (account.js): achievement id } }
  const UNLOCK = {
    bg: { 10: 'play100', 11: 'play100', 12: 'play100', 13: 'play100', 14: 'friend', 15: 'hue250', 16: 'hue250', 17: 'hue250' },
    sh: { 1: 'play50', 2: 'play50', 3: 'play50', 4: 'play50', 5: 'play50' }
  };
  // plays from account stats: "<game>:<mode>:w|l|d", and ":p" for solo games with no winner.
  // A best score shows a game was played at least once, even from before ":p" was counted.
  function counts(stats) {
    const by = {}, had = new Set(); let online = 0;
    for (const k in stats || {}) {
      const [g, key, r] = k.split(':');
      if (r === undefined) { if (/^best_/.test(key || '')) had.add(g); continue; }
      if (!/^[wldp]$/.test(r)) continue;
      const n = +stats[k] || 0; by[g] = (by[g] || 0) + n; if (key === 'online') online += n;
    }
    for (const g of had) if (!by[g]) by[g] = 1;
    const games = Object.keys(by).filter(g => by[g] > 0);
    return { played: games.reduce((s, g) => s + by[g], 0), unique: games.length, online };
  }
  const api = { LIST, UNLOCK, counts, byId: id => LIST.find(a => a.id === id) };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ACH = api;
})(this);

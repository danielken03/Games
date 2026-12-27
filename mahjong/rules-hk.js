// Hong Kong Old Style scoring, as in the mahjong4friends guide linked from How to play
// (https://mahjong4friends.com/guides/hong-kong-old-style-mahjong-guide). Each style is its own module:
// it says what a winning hand is worth (faan), turns faan into points, and says who pays.
// The game itself doesn't know any style's rules.
//
// A style module: { id, name, minFaan, minFaan3, limit, score(ctx), points(faan), settle(winner, from, faan, n) }
//   ctx = { concealed: tiles in hand including the winning tile, melds: [{t:'pung'|'kong'|'chow', k, concealed}],
//           flowers: [kinds], seatWind 0-3, roundWind 0-3, players 3|4, flowersOn,
//           win: { tile, self, kongDraw, lastTile, robbed, heavenly, earthly } }
//   score -> { faan, limit, items: [[label, faan]] } for the best reading of the hand, or null if it isn't a winning shape
(function (root) {
  const MJ = root.MJ || (typeof require !== 'undefined' ? require('./core.js') : null);
  const LIMIT = 8;   // the guide's fan limit: points stop growing at 8 faan
  // the guide's points for a hand: 1 faan 2, 2 faan 4, 3 faan 8, 4 faan 16, 5 faan 24, 6 faan 32, 7 faan 48, 8 faan 64
  // (0 faan, only possible in the 3-player game, which has no minimum: 1)
  const POINTS = [1, 2, 4, 8, 16, 24, 32, 48, 64];

  function scoreReading(d, ctx) {
    const items = [], special = [];
    const add = (label, f) => items.push([label, f]);
    const sets = ctx.melds.map(m => ({ t: m.t === 'chow' ? 'chow' : 'pung', k: m.k, kong: m.t === 'kong' }));
    if (!d.orphans) for (const s of d.sets) sets.push({ t: s.t, k: s.k, kong: false });
    const all = [...ctx.concealed, ...ctx.melds.flatMap(m => m.t === 'chow' ? [m.k, m.k + 1, m.k + 2] : [m.k, m.k, m.k])];
    const suits = new Set(all.filter(MJ.isSuit).map(MJ.suit)), honors = all.some(MJ.isHonor);
    const pungs = sets.filter(s => s.t === 'pung'), chows = sets.filter(s => s.t === 'chow');
    const dragonP = pungs.filter(s => MJ.isDragon(s.k)).length, windP = pungs.filter(s => MJ.isWind(s.k)).length;
    const pair = d.orphans ? -1 : d.pair;

    // special hands: worth their own faan (more than the limit, but paid at the limit)
    if (d.orphans) special.push(['Thirteen orphans', 13]);
    if (!d.orphans) {
      if (all.every(MJ.isHonor)) special.push(['All honours', 10]);
      if (windP === 4) special.push(['Big winds', 15]);
      else if (windP === 3 && MJ.isWind(pair)) special.push(['Small winds', 10]);
      if (sets.filter(s => s.kong).length === 4) special.push(['Eighteen arhats (four kongs)', 18]);
      if (ctx.melds.length === 0 && suits.size === 1 && !honors) {
        const c = MJ.counts(ctx.concealed), s0 = [...suits][0] * 9, base = [3, 1, 1, 1, 1, 1, 1, 1, 3];
        let extra = 0, ok = true; for (let i = 0; i < 9; i++) { const x = c[s0 + i] - base[i]; if (x < 0) ok = false; extra += Math.max(0, x); }
        if (ok && extra === 1) special.push(['Nine gates', 15]);
      }
    }
    if (ctx.win.heavenly) special.push(['Blessing of heaven', 10]);
    if (ctx.win.earthly) special.push(['Blessing of earth', 10]);
    if (special.length) {
      special.sort((a, b) => b[1] - a[1]);
      return { faan: special[0][1], limit: true, items: [special[0]] };
    }

    // patterns
    if (ctx.win.self) add('Self-drawn', 1);
    if (ctx.flowersOn && !ctx.flowers.length) add('No flowers or seasons', 1);
    if (dragonP === 3) add('Big dragons', 8);
    else if (dragonP === 2 && MJ.isDragon(pair)) add('Little dragons', 5);
    else for (const s of pungs) if (MJ.isDragon(s.k)) add(MJ.name(s.k) + ' pung', 1);
    if (pungs.some(s => s.k === 27 + ctx.seatWind)) add('Seat wind', 1);
    if (pungs.some(s => s.k === 27 + ctx.roundWind)) add('Round wind', 1);
    if (chows.length === 4) add('All chows', 1);
    if (pungs.length === 4) add('All pungs', 3);
    // 3 players play with dots only, so every hand is one suit: no flush there
    if (ctx.players !== 3) {
      if (suits.size === 1 && !honors) add('Pure flush', 7);
      else if (suits.size === 1 && honors) add('Half flush', 3);
    }
    const faan = items.reduce((a, i) => a + i[1], 0);
    return { faan: Math.min(faan, LIMIT), limit: faan >= LIMIT, items };
  }

  const HK = {
    id: 'hk', name: 'Hong Kong', limit: LIMIT,
    // the guide asks for 3 faan, but the owner's house rule (Dec 26 2026) is first to go out wins, no faan required,
    // for 3 and 4 players: faan only set the payout
    minFaan: 0, minFaan3: 0,
    score(ctx) {
      const tiles = ctx.concealed;
      if (!MJ.isComplete(tiles, ctx.melds.length)) return null;
      let best = null;
      for (const d of MJ.decompose(tiles)) {
        if (d.orphans && ctx.melds.length) continue;
        const r = scoreReading(d, ctx);
        if (!best || r.faan > best.faan) best = r;
      }
      return best;
    },
    // the hand's points (faan above the limit pay as the limit)
    points: faan => POINTS[Math.max(0, Math.min(LIMIT, faan))],
    // who pays: off a discard, the discarder pays double the hand's points and the others pay the points;
    // self-drawn, every other player pays double. Returns the change to each seat's score.
    settle(winner, from, faan, n = 4) {
      const p = HK.points(faan), d = new Array(n).fill(0);
      for (let k = 0; k < n; k++) if (k !== winner) { const pay = from < 0 || from === k ? 2 * p : p; d[k] -= pay; d[winner] += pay; }
      return d;
    },
    rules: [
      'First to go out wins, even with no faan (a chicken hand). Faan only decide how much the winner is paid.',
      'Off a discard, the player who threw it pays double the hand\'s points and the others pay the points. Self-drawn, everyone pays double.',
      'The most a hand can be paid is 8 faan (64 points).',
      'With 3 players only the dots suit is used, with the winds, dragons and flowers, so there is no flush.',
    ],
    table: [
      ['Self-drawn', 1], ['No flowers or seasons', 1], ['Dragon pung', '1 each'], ['Seat wind pung', 1], ['Round wind pung', 1],
      ['All chows', 1], ['All pungs', 3], ['Half flush (one suit + honours)', 3], ['Little dragons', 5], ['Pure flush (one suit only)', 7], ['Big dragons', 8],
      ['All honours', 10], ['Small winds', 10], ['Blessing of heaven or earth', 10], ['Thirteen orphans', 13], ['Big winds', 15], ['Nine gates', 15], ['Eighteen arhats (four kongs)', 18],
      ['Points: 1 faan 2, 2 faan 4, 3 faan 8, 4 faan 16, 5 faan 24, 6 faan 32, 7 faan 48, 8 faan or more 64', ''],
    ],
  };
  MJ.styles.hk = HK;
  if (typeof module !== 'undefined' && module.exports) module.exports = HK;
})(typeof window !== 'undefined' ? window : globalThis);

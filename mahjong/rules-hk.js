// Hong Kong style scoring. Each style is its own module: it says what a winning hand is worth (faan),
// turns faan into points, and says who pays. The game itself doesn't know any style's rules.
//
// A style module: { id, name, minFaan, limit, score(ctx), points(faan), settle(winner, from, faan) }
//   ctx = { concealed: tiles in hand including the winning tile, melds: [{t:'pung'|'kong'|'chow', k, concealed}],
//           flowers: [kinds], seatWind 0-3, roundWind 0-3, flowersOn,
//           win: { tile, self, kongDraw, lastTile, robbed, heavenly, earthly } }
//   score -> { faan, limit, items: [[label, faan]] } for the best reading of the hand, or null if it isn't a winning shape
(function (root) {
  const MJ = root.MJ || (typeof require !== 'undefined' ? require('./core.js') : null);
  const LIMIT = 13;
  // half-spicy points: doubles up to 4 faan, then grows by half steps
  const HALF = [1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384];

  function scoreReading(d, ctx) {
    const items = [], lim = [];
    const add = (label, f) => items.push([label, f]);
    const exposed = ctx.melds.some(m => !m.concealed);
    const sets = ctx.melds.map(m => ({ t: m.t === 'chow' ? 'chow' : 'pung', k: m.k, kong: m.t === 'kong', concealed: !!m.concealed }));
    if (!d.orphans) for (const s of d.sets) {
      // a pung finished by someone else's discard counts as exposed
      const byDiscard = !ctx.win.self && s.t === 'pung' && s.k === ctx.win.tile && d.pair !== ctx.win.tile;
      sets.push({ t: s.t, k: s.k, kong: false, concealed: !byDiscard });
    }
    const all = [...ctx.concealed, ...ctx.melds.flatMap(m => m.t === 'chow' ? [m.k, m.k + 1, m.k + 2] : [m.k, m.k, m.k])];
    const suits = new Set(all.filter(MJ.isSuit).map(MJ.suit)), honors = all.some(MJ.isHonor);
    const pungs = sets.filter(s => s.t === 'pung'), chows = sets.filter(s => s.t === 'chow');
    const dragonP = pungs.filter(s => MJ.isDragon(s.k)).length, windP = pungs.filter(s => MJ.isWind(s.k)).length;
    const pair = d.orphans ? -1 : d.pair;

    // limit hands
    if (d.orphans) lim.push('Thirteen orphans');
    if (!d.orphans) {
      if (all.every(MJ.isHonor)) lim.push('All honours');
      if (all.every(MJ.isTerminal)) lim.push('All terminals');
      if (windP === 4) lim.push('Great four winds');
      if (pungs.length === 4 && pungs.every(s => s.concealed)) lim.push('Four concealed pungs');
      if (sets.filter(s => s.kong).length === 4) lim.push('Four kongs');
      if (!exposed && suits.size === 1 && !honors && ctx.melds.length === 0) {
        const c = MJ.counts(ctx.concealed), s0 = [...suits][0] * 9, base = [3, 1, 1, 1, 1, 1, 1, 1, 3];
        let extra = 0, ok = true; for (let i = 0; i < 9; i++) { const x = c[s0 + i] - base[i]; if (x < 0) ok = false; extra += Math.max(0, x); }
        if (ok && extra === 1) lim.push('Nine gates');
      }
    }
    if (ctx.win.heavenly) lim.push('Heavenly hand');
    if (ctx.win.earthly) lim.push('Earthly hand');
    if (lim.length) return { faan: LIMIT, limit: true, items: lim.map(l => [l, LIMIT]) };

    // 3 players play with dots only, so every hand is one suit: no flush bonus there
    if (ctx.players !== 3) {
      if (suits.size === 1 && !honors) add('Full flush', 7);
      else if (suits.size === 1 && honors) add('Half flush', 3);
    }
    if (pungs.length === 4) add('All pungs', 3);
    if (chows.length === 4) add('All chows', 1);
    if (all.every(MJ.isOrphan)) add('Terminals and honours', 1);
    // dragons
    if (dragonP === 3) add('Great three dragons', 8);
    else if (dragonP === 2 && MJ.isDragon(pair)) add('Small three dragons', 5);
    else for (const s of pungs) if (MJ.isDragon(s.k)) add(MJ.name(s.k) + ' pung', 1);
    // winds
    if (windP === 3 && MJ.isWind(pair)) add('Small four winds', 6);
    else {
      if (pungs.some(s => s.k === 27 + ctx.seatWind)) add('Seat wind', 1);
      if (pungs.some(s => s.k === 27 + ctx.roundWind)) add('Round wind', 1);
      // 3 players (Malaysian rule): nobody sits North, so a North pung counts for everyone
      if (ctx.players === 3 && pungs.some(s => s.k === 30)) add('North wind', 1);
    }
    // how it was won
    if (ctx.win.self) add('Self-drawn', 1);
    if (!exposed) add('Concealed hand', 1);
    if (ctx.win.kongDraw) add('Win on a kong tile', 1);
    if (ctx.win.lastTile) add(ctx.win.self ? 'Last tile of the wall' : 'Last discard', 1);
    if (ctx.win.robbed) add('Robbing a kong', 1);
    // flowers and seasons
    if (ctx.flowersOn) {
      if (!ctx.flowers.length) add('No flowers', 1);
      for (const base of [34, 38]) {
        const got = ctx.flowers.filter(f => f >= base && f < base + 4);
        if (got.length === 4) add(base === 34 ? 'All four flowers' : 'All four seasons', 2);
        else {
          if (got.includes(base + ctx.seatWind)) add(base === 34 ? 'Seat flower' : 'Seat season', 1);
          // 3 players: flower 4 and season 4 (North's) count for everyone
          if (ctx.players === 3 && got.includes(base + 3)) add(base === 34 ? 'Flower 4' : 'Season 4', 1);
        }
      }
    }
    let faan = items.reduce((a, i) => a + i[1], 0);
    if (faan >= LIMIT) return { faan: LIMIT, limit: true, items };
    return { faan, limit: false, items };
  }

  const HK = {
    id: 'hk', name: 'Hong Kong', minFaan: 0, limit: LIMIT,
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
    // points for one player paying in full
    points: faan => 2 * HALF[Math.max(0, Math.min(LIMIT, faan))],
    // who pays (half-shooter): off a discard, the discarder pays in full and the other two pay half;
    // self-drawn, all three pay half. Returns the change to each seat's score.
    settle(winner, from, faan, n = 4) {
      const full = HK.points(faan), half = full / 2, d = new Array(n).fill(0);
      for (let k = 0; k < n; k++) if (k !== winner) { const p = from === k ? full : half; d[k] -= p; d[winner] += p; }
      return d;
    },
    rules: [
      'Any complete hand wins, even one with no faan (a chicken hand). First to finish takes the hand; faan only decide how much the winner is paid.',
      'Off a discard, the player who threw it pays in full and the other two pay half. Self-drawn, all three pay half.',
      'Limit hands are worth 13 faan.',
      'With 3 players (Malaysian style) only the dots suit is used, with the winds, dragons and flowers, so there is no flush bonus. There is no North seat: a North pung, flower 4 and season 4 count for everyone.',
    ],
    table: [
      ['Chicken hand (nothing below)', 0],
      ['Self-drawn', 1], ['Concealed hand', 1], ['All chows', 1], ['Dragon pung', '1 each'], ['Seat wind pung', 1], ['Round wind pung', 1],
      ['Seat flower or season', '1 each'], ['No flowers', 1], ['Win on a kong tile', 1], ['Robbing a kong', 1], ['Last tile or last discard', 1],
      ['Terminals and honours', 1], ['All four flowers or seasons', 2], ['All pungs', 3], ['Half flush (one suit + honours)', 3],
      ['Small three dragons', 5], ['Small four winds', 6], ['Full flush (one suit only)', 7], ['Great three dragons', 8],
      ['Limit: thirteen orphans, all honours, all terminals, four concealed pungs, four kongs, nine gates, great four winds, heavenly or earthly hand', 13],
    ],
  };
  MJ.styles.hk = HK;
  if (typeof module !== 'undefined' && module.exports) module.exports = HK;
})(typeof window !== 'undefined' ? window : globalThis);

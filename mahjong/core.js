// Mahjong tile logic shared by every scoring style: the tiles, hand shapes, and how far a hand is from winning.
// Tiles are kinds (numbers), not physical tiles:
//   0-8 characters 1-9, 9-17 dots 1-9, 18-26 bamboo 1-9, 27-30 winds E S W N, 31-33 dragons red, green, white,
//   34-37 flowers 1-4, 38-41 seasons 1-4.
(function (root) {
  const MJ = {};
  const SUITS = ['m', 'p', 's'];
  MJ.isSuit = k => k < 27;
  MJ.suit = k => k < 27 ? (k / 9 | 0) : k < 34 ? 3 : 4;      // 0 characters, 1 dots, 2 bamboo, 3 honours, 4 flowers
  MJ.num = k => k < 27 ? k % 9 + 1 : k < 31 ? k - 26 : k < 34 ? k - 30 : (k - 34) % 4 + 1;
  MJ.isHonor = k => k >= 27 && k < 34;
  MJ.isWind = k => k >= 27 && k < 31;
  MJ.isDragon = k => k >= 31 && k < 34;
  MJ.isFlower = k => k >= 34;
  MJ.isTerminal = k => k < 27 && (k % 9 === 0 || k % 9 === 8);
  MJ.isOrphan = k => MJ.isTerminal(k) || MJ.isHonor(k);
  const WIND = ['East', 'South', 'West', 'North'], DRAGON = ['Red', 'Green', 'White'], SUITNAME = ['Characters', 'Dots', 'Bamboo'];
  MJ.WIND = WIND;
  MJ.name = k => k < 27 ? `${MJ.num(k)} ${SUITNAME[MJ.suit(k)]}` : k < 31 ? WIND[k - 27] + ' wind' : k < 34 ? DRAGON[k - 31] + ' dragon' : k < 38 ? 'Flower ' + (k - 33) : 'Season ' + (k - 37);
  MJ.ORPHANS = [0, 8, 9, 17, 18, 26, 27, 28, 29, 30, 31, 32, 33];

  // a fresh shuffled wall: four of each tile, plus the eight flowers and seasons if they're in play.
  // suits: which suits to use (0 characters, 1 dots, 2 bamboo); 3-player games use dots only
  MJ.wall = (flowers, rnd = Math.random, suits = null) => {
    const w = [];
    for (let k = 0; k < 34; k++) if (k >= 27 || !suits || suits.includes(MJ.suit(k))) for (let i = 0; i < 4; i++) w.push(k);
    if (flowers) for (let k = 34; k < 42; k++) w.push(k);
    for (let i = w.length - 1; i > 0; i--) { const j = rnd() * (i + 1) | 0; [w[i], w[j]] = [w[j], w[i]]; }
    return w;
  };
  MJ.counts = tiles => { const c = new Array(34).fill(0); for (const k of tiles) if (k < 34) c[k]++; return c; };
  MJ.sort = tiles => tiles.slice().sort((a, b) => a - b);

  // ---------- shanten: how many tiles away from ready (0 = one tile from winning, -1 = a winning hand) ----------
  // Per suit, every useful split into sets (m) and partial sets (t), keeping only the ones nothing else beats.
  const memo = new Map();
  function prune(list) {
    const out = [];
    for (const a of list) if (!list.some(b => b !== a && b[0] >= a[0] && b[1] >= a[1] && (b[0] > a[0] || b[1] > a[1]))) if (!out.some(b => b[0] === a[0] && b[1] === a[1])) out.push(a);
    return out;
  }
  function suitOpts(c) {   // c: 9 counts
    const key = c.join('');
    if (memo.has(key)) return memo.get(key);
    let i = 0; while (i < 9 && !c[i]) i++;
    let res;
    if (i === 9) res = [[0, 0]];
    else {
      const all = [];
      const sub = (f, dm, dt) => { f(-1); for (const [m, t] of suitOpts(c)) all.push([m + dm, t + dt]); f(1); };
      sub(s => { c[i] += s; }, 0, 0);                                                            // leave this tile alone
      if (c[i] >= 3) sub(s => { c[i] += 3 * s; }, 1, 0);                                          // pung
      if (i <= 6 && c[i + 1] && c[i + 2]) sub(s => { c[i] += s; c[i + 1] += s; c[i + 2] += s; }, 1, 0);   // chow
      if (c[i] >= 2) sub(s => { c[i] += 2 * s; }, 0, 1);                                          // pair as a partial set
      if (i <= 7 && c[i + 1]) sub(s => { c[i] += s; c[i + 1] += s; }, 0, 1);                      // two in a row
      if (i <= 6 && c[i + 2]) sub(s => { c[i] += s; c[i + 2] += s; }, 0, 1);                      // gap
      res = prune(all);
    }
    memo.set(key, res);
    return res;
  }
  function regularShanten(c, melds) {
    let best = 8;
    const groups = () => {
      const g = [0, 1, 2].map(s => suitOpts(c.slice(s * 9, s * 9 + 9)));
      let hm = 0, ht = 0; for (let k = 27; k < 34; k++) { if (c[k] >= 3) hm++; else if (c[k] === 2) ht++; }
      g.push([[hm, ht]]);
      return g;
    };
    const evalPair = pair => {
      let acc = [[0, 0]];
      for (const g of groups()) { const nx = []; for (const a of acc) for (const b of g) nx.push([a[0] + b[0], a[1] + b[1]]); acc = prune(nx); }
      for (const [m0, t0] of acc) { const m = m0 + melds, t = Math.min(t0, 4 - m); const s = 8 - 2 * m - Math.max(0, t) - pair; if (s < best) best = s; }
    };
    evalPair(0);
    for (let k = 0; k < 34; k++) if (c[k] >= 2) { c[k] -= 2; evalPair(1); c[k] += 2; }
    return best;
  }
  function orphansShanten(c) {
    let kinds = 0, pair = 0; for (const k of MJ.ORPHANS) if (c[k]) { kinds++; if (c[k] >= 2) pair = 1; }
    return 13 - kinds - pair;
  }
  // tiles: concealed tiles (no flowers); melds: how many sets are already declared
  MJ.shanten = (tiles, melds = 0) => {
    const c = MJ.counts(tiles);
    let s = regularShanten(c, melds);
    if (melds === 0 && tiles.length >= 13) s = Math.min(s, orphansShanten(c));
    return s;
  };
  MJ.isComplete = (tiles, melds = 0) => tiles.length % 3 === 2 && MJ.shanten(tiles, melds) === -1;
  // tiles that would complete a hand of 3n+1 tiles
  MJ.waits = (tiles, melds = 0) => { const out = []; for (let k = 0; k < 34; k++) if (MJ.isComplete([...tiles, k], melds)) out.push(k); return out; };

  // ---------- every way to read a complete hand as sets and a pair ----------
  // returns [{pair, sets:[{t:'pung'|'chow', k}]}] and, for thirteen orphans, [{orphans:true}]
  MJ.decompose = tiles => {
    const c = MJ.counts(tiles), out = [];
    const need = (tiles.length - 2) / 3;
    const walk = (sets) => {
      let i = 0; while (i < 34 && !c[i]) i++;
      if (i === 34) { if (sets.length === need) out.push(sets.slice()); return; }
      if (c[i] >= 3) { c[i] -= 3; sets.push({ t: 'pung', k: i }); walk(sets); sets.pop(); c[i] += 3; }
      if (i < 27 && i % 9 <= 6 && c[i + 1] && c[i + 2]) { c[i]--; c[i + 1]--; c[i + 2]--; sets.push({ t: 'chow', k: i }); walk(sets); sets.pop(); c[i]++; c[i + 1]++; c[i + 2]++; }
    };
    const res = [];
    for (let p = 0; p < 34; p++) if (c[p] >= 2) { c[p] -= 2; out.length = 0; walk([]); for (const s of out) res.push({ pair: p, sets: s }); c[p] += 2; }
    if (tiles.length === 14 && orphansShanten(MJ.counts(tiles)) === -1) res.push({ orphans: true });
    return res;
  };

  MJ.styles = MJ.styles || {};
  root.MJ = MJ;
  if (typeof module !== 'undefined' && module.exports) module.exports = MJ;
})(typeof window !== 'undefined' ? window : globalThis);

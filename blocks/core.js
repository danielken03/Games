// The block puzzle's pieces and boards, shared by the page and tools/test_blocks.js (works in node too).
//
// A board is made backwards: every piece is laid down at random first, and whatever squares are left over become
// the X's. So every board has at least one answer (the one it was made from), and usually many more.
// The same seed gives the same board on every device (whole-number maths only), so online players race on one board.
(function (root) {
  const shape = (...rows) => { const out = []; rows.forEach((s, r) => [...s].forEach((ch, c) => { if (ch === '#') out.push([r, c]); })); return out; };
  const P = {
    dot: shape('#'), two: shape('##'), three: shape('###'), corner: shape('##', '#.'),
    bar: shape('####'), square: shape('##', '##'), tee: shape('###', '.#.'), ell: shape('###', '#..'), zig: shape('##.', '.##'),
    // 9x9 only
    boot: shape('###.', '####'),          // a 2x3 block with one more on the end
    stairs: shape('#..', '##.', '.##'),   // W
    cup: shape('#.#', '###'),             // U
    plus: shape('.#.', '###', '.#.'),
    bigcorner: shape('#..', '#..', '###'),
    bigtee: shape('###', '.#.', '.#.'),
    flag: shape('##', '##', '#.'),
    hook: shape('####', '#...'),
  };
  const SIZES = {
    6: { n: 6, x: 7, set: ['bar', 'square', 'tee', 'ell', 'zig', 'three', 'corner', 'two', 'dot'] },
    9: { n: 9, x: 14, set: ['boot', 'stairs', 'cup', 'plus', 'bigcorner', 'bigtee', 'flag', 'hook', 'square', 'tee', 'ell', 'zig', 'three', 'corner', 'two', 'dot'] },
  };
  const norm = cs => { const r0 = Math.min(...cs.map(c => c[0])), c0 = Math.min(...cs.map(c => c[1])); return cs.map(([r, c]) => [r - r0, c - c0]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); };
  const rot = cs => norm(cs.map(([r, c]) => [c, -r])), flip = cs => norm(cs.map(([r, c]) => [r, -c]));
  // a piece turned t quarter turns clockwise, mirrored first when t is 4 or more
  const turn = (name, t) => { let s = norm(P[name]); if (t >= 4) s = flip(s); for (let i = 0; i < t % 4; i++) s = rot(s); return s; };
  // every different way each piece can lie: [{t, cells}]
  const WAYS = {};
  for (const k in P) { const seen = new Set(); WAYS[k] = []; for (let t = 0; t < 8; t++) { const cells = turn(k, t), id = JSON.stringify(cells); if (!seen.has(id)) { seen.add(id); WAYS[k].push({ t, cells }); } } }
  const canFlip = k => WAYS[k].some(w => w.t >= 4);

  // mulberry32: the same numbers from the same seed everywhere
  const rng = a => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return (t ^ (t >>> 14)) >>> 0; };
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };

  // every place a piece could go on an empty board of side n: lists of squares (row * n + col), with how it lies
  const SPOTS = {};
  const spots = (n, k) => SPOTS[n + k] || (SPOTS[n + k] = WAYS[k].flatMap(({ t, cells }) => {
    const h = Math.max(...cells.map(c => c[0])), w = Math.max(...cells.map(c => c[1])), out = [];
    for (let r = 0; r + h < n; r++) for (let c = 0; c + w < n; c++) out.push({ t, r, c, sq: cells.map(([a, b]) => (r + a) * n + c + b) });
    return out; }));

  const TRIES = 3, PICK = 6;
  // how much of a piece's outline is against a wall or another piece
  function snug(n, full, sq) { let s = 0; for (const q of sq) { const r = q / n | 0, c = q % n;
    s += (r === 0 || full[q - n]) + (r === n - 1 || full[q + n]) + (c === 0 || full[q - 1]) + (c === n - 1 || full[q + 1]); } return s; }

  // make(9, 'any text') -> {n, x: [squares with an X], answer: [{k, t, r, c}] in the set's order}
  // Of a few boards, it keeps the one whose X's are the most spread out.
  function make(size, seed) {
    const rnd = rng(hash(size + '|' + seed)); let best = null, bt = 1e9;
    for (let i = 0; i < PICK; i++) { const b = one(size, rnd), t = touching(b); if (t < bt) { bt = t; best = b; } }
    return best;
  }
  const touching = ({ n, x }) => x.reduce((s, q) => s + ((q % n < n - 1 && x.includes(q + 1)) ? 1 : 0) + (x.includes(q + n) ? 1 : 0), 0);
  function one(size, rnd) {
    const S = SIZES[size], n = S.n;
    for (;;) {   // the set is largest first, so a dead end is rare; when one comes up, start again
      const full = new Uint8Array(n * n), answer = [];
      for (const k of S.set) {
        const open = spots(n, k).filter(p => p.sq.every(q => !full[q]));
        if (!open.length) break;
        // of a few random places, mostly take the snuggest (touching walls and other pieces), or the X's would pile up in the corners
        let p = open[rnd() % open.length];
        for (let i = 0; i < TRIES; i++) { const q = open[rnd() % open.length]; if (snug(n, full, q.sq) > snug(n, full, p.sq)) p = q; }
        for (const q of p.sq) full[q] = 1;
        answer.push({ k, t: p.t, r: p.r, c: p.c });
      }
      if (answer.length < S.set.length) continue;
      const x = []; full.forEach((v, q) => { if (!v) x.push(q); });
      return { n, x, answer };
    }
  }
  // is the board finished? placed = [{k, t, r, c}]: each piece once, nothing overlapping, off the board or on an X
  function solved(size, x, placed) {
    const S = SIZES[size], n = S.n, full = new Uint8Array(n * n); for (const q of x) full[q] = 1;
    if (placed.length !== S.set.length || new Set(placed.map(p => p.k)).size !== S.set.length) return false;
    for (const p of placed) { if (!S.set.includes(p.k)) return false;
      for (const [a, b] of turn(p.k, p.t)) { const r = p.r + a, c = p.c + b; if (r < 0 || c < 0 || r >= n || c >= n || full[r * n + c]) return false; full[r * n + c] = 1; } }
    return full.every(Boolean);
  }
  const api = { P, SIZES, turn, canFlip, make, solved };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Blocks = api;
})(this);

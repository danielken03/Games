// Chinese Checkers: the board, the rules and the bots. Works in the browser (window.CC) and in node (tests).
// The star board has 121 holes: a hexagon of 61 with a 10-hole corner on each side. Holes use axial
// coordinates (q, r) with s = -q - r; the star is every point where q, r, s are all >= -4, or all <= 4.
(function (root) {
  const CC = {};
  const HOLES = [], AT = new Map();
  for (let r = -8; r <= 8; r++) for (let q = -8; q <= 8; q++) {
    const s = -q - r;
    if ((q >= -4 && r >= -4 && s >= -4) || (q <= 4 && r <= 4 && s <= 4)) {
      AT.set(q + ',' + r, HOLES.length);
      HOLES.push({ q, r, s, x: q + r / 2, y: r * Math.sqrt(3) / 2 });
    }
  }
  const N = HOLES.length; // 121
  const DIRS = [[1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1]];
  const at = (q, r) => { const i = AT.get(q + ',' + r); return i === undefined ? -1 : i; };
  // NB[i][d]: the next hole in direction d (or -1); JUMP[i][d]: the hole two along (or -1)
  const NB = HOLES.map(h => DIRS.map(([dq, dr]) => at(h.q + dq, h.r + dr)));
  const JUMP = HOLES.map(h => DIRS.map(([dq, dr]) => at(h.q + 2 * dq, h.r + 2 * dr)));

  // the six corners, ordered clockwise on screen starting at the bottom one
  const raw = [h => h.q > 4, h => h.r > 4, h => h.s > 4, h => h.q < -4, h => h.r < -4, h => h.s < -4].map(f => {
    const ids = []; HOLES.forEach((h, i) => { if (f(h)) ids.push(i); });
    const cx = ids.reduce((a, i) => a + HOLES[i].x, 0) / ids.length, cy = ids.reduce((a, i) => a + HOLES[i].y, 0) / ids.length;
    let ang = Math.atan2(cy, cx) * 180 / Math.PI - 90; ang = ((Math.round(ang) % 360) + 360) % 360;
    return { ids, ang };
  }).sort((a, b) => a.ang - b.ang);
  const CORNERS = raw.map(c => c.ids), ANGLE = raw.map(c => c.ang); // ANGLE[0] is 0 (bottom); then 60, 120... clockwise
  const CORNER_OF = new Int8Array(N).fill(-1); CORNERS.forEach((ids, c) => ids.forEach(i => { CORNER_OF[i] = c; }));
  const OPP = c => (c + 3) % 6;
  // which corners are used for each number of players (opposite pairs where possible)
  const LAYOUT = { 2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5] };
  // DIST[c][i]: single steps from hole i to the far tip of corner c
  const DIST = CORNERS.map(ids => {
    const tip = ids.reduce((b, i) => (Math.abs(HOLES[i].q) + Math.abs(HOLES[i].r) + Math.abs(HOLES[i].s) > Math.abs(HOLES[b].q) + Math.abs(HOLES[b].r) + Math.abs(HOLES[b].s) ? i : b), ids[0]);
    const d = new Int16Array(N).fill(99); d[tip] = 0; const qu = [tip];
    while (qu.length) { const i = qu.shift(); for (const j of NB[i]) if (j >= 0 && d[j] > d[i] + 1) { d[j] = d[i] + 1; qu.push(j); } }
    return d;
  });
  const BEST = CORNERS.map((ids, c) => ids.reduce((a, i) => a + DIST[c][i], 0)); // a full corner (20)

  // every hole a marble at i can reach: one step to an empty neighbour, or a chain of hops over single marbles.
  // returns Map dest -> previous hole on the way (so the path can be rebuilt)
  function moves(board, i) {
    const out = new Map(), me = board[i];
    for (let d = 0; d < 6; d++) { const j = NB[i][d]; if (j >= 0 && board[j] < 0) out.set(j, i); }
    board[i] = -1; // the marble has left its hole while it hops
    const seen = new Set([i]), qu = [i];
    while (qu.length) {
      const k = qu.shift();
      for (let d = 0; d < 6; d++) {
        const over = NB[k][d], to = JUMP[k][d];
        if (over < 0 || to < 0 || board[over] < 0 || board[to] >= 0 || seen.has(to)) continue;
        seen.add(to); qu.push(to); if (!out.has(to)) out.set(to, k);
      }
    }
    board[i] = me; out.delete(i);
    return out;
  }
  // the holes a move passes through, start to finish
  function path(board, from, to) {
    const m = moves(board, from); if (!m.has(to)) return null;
    const p = [to]; let k = to, guard = 0;
    while (k !== from && guard++ < 200) { k = m.get(k); p.push(k); }
    return p.reverse();
  }

  // ---------- a game ----------
  // seats: [{name, ...}]; each seat gets a corner from LAYOUT and races to the opposite corner
  function newBoard(n) {
    const b = new Int8Array(N).fill(-1);
    LAYOUT[n].forEach((c, k) => CORNERS[c].forEach(i => { b[i] = k; }));
    return b;
  }
  const homeOf = (n, k) => LAYOUT[n][k], targetOf = (n, k) => OPP(LAYOUT[n][k]);
  // a seat has won once its target corner is full and at least one marble there is its own
  // (so another player can't block a corner by leaving marbles in it)
  function won(board, n, k) {
    const ids = CORNERS[targetOf(n, k)]; let mine = false;
    for (const i of ids) { if (board[i] < 0) return false; if (board[i] === k) mine = true; }
    return mine;
  }
  const inTarget = (board, n, k) => CORNERS[targetOf(n, k)].reduce((a, i) => a + (board[i] === k ? 1 : 0), 0);
  function allMoves(board, k) {
    const out = [];
    for (let i = 0; i < N; i++) if (board[i] === k) for (const to of moves(board, i).keys()) out.push([i, to]);
    return out;
  }

  // ---------- bots ----------
  // A position is scored by how far the seat's marbles still have to go (single steps to the far tip of
  // the target corner), plus a little extra for the marble furthest behind, so nobody gets left at home.
  function score(board, n, k, w) {
    const D = DIST[targetOf(n, k)]; let sum = 0, mx = 0;
    for (let i = 0; i < N; i++) if (board[i] === k) { const d = D[i]; sum += d; if (d > mx) mx = d; }
    return sum + w * mx;
  }
  const LV = {
    easy: { w: 0, noise: 5, look: 0, slip: 0.25 },
    normal: { w: 0.6, noise: 0.8, look: 0, slip: 0 },
    hard: { w: 0.9, noise: 0.15, look: 1, slip: 0 },
  };
  // last: the bot's own previous move [from, to], so it doesn't shuffle back and forth
  function botMove(board, n, k, lvl, last, rnd) {
    rnd = rnd || Math.random; const L = LV[lvl] || LV.normal;
    const ms = allMoves(board, k); if (!ms.length) return null;
    if (L.slip && rnd() < L.slip) {
      // Easy sometimes just moves something forward-ish without thinking
      const D = DIST[targetOf(n, k)], fw = ms.filter(([a, b]) => D[b] <= D[a]);
      const pool = fw.length ? fw : ms; return pool[rnd() * pool.length | 0];
    }
    const base = score(board, n, k, L.w), D = DIST[targetOf(n, k)];
    let best = null, bv = -1e9;
    for (const [a, b] of ms) {
      board[b] = k; board[a] = -1;
      let v = base - score(board, n, k, L.w);
      if (won(board, n, k)) v += 1000;
      else if (L.look) {
        // and the best follow-up move from there (opponents ignored)
        let f = 0; const s1 = score(board, n, k, L.w);
        for (const [c, d] of allMoves(board, k)) { board[d] = k; board[c] = -1; const g = s1 - score(board, n, k, L.w) + (won(board, n, k) ? 500 : 0); if (g > f) f = g; board[c] = k; board[d] = -1; }
        v += 0.6 * f;
      }
      board[a] = k; board[b] = -1;
      if (last && last[0] === b && last[1] === a) v -= 3;            // undoing its own last move
      if (CORNER_OF[a] === targetOf(n, k) && CORNER_OF[b] !== targetOf(n, k)) v -= 4; // leaving the target corner
      if (D[b] > D[a]) v -= 0.3;                                     // a step backwards is a last resort
      v += rnd() * L.noise;
      if (v > bv) { bv = v; best = [a, b]; }
    }
    return best;
  }

  Object.assign(CC, { HOLES, N, NB, JUMP, CORNERS, ANGLE, CORNER_OF, LAYOUT, DIST, BEST, OPP, moves, path, newBoard, homeOf, targetOf, won, inTarget, allMoves, score, botMove, LV });
  if (typeof module !== 'undefined' && module.exports) module.exports = CC; else root.CC = CC;
})(typeof window !== 'undefined' ? window : globalThis);

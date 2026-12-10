// Tile faces, drawn as SVG. Original artwork: ivory tiles, characters with a red 萬, dots, bamboo sticks,
// winds, dragons, flowers and seasons. MJ.tileHTML(kind, cls) gives a tile; kind -1 is a face-down tile.
(function (root) {
  const MJ = root.MJ;
  const G = '#1f7a46', R = '#b3202a', B = '#1d4e9e', K = '#1b1b1b';
  const NUM = '一二三四五六七八九';
  const cj = (x, y, size, fill, ch, extra = '') => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="middle" class="cj"${extra}>${ch}</text>`;
  const dot = (x, y, r, c) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/><circle cx="${x}" cy="${y}" r="${r * .62}" fill="#fbf7ec"/><circle cx="${x}" cy="${y}" r="${r * .32}" fill="${c}"/>`;
  const DOTS = {
    1: [[15, 20, 9.5, 'x']],
    2: [[15, 11, 5.5, G], [15, 29, 5.5, B]],
    3: [[7.5, 8.5, 4.4, B], [15, 20, 4.4, R], [22.5, 31.5, 4.4, G]],
    4: [[9, 11.5, 4.8, B], [21, 11.5, 4.8, G], [9, 28.5, 4.8, G], [21, 28.5, 4.8, B]],
    5: [[8, 9, 4.3, B], [22, 9, 4.3, G], [15, 20, 4.3, R], [8, 31, 4.3, G], [22, 31, 4.3, B]],
    6: [[9, 8.5, 4.2, G], [21, 8.5, 4.2, G], [9, 20, 4.2, R], [21, 20, 4.2, R], [9, 31.5, 4.2, R], [21, 31.5, 4.2, R]],
    7: [[6.5, 6.5, 3.5, G], [15, 10, 3.5, G], [23.5, 13.5, 3.5, G], [9.5, 24, 3.6, R], [20.5, 24, 3.6, R], [9.5, 33, 3.6, R], [20.5, 33, 3.6, R]],
    8: [[9, 6.5, 3.6, B], [21, 6.5, 3.6, B], [9, 15.2, 3.6, B], [21, 15.2, 3.6, B], [9, 24.6, 3.6, B], [21, 24.6, 3.6, B], [9, 33.4, 3.6, B], [21, 33.4, 3.6, B]],
    9: [[6.5, 8, 3.6, B], [15, 8, 3.6, B], [23.5, 8, 3.6, B], [6.5, 20, 3.6, R], [15, 20, 3.6, R], [23.5, 20, 3.6, R], [6.5, 32, 3.6, G], [15, 32, 3.6, G], [23.5, 32, 3.6, G]],
  };
  const stick = (x, y, c, h = 10) => `<rect x="${x - 1.9}" y="${y - h / 2}" width="3.8" height="${h}" rx="1.9" fill="${c}"/><rect x="${x - 2.3}" y="${y - .6}" width="4.6" height="1.2" rx=".6" fill="${c}"/><rect x="${x - .5}" y="${y - h / 2 + 1.2}" width="1" height="${h - 2.4}" rx=".5" fill="#fbf7ec" opacity=".45"/>`;
  const STICKS = {
    2: [[15, 11, G], [15, 29, B]],
    3: [[15, 11, G], [9, 29, B], [21, 29, B]],
    4: [[9, 11, B], [21, 11, G], [9, 29, G], [21, 29, B]],
    5: [[8, 11, G], [22, 11, B], [15, 20, R], [8, 29, B], [22, 29, G]],
    6: [[7, 11, G], [15, 11, G], [23, 11, G], [7, 29, B], [15, 29, B], [23, 29, B]],
    7: [[15, 7, R, 9], [7, 20, G, 9], [15, 20, G, 9], [23, 20, G, 9], [7, 32, G, 9], [15, 32, G, 9], [23, 32, G, 9]],
    8: [[6, 11, G], [12, 11, G], [18, 11, G], [24, 11, G], [6, 29, B], [12, 29, B], [18, 29, B], [24, 29, B]],
    9: [[7, 8, G, 9], [15, 8, R, 9], [23, 8, B, 9], [7, 20, G, 9], [15, 20, R, 9], [23, 20, B, 9], [7, 32, G, 9], [15, 32, R, 9], [23, 32, B, 9]],
  };
  // one of bamboo: a little sparrow on a stalk
  const BIRD = `<path d="M15 34 L15 25" stroke="${G}" stroke-width="2.4" stroke-linecap="round"/><path d="M15 29 q5 -2 7 -6" stroke="${G}" stroke-width="1.6" fill="none" stroke-linecap="round"/>`
    + `<ellipse cx="14" cy="18" rx="7.5" ry="5.6" fill="${G}"/><path d="M7.5 17 L2.5 12 L4.5 19 Z" fill="${B}"/><circle cx="20.5" cy="13" r="3.6" fill="${R}"/><path d="M23.6 12.4 L27 13.4 L23.6 14.4 Z" fill="#e8a317"/><circle cx="21.3" cy="12.3" r=".9" fill="#fbf7ec"/><path d="M10 18 q4 3 8 -1" stroke="#fbf7ec" stroke-width="1" fill="none" opacity=".6"/>`;
  function face(k) {
    if (k < 9) return cj(15, 17.5, 15, K, NUM[k]) + cj(15, 36.5, 17, R, '萬') + `<text x="2.5" y="7" font-size="6" fill="${K}" font-weight="700" font-family="Inter,Arial,sans-serif">${k + 1}</text>`;
    if (k < 18) { const n = k - 8; if (n === 1) return `<circle cx="15" cy="20" r="11" fill="${G}"/><circle cx="15" cy="20" r="8.2" fill="#fbf7ec"/><circle cx="15" cy="20" r="6.3" fill="${R}"/><circle cx="15" cy="20" r="3.6" fill="#fbf7ec"/><circle cx="15" cy="20" r="2" fill="${B}"/>`;
      return DOTS[n].map(([x, y, r, c]) => dot(x, y, r, c)).join(''); }
    if (k < 27) { const n = k - 17; if (n === 1) return BIRD; return STICKS[n].map(([x, y, c, h]) => stick(x, y, c, h)).join(''); }
    if (k < 31) return cj(15, 27, 21, K, '東南西北'[k - 27]) + `<text x="27.5" y="7" font-size="6" fill="${R}" font-weight="700" text-anchor="end" font-family="Inter,Arial,sans-serif">${'ESWN'[k - 27]}</text>`;
    if (k === 31) return cj(15, 28, 23, R, '中');
    if (k === 32) return cj(15, 28, 22, G, '發');
    if (k === 33) return `<rect x="5" y="5" width="20" height="30" rx="2" fill="none" stroke="${B}" stroke-width="2.4"/><rect x="8.5" y="8.5" width="13" height="23" rx="1" fill="none" stroke="${B}" stroke-width="1"/>`;
    const n = (k - 34) % 4, flower = k < 38;
    return cj(15, 28, 18, flower ? G : B, (flower ? '梅蘭菊竹' : '春夏秋冬')[n]) + `<text x="2.5" y="8" font-size="7" fill="${R}" font-weight="800" font-family="Inter,Arial,sans-serif">${n + 1}</text>`
      + `<circle cx="25" cy="34" r="2.2" fill="${flower ? R : '#e8a317'}"/>`;
  }
  const cache = {};
  MJ.tileSVG = k => cache[k] || (cache[k] = `<svg viewBox="0 0 30 40" aria-hidden="true">${face(k)}</svg>`);
  MJ.tileHTML = (k, cls = '', attrs = '') => k < 0
    ? `<span class="tile back ${cls}" ${attrs}></span>`
    : `<span class="tile ${cls}" data-k="${k}" title="${MJ.name(k)}" ${attrs}>${MJ.tileSVG(k)}</span>`;
})(window);

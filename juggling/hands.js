// Draws one of Juggling's hands (the right one; the page flips it for the left).
// Hands.draw(c, kind, k, front, skin)
//   c      a canvas context already moved to the palm and scaled so the hand is about 0.35 wide (y goes down)
//   kind   'balls' (palm up), 'clubs' (wraps round the handle) or 'rings' (turned on its side, palm in)
//   k      0 open ... 1 closed     front  true = only the parts that go over what it holds
//   skin   'classic' (free), 'robot', 'bear' (UNLOCK.jughand in /ach.js)
(function () {
  const SKINS = {
    classic: { O: '#5d3520', S: '#dda377', L: '#f0c19a', D: '#b97c52', H: '#c98d62' },
    robot: { O: '#1f2833', S: '#aebbc8', L: '#e6eef5', D: '#6c7d8f', H: '#2c3a4a', J: '#56677a', G: '#4fe3ff' },
    bear: { O: '#2c180d', S: '#85512f', L: '#a56c43', D: '#5f3820', H: '#3b2318', C: '#f0e4cd' }
  };
  const lerp = (a, b, u) => a + (b - a) * u, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ease = u => u * u * (3 - 2 * u);
  function draw(c, kind, k, front, skin) {
    const P = SKINS[skin] || SKINS.classic, { O, S, L, D } = P, robot = !!P.J, bear = !!P.C;
    const grips = kind !== 'balls', g = grips ? ease(clamp(k, 0, 1)) : 0, kb = grips ? 0 : k;
    const mix = (a, b) => a.map((q, i) => [lerp(q[0], b[i][0], g), lerp(q[1], b[i][1], g)]);
    const line = (pts, w, col) => { c.beginPath(); c.moveTo(...pts[0]); pts.slice(1).forEach(q => c.lineTo(...q)); c.lineWidth = w; c.strokeStyle = col; c.stroke(); };
    const dot = (x, y, rx, ry, a, col, edge) => { c.beginPath(); c.ellipse(x, y, rx, ry, a, 0, 7); c.fillStyle = col; c.fill(); if (edge) { c.lineWidth = .009; c.strokeStyle = edge; c.stroke(); } };
    c.lineCap = c.lineJoin = 'round';
    // a robot's joint and rubber fingertip, or a bear's pad and claw, on a finger that runs A, M, T
    function tip([, M, T], r = 1) {
      let dx = T[0] - M[0], dy = T[1] - M[1]; const n = Math.hypot(dx, dy) || 1; dx /= n; dy /= n;
      if (robot) { line([[T[0] - dx * .012, T[1] - dy * .012], T], .052 * r, P.H); dot(T[0], T[1], .012, .012, 0, P.G); dot(M[0], M[1], .034 * r, .034 * r, 0, P.J, O); dot(M[0], M[1], .011, .011, 0, L); }
      if (bear) {
        const x = T[0] + dx * .03, y = T[1] + dy * .03; c.beginPath(); c.moveTo(x - dy * .024, y + dx * .024); c.quadraticCurveTo(x + dx * .05 - dy * .012, y + dy * .05 + dx * .012, x + dx * .07, y + dy * .07); c.quadraticCurveTo(x + dx * .03 + dy * .02, y + dy * .03 - dx * .02, x + dy * .024, y - dx * .024); c.closePath();
        c.fillStyle = P.C; c.fill(); c.lineWidth = .01; c.strokeStyle = O; c.stroke(); dot(T[0], T[1], .03, .034, 0, P.H);
      }
    }
    const W = robot ? .068 : bear ? .094 : .076, E = W + .024;   // finger widths
    const stub = ([A, M, T]) => bear ? [A, [lerp(A[0], M[0], .8), lerp(A[1], M[1], .8)], [lerp(A[0], T[0], .8), lerp(A[1], T[1], .8)]] : [A, M, T];   // a bear's are shorter

    // pinky to index: [x, length, lean, height in the grip, reach of the tip in the grip]
    const fingers = () => [[-.135, .165, -.2, .125, .02], [-.048, .225, -.06, .046, .045], [.042, .24, .05, -.035, .055], [.128, .205, .17, -.113, .04]].forEach(([x, l, a, gy, gx]) => {
      const dx = Math.sin(a), dy = -Math.cos(a), m = l * .6 * (1 - .2 * kb), t = l * .45 * (1 - 1.15 * kb), mx = x + dx * m, my = -.09 + dy * m;
      let f = mix([[x, -.09], [mx, my], [mx + dx * t - .012 * kb, my + dy * t]], [[-.145, gy + .012], [-.07, gy - .008], [gx, gy + .012]]); if (g < .5) f = stub(f);
      const [, M, T] = f; line(f, E, O); line(f, W, S);
      if (robot || bear) { if (robot) line([M, T], .022, L); tip(f); return; }
      line([M, T], .04 + .02 * kb, L);
      if (g < .5) line([[M[0] - .022, M[1] + .012], [M[0] + .022, M[1] + .012]], .01, D);
      else { line([[M[0] - .012, M[1] - .022], [M[0] - .016, M[1] + .022]], .01, D); dot(T[0] + .008, T[1], .021, .017, 0, '#fbe3cf', D); }
    });
    const thumb = mix([[.13, .1], [.215, .02], [.235 - .045 * kb, -.085 + .01 * kb]], [[.135, .1], [.158, -.045], [.05, -.168]]);
    const sideThumb = () => {
      const t = mix([[-.04, .1], [-.125, .0], [-.165, -.125]], [[-.04, .1], [-.115, -.01], [-.1, -.15]]);
      line(t, E + .005, O); line(t, W + .004, S); line([[-.04, .1], [.005, .165]], W + .002, S);
      if (robot || bear) { if (robot) line([[lerp(t[1][0], t[2][0], .3), lerp(t[1][1], t[2][1], .3)], t[2]], .022, L); tip(t, 1.08); return; }
      line([[lerp(t[1][0], t[2][0], .3) - .008, lerp(t[1][1], t[2][1], .3)], [t[2][0] - .008, t[2][1]]], .03, L); dot(t[2][0] + .004, t[2][1] - .012, .02, .026, .1, '#fbe3cf', D);
    };
    if (kind === 'rings' && front) { sideThumb(); return; }
    if (front) {
      if (g >= .5) fingers();   // wrap around the handle
      line(thumb.slice(1), E, O); line(thumb, W, S);
      if (robot || bear) { if (robot) line(thumb.slice(1), .022, L); tip(thumb); return; }
      line(grips ? [[lerp(thumb[1][0], thumb[2][0], .25), lerp(thumb[1][1], thumb[2][1], .25)], thumb[2]] : [[.222, .0], [.23 - .045 * k, -.07]], .03, L); return;
    }

    // the arm runs off the bottom of the screen
    const shape = (pts, fill, edge) => { c.beginPath(); pts.forEach((q, i) => q.length > 2 ? c.quadraticCurveTo(...q) : i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath(); c.fillStyle = fill; c.fill(); c.lineWidth = .024; c.strokeStyle = edge; c.stroke(); };
    if (bear) {
      shape([[-.115, .14], [-.15, .3], [-.13, .36], [-.175, .5], [-.15, .57], [-.19, .75], [-.14, 3], [.82, 3], [.27, .75], [.28, .6], [.225, .54], [.235, .4], [.175, .34], [.13, .14]], S, O);
      for (const [x, y] of [[-.06, .34], [.05, .4], [.14, .5], [-.08, .55], [.03, .62], [.17, .7], [-.04, .78], [.09, .85]]) line([[x - .022, y - .03], [x, y], [x + .022, y - .03]], .014, D);
    } else {
      shape([[-.1, .16], [-.06, 3], [.62, 3], [.11, .16]], robot ? P.J : S, O);
      if (robot) for (const y of [.24, .31, .38]) line([[-.085, y], [.12 + (y - .24) * .2, y]], .012, O);   // the bellows at the wrist
      shape([[-.14, .43], [.03, .5, .19, .41], [.75, 3], [-.14, 3]], robot ? '#8494a5' : '#3c62b5', robot ? O : '#1c2f5c');
      line([[-.12, .5], [.035, .55], [.19, .48]], .035, robot ? P.G : '#7fa2ea');
      if (robot) for (const [x, y] of [[-.09, .62], [.2, .6], [-.09, .8], [.25, .78]]) dot(x, y, .018, .018, 0, L, O);
    }

    if (kind === 'rings') {
      [[[.135, -.0], [.2, -.11], [.19, -.215], [.185, -.1], [.15, -.19]], [[.115, -.03], [.175, -.165], [.15, -.285], [.17, -.15], [.12, -.255]], [[.085, -.05], [.135, -.195], [.095, -.325], [.14, -.18], [.075, -.29]], [[.045, -.05], [.085, -.19], [.03, -.3], [.1, -.175], [.025, -.265]]].forEach(([A, M, T, M2, T2]) => {
        const f = stub(mix([A, M, T], [A, M2, T2])); line(f, E, O); line(f, W, S);
        if (robot || bear) { if (robot) line(f.slice(1), .02, L); tip(f); return; }
        line([[f[1][0] + .008, f[1][1] - .02], [f[2][0] + .006, f[2][1] + .006]], .034, L); line([[f[1][0] - .022, f[1][1] + .004], [f[1][0] + .024, f[1][1] + .01]], .01, D);
      });
      c.beginPath(); c.moveTo(-.095, .2); c.bezierCurveTo(-.11, .1, -.075, .02, -.015, -.03); c.quadraticCurveTo(.03, -.075, .09, -.07); c.quadraticCurveTo(.165, -.06, .175, .01); c.bezierCurveTo(.175, .09, .135, .14, .11, .2);
      c.fillStyle = S; c.fill(); c.lineWidth = .024; c.strokeStyle = O;
      // outline the two sides only, so the fingers run straight into the hand (owner's request)
      c.beginPath(); c.moveTo(-.095, .2); c.bezierCurveTo(-.11, .1, -.075, .02, -.012, -.032); c.stroke();
      c.beginPath(); c.moveTo(.178, -.005); c.bezierCurveTo(.178, .09, .135, .14, .11, .2); c.stroke();
      if (robot) { dot(.085, .05, .036, .036, 0, P.J, O); dot(.085, .05, .015, .015, 0, P.G); }
      else if (bear) for (const [x, y] of [[.06, .0], [.12, .05], [.05, .1]]) line([[x - .018, y - .025], [x, y], [x + .018, y - .025]], .012, D);
      if (!robot) dot(-.02, .045, .035, .075, .55, P.H);   // the hollow where the ring rests
      sideThumb(); return;
    }

    if (g < .5) fingers();
    // palm
    c.beginPath(); c.moveTo(-.1, .2); c.bezierCurveTo(-.17, .1, -.19, .0, -.175, -.1); c.quadraticCurveTo(0, -.16, .168, -.1);
    c.bezierCurveTo(.2, .0, .2, .12, .11, .2); c.quadraticCurveTo(0, .23, -.1, .2); c.fillStyle = S; c.fill();
    c.beginPath(); c.moveTo(-.175, -.1); c.bezierCurveTo(-.19, 0, -.17, .1, -.1, .2); c.lineWidth = .024; c.strokeStyle = O; c.stroke();
    if (robot) { c.beginPath(); c.roundRect(-.125, -.085, .245, .2, .05); c.fillStyle = '#8f9eae'; c.fill(); c.lineWidth = .012; c.strokeStyle = D; c.stroke(); dot(0, .012, .062, .062, 0, P.H, O); dot(0, .012, .036, .036, 0, P.G); dot(-.01, .0, .012, .012, 0, '#fff'); }
    else if (bear) { c.beginPath(); c.moveTo(-.12, .03); c.bezierCurveTo(-.15, -.1, .13, -.12, .125, .02); c.bezierCurveTo(.125, .1, .05, .09, 0, .11); c.bezierCurveTo(-.05, .1, -.11, .11, -.12, .03); c.fillStyle = P.H; c.fill(); dot(-.03, -.02, .05, .022, -.15, '#5a3a2a'); }
    else {
      dot(0, 0, .105, .085, 0, P.H);
      c.globalAlpha = .55; dot(.105, .09, .055, .085, .5, L); c.globalAlpha = 1;
      line([[-.13, -.03], [-.03, -.075], [.11, -.07]], .011, D); line([[.03, .15], [.035, .05], [.11, -.03]], .011, D);
    }
    line(thumb, E, O); line(thumb, W, S); if (robot || bear) tip(thumb);
  }
  window.Hands = { draw, NAMES: { classic: 'Classic', robot: 'Robot', bear: 'Bear' } };
})();

// Chess multiplayer. Quick match is live, on the shared relay (lib/mp-core.js).
// Private rooms are saved games with 1 day for each move (lib/day.js); the d… ops are theirs.
const { creds, readBody } = require('../store.js');
const C = require('../../chess/core.js');

const seat = (color, round) => ((color === 'w') === (round % 2 === 1) ? 'a' : 'b');   // the player who joined is White first, then they swap
const rules = {
  start() { const p = C.newPos(); return { p, reps: { [C.keyOf(p)]: 1 } }; },
  turn: (s, round) => seat(s.p.turn, round),
  same: C.same,
  move(s, mv, round) {
    const m = C.legal(s.p).find(o => C.same(o, mv)); if (!m) return null;
    const p = C.make(s.p, m), k = C.keyOf(p), reps = p.half ? { ...s.reps } : {};   // after a capture or pawn move nothing earlier can come back
    delete p.cap; reps[k] = (reps[k] || 0) + 1;
    const draw = why => ({ win: null, why });
    const over = !C.legal(p).length ? (C.inCheck(p, p.turn) ? { win: seat(C.other(p.turn), round), why: 'mate' } : draw('stale'))
      : reps[k] >= 3 ? draw('rep') : p.half >= 100 ? draw('fifty') : C.insufficient(p.b) ? draw('few') : null;
    return { s: { p, reps }, m: { from: m.from, to: m.to, promo: m.promo || null }, over };
  },
};
const day = require('../day.js')({ P: 'chess:mp:', game: 'chess', title: 'Chess', page: '/chess/', rules });
const live = require('../mp-core')('chess:mp:', { join: day.start });
const OPS = new Set(['dlist', 'dstate', 'dmove', 'dresign', 'dagain', 'dleave', 'daway', 'demote']);

module.exports = async (req, res) => {
  const c = creds();
  if (req.method !== 'POST' || !c) return live(req, res);
  const body = await readBody(req, 20000);
  if (OPS.has(body.op)) return day.handle(c, body, res);
  if (!req.body) req.body = body;   // already read from the stream: hand it on
  return live(req, res);
};

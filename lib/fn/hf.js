// High Five Dice tables: online games for 2 to 4 real players (empty seats stay empty).
// Normal and High Five + have separate quick-match queues; rooms, codes and messages share one prefix.
// Each player's own page rolls their dice; every page applies the same messages in log order.
const make = require('../tables.js');
const { readBody } = require('../store.js');
const base = { prefix: 'hf:', game: 'hf', quickMax: 4, roomMax: 4, minStart: 2 };
const normal = make(Object.assign({ open: 'open' }, base)), plus = make(Object.assign({ open: 'openplus' }, base));
module.exports = async (req, res) => {
  if (req.method === 'POST') req.body = await readBody(req, 20000);
  const b = req.body && typeof req.body === 'object' ? req.body : {};
  return (b.op === 'quick' && b.mode === 'plus' ? plus : normal)(req, res);
};

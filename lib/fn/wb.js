// WordBox tables: quick match for up to 4 players, private rooms of 2 to 4 seats (empty seats stay empty).
// The 4x4 and 5x5 boards have separate quick-match queues; everything else (rooms, codes, messages) shares one prefix.
// The host's browser picks the board and round time and does the scoring; this only keeps the lobby and passes messages.
const make = require('../tables.js');
const { readBody } = require('../store.js');
const base = { prefix: 'wb:', game: 'wb', quickMax: 4, roomMax: 4, minStart: 2 };
const q4 = make(Object.assign({ open: 'open4' }, base)), q5 = make(Object.assign({ open: 'open5' }, base));
module.exports = async (req, res) => {
  if (req.method === 'POST') req.body = await readBody(req, 20000);
  const b = req.body && typeof req.body === 'object' ? req.body : {};
  return (b.op === 'quick' && +b.sz === 5 ? q5 : q4)(req, res);
};

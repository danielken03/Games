// Color Fit tables: online races for 2 to 4 real players (empty seats stay empty).
// The 6x6 and 9x9 boards have separate quick-match queues; rooms, codes and messages share one prefix.
// Every page makes the same board from the table's id and reads the same message log, so this only keeps the lobby and passes messages.
const make = require('../tables.js');
const { readBody } = require('../store.js');
const base = { prefix: 'blk:', game: 'blk', quickMax: 4, roomMax: 4, minStart: 2 };
const q6 = make(Object.assign({ open: 'open6' }, base)), q9 = make(Object.assign({ open: 'open9' }, base));
module.exports = async (req, res) => {
  if (req.method === 'POST') req.body = await readBody(req, 20000);
  const b = req.body && typeof req.body === 'object' ? req.body : {};
  return (b.op === 'quick' && +b.sz === 9 ? q9 : q6)(req, res);
};

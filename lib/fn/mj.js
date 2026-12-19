// Mahjong tables: 3 or 4 seats; the host's browser fills empty seats with bots, so a room host can start alone.
// 3-player and 4-player quick match have separate queues; rooms take their size from the host's choice.
const make = require('../tables.js');
const { readBody } = require('../store.js');
const base = { prefix: 'mj:', game: 'mj', roomMax: 4, minStart: 1 };
const q4 = make(Object.assign({ open: 'open', quickMax: 4 }, base)), q3 = make(Object.assign({ open: 'open3', quickMax: 3 }, base));
module.exports = async (req, res) => {
  if (req.method === 'POST') req.body = await readBody(req, 20000);
  const b = req.body && typeof req.body === 'object' ? req.body : {};
  return (b.op === 'quick' && +b.players === 3 ? q3 : q4)(req, res);
};

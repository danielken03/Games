// One serverless function for every /api/<name> route (Vercel Hobby allows 12 functions).
// Each handler lives in lib/fn/<name>.js; static requires so the bundler includes them.
const H = {
  'account': require('../lib/fn/account.js'),
  'bg': require('../lib/fn/bg.js'),
  'bs': require('../lib/fn/bs.js'),
  'c4': require('../lib/fn/c4.js'),
  'cards': require('../lib/fn/cards.js'),
  'gf': require('../lib/fn/gf.js'),
  'chess': require('../lib/fn/chess.js'),
  'ck': require('../lib/fn/ck.js'),
  'dab': require('../lib/fn/dab.js'),
  'define': require('../lib/fn/define.js'),
  'feedback': require('../lib/fn/feedback.js'),
  'golf': require('../lib/fn/golf.js'),
  'leaderboard': require('../lib/fn/leaderboard.js'),
  'man': require('../lib/fn/man.js'),
  'mp': require('../lib/fn/mp.js'),
  'pool': require('../lib/fn/pool.js'),
  'times': require('../lib/fn/times.js'),
  'ttt': require('../lib/fn/ttt.js'),
  'ff': require('../lib/fn/ff.js'),
  'carrom': require('../lib/fn/carrom.js'),
  'ws': require('../lib/fn/ws.js'),
  'mj': require('../lib/fn/mj.js'),
  'wb': require('../lib/fn/wb.js'),
  'cc': require('../lib/fn/cc.js'),
  'gin': require('../lib/fn/gin.js'),
  'hf': require('../lib/fn/hf.js'),
  'gloopt': require('../lib/fn/gloopt.js'),
  'curl': require('../lib/fn/curl.js'),
  'blk': require('../lib/fn/blk.js'),
  'hue': require('../lib/fn/hue.js'),
};
module.exports = async (req, res) => {
  const m = /^\/api\/([a-z0-9]+)/.exec(req.url || '');
  const name = (req.query && req.query.name) || (m && m[1]);
  const h = Object.prototype.hasOwnProperty.call(H, name) ? H[name] : null;
  if (!h) { res.statusCode = 404; res.setHeader('Content-Type', 'application/json'); return res.end('{"error":"not found"}'); }
  if (req.query) delete req.query.name;
  return h(req, res);
};

// Mahjong tables: always 4 seats; the host's browser fills empty seats with bots, so a room host can start alone.
module.exports = require('../tables.js')({ prefix: 'mj:', game: 'mj', quickMax: 4, roomMax: 4, minStart: 1 });

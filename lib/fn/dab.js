// Dots and Boxes tables: online games for 2 to 4 players (quick match fills up to 4; private rooms of 2 to 4 seats).
// Only real players sit at an online table: empty seats stay empty, so a room needs 2 players to start. Bots are one on one, on the page.
module.exports = require('../tables.js')({ prefix: 'dab:t:', game: 'dab', quickMax: 4, roomMax: 4, minStart: 2 });

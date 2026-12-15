// Chinese Checkers tables: quick match for up to 6 players, private rooms of 2 to 6 seats.
// Like Wordsea, only real players sit at an online table: empty seats stay empty, so a room needs 2 players to start.
module.exports = require('../tables.js')({ prefix: 'cc:', game: 'cc', quickMax: 6, roomMax: 6, minStart: 2 });

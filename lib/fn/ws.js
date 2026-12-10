// Wordsea tables: quick match for up to 4 players, private rooms of 2 to 4 seats.
// Empty seats stay empty (no bots online), so a room needs at least 2 players to start.
module.exports = require('../tables.js')({ prefix: 'ws:', game: 'ws', quickMax: 4, roomMax: 4, minStart: 2 });

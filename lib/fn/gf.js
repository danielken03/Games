// Go Fish tables: quick match for up to 4 players, private rooms of 2 to 6 seats.
// The host's browser runs the game; in a room, empty seats become bots, so the host can start alone.
module.exports = require('../tables.js')({ prefix: 'gf:', game: 'gf', quickMax: 4, roomMax: 6, minStart: 1 });

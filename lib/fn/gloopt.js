// Gloop Gloop private rooms for 2 to 4 players (Dec 2026). Quick match stays one on one on lib/fn/mp.js (the two-player relay).
// Every page plays its own pit; the table passes attacks and 'lose' messages along, and keeps each player's latest
// pit picture (sync {snap}, read back with {snaps:1}) for the small previews of the other pits.
module.exports = require('../tables.js')({ prefix: 'hub:gloop:t:', game: 'gloop', quickMax: 2, roomMax: 4, minStart: 2 });

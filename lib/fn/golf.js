// Mini Golf tables: quick match and private rooms for 2 to 4 players (no bots online).
// Everyone plays each hole at the same time; the table only passes moves along (see lib/tables.js).
module.exports = require('../tables.js')({ prefix: 'golf:t:', game: 'golf', quickMax: 4, roomMax: 4, minStart: 2 });

// Achievements (Dec 2026, owner's list and wording: only a category and a name, no descriptions; none are hidden).
// Shared by the server (lib/ach.js) and the hub. Every achievement gives the gold badge (/badge.svg).
// To add one: a line in LIST. Its name also needs a line in i18n/zh.js. What it unlocks goes in UNLOCK below. An id is saved on accounts, so never change or reuse one.
//   need: [count, at least]  counts: played, unique, online (from account stats), friends, best, push,
//         or a field of the account's stats, like 'hue:best_streak',
//         or a pattern: all the fields that match it, added up (or the highest, with 'max' at the end)
//         'low' at the end: the field must be this number or less (a best score where fewer is better)
//   once: true               something that happens once; the server or page reports it
(function (root) {
  const LIST = [
    { id: 'account', cat: 'Misc', name: 'Make an account', need: ['account', 1] },
    { id: 'play10', cat: 'Misc', name: 'Play 10 games', need: ['played', 10] },
    { id: 'play25', cat: 'Misc', name: 'Play 25 games', need: ['played', 25] },
    { id: 'play50', cat: 'Misc', name: 'Play 50 games', need: ['played', 50] },
    { id: 'play100', cat: 'Misc', name: 'Play 100 games', need: ['played', 100] },
    { id: 'play250', cat: 'Misc', name: 'Play 250 games', need: ['played', 250] },
    { id: 'play500', cat: 'Misc', name: 'Play 500 games', need: ['played', 500] },
    { id: 'uniq5', cat: 'Misc', name: 'Play 5 unique games', need: ['unique', 5] },
    { id: 'uniq10', cat: 'Misc', name: 'Play 10 unique games', need: ['unique', 10] },
    { id: 'uniq25', cat: 'Misc', name: 'Play 25 unique games', need: ['unique', 25] },
    { id: 'friend', cat: 'Misc', name: 'Add a friend', need: ['friends', 1] },
    { id: 'best', cat: 'Misc', name: 'Make someone a best friend', need: ['best', 1] },
    { id: 'invite', cat: 'Misc', name: 'Invite a friend to play a game', once: true },
    { id: 'notif', cat: 'Misc', name: 'Turn on notifications', need: ['push', 1] },
    { id: 'fav', cat: 'Misc', name: 'Favorite a game', once: true },
    { id: 'online1', cat: 'Misc', name: 'Play an online game', need: ['online', 1] },
    { id: 'online10', cat: 'Misc', name: 'Play 10 online games', need: ['online', 10] },
    { id: 'online25', cat: 'Misc', name: 'Play 25 online games', need: ['online', 25] },   // later: a new expression
    // Hue Knew? (its server keeps these three bests in the account's stats, lib/fn/hue.js)
    { id: 'hue3', cat: 'Hue Knew?', name: 'Get a 3 day streak', need: ['hue:best_streak', 3] },
    { id: 'hue10', cat: 'Hue Knew?', name: 'Get a 10 day streak', need: ['hue:best_streak', 10] },
    { id: 'hue25', cat: 'Hue Knew?', name: 'Get a 25 day streak', need: ['hue:best_streak', 25] },
    { id: 'hue75', cat: 'Hue Knew?', name: 'Get a 75+/100 score', need: ['hue:best_one', 75] },
    { id: 'hue100', cat: 'Hue Knew?', name: 'Get a 100/100 score', need: ['hue:best_one', 100] },
    { id: 'hue200', cat: 'Hue Knew?', name: 'Get 200+ total score', need: ['hue:best_total', 200] },
    { id: 'hue250', cat: 'Hue Knew?', name: 'Get 250+ total score', need: ['hue:best_total', 250] },
    // Gloop Gloop (gloop/index.html: solo_<mode> plays, and the biggest gloop made; Hard's numbers are kept apart)
    { id: 'gleasy3', cat: 'Gloop Gloop', name: 'Play 3 casual games', need: ['gloop:solo_easy:p', 3] },
    { id: 'glnormal3', cat: 'Gloop Gloop', name: 'Play 3 normal games', need: ['gloop:solo_normal:p', 3] },
    { id: 'glhard3', cat: 'Gloop Gloop', name: 'Play 3 hard games', need: ['gloop:solo_hard:p', 3] },
    { id: 'glmulti5', cat: 'Gloop Gloop', name: 'Play 5 multiplayer games', need: [/^gloop:(online|bot_\w+):[wld]$/, 5] },
    { id: 'glwin10', cat: 'Gloop Gloop', name: 'Win 10 online games', need: ['gloop:online:w', 10] },
    { id: 'glwin25', cat: 'Gloop Gloop', name: 'Win 25 online games', need: ['gloop:online:w', 25] },
    { id: 'gl8192', cat: 'Gloop Gloop', name: 'Get an 8192 gloop', need: ['gloop:best_gloop', 8192] },
    { id: 'gl16384', cat: 'Gloop Gloop', name: 'Get a 16384 gloop', need: ['gloop:best_gloop', 16384] },
    { id: 'gl32768', cat: 'Gloop Gloop', name: 'Get a 32768 gloop', need: ['gloop:best_gloop', 32768] },
    { id: 'glh5000', cat: 'Gloop Gloop', name: 'Get a 5000+ gloop in Hard difficulty', need: ['gloop:best_hard_gloop', 5000] },
    // High Five Dice (highfive/index.html, report(): five = rolled five of a kind, left = 63+ in Ones to Sixes, right = the High Five bonus)
    { id: 'hf5', cat: 'High Five Dice', name: 'Play 5 games', need: [/^hf:(solo:p|online:[wld])$/, 5] },
    { id: 'hf10', cat: 'High Five Dice', name: 'Play 10 games', need: [/^hf:(solo:p|online:[wld])$/, 10] },
    { id: 'hf25', cat: 'High Five Dice', name: 'Play 25 games', need: [/^hf:(solo:p|online:[wld])$/, 25] },
    { id: 'hfwin', cat: 'High Five Dice', name: 'Win a game online', need: ['hf:online:w', 1] },
    { id: 'hffive', cat: 'High Five Dice', name: 'Get a High Five', need: ['hf:best_five', 1] },
    { id: 'hfleft', cat: 'High Five Dice', name: 'Get a left column bonus', need: ['hf:best_left', 63] },
    { id: 'hfright', cat: 'High Five Dice', name: 'Get a right column bonus', need: ['hf:best_right', 100] },
    { id: 'hf250', cat: 'High Five Dice', name: 'Get a score of 250+ in any game', need: [/^hf:best_(normal|plus)$/, 250, 'max'] },
    // Color Fit (blocks/index.html, feats(): solo and online, but in a row is solo only)
    { id: 'bk1', cat: 'Color Fit', name: 'Solve your first board', need: [/^blk:(solo:p|online:w)$/, 1] },
    { id: 'bk25', cat: 'Color Fit', name: 'Solve 25 boards', need: [/^blk:(solo:p|online:w)$/, 25] },
    { id: 'bkrow5', cat: 'Color Fit', name: 'Solve 5 boards in a row', need: ['blk:best_inrow', 5] },
    { id: 'bkrow10', cat: 'Color Fit', name: 'Solve 10 boards in a row', need: ['blk:best_inrow', 10] },
    { id: 'bk9', cat: 'Color Fit', name: 'Solve a 9x9 board', need: ['blk:best_nine', 1] },
    { id: 'bkfast6', cat: 'Color Fit', name: 'Solve a 6x6 board in under 1 minute', need: ['blk:best_fast6', 1] },
    { id: 'bkfast9', cat: 'Color Fit', name: 'Solve a 9x9 board in under 3 1/2 minutes', need: ['blk:best_fast9', 1] },
    { id: 'bkstay', cat: 'Color Fit', name: 'Solve a board without taking a piece back', need: ['blk:best_stay', 1] },
    { id: 'bkwin10', cat: 'Color Fit', name: 'Win 10 online games', need: ['blk:online:w', 10] },
    { id: 'bkfour', cat: 'Color Fit', name: 'Win an online game against 3 players', need: ['blk:best_four', 1] },
    // Juggling (juggling/index.html, heldNow() and timeNow(): the most in the air at once, counted once the newest is caught, and the longest time in seconds)
    { id: 'jg5', cat: 'Juggling', name: 'Juggle 5 balls at once', need: ['jug:best_held_balls', 5] },
    { id: 'jg2m', cat: 'Juggling', name: 'Juggle for 2 minutes', need: ['jug:best_long', 120] },
    { id: 'jgclubs', cat: 'Juggling', name: 'Juggle for 3 minutes with clubs', need: ['jug:best_long_clubs', 180] },
    { id: 'jgrings', cat: 'Juggling', name: 'Juggle for 3 minutes with rings', need: ['jug:best_long_rings', 180] },
    { id: 'jg17', cat: 'Juggling', name: 'Juggle 17 of any object at once', need: ['jug:best_held', 17] },
    // Curling (tools/curling_parts.py, reach(): extra end won, opponent's stones knocked out in a throw, thrown stone resting on the button, most points in an end)
    { id: 'cu5', cat: 'Curling', name: 'Play 5 games', need: [/^curl:(online|bot_\w+):[wld]$/, 5] },
    { id: 'cu25', cat: 'Curling', name: 'Play 25 games', need: [/^curl:(online|bot_\w+):[wld]$/, 25] },
    { id: 'cuwin', cat: 'Curling', name: 'Win a game online', need: ['curl:online:w', 1] },
    { id: 'cuwin10', cat: 'Curling', name: 'Win 10 online games', need: ['curl:online:w', 10] },
    { id: 'cuhard', cat: 'Curling', name: 'Beat a hard bot', need: ['curl:bot_hard:w', 1] },
    { id: 'cuextra', cat: 'Curling', name: 'Win in an extra end', need: ['curl:best_extra', 1] },
    { id: 'cudouble', cat: 'Curling', name: 'Knock out 2 stones with one throw', need: ['curl:best_out', 2] },
    { id: 'cubutton', cat: 'Curling', name: 'Land a stone on the button', need: ['curl:best_button', 1] },
    { id: 'cu3', cat: 'Curling', name: 'Score 3+ in one end', need: ['curl:best_end', 3] },
    { id: 'cu4', cat: 'Curling', name: 'Score 4 in one end', need: ['curl:best_end', 4] },
    // Sea Battle (battleship/index.html, wonAs(): the class won with, and 100 minus the misses in a win, so 39 misses = 61). Badges only until the owner's custom ships
    { id: 'bs10', cat: 'Sea Battle', name: 'Play 10 games', need: [/^bs:(online|bot_\w+):[wld]$/, 10] },
    { id: 'bs25', cat: 'Sea Battle', name: 'Play 25 games', need: [/^bs:(online|bot_\w+):[wld]$/, 25] },
    { id: 'bshard', cat: 'Sea Battle', name: 'Beat a hard bot', need: ['bs:bot_hard:w', 1] },
    { id: 'bsextreme', cat: 'Sea Battle', name: 'Beat an extreme bot', need: ['bs:bot_extreme:w', 1] },
    { id: 'bsbomb', cat: 'Sea Battle', name: 'Win a game as bomber', need: ['bs:best_won_bomb', 1] },
    { id: 'bsscout', cat: 'Sea Battle', name: 'Win a game as scout', need: ['bs:best_won_scout', 1] },
    { id: 'bsgun', cat: 'Sea Battle', name: 'Win a game as gunner', need: ['bs:best_won_raid', 1] },
    { id: 'bswin5', cat: 'Sea Battle', name: 'Win 5 online games', need: ['bs:online:w', 5] },
    { id: 'bsmiss', cat: 'Sea Battle', name: 'Win a game with less than 40 misses', need: ['bs:best_clean', 61] },
    // Pool (tools/pool_parts.py, feats(): only legal shots, never the break except for pobreak)
    { id: 'po10', cat: 'Pool', name: 'Play 10 games', need: [/^pool:(online|bot_\w+):[wld]$/, 10] },
    { id: 'po25', cat: 'Pool', name: 'Play 25 games', need: [/^pool:(online|bot_\w+):[wld]$/, 25] },
    { id: 'powin5', cat: 'Pool', name: 'Win 5 online games', need: ['pool:online:w', 5] },
    { id: 'pohard', cat: 'Pool', name: 'Beat a hard bot', need: ['pool:bot_hard:w', 1] },
    { id: 'pobreak', cat: 'Pool', name: 'Pocket a ball on the break', need: ['pool:best_break', 1] },
    { id: 'pocombo', cat: 'Pool', name: 'Make a combo shot', need: ['pool:best_combo', 1] },
    { id: 'pobank', cat: 'Pool', name: 'Make a bank shot', need: ['pool:best_bank', 1] },
    { id: 'po2', cat: 'Pool', name: 'Pocket 2 balls in one shot', need: ['pool:best_shot', 2] },
    { id: 'po4', cat: 'Pool', name: 'Pocket 4 balls in one turn', need: ['pool:best_turn', 4] },
    { id: 'poclean', cat: 'Pool', name: 'Win without a foul', need: ['pool:best_clean', 1] },
    { id: 'porun', cat: 'Pool', name: 'Run the table', need: ['pool:best_run', 1] },
    // Mini Golf (tools/golf_parts.py, reach(): a hole in one, a putt that bounced off a wall and went in, 18 solo holes without the water; the strokes are the solo bests)
    { id: 'goone', cat: 'Mini Golf', name: 'Make a hole in one', need: ['golf:best_ace', 1] },
    { id: 'gobank', cat: 'Mini Golf', name: 'Make a bank shot', need: ['golf:best_bank', 1] },
    { id: 'godry', cat: 'Mini Golf', name: 'Stay dry for 18 holes', need: ['golf:best_dry', 1] },
    { id: 'gowin5', cat: 'Mini Golf', name: 'Win 5 online games', need: ['golf:online:w', 5] },
    { id: 'gowin10', cat: 'Mini Golf', name: 'Win 10 online games', need: ['golf:online:w', 10] },
    { id: 'gowin25', cat: 'Mini Golf', name: 'Win 25 online games', need: ['golf:online:w', 25] },
    { id: 'go9', cat: 'Mini Golf', name: 'Finish 9 holes under 18 strokes', need: ['golf:best_h9v2', 17, 'low'] },
    { id: 'go18', cat: 'Mini Golf', name: 'Finish 18 holes under 36 strokes', need: ['golf:best_h18v2', 35, 'low'] },
    // WordBox (wordbox/index.html, reach(): words found in a round, longest word, a word with Q, Z, X or J, points online; practice points are the practice bests)
    { id: 'wb10', cat: 'WordBox', name: 'Play 10 games', need: [/^wb:(online:[wld]|solo:p)$/, 10] },
    { id: 'wb25', cat: 'WordBox', name: 'Play 25 games', need: [/^wb:(online:[wld]|solo:p)$/, 25] },
    { id: 'wbwin5', cat: 'WordBox', name: 'Win 5 online games', need: ['wb:online:w', 5] },
    { id: 'wbwin10', cat: 'WordBox', name: 'Win 10 online games', need: ['wb:online:w', 10] },
    { id: 'wbw10', cat: 'WordBox', name: 'Find 10 words in one game', need: ['wb:best_words', 10] },
    { id: 'wbw25', cat: 'WordBox', name: 'Find 25 words in one game', need: ['wb:best_words', 25] },
    { id: 'wb7', cat: 'WordBox', name: 'Get a 7 letter long word', need: ['wb:best_len', 7] },
    { id: 'wb9', cat: 'WordBox', name: 'Get a 9 letter long word', need: ['wb:best_len', 9] },
    { id: 'wbrare', cat: 'WordBox', name: 'Make a word with Q, Z, X, or J', need: ['wb:best_rare', 1] },
    { id: 'wbs25', cat: 'WordBox', name: 'Score 25 points in one game', need: [/^wb:best_(p4|p5|total)$/, 25, 'max'] },
    { id: 'wbs50', cat: 'WordBox', name: 'Score 50 points in one game', need: [/^wb:best_(p4|p5|total)$/, 50, 'max'] },
    // Wordsea (wordsea/index.html, feats(): from your own moves in the move list, and your final score). ws300 is waiting for a new hairstyle
    { id: 'ws10', cat: 'Wordsea', name: 'Play 10 games', need: [/^ws:(online|bot_\w+):[wld]$/, 10] },
    { id: 'ws25', cat: 'Wordsea', name: 'Play 25 games', need: [/^ws:(online|bot_\w+):[wld]$/, 25] },
    { id: 'wswin5', cat: 'Wordsea', name: 'Win 5 online games', need: ['ws:online:w', 5] },
    { id: 'wswin10', cat: 'Wordsea', name: 'Win 10 online games', need: ['ws:online:w', 10] },
    { id: 'wshard', cat: 'Wordsea', name: 'Beat a hard bot', need: ['ws:bot_hard:w', 1] },
    { id: 'ws7', cat: 'Wordsea', name: 'Use all 7 tiles in one word', need: ['ws:best_seven', 1] },
    { id: 'wsrare', cat: 'Wordsea', name: 'Make a word with Q, Z, X, or J', need: ['ws:best_rare', 1] },
    { id: 'ws3', cat: 'Wordsea', name: 'Make 3 words in one turn', need: ['ws:best_words', 3] },
    { id: 'wst30', cat: 'Wordsea', name: 'Score 30 points in one turn', need: ['ws:best_move', 30] },
    { id: 'wst50', cat: 'Wordsea', name: 'Score 50 points in one turn', need: ['ws:best_move', 50] },
    { id: 'ws300', cat: 'Wordsea', name: 'Score 300 points in one game', need: ['ws:best_total', 300] },
    // Ena (cards/index.html, feats(): the engine counts the cards each player drew this round and the most they made someone draw)
    { id: 'en10', cat: 'Ena', name: 'Play 10 games', need: [/^cards:(online|bots):[wld]$/, 10] },
    { id: 'en25', cat: 'Ena', name: 'Play 25 games', need: [/^cards:(online|bots):[wld]$/, 25] },
    { id: 'enwin5', cat: 'Ena', name: 'Win 5 online games', need: ['cards:online:w', 5] },
    { id: 'enwin10', cat: 'Ena', name: 'Win 10 online games', need: ['cards:online:w', 10] },
    { id: 'encatch', cat: 'Ena', name: 'Catch someone who forgot to call Last card!', need: ['cards:best_catch', 1] },
    { id: 'enw4', cat: 'Ena', name: 'Win on a Wild +4', need: ['cards:best_w4', 1] },
    { id: 'endraw6', cat: 'Ena', name: 'Make someone draw 6 or more cards', need: ['cards:best_push', 6] },
    { id: 'endraw10', cat: 'Ena', name: 'Make someone draw 10 or more cards', need: ['cards:best_push', 10] },
    { id: 'encustom', cat: 'Ena', name: 'Win a Custom game', need: ['cards:best_custom', 1] },
    { id: 'ensix', cat: 'Ena', name: 'Win a game with 6 or more players', need: ['cards:best_table', 6] },
    { id: 'ennodraw', cat: 'Ena', name: 'Win without drawing a card', need: ['cards:best_nodraw', 1] },
    // Go Fish (gofish/index.html, feats(): the engine counts the most books each player made in one turn). Six on purpose (owner's choice)
    { id: 'gf10', cat: 'Go Fish', name: 'Play 10 games', need: [/^gf:(online|bots):[wld]$/, 10] },
    { id: 'gfwin5', cat: 'Go Fish', name: 'Win 5 online games', need: ['gf:online:w', 5] },
    { id: 'gflucky', cat: 'Go Fish', name: 'Fish the card you asked for', need: ['gf:best_lucky', 1] },
    { id: 'gf3', cat: 'Go Fish', name: 'Get 3 cards from one ask', need: ['gf:best_got', 3] },
    { id: 'gfturn3', cat: 'Go Fish', name: 'Get 3 books in one turn', need: ['gf:best_turn', 3] },
    { id: 'gf7', cat: 'Go Fish', name: 'Win with 7 or more books', need: ['gf:best_books', 7] },
    // Gin Rummy (tools/gin_parts.py, feats(), at the end of every hand)
    { id: 'gi10', cat: 'Gin Rummy', name: 'Play 10 games', need: [/^gin:(online|bot_\w+):[wld]$/, 10] },
    { id: 'giwin5', cat: 'Gin Rummy', name: 'Win 5 online games', need: ['gin:online:w', 5] },
    { id: 'gihard', cat: 'Gin Rummy', name: 'Beat a hard bot', need: ['gin:bot_hard:w', 1] },
    { id: 'gigin', cat: 'Gin Rummy', name: 'Get gin', need: ['gin:best_gin', 1] },
    { id: 'giunder', cat: 'Gin Rummy', name: 'Undercut your opponent', need: ['gin:best_under', 1] },
    { id: 'gi50', cat: 'Gin Rummy', name: 'Score 50 points in one hand', need: ['gin:best_hand', 50] },
    { id: 'giclean', cat: 'Gin Rummy', name: 'Win a game without losing a hand', need: ['gin:best_clean', 1] },
    { id: 'gibig', cat: 'Gin Rummy', name: 'Get a Big Gin', need: ['gin:best_big', 1] },
    // Mancala (mancala/index.html: most stones in one capture, most moves in one turn, stones in your store in a win)
    { id: 'ma10', cat: 'Mancala', name: 'Play 10 games', need: [/^man:(online|bot_\w+):[wld]$/, 10] },
    { id: 'mawin5', cat: 'Mancala', name: 'Win 5 online games', need: ['man:online:w', 5] },
    { id: 'mahard', cat: 'Mancala', name: 'Beat a hard bot', need: ['man:bot_hard:w', 1] },
    { id: 'macap10', cat: 'Mancala', name: 'Capture 10 stones in one move', need: ['man:best_cap', 10] },
    { id: 'ma5', cat: 'Mancala', name: 'Go 5 times in a row', need: ['man:best_run', 5] },
    { id: 'ma35', cat: 'Mancala', name: 'Win with 35 or more stones', need: ['man:best_win', 35] },
    // Face Finder (tools/ff_parts.py, feats(): questions asked before a right guess, and how many faces the other player had left)
    { id: 'ff10', cat: 'Face Finder', name: 'Play 10 games', need: [/^ff:(online|bot_\w+):[wld]$/, 10] },
    { id: 'ffwin5', cat: 'Face Finder', name: 'Win 5 online games', need: ['ff:online:w', 5] },
    { id: 'ffhard', cat: 'Face Finder', name: 'Beat a hard bot', need: ['ff:bot_hard:w', 1] },
    { id: 'ffclutch', cat: 'Face Finder', name: 'Win when your opponent has 1 face left', need: ['ff:best_clutch', 1] },
    { id: 'ffquick', cat: 'Face Finder', name: 'Win after 3 questions or fewer', need: ['ff:best_quick', 1] },
    { id: 'fffirst', cat: 'Face Finder', name: 'Guess right on your first turn', need: ['ff:best_first', 1] },
    // Dots and Boxes (dots/index.html, place() and endRound()). Badges only; dab15 is waiting for a new expression
    { id: 'dab4p', cat: 'Dots and Boxes', name: 'Win a 4 player game', need: ['dab:best_four', 1] },
    { id: 'dabhard', cat: 'Dots and Boxes', name: 'Beat a hard bot', need: ['dab:bot_hard:w', 1] },
    { id: 'dab25', cat: 'Dots and Boxes', name: 'Win with 25 or more boxes', need: ['dab:best_boxes', 25] },
    { id: 'dab15', cat: 'Dots and Boxes', name: 'Claim 15 boxes in one turn', need: ['dab:best_run', 15] },
    // Carrom (tools/carrom_parts.py, judge(): shots where the striker goes in never count)
    { id: 'cawin5', cat: 'Carrom', name: 'Win 5 online games', need: ['carrom:online:w', 5] },
    { id: 'cahard', cat: 'Carrom', name: 'Beat a hard bot', need: ['carrom:bot_hard:w', 1] },
    { id: 'ca5', cat: 'Carrom', name: 'Pocket 5 coins in one turn', need: ['carrom:best_run', 5] },
    { id: 'caqueen', cat: 'Carrom', name: 'Pocket and cover the queen in one shot', need: ['carrom:best_queen', 1] },
    // Checkers (best_row: wins in a row, counted by the server; see winRow() in lib/ach.js)
    { id: 'ckwin5', cat: 'Checkers', name: 'Win 5 online games', need: ['ck:online:w', 5] },
    { id: 'ckrow3', cat: 'Checkers', name: 'Win 3 games in a row', need: ['ck:best_row', 3] },
    { id: 'ckhard', cat: 'Checkers', name: 'Beat a hard bot', need: ['ck:bot_hard:w', 1] },
    { id: 'ckjump3', cat: 'Checkers', name: 'Jump 3 pieces in one move', need: ['ck:best_jump', 3] },
    { id: 'ckking3', cat: 'Checkers', name: 'Get 3 kings in one game', need: ['ck:best_kings', 3] },
    { id: 'cksix', cat: 'Checkers', name: 'Win with 6 or more pieces left', need: ['ck:best_left', 6] },
    // Chess (feats in tools/chess_parts.py; private games of 1 day a move count as online)
    { id: 'chwin5', cat: 'Chess', name: 'Win 5 online games', need: ['chess:online:w', 5] },
    { id: 'chhard', cat: 'Chess', name: 'Beat a hard bot', need: ['chess:bot_hard:w', 1] },
    { id: 'chrow3', cat: 'Chess', name: 'Win 3 games in a row', need: ['chess:best_row', 3] },
    { id: 'chpromo', cat: 'Chess', name: 'Promote a pawn', need: ['chess:best_promo', 1] },
    { id: 'chnoq', cat: 'Chess', name: 'Checkmate without a queen', need: ['chess:best_noqueen', 1] },
    { id: 'chkeepq', cat: 'Chess', name: 'Win without losing your queen', need: ['chess:best_keepqueen', 1] },
    // Chinese Checkers (feats in chinesecheckers/index.html)
    { id: 'ccwin5', cat: 'Chinese Checkers', name: 'Win 5 online games', need: ['cc:online:w', 5] },
    { id: 'cchard', cat: 'Chinese Checkers', name: 'Beat a hard bot', need: ['cc:best_hard', 1] },
    { id: 'ccjump5', cat: 'Chinese Checkers', name: 'Jump 5 marbles in one move', need: ['cc:best_hops', 5] },
    { id: 'ccsix', cat: 'Chinese Checkers', name: 'Win a 6 player game', need: ['cc:best_six', 1] },
    // Backgammon (feats in tools/bg_parts.py). The gammon one is waiting for its new hairstyle
    { id: 'bgwin5', cat: 'Backgammon', name: 'Win 5 online games', need: ['bg:online:w', 5] },
    { id: 'bghard', cat: 'Backgammon', name: 'Beat a hard bot', need: ['bg:bot_hard:w', 1] },
    { id: 'bgdbl3', cat: 'Backgammon', name: 'Roll doubles 3 times in one game', need: ['bg:best_doubles', 3] },
    { id: 'bggammon', cat: 'Backgammon', name: 'Win a gammon', need: ['bg:best_gammon', 1] },
    // Four in a Row (endRound() in connect4/index.html)
    { id: 'c4win5', cat: 'Four in a Row', name: 'Win 5 online games', need: ['c4:online:w', 5] },
    { id: 'c4hard', cat: 'Four in a Row', name: 'Beat a hard bot', need: ['c4:bot_hard:w', 1] },
    { id: 'c4two', cat: 'Four in a Row', name: 'Win in 2 directions at once', need: ['c4:best_two', 1] },
    // Tic Tac Toe (wins in a row: winRow() in lib/ach.js)
    { id: 'tttwin5', cat: 'Tic Tac Toe', name: 'Win 5 online games', need: ['ttt:online:w', 5] },
    { id: 'tttrow3', cat: 'Tic Tac Toe', name: 'Win 3 games in a row', need: ['ttt:best_row', 3] },
    { id: 'ttthard', cat: 'Tic Tac Toe', name: 'Beat a hard bot', need: ['ttt:bot_hard:w', 1] },
    // Mahjong (feats() in mahjong/index.html). The 3 in a row one is waiting for its new hairstyle
    { id: 'mjwin5', cat: 'Mahjong', name: 'Win 5 online games', need: ['mj:online:w', 5] },
    { id: 'mjhard', cat: 'Mahjong', name: 'Beat a hard bot', need: ['mj:best_hard', 1] },
    { id: 'mjkong', cat: 'Mahjong', name: 'Get a kong', need: ['mj:best_kong', 1] },
    { id: 'mjdragon', cat: 'Mahjong', name: 'Win with a dragon pung', need: ['mj:best_dragon', 1] },
    { id: 'mjself', cat: 'Mahjong', name: 'Draw your own winning tile', need: ['mj:best_self', 1] },
    { id: 'mjnoclaim', cat: 'Mahjong', name: 'Win a hand without claiming a tile', need: ['mj:best_noclaim', 1] },
    { id: 'mjpungs', cat: 'Mahjong', name: 'Win with all pungs', need: ['mj:best_pungs', 1] },
    { id: 'mjrow3', cat: 'Mahjong', name: 'Win 3 hands in a row', need: ['mj:best_streak', 3] },
    { id: 'mjfaan5', cat: 'Mahjong', name: 'Win a hand worth 5 or more faan', need: ['mj:best_faan', 5] },
    // Sudoku (times in seconds, check penalties included, as on the leaderboard)
    { id: 'sueasy', cat: 'Sudoku', name: 'Beat easy', need: ['sudoku:easy:w', 1] },
    { id: 'sunormal', cat: 'Sudoku', name: 'Beat normal', need: ['sudoku:normal:w', 1] },
    { id: 'suhard', cat: 'Sudoku', name: 'Beat hard', need: ['sudoku:hard:w', 1] },
    { id: 'sueasy5', cat: 'Sudoku', name: 'Beat easy in 5 minutes or less', need: ['sudoku:best_easy', 300, 'low'] },
    { id: 'sunormal10', cat: 'Sudoku', name: 'Beat normal in 10 minutes or less', need: ['sudoku:best_normal', 600, 'low'] },
    { id: 'suhard15', cat: 'Sudoku', name: 'Beat hard in 15 minutes or less', need: ['sudoku:best_hard', 900, 'low'] },
    // Solitaire (times in seconds, hint penalties included, as on the leaderboard)
    { id: 'solklon', cat: 'Solitaire', name: 'Win a game of Klondike', need: ['sol:klondike:w', 1] },
    { id: 'solspider', cat: 'Solitaire', name: 'Win a game of Spider', need: ['sol:spider:w', 1] },
    { id: 'solnohint', cat: 'Solitaire', name: 'Win without using a hint', need: ['sol:best_nohint', 1] },
    { id: 'solday7', cat: 'Solitaire', name: 'Get a 7 day streak', need: ['sol:best_streak', 7] },
    { id: 'solklon3', cat: 'Solitaire', name: 'Win Klondike in 3 minutes or less', need: ['sol:best_klondike', 180, 'low'] },
    { id: 'solspider10', cat: 'Solitaire', name: 'Win Spider in 10 minutes or less', need: ['sol:best_spider', 600, 'low'] },
    // Minesweeper (wins in a row: winRow() in lib/ach.js). Beat hard is waiting for its new expression
    { id: 'mseasy', cat: 'Minesweeper', name: 'Beat easy', need: ['ms:easy:w', 1] },
    { id: 'msnormal', cat: 'Minesweeper', name: 'Beat normal', need: ['ms:normal:w', 1] },
    { id: 'mshard', cat: 'Minesweeper', name: 'Beat hard', need: ['ms:hard:w', 1] },
    { id: 'msrow3', cat: 'Minesweeper', name: 'Win 3 games in a row', need: ['ms:best_row', 3] },
    { id: 'msnoflag', cat: 'Minesweeper', name: 'Win without using a flag', need: ['ms:best_noflag', 1] }
  ];
  // What comes with an achievement: { kind: { number: achievement id } }. The editor never shows what isn't unlocked yet
  // (owner's rule: you don't know it exists until you get it), and the server checks every one.
  //   bg, sh: background and shirt numbers in AVX (account.js)     nc, nf: name colours and fonts (lib/nc.js, account.js)
  //   'later' = not given out by anything yet: old default backgrounds kept for future achievements
  const UNLOCK = {
    bg: { 1: 'later', 6: 'later', 7: 'later', 8: 'later', 9: 'later', 10: 'play100', 11: 'play100', 12: 'play100', 13: 'play100', 14: 'friend', 15: 'hue250', 16: 'hue250', 17: 'hue250' },
    sh: { 1: 'play50', 2: 'play50', 3: 'play50', 4: 'play50', 5: 'play50', 6: 'sunormal10', 7: 'sunormal10', 8: 'sunormal10' },
    nc: { 2: 'play10', 6: 'play10', 8: 'uniq25', 9: 'play500', 10: 'hue100', 11: 'hue100', 12: 'hue100', 13: 'glh5000', 14: 'cubutton', 15: 'porun', 16: 'wb9', 17: 'gfturn3', 18: 'gi50', 19: 'ckjump3', 20: 'suhard15', 21: 'solklon3', 22: 'solklon3', 23: 'bkfast9', 24: 'jgrings' },
    nf: { 1: 'hue25', 2: 'glwin25', 3: 'pobank', 4: 'solspider10', 5: 'msnoflag' },
    look: { pastel: 'gl16384' },         // Gloop Gloop themes (lookOpen() in gloop/index.html); Original and Midnight are free
    dice: { 2: 'hffive', 3: 'hf25', 4: 'hfright', 5: 'hf250' },   // High Five Dice sets (highfive/dice<n>.webp); 1, white, is free
    blkcol: { green: 'bkfast6', pink: 'bkfast6', gold: 'bkstay' },   // Color Fit blocks; blue is free
    jughand: { robot: 'jg2m', bear: 'jg17' },   // Juggling hands (juggling/hands.js); classic is free
    curlc: { 1: 'cu25', 2: 'cuhard' },   // Curling colours, in home/away pairs: 0 red/yellow (free), 1 orange/purple, 2 blue/green
    curls: { 1: 'cu3', 2: 'cu4' },       // Curling stones: 0 classic (free), 1 granite, 2 gold
    felt: { blue: 'po25', red: 'po2', purple: 'po2', black: 'po4' },   // Pool tables; green is free
    cue: { 1: 'pocombo', 2: 'porun' },   // Pool cues: 0 wood (free), 1 silver, 2 gold
    ball: { 1: 'gowin10', 2: 'go9', 3: 'go9', 4: 'gowin25' },   // Mini Golf balls: 0 white (free), 1 purple, 2 red, 3 green, 4 gold
    grass: { 1: 'go18' },                // Mini Golf grass: 0 green (free), 1 gold
    tile: { 1: 'wb25', 2: 'wbwin10', 3: 'wbw25', 4: 'wb9', 5: 'wbs50' },  // WordBox tiles: 0 classic (free), 1 blue, 2 wood, 3 green, 4 gold, 5 black with neon letters
    board: { midnight: 'ws25', ocean: 'wswin10' },   // Wordsea boards; wood is free
    wtile: { 1: 'wshard', 2: 'wst50' },  // Wordsea letter tiles: 0 classic (free), 1 gold, 2 marble
    eback: { 1: 'en25', 2: 'enwin10', 3: 'endraw10', 4: 'ensix' },  // Ena card backs: 0 classic (free), 1 color stripes, 2 galaxy, 3 gold, 4 Hue Knew? swirl
    gback: { 1: 'gf7' },                 // Go Fish card backs: 0 red pattern (free), 1 goldfish
    gincard: { 1: 'gihard', 2: 'gibig' }, // Gin Rummy cards: 0 classic (free), 1 red velvet back, 2 golden cards (back and faces)
    manboard: { midnight: 'mahard' },    // Mancala boards; wood is free
    ffframe: { 1: 'ffquick' },           // Face Finder frames: 0 classic (free), 1 gold
    carboard: { midnight: 'caqueen' },   // Carrom boards; wood is free
    chboard: { midnight: 'chhard' },     // Chess boards; wood is free
    ccboard: { midnight: 'ccsix' },      // Chinese Checkers boards; wood is free
    c4board: { midnight: 'c4two' },      // Four in a Row boards; blue is free
    ckboard: { midnight: 'cksix' },      // Checkers boards; wood is free
    mjset: { blue: 'mjhard', red: 'mjfaan5' },   // Mahjong table and tile backs together; green is free
    suboard: { neon: 'sueasy5' },        // Sudoku boards; classic is free
    solback: { galaxy: 'solday7' }       // Solitaire card backs; red is free
  };
  for (let i = 18; i < 34; i++) UNLOCK.bg[i] = 'gl32768';   // Gloop Gloop's Original colours, gloops 1 to 32768
  UNLOCK.bg[34] = 'cuwin10';   // Snowy
  UNLOCK.bg[35] = 'poclean';   // Green felt
  UNLOCK.bg[36] = 'go18';      // Grass
  UNLOCK.bg[37] = 'ws7';       // Wave
  UNLOCK.bg[38] = 'ennodraw';  // Ena
  UNLOCK.bg[39] = 'giclean';   // Poker chip
  UNLOCK.bg[40] = 'ma35';      // Bubbles
  UNLOCK.bg[41] = 'fffirst';   // Question marks
  UNLOCK.bg[42] = 'chkeepq';   // Chess
  UNLOCK.bg[43] = 'mjpungs';   // Mahjong
  UNLOCK.bg[44] = 'bkfour';    // Fire
  UNLOCK.bg[45] = 'jgclubs';   // Juggling clubs
  // What the game looks in UNLOCK are called, for the "?" on the achievements card: { kind: [game, { key: name }] }.
  // Name colours, fonts, backgrounds and shirts get their names from account.js. tools/check_unlocks.js checks nothing is missing
  const M = { midnight: 'Midnight board' };
  const NAMES = {
    look: ['Gloop Gloop', { pastel: 'Pastel theme' }],
    dice: ['High Five Dice', { 2: 'Red dice', 3: 'Wood dice', 4: 'Galaxy dice', 5: 'Holographic dice' }],
    blkcol: ['Color Fit', { green: 'Green blocks', pink: 'Pink blocks', gold: 'Gold blocks' }],
    jughand: ['Juggling', { robot: 'Robot hands', bear: 'Bear hands' }],
    curlc: ['Curling', { 1: 'Orange and purple stones', 2: 'Blue and green stones' }],
    curls: ['Curling', { 1: 'Granite stones', 2: 'Gold stones' }],
    felt: ['Pool', { blue: 'Blue table', red: 'Red table', purple: 'Purple table', black: 'Black and gold table' }],
    cue: ['Pool', { 1: 'Silver cue stick', 2: 'Gold cue stick' }],
    ball: ['Mini Golf', { 1: 'Purple ball', 2: 'Red ball', 3: 'Green ball', 4: 'Gold ball' }],
    grass: ['Mini Golf', { 1: 'Gold grass' }],
    tile: ['WordBox', { 1: 'Blue tiles', 2: 'Wood tiles', 3: 'Green tiles', 4: 'Gold tiles', 5: 'Neon tiles' }],
    board: ['Wordsea', { midnight: 'Midnight board', ocean: 'Ocean board' }],
    wtile: ['Wordsea', { 1: 'Gold letter tiles', 2: 'Marble letter tiles' }],
    eback: ['Ena', { 1: 'Color stripes card back', 2: 'Galaxy card back', 3: 'Gold card back', 4: 'Swirl card back' }],
    gback: ['Go Fish', { 1: 'Goldfish card back' }],
    gincard: ['Gin Rummy', { 1: 'Red velvet card back', 2: 'Golden cards' }],
    manboard: ['Mancala', M], ffframe: ['Face Finder', { 1: 'Gold frames' }], carboard: ['Carrom', M], chboard: ['Chess', M],
    ccboard: ['Chinese Checkers', M], c4board: ['Four in a Row', M], ckboard: ['Checkers', M],
    mjset: ['Mahjong', { blue: 'Blue table and tile backs', red: 'Red velvet table and red tile backs' }],
    suboard: ['Sudoku', { neon: 'Neon board' }], solback: ['Solitaire', { galaxy: 'Galaxy card back' }]
  };
  // plays from account stats: "<game>:<mode>:w|l|d", and ":p" for solo games with no winner.
  // A best score shows a game was played at least once, even from before ":p" was counted.
  function counts(stats) {
    const by = {}, had = new Set(); let online = 0;
    for (const k in stats || {}) {
      const [g, key, r] = k.split(':');
      if (r === undefined) { if (/^best_/.test(key || '')) had.add(g); continue; }
      if (!/^[wldp]$/.test(r)) continue;
      const n = +stats[k] || 0; by[g] = (by[g] || 0) + n; if (key === 'online') online += n;
    }
    for (const g of had) if (!by[g]) by[g] = 1;
    const games = Object.keys(by).filter(g => by[g] > 0);
    return { played: games.reduce((s, g) => s + by[g], 0), unique: games.length, online };
  }
  const api = { LIST, UNLOCK, NAMES, counts, byId: id => LIST.find(a => a.id === id) };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ACH = api;
})(this);

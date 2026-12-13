# Games hub handoff

Notes for picking up work on games.kenndoesdev.com in a new chat. The code lives in the GitHub repo **danielken03/Games** (branch `main`). Vercel deploys every push to `main` within a minute or two.

## How the site is set up

- **Hosting:** Vercel, free (Hobby) plan. The free plan allows **at most 12 server functions**. To stay under that, every `/api/<name>` route goes through the single file `api/[name].js`, and each handler lives in `lib/fn/<name>.js`. **Never add new files to `api/`.** Register new handlers in the map in `api/[name].js` instead (the builders do this for you).
- **Database:** Upstash Redis (free plan, 500K commands a month), shared with the Gloop Gloop site (gloop.kenndoesdev.com, repo danielken03/Gloop-gloop). Hub keys for Gloop are prefixed `hub:gloop:` so the two sites don't collide.
- **Sign-in:** Firebase project `kenndoesdev-games`, used for sign-in only (Google and guest). The auth pages are proxied through games.kenndoesdev.com/__/auth (see `vercel.json`).
- **Developer account:** the developer key never goes in code or commits. Only its SHA-256 hash is used. The username "Daniel" is reserved for the developer.
- **Commits:** author `Daniel Kennedy <danielrkemail@gmail.com>`. Push with `git -c push.negotiate=true push origin main`. Test before pushing.

## Design rules

- Background is **#191919** everywhere.
- Every game shows a disclaimer that it was made with the help of AI.
- **No chat feature, ever.** This is for anti-bullying reasons. Players can only send friend requests and game invites. Any in-game communication must use preset buttons.
- Keep the owner's email address private.
- Usernames: unique, case-insensitive, ASCII only.
- **No brand-name game titles.** Use generic or original names (Sea Battle, Four in a Row, Wordsea, Ena, Face Finder), never trademarked ones like Battleship, Connect Four, Scrabble, Uno or Guess Who.
- **Every new piece of on-screen text needs a Chinese translation** in `i18n/zh.js` (see Languages below), except in Wordsea.
- **No Leave game button** during play (owner's choice, Dec 2026): the back arrow at the top left is the way out. Only Gloop Gloop keeps its Leave match button, because it has no back arrow. The Leave button beside Play again after a game ends stays.

## What's built

- **Multiplayer cards, in this order** (owner's order, Dec 2026; the side menu, How to play and the `STATS` list follow it): Gloop Gloop, Sea Battle (renamed from Battleship in Dec 2026, a Hasbro trademark; still at `/battleship/` with stats key `bs`), Pool, Mini Golf, Wordsea (a Scrabble-style crossword tile game, at `/wordsea/` with stats key `ws`), Ena (an Uno-like card game for 2 to 8 seats; renamed from Color Clash, still at `/cards/` with stats key `cards`), Mancala, Face Finder (a Guess Who-style game), Dots and Boxes, Carrom, Checkers, Chess, Backgammon, Four in a Row (renamed from Connect Four in Dec 2026, a Hasbro trademark; still at `/connect4/` with stats key `c4`), Tic Tac Toe, Mahjong (its card has a "Work in progress" badge, `.wip`, owner's request).
- **Single player section:** Sudoku and Minesweeper. Both have daily streaks.
- **Bots:** every two-player game has Easy, Normal and Hard bots, private rooms and quick match. **Exception: Mini Golf has no bots** (owner's choice, Dec 2026): only solo 9 or 18 holes, and online for **2 to 4 players**. **Wordsea:** bots are one-on-one only. Online is 2 to 4 real players: quick match fills up to 4 (30 seconds after the second player joins), and private rooms have 2 to 4 seats, need at least 2 players to start, and leave empty seats empty (never bots) (owner's choice). Mini Golf online works the same way.
- **Accounts:** per-game stats in View account, and leaderboards (Gloop, Sudoku, Minesweeper, Mini Golf) via `/api/times` and `/api/leaderboard`.
- **Elo ratings:** one rating per game, starting at 1200. It only changes in online games where both players are signed in. Bot games never count.
- **Friends:** add by username, accept or decline, recent players, online status, and "Invite a friend" on private room screens. No chat.
  - **Notification bubble** (Dec 2026): a number on the hub's account circle (and the Friends menu item) counting friend requests plus game invites waiting. Updates on each `ping` (every 30 seconds).
  - **Game invites** show as a pop-up on any page and are also listed at the top of the Friends screen with Join and dismiss (`Acct.joinInvite`, `Acct.dismissInvite` in `account.js`). Invites last 10 minutes.
  - **Friend stats** (Dec 2026): tap a friend to see their stats, Elo, bests and streaks (`dlg-fprofile`; server op `fprofile`, friends only). It shows only the games they've played, then one line naming the rest. `paintStats(S,E,N,el,playedOnly)` draws both this and View account.
- **Languages** (Dec 2026): English and Simplified Chinese (简体中文). The translate button (an "A" and "文" icon, the owner's choice over a globe) sits right of the menu button on the hub and opens `dlg-lang`. The choice is saved as localStorage `hub-lang` and applies to every page. **Wordsea stays English** (owner's choice): with Chinese on, it shows a one-time notice ("这是一款英文游戏", acknowledged with 我知道了, saved as `lang-en-ack`). Game names Gloop Gloop, Ena and Wordsea stay as they are; the rest use Chinese names (井字棋, 点格棋, 海战棋, 播棋, 四子棋, 双陆棋, 跳棋, 国际象棋, 台球, 迷你高尔夫, 猜脸, 克朗棋, 麻将, 数独, 扫雷). Mahjong uses Hong Kong terms (碰, 杠, 上, 胡, 番).
- **Offline mode** (Dec 2026): the site saves itself on the device (service worker `sw.js`), so the installed app opens and plays with no connection after one visit online. Offline, the hub shows a "You're offline" banner and hides online counts, Leaderboards and feedback; every game still plays solo or against bots (Gloop Gloop: solo only, its bots run on the server). Stats (`Acct.record`, `Acct.best`) and leaderboard times (`TimesLB.submit`) made offline wait in localStorage `games-outbox` and are sent when the connection comes back (`Acct.later`, `flush()` in `account.js`).
- **Favourites** (Dec 2026): a star beside each game card's ? adds it to favourites (`.fav`, localStorage `hub-favs`, a list of game paths, this device only). The side drawer has two tabs, All games and Favourites (`#tab-all`, `#tab-fav`, last choice saved as `hub-drawer-tab`); `paintDrawerGames()` hides the drawer links that aren't starred.
- **Emotes** (Dec 2026): in online games, a smiley button just left of the ? opens a wheel of five preset reactions (smile, clap, wow, sad, laugh) that pop up on the other players' screens with the sender's name. One every 1.5 seconds. Not shown in bot games. Gloop Gloop doesn't have it (no ? button there).

## Code layout

- **Hub:** `index.html` (game cards, side menu, info dialogs, How to play, stats list, leaderboards, account and friends dialogs) and `account.js` (sign-in, stats, Elo reporting, presence, invites).
- **Games:** one folder per game, each with its own `index.html` and `icon.svg`.
- **`emote.js`** (shared): every online game loads it after `account.js`. Each game's `netLink` calls `Emote.link(t, wrap)` when a match starts (the button hides again when the link closes), and its message loop skips anything `Emote.take(m, name, self, seat)` handles. Emotes ride the normal game messages (`{t:'emote',e:<0-4>}`), so the servers need nothing. In the builders the hook lives in the Four in a Row and Tic Tac Toe pages (copied by every builder) and in `NET_JS` in `tools/golf_parts.py`.
- **`lang.js` and `i18n/zh.js`** (Dec 2026): every page loads `lang.js` just before `account.js`. In English it does nothing. In Chinese it loads `i18n/zh.js` (`window.LANG_DICT`, one `"English":"中文"` pair per line, about 1,100 entries) and swaps text in the page, attributes (`aria-label`, `placeholder`, `title`, `alt`) and the page title, then keeps watching with a MutationObserver, so text the games write later gets translated too. No game code calls it; for canvas text or strings built in code use `Lang.t(str)`.
  - **Keys** are the English exactly as shown, spaces collapsed. A sentence with bold or other inline parts is one key including its tags (e.g. `"Tap <b>Notes</b> ..."`); the translation must keep the same tags. Parts that change are `{0}`, `{1}` (`"{0}'s turn":"轮到 {0}"`); the changing parts are translated too when they match a key. `{0}` patterns match the whole text, longest first.
  - **Context:** inside an element with `data-trctx="ship"` (Sea Battle's fleet lists), `ship:<name>` is used before `<name>`. Since the rename, `Battleship` itself means the ship (战列舰) and `Sea Battle` is the game (海战棋). A translation can write `{0:ship}` to use the same context for that part.
  - Add class `notr` to anything that must never be translated.
  - **Finding missing text:** open any page with `?langharvest=1`; `Lang.harvest` (a Set) collects every English string it couldn't translate. Check the dictionary with `python3 tools/check_i18n.py` (placeholders and tags must match).
- **`sw.js`** is generated by `python3 tools/build_sw.py` (it lists every page and file). **Rerun it when a game or file is added or removed.** Online, every same-origin request still goes to the network first (6-second timeout) and the response is saved; offline, the saved copy is used. `/api/` and `/__/` are never saved. Google sign-in and font files are saved on first use. `vercel.json` sends `sw.js` with `Cache-Control: no-cache`. Registered from `account.js` on every page. To test, use Playwright's `context.setOffline(true)` after the cache fills (58 files).
- **Server code:**
  - `lib/mp-core.js` is the shared two-player relay (rooms, quick match, results, Elo).
  - `lib/fn/cards.js` is the Ena table lobby (its own older copy; not yet switched to `lib/tables.js`). Ena has no builder: edit `cards/index.html` directly (`tools/cards_body.html` is an old copy and is not used).
  - `lib/tables.js` is a copy of the Ena table lobby turned into a reusable builder (options `prefix`, `game`, `quickMax`, `roomMax`, `minStart`). `lib/fn/ws.js` uses it for Wordsea (Redis keys `ws:`), `lib/fn/mj.js` for Mahjong (`mj:`) and `lib/fn/golf.js` for Mini Golf (`golf:t:`). Ena still uses its own `cards.js`; it could move onto `tables.js` later.
  - **Mahjong** (Dec 2026, `/mahjong/`, stats key `mj`) has no builder. Hong Kong style, no animal tiles, 3 faan minimum, half-shooter payments. Files: `mahjong/core.js` (tiles, shanten, hand readings; works in node for tests), `mahjong/rules-hk.js` (the HK scoring style: faan table, points, who pays), `mahjong/tiles.js` (original SVG tile art), `mahjong/index.html` (engine, bots, UI). **Scoring styles are modules:** a new style registers `MJ.styles.<id>` with the same shape as `rules-hk.js` (`score`, `points`, `settle`, `minFaan`, `rules`, `table`); the engine only calls those. Table rules on the menu: East round or full game, with or without flowers. Like Ena, the host's browser runs the game and empty seats become bots (quick match: Normal bots after the 30-second wait). Bot tuning is the `TUNE` object in `mahjong/index.html` (tested over thousands of simulated games: about 25 to 30% drawn hands; Hard beats Normal beats Easy). Elo is rated once per game for the top scorer.
  - `lib/fn/account.js` handles accounts, stats and friends.
  - `lib/fn/times.js` handles the leaderboards.
- **Word list:** `words/enable.txt` is ENABLE (public domain, about 173,000 words, lowercase, one per line), served at `/words/enable.txt`. Wordsea uses it, and **Boggle should share the same file** (and can reuse the bot levels in `words/easy.txt` / `normal.txt` / `blocked.txt`). ENABLE does not include newer words like QI or ZA.
- **Wordsea** has no builder: edit `wordsea/index.html` directly.
  - The host's browser runs the rules and checks every word, as in Ena. Guests get a score preview and word check before they play.
  - Bots use a full move finder over a compact trie of the word list.
  - **Bot vocabulary levels** (owner's request, Dec 2026): Easy plays only everyday words (`words/easy.txt`, about 12,000), Normal adds familiar but less common ones (`words/normal.txt`, about 34,800 in all), Hard plays anything in ENABLE. No bot plays `words/blocked.txt` (profanity and slurs: the LDNOOBW list plus `EXTRA_BLOCK` in the build script, which adds slurs it misses, e.g. YIDS, which a Hard bot played in testing). Every word a bot makes, across and down, must be in its level; players can still play any ENABLE word. Built by `tools/build_word_levels.py` from wordfreq frequencies plus SCOWL size levels (which keep out names and abbreviations), with hand-picked two-letter words; thresholds are at the top of the script. Sources and licences are in `words/README.md`; the How to play box credits wordfreq and SCOWL. In tests: Easy about 180 points a game, Normal 240, Hard 400 (each against itself).
  - The board layout, tile mix and letter values are Wordsea's own (`PREM`, `BAG` and `VAL` in the page).
  - Opening deal only: every player starts with at least one vowel (A E I O U; blanks and Y don't count). A rack without one swaps a random non-blank tile for a vowel from the bag (owner's rule, Dec 2026). Later draws are never adjusted.
  - Board styles: **Wood** (maple field, brown frame, cream tiles) and **Midnight** (black board, white grid, each player's tiles in their own color). The choice is saved as `ws-theme`.
  - Dragging (Dec 2026): resting a dragged tile over the board zooms in once around it; the zoomed view only moves when the player drags the board (no edge auto-scroll); it zooms out on Play, Swap, Pass, game end or the zoom-out button. Tray tiles slide apart to show where a dragged tile will land. Redraws wait until the finger lifts (an iPad Safari fix for stuck drag tiles). No Leave game button; the back arrow leaves.
  - **Definitions** (Dec 2026): tap a word in the line under the scores ("Alex played QUALIA for 32"), or tap any tile on the board, to open a pop-up with the meanings of the words through it. `lib/fn/define.js` (`/api/define?w=word`) asks **Merriam-Webster's Collegiate Dictionary** first (free non-commercial key, 1,000 lookups a day, in the Vercel environment variable `MW_DICT_KEY`; it never reaches the browser and nothing from it is stored), then the Wiktionary-based Free Dictionary API (dictionaryapi.dev) when Merriam-Webster has no entry, following "plural of X" entries to the base word. Offline it says to connect. The pop-up credits its source with a link. If the site ever shows ads, Merriam-Webster's free terms no longer apply.
  - **Move list** (Dec 2026): an arrow beside the last-move line (or tapping the line) opens every move of the game, newest first (`#hist`); every word in it opens its definition. The engine keeps the moves in `E.hist` (no board squares) and sends them to guests with the table (`pub.hist`).
  - Tiles taken back by tapping them or by Recall go to the left end of the tray in board order; a tile dragged back lands where it's dropped. Placed tiles can be dragged to another square. Safari fixes: a press finishes from `touchend` or lost pointer capture if the pointer lift never arrives, and pressing a tile never scrolls the page.
  - Online turns have no time limit (owner's choice). A player who leaves or stops checking in for 30 seconds has their tiles returned to the bag and play goes on; if only one player is left, they win.
  - Add `?wstest=1` to the URL for a test hook (`window.__ws`).
- **Builders, in `tools/`:** most two-player games are generated from the Four in a Row page (`connect4/index.html`). Run them from the repo root:
  - `tools/board_common.py` holds the shared game shell.
  - `tools/<game>_parts.py` holds each game's CSS, markup, how-to and code.
  - `python3 tools/build_<game>.py` builds the game. It writes `<slug>/index.html` and `icon.svg`, and registers the API route.
  - **Sea Battle has no builder.** Edit `battleship/index.html` directly, then copy its parts back into `tools/bs_parts.py` so the two stay in step.
  - **Mini Golf:** `tools/build_golf.py` strips the shell's bot panel and bot-difficulty code, swaps the shell's two-player online panel and queue code for a 2-to-4 player table lobby (`ONLINE_PANEL`, `LOBBY_HTML` and `NET_JS` in `tools/golf_parts.py`), and rewrites `lib/fn/golf.js` to use `lib/tables.js` after the shell's builder writes its two-player route. Physics constants are at the top of the physics section in `tools/golf_parts.py` (sand: `SAND`, `SAND_DRAG`; cup: `GRAV`, `DROP`, `CATCH`, `CATCH_V`, `RIM`, `RIM_PULL`, `IN_PULL`). The cup is a real hole: the ball only drops if it's slow enough, can lip out and curve, and skips over if hit too hard.
    - **Online play (Dec 2026):** 2 to 4 players. Quick match fills up to 4 (starts 30 seconds after the second player joins, or on "Start now"); private rooms have 2 to 4 spots (stepper on the menu), the host starts once at least 2 are in, and empty spots stay empty. There is no host authority: each browser plays its own putts and sends them to everyone through the table's message log (`move` messages with the putt and the resting spot), and a hole moves on when every player still in has finished it. Players are `g.ps[]` by seat; `g.seat` is you. Each seat has its own ball color (`COLORS`). Someone who leaves or stops checking in for 25 seconds drops out; if only you are left, you win. Rematch starts when everyone still at the table taps Play again. Elo: each signed-in player reports the winner (lowest total, no ties) with the tables `result` op.
    - **Holes:** the owner's 18 custom holes (Dec 2026) are the `HOLES` array in `tools/golf_parts.py`. Solo plays holes 1–9 or 1–18 in order. **Online games play 5 random holes**, picked by `pickHoles()` from a seed of the table id and round number so every player gets the same holes in the same order (a rematch picks a new set). Holes are designed in the **Mini Golf hole editor** artifact (slug `0dcde1fe-5783-4359-9e7b-f80e7dffb1b1`, https://claude.ai/artifact/2hsHv6NHtrodrCJFvomNyn), which saves each hole to its database as `holes/h1` … `holes/h18` (a `json` field holding `{par,out,start,cup,walls,bump,sand,water}`, 300×520 course units). Holes 1, 3 and 4 have no doc there; they are the original placeholders, which the owner kept. To apply future edits: `db_list` collection `holes`, update `HOLES`, rebuild, test, push.
    - **Leaderboards were reset** when the custom holes went in: Mini Golf Redis keys now end in `:v2` (`hub:times:golf:h9:v2`, `…:h18:v2`; see `key()` in `lib/fn/times.js`). Personal bests moved to account stat keys `best_h9v2` / `best_h18v2` and localStorage `golf-best2-9` / `golf-best2-18`. The old keys still hold the old scores (hidden) and can be deleted in the Upstash console. If the course changes again, bump the version the same way.
- **Test server:** `ACCOUNT_FAKE=1 node tools/server.js "$PWD" 8800` from the repo root (an absolute path; `.` fails with "Cannot find module 'api/[name].js'") serves the repo, runs the API, and fakes Redis and sign-in. Add `?fakeauth=1` to the hub URL to test accounts. Playwright tests drive it. Restart it after changing anything in `lib/` (it caches modules).

### Adding a two-player game to the hub

1. Write `tools/<game>_parts.py` and `tools/build_<game>.py`, then build it.
2. In `index.html`, add:
   - the game card (multiplayer list; ask the owner where it goes in the order)
   - the side-menu link
   - the `dlg-<key>` info dialog
   - the How to play entry
   - the `STATS` row
   - the `ONLINE` URL
3. In `account.js`, add the key to the `MP` regex and the `GAMES` map.
4. In `lib/fn/account.js`, add the key to the `GAMES` list.
5. Run `python3 tools/build_sw.py` so the new game works offline.
6. Add Chinese for the new game's text to `i18n/zh.js` (find it with `?langharvest=1`), then run `python3 tools/check_i18n.py`.

## To-do list

- **Boggle:** next, in a fresh chat. Reuse `words/enable.txt` (the trie code in `wordsea/index.html` can be copied). Needs an original name.
- **Mahjong:** more styles as modes (e.g. Malaysian with animal tiles), added as new `MJ.styles` modules.
- **Yahtzee:** port from the owner's Android project once it's uploaded. The dice animation comes from that project.
- **Ena:** custom cards mode, once the owner shares card ideas. (Dec 2026: tap a card to pick it, tap it again or the pile to play; cards fly between hands, deck and pile; pile sits mid-screen.)
- **Sea Battle:** ship art from the owner. (Dec 2026: classes reworked to Bomber, Scout and Gunner, with drag-aimed Bomb, Airstrike and Torpedo.)
- **Art:** avatar art from the owner (16 placeholder avatars for now). Face Finder faces could also be replaced with custom art.
- **Privacy policy page:** needed for Google sign-in branding.
- **Hub settings:** text size and button color.

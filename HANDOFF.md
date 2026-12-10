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

## What's built

- **Multiplayer cards, in this order:** Gloop Gloop, Tic Tac Toe, Dots and Boxes, Battleship, Mancala, Connect Four, Backgammon, Ena (an Uno-like card game for 2 to 8 seats; renamed from Color Clash in Dec 2026, still at `/cards/` with stats key `cards`), Checkers, Chess, Pool, Mini Golf, Face Finder (a Guess Who-style game), Carrom.
- **Single player section:** Sudoku and Minesweeper. Both have daily streaks.
- **Bots:** every two-player game has Easy, Normal and Hard bots, private rooms and quick match.
- **Accounts:** per-game stats in View account, and leaderboards (Gloop, Sudoku, Minesweeper, Mini Golf) via `/api/times` and `/api/leaderboard`.
- **Elo ratings:** one rating per game, starting at 1200. It only changes in online games where both players are signed in. Bot games never count.
- **Friends:** add by username, accept or decline, recent players, online status, and "Invite a friend" on private room screens. No chat.

## Code layout

- **Hub:** `index.html` (game cards, side menu, info dialogs, How to play, stats list, leaderboards, account and friends dialogs) and `account.js` (sign-in, stats, Elo reporting, presence, invites).
- **Games:** one folder per game, each with its own `index.html` and `icon.svg`.
- **Server code:**
  - `lib/mp-core.js` is the shared two-player relay (rooms, quick match, results, Elo).
  - `lib/fn/cards.js` is the Ena table lobby. Ena has no builder: edit `cards/index.html` directly (`tools/cards_body.html` is an old copy and is not used).
  - `lib/fn/account.js` handles accounts, stats and friends.
  - `lib/fn/times.js` handles the leaderboards.
- **Builders, in `tools/`:** most two-player games are generated from the Connect Four page. Run them from the repo root:
  - `tools/board_common.py` holds the shared game shell.
  - `tools/<game>_parts.py` holds each game's CSS, markup, how-to and code.
  - `python3 tools/build_<game>.py` builds the game. It writes `<slug>/index.html` and `icon.svg`, and registers the API route.
  - **Battleship has no builder.** Edit `battleship/index.html` directly, then copy its parts back into `tools/bs_parts.py` so the two stay in step.
- **Test server:** `ACCOUNT_FAKE=1 node tools/server.js . 8800` serves the repo, runs the API, and fakes Redis and sign-in. Add `?fakeauth=1` to the hub URL to test accounts. Playwright tests drive it.

### Adding a two-player game to the hub

1. Write `tools/<game>_parts.py` and `tools/build_<game>.py`, then build it.
2. In `index.html`, add:
   - the game card (multiplayer list, before "Single player")
   - the side-menu link
   - the `dlg-<key>` info dialog
   - the How to play entry
   - the `STATS` row
   - the `ONLINE` URL
3. In `account.js`, add the key to the `MP` regex and the `GAMES` map.
4. In `lib/fn/account.js`, add the key to the `GAMES` list.

## To-do list

- **Mahjong:** **Hong Kong style** (the owner learned it from friends in Malaysia, with no animal tiles). Keep scoring as its own module so other styles could be added later as modes.
- **Yahtzee:** port from the owner's Android project once it's uploaded. The dice animation comes from that project.
- **Boggle and Scrabble:** build together, since they share a word list. They need original names.
- **Ena:** custom cards mode, once the owner shares card ideas. (Dec 2026: tap a card to pick it, tap it again or the pile to play; cards fly between hands, deck and pile; pile sits mid-screen.)
- **Battleship:** ship art from the owner. (Dec 2026: classes reworked to Bomber, Scout and Gunner, with drag-aimed Bomb, Airstrike and Torpedo.)
- **Art:** avatar art from the owner (16 placeholder avatars for now). Face Finder faces could also be replaced with custom art.
- **Custom golf holes:** Mini Golf holes 10 to 18 are mirrors of 1 to 9 for now.
- **Privacy policy page:** needed for Google sign-in branding.
- **Hub settings:** text size and button color.

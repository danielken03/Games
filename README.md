# Games · kenndoesdev

The games hub at games.kenndoesdev.com: one site, one install, every game in its own folder.

- `/` is the hub page (side menu, account button, game cards with live player counts)
- `/gloop/` is Gloop Gloop (single player and multiplayer)
- `/api/[name].js` is the one server function for every route (handlers live in `lib/fn/`). See HANDOFF.md.
  - `leaderboard.js` for Gloop's leaderboards
  - `mp.js` for multiplayer matchmaking and matches (also gives the hub its online counts)
  - `feedback.js` for feedback and bug reports

## Setup

1. **Vercel:** import this repo as a new project (no build settings needed).
2. **Storage:** in the Vercel project, open Storage and connect **Upstash for Redis** (free tier). This powers leaderboards, multiplayer and saved feedback.
3. **Domain:** in Vercel, add `games.kenndoesdev.com` to the project. In Squarespace DNS, add the record Vercel shows (a CNAME named `games`).
4. **Feedback emails (optional):** make a free Resend account, then add these environment variables in Vercel:
   - `RESEND_API_KEY`, your Resend API key
   - `FEEDBACK_TO`, the email address reports should go to
   Without these, reports are still saved in Redis under `games:feedback`.

## Adding a game

Make a folder like `/battleship/` with its own `index.html`, link the site manifest (`/manifest.webmanifest`) so installs stay one app, and add a card for it on the hub and in the side menu.

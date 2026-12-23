// Rejoin: an online match survives a refresh, an app switch or a closed tab.
//
// While a match is on, the page keeps a copy of it in localStorage ('live:<game>'): the game's own
// snapshot of the board, plus every move sent or received since that snapshot. Reloading the page puts
// you straight back in (the game redraws the snapshot, then replays those moves). The other player sees
// "<name> is reconnecting… 1:42" and wins only if you stay away longer than the grace period.
// Leaving on purpose (the back arrow, after "Leave this game?") ends the match right away.
//
// The game page supplies the game-specific parts; this file has the shared ones:
//   Rejoin.track(base)         a match started (or was restored): base = {game, page, title, mid, pid, seat,
//                              oppName, oppAv, myName, grace}
//   Rejoin.log(mine, m)        a game message was sent (mine) or received since the last snapshot
//   Rejoin.save(state, extra)  state = the game's snapshot, or null when the game is mid-move (moves are kept)
//   Rejoin.end()               the match is over for good (left, forfeited, or the page moved on)
//   Rejoin.load(game)          a saved match still inside its grace period, or null (Rejoin.expired: one that ran out)
//   Rejoin.away(name, msLeft)  show (or with name null, hide) the reconnecting pill
//   Rejoin.confirmLeave()      Promise<boolean> for "Leave this game?"
//   Rejoin.pending()           every saved match still waiting, for the hub's Rejoin banner
// Delivery: each game message you send gets a number (m.q, Rejoin.nextQ) and stays in rec.pend until the
// server has taken it (Rejoin.ack). After a reload anything still pending is sent again, and the other side
// drops numbers it has already seen (Rejoin.seen), so a move cut off by the reload is never lost or doubled.
(function () {
  const PRE = 'live:';
  const LS = {
    get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set(k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  };
  let rec = null;
  const write = () => { if (rec && rec.state) { rec.t = Date.now(); LS.set(PRE + rec.game, rec); } };
  const SKIP = new Set(['emote', 'leave', 'timeout', 'live']);   // live: Curling's running updates of a throw
  const fresh = r => r && r.v === 1 && r.mid && r.state && Date.now() - (r.t || 0) < (r.grace || 120000) - 5000;

  const R = window.Rejoin = {
    track(base) { rec = Object.assign({ v: 1, ev: [], state: null }, rec && rec.mid === base.mid ? rec : {}, base, { t: Date.now() }); },
    log(mine, m) {
      if (!rec || !m || SKIP.has(m.t)) return;
      rec.ev.push(mine ? { o: 1, m } : { m });
      if (rec.ev.length > 200) rec.ev.splice(0, rec.ev.length - 200);
      if (rec.state) { rec.t = Date.now(); LS.set(PRE + rec.game, rec); }
    },
    save(state, extra) {
      if (!rec) return;
      if (state) { rec.state = state; rec.ev = []; }
      if (extra) Object.assign(rec, extra);
      rec.t = Date.now();
      if (rec.state) LS.set(PRE + rec.game, rec);
    },
    nextQ() { if (!rec) return 0; rec.qOut = (rec.qOut || 0) + 1; return rec.qOut; },
    pend(m) { if (!rec) return; rec.pend = (rec.pend || []).concat([m]).slice(-60); write(); },
    ack(qs) { if (!rec || !rec.pend || !qs.length) return; rec.pend = rec.pend.filter(m => !qs.includes(m.q)); write(); },
    seen(q) { if (!rec) return false; if (q <= (rec.qIn || 0)) return true; rec.qIn = q; return false; },
    end(game) { const k = game || rec && rec.game; if (k) LS.set(PRE + k, null); rec = null; },
    // a match too old to rejoin is dropped, and R.expired says so (the page can tell the player)
    load(game) { const r = LS.get(PRE + game); if (fresh(r)) return r; if (r) { LS.set(PRE + game, null); R.expired = r; } return null; },
    // bot games: a refresh puts you back where you were; leaving (back arrow, Leave, closing the tab) doesn't.
    // Kept in sessionStorage (gone with the tab) and only used when the page was reloaded or reached with back/forward.
    botSave(game, data) { try { sessionStorage.setItem('bot:' + game, JSON.stringify(data)); } catch (e) {} },
    botEnd(game) { try { sessionStorage.removeItem('bot:' + game); } catch (e) {} },
    botLoad(game) {
      let d = null; try { d = JSON.parse(sessionStorage.getItem('bot:' + game)); } catch (e) {}
      let nav = 'navigate'; try { const n = performance.getEntriesByType('navigation')[0]; if (n) nav = n.type; } catch (e) {}
      if (!d || (nav !== 'reload' && nav !== 'back_forward')) { R.botEnd(game); return null; }
      return d;
    },
    pending() {
      const out = [];
      try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.startsWith(PRE)) { const r = LS.get(k); if (fresh(r)) out.push(r); } } } catch (e) {}
      return out.sort((a, b) => b.t - a.t);
    },
  };

  // ---------- shared look ----------
  const css = `.rj-away{position:fixed;left:50%;top:calc(64px + env(safe-area-inset-top));transform:translateX(-50%);z-index:58;display:flex;align-items:center;gap:8px;
  padding:8px 14px;border-radius:999px;background:rgba(38,38,38,.96);border:1px solid rgba(245,197,66,.45);color:#f2f2f2;font:600 .9rem/1.2 system-ui,-apple-system,sans-serif;
  box-shadow:0 10px 28px rgba(0,0,0,.5);pointer-events:none;white-space:nowrap}
.rj-away[hidden]{display:none}
.rj-away i{width:9px;height:9px;border-radius:50%;background:#f5c542;animation:rj-pulse 1.2s ease-in-out infinite}
@keyframes rj-pulse{50%{opacity:.25}}
.rj-dlg{max-width:340px;width:calc(100% - 40px);border:1px solid rgba(255,255,255,.14);border-radius:22px;background:#232323;color:#f2f2f2;padding:22px;
  box-shadow:0 20px 60px rgba(0,0,0,.6);font:16px/1.5 system-ui,-apple-system,sans-serif}
.rj-dlg::backdrop{background:rgba(0,0,0,.55)}
.rj-dlg h3{margin:0 0 6px;font-size:1.3rem}
.rj-dlg p{margin:0 0 18px;color:#bdbdbd}
.rj-dlg .row{display:flex;gap:10px}
.rj-dlg button{flex:1;padding:13px;border-radius:999px;font:700 1rem system-ui,-apple-system,sans-serif;cursor:pointer;border:1px solid rgba(255,255,255,.16);background:#2e2e2e;color:#f2f2f2}
.rj-dlg button.leave{background:#e5484d;border-color:#e5484d;color:#fff}`;
  let styled = false;
  function style() { if (styled) return; styled = true; const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s); }

  let pill = null;
  R.away = (name, msLeft) => {
    style();
    if (!pill) { pill = document.createElement('div'); pill.className = 'rj-away'; pill.setAttribute('role', 'status'); pill.hidden = true; document.body.appendChild(pill); }
    if (!name) { pill.hidden = true; return; }
    const s = Math.max(0, Math.ceil(msLeft / 1000));
    pill.innerHTML = '<i></i><span></span>';
    pill.querySelector('span').textContent = name + ' is reconnecting… ' + Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
    pill.hidden = false;
  };

  R.confirmLeave = () => new Promise(res => {
    style();
    const d = document.createElement('dialog'); d.className = 'rj-dlg'; d.setAttribute('aria-labelledby', 'rj-t');
    d.innerHTML = '<h3 id="rj-t">Leave this game?</h3><p>Leaving ends the match, and the other player wins.</p><div class="row"><button type="button" class="stay">Stay</button><button type="button" class="leave">Leave</button></div>';
    const done = v => { d.close(); d.remove(); res(v); };
    d.querySelector('.stay').onclick = () => done(false);
    d.querySelector('.leave').onclick = () => done(true);
    d.addEventListener('cancel', e => { e.preventDefault(); done(false); });
    document.body.appendChild(d); d.showModal(); d.querySelector('.stay').focus();
  });
})();

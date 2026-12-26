// How to play opens by itself every time a game page is opened, until the player ticks
// "Don't show this again" on the card (kept per game, on this device). The ? button always opens it.
//
// It stays closed when the page is picking up a match or a bot game (Rejoin, a refresh, the browser's
// back and forward buttons), so it never covers a game that is already running.
// A player arriving from an invite reads it first: account.js waits for HowTo.ready before joining the room.
// The hub shows the same cards through howto-view.js, which sets HOWTO_PAGE.
// Every game page needs id="howto" (a <dialog> with a .dlg inside; Gloop Gloop has its own .howcard)
// and a button that opens it: #helpbtn, or [data-howto] in Gloop Gloop.
(function () {
  const KEY = 'howto-off';   // {"/chess/": 1}
  const page = window.HOWTO_PAGE || location.pathname.replace(/index\.html$/, '');
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
  const write = off => { const o = read(); if (off) o[page] = 1; else delete o[page]; try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} };
  let done; const ready = new Promise(r => { done = r; });
  window.HowTo = { ready, off: () => !!read()[page] };

  const css = `#howto a{color:#ffd166;overflow-wrap:anywhere}
.howoff{position:sticky;bottom:0;z-index:1;display:flex;align-items:center;gap:12px;box-sizing:border-box;cursor:pointer;user-select:none;-webkit-user-select:none;
  font-size:1rem;font-weight:600;line-height:1.3;text-align:left;color:var(--ink,#f3f1ec)}
.dlg>.howoff{margin:4px -22px -22px;padding:15px 22px;background:var(--surface,#222);border-top:1px solid var(--line,#333)}
.dlg>.howhead{position:sticky;top:0;z-index:2;display:flex;flex-direction:column;gap:12px;margin:-22px -22px 4px;padding:20px 64px 14px 22px;background:var(--surface,#222);border-bottom:1px solid var(--line,#333)}
.howcard{max-height:calc(100% - 16px);overflow:auto;padding-top:0!important;padding-bottom:0!important}
.howcard>*{flex:none}
.howcard>.howhead{position:sticky;top:0;z-index:2;align-self:stretch;margin:0 -20px;padding:18px 20px 6px;background:linear-gradient(var(--card),var(--card)),var(--bg)}
.howcard>.howoff{justify-content:center;align-self:stretch;margin:6px -20px 0;padding:12px 20px 16px;background:linear-gradient(var(--card),var(--card)),var(--bg)}
.howoff input{appearance:none;-webkit-appearance:none;flex:none;width:24px;height:24px;margin:0;border:2px solid #77746e;border-radius:7px;background:#191919;cursor:pointer}
.howoff input:checked{border-color:#ffd166;background:#ffd166 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%232a2003' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12.5l5 5 9-11'/%3E%3C/svg%3E") center/18px no-repeat}
.howoff input:focus-visible{outline:3px solid #ffd166;outline-offset:2px}`;

  const navType = () => { try { return performance.getEntriesByType('navigation')[0].type; } catch (e) { return 'navigate'; } };
  const resuming = () => document.body.classList.contains('playing') || /^(reload|back_forward)$/.test(navType()) ||
    !!(window.Rejoin && Rejoin.pending().some(r => r.page === page));

  function start() {
    const card = document.getElementById('howto'), box = card && card.querySelector('.dlg,.howcard');
    if (!box) { done(); return; }
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    // the title and the x stay at the top while the card scrolls (Sea Battle's "1 of 3" goes with them)
    const x = box.querySelector(':scope > .x,:scope > .xclose'), h = box.querySelector(':scope > h3,:scope > h2');
    if (x && h) {
      const head = document.createElement('div'); head.className = 'howhead';
      box.prepend(head); head.append(x, ...box.querySelectorAll(':scope > .howstep'), h);
    }
    const l = document.createElement('label'); l.className = 'howoff';
    l.innerHTML = '<input type="checkbox" id="howoff"><span>Don\'t show this again</span>';
    const cb = l.firstChild; cb.checked = HowTo.off(); cb.onchange = () => write(cb.checked);
    box.appendChild(l);
    const opener = document.getElementById('helpbtn') || document.querySelector('[data-howto]');
    // Gloop Gloop's bot frames and pages inside another page never show it
    // Play on the hub's copy of this card: it was read a moment ago
    let read = false; try { read = !window.HOWTO_PAGE && sessionStorage.getItem('howto-read') === page; if (read) sessionStorage.removeItem('howto-read'); } catch (e) {}
    if (!opener || read || HowTo.off() || resuming() || window.top !== window || new URLSearchParams(location.search).has('bot') || new URLSearchParams(location.search).has('game')) { done(); return; }
    const isOpen = () => card.tagName === 'DIALOG' ? card.open : !card.hidden;
    opener.click();
    if (!isOpen()) { done(); return; }
    const mo = new MutationObserver(() => { if (!isOpen()) { mo.disconnect(); done(); } });
    mo.observe(card, { attributes: true, attributeFilter: ['open', 'hidden'] });
  }
  // after the page's own script has run and put back any saved game
  const go = () => setTimeout(start, 0);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();

// The ? on a hub game card opens that game's own How to play card, without entering the game
// (owner's request, Dec 2026). The card is read from the game's page each time, so there is only one
// copy of the text and pictures: change it in the game and the hub shows the change.
//
// HowToView.open('/chess/') fetches the page, keeps its styles and its #howto, and shows them in a
// see-through full-screen frame. None of the game's code runs there (no sign-in, rejoin or sounds), except the
// parts marked "// <howto-card>" ... "// </howto-card>" that draw the cards of the games in CODE below.
(function () {
  const $h = "const $=id=>document.getElementById(id);";
  const CODE = {
    '/gloop/': { before: $h + "const label=l=>String(2**l);", after: 'openHowto();' },
    '/battleship/': { before: $h + "let mode='advanced';", after: "openGuide('advanced');" },
    '/mahjong/': { src: ['/mahjong/core.js', '/mahjong/rules-hk.js', '/mahjong/tiles.js'],
      before: $h + "const STYLE='hk',T=(k,c,a)=>MJ.tileHTML(k,c,a),esc=t=>String(t).replace(/[&<>\"]/g,c=>'&#'+c.charCodeAt(0)+';');", after: '' }
  };
  const safe = s => s.replace(/<\/script/gi, '<\\/script');
  let frame = null, from = null, turn = 0;

  function close() {
    turn++;
    if (!frame) return;
    frame.remove(); frame = null; document.documentElement.style.overflow = '';
    if (from && document.contains(from)) from.focus();
  }

  // runs inside the frame
  function card(page, go) {
    const c = document.getElementById('howto'), tell = m => parent.postMessage({ howtoView: m }, location.origin === 'null' ? '*' : parent.location.origin);
    const leave = e => { if (e) e.stopImmediatePropagation(); tell('play'); };
    const shut = () => { if (c.tagName === 'DIALOG') { if (c.open) c.close(); } else c.hidden = true; };
    for (const b of c.querySelectorAll('.x,.xclose,[data-close]')) b.addEventListener('click', shut);
    c.addEventListener('click', e => { if (e.target === c) shut(); });
    // Solitaire has a card for each mode: show both, each under its name
    for (const p of c.querySelectorAll('[data-how]')) {
      const h = document.createElement('h4'); h.textContent = p.dataset.how[0].toUpperCase() + p.dataset.how.slice(1);
      h.style.cssText = 'margin:4px 0 -4px;font-size:1.05rem'; p.hidden = false; p.before(h);
    }
    // "Let's play" on the last page of a card with pictures goes to the game
    const next = document.getElementById('hownext');
    if (next) next.addEventListener('click', e => { if (next.classList.contains('wide')) leave(e); }, true);
    go();
    if (c.tagName === 'DIALOG') { if (!c.open) c.showModal(); c.addEventListener('close', () => tell('close')); }
    else { c.hidden = false; new MutationObserver(() => { if (c.hidden) tell('close'); }).observe(c, { attributes: true, attributeFilter: ['hidden'] }); }
    addEventListener('keydown', e => { if (e.key === 'Escape') shut(); });
    const show = () => {
      const foot = c.querySelector('.howoff');
      if (foot) { const a = document.createElement('button'); a.type = 'button'; a.className = 'howplay'; a.textContent = 'Play'; a.onclick = leave; foot.append(a); }
      tell('ready');
    };
    const lang = window.Lang && Lang.ready ? Lang.ready : Promise.resolve();
    addEventListener('load', () => setTimeout(() => lang.then(show, show), 30));
  }

  async function open(page, opener) {
    close(); from = opener || null;
    const me = ++turn;
    let html;
    try { const r = await fetch(page); if (!r.ok) throw 0; html = await r.text(); } catch (e) { html = ''; }
    if (me !== turn) return;
    const d = new DOMParser().parseFromString(html, 'text/html'), c = d.getElementById('howto');
    if (!c) { if (html) location.href = page; return; }   // no card to show: the game itself opens it
    const own = CODE[page], parts = [];
    if (own) for (const s of d.scripts) if (!s.src) for (const m of s.textContent.matchAll(/\/\/ <howto-card>([\s\S]*?)\/\/ <\/howto-card>/g)) parts.push(m[1]);
    const css = [...d.querySelectorAll('link[rel=stylesheet],link[rel=preconnect],style')].map(e => e.outerHTML).join('\n');
    const src = [...(page === '/wordsea/' ? [] : ['/lang.js']), ...(own && own.src || [])].map(s => `<script src="${s}"><\/script>`).join('');
    const doc = `<!DOCTYPE html><html lang="en" data-look="original"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="${page}">${css}
<style>html,body{background:transparent!important;margin:0;height:100%;min-height:0!important;overflow:hidden!important}body::before,body::after{display:none!important}
.howcard{background:linear-gradient(var(--card),var(--card)),var(--bg)!important}
.howoff .howplay{margin:-4px 0 -4px auto;min-height:40px;padding:0 20px;border:0;border-radius:999px;background:#ffd166;color:#2a2003;font:inherit;font-weight:700;cursor:pointer;width:auto;flex:none}
.howoff .howplay:focus-visible{outline:3px solid #fff;outline-offset:2px}</style>
<script>window.HOWTO_PAGE=${JSON.stringify(page)}<\/script>${src}</head><body>${c.outerHTML}
<script>(${safe(card.toString())})(${JSON.stringify(page)},()=>{${own ? safe(own.before + parts.join('\n') + own.after) : ''}})<\/script><script src="/howto.js"><\/script></body></html>`;
    frame = document.createElement('iframe'); frame.title = 'How to play'; frame.dataset.page = page;
    frame.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;border:0;z-index:1000;background:transparent;color-scheme:dark;opacity:0';
    frame.srcdoc = doc; document.body.append(frame); document.documentElement.style.overflow = 'hidden';
    const f = frame; setTimeout(() => { if (frame === f) f.style.opacity = 1; }, 2500);   // never leave it unseen if a font or script is slow
  }
  addEventListener('message', e => {
    if (!frame || e.source !== frame.contentWindow || !e.data) return;
    const m = e.data.howtoView;
    if (m === 'ready') { frame.style.opacity = 1; frame.contentWindow.focus(); }
    else if (m === 'close') close();
    else if (m === 'play') {   // just read it: howto.js skips opening it once
      try { sessionStorage.setItem('howto-read', frame.dataset.page); } catch (x) {}
      location.href = frame.dataset.page;
    }
  });
  window.HowToView = { open, close };
})();

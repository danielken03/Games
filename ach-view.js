// Achievements on every page (hub and games; account.js loads this in the games):
//   - the trophy button beside a game's ? opens that game's achievements
//   - the pop-up at the bottom when one is earned, during games too (owner's requests, Dec 27, 2026)
//   - the card for one achievement: "Achievement badge", then a line and a picture for each thing it unlocks,
//     with a checkmark on every line once it's earned
// What unlocks what is UNLOCK in ach.js. Pictures of game looks are unl/<kind>-<key>.webp (tools/build_unlock_pics.py);
// username colors and fonts, avatar backgrounds and shirts are drawn here from the player's own name and avatar.
(function () {
  if (window.AchView) return;
  const T = s => window.Lang && Lang.t ? Lang.t(s) : s;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const CHECK = () => '<svg class="av-ck" viewBox="0 0 24 24" role="img" aria-label="' + esc(T('Unlocked')) + '"><circle cx="12" cy="12" r="11" fill="#3fae5a"/><path d="M6.8 12.6l3.5 3.5 7-7.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const TROPHY = '<svg viewBox="0 0 24 24" fill="none" stroke="#ffd166" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4h10v6a5 5 0 0 1-10 0zM7 5.5H3.8V7A3.6 3.6 0 0 0 7.3 10.6M17 5.5h3.2V7a3.6 3.6 0 0 1-3.5 3.6M12 15v4M8 20h8"/></svg>';
  const names = () => window.ACH ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = '/ach.js'; s.onload = ok; s.onerror = () => { s.remove(); no(); }; document.head.appendChild(s); });
  // every selector starts with .achv twice so a game's own styles for buttons, lists and pictures don't get in
  const D = '.achv.achv', css = document.createElement('style');
  css.textContent = `
dialog${D}{box-sizing:border-box;position:fixed;inset:0;margin:auto;width:min(400px,calc(100vw - 32px));max-width:none;height:fit-content;max-height:calc(100dvh - 48px);padding:0;overflow:auto;overscroll-behavior:contain;border:1px solid #3a3a3a;border-radius:22px;background:#222;color:#f3f1ec;font:500 1rem/1.4 Inter,system-ui,var(--cjk,sans-serif),sans-serif;text-align:left;box-shadow:0 30px 80px rgba(0,0,0,.6);letter-spacing:normal;touch-action:auto;user-select:none;-webkit-user-select:none}
dialog${D}:not([open]){display:none}dialog${D}::backdrop{background:rgba(0,0,0,.6)}
${D} *{box-sizing:border-box}
${D} .av-head{position:sticky;top:0;z-index:2;padding:20px 64px 12px 20px;background:#222;border-bottom:1px solid #333}
${D} h3{margin:0;padding:0;font:700 1.35rem/1.25 var(--display,Inter),Inter,system-ui,sans-serif;color:#f3f1ec;text-transform:none;letter-spacing:normal;text-align:inherit}
${D} .av-x{position:absolute;top:12px;right:12px;z-index:3;display:grid;place-items:center;width:40px;height:40px;min-width:0;min-height:0;margin:0;padding:0;border:0;border-radius:50%;background:#333;color:#f3f1ec;font:600 1.4rem/1 Inter,system-ui,sans-serif;cursor:pointer;box-shadow:none}
${D} button:focus-visible,${D} li:focus-visible{outline:3px solid #ffd166;outline-offset:3px}
${D} .av-who{display:flex;align-items:center;gap:8px;margin:6px -44px 0 0;font-weight:600}${D} .av-who .av-cnt{margin-left:auto;color:#a6a39c;font-variant-numeric:tabular-nums}
${D} ul.av-grid{list-style:none;margin:0;padding:18px 14px 22px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 10px}
${D} .av-grid li{display:flex;flex-direction:column;align-items:center;gap:7px;margin:0;padding:0;border:0;border-radius:12px;background:none;text-align:center;font-size:.85rem;font-weight:600;line-height:1.25;color:#f3f1ec;cursor:pointer;-webkit-tap-highlight-color:transparent}
${D} .av-grid img{width:72px;height:72px;margin:0}${D} .av-grid li.off{color:#a6a39c}${D} .off>img{filter:grayscale(1);opacity:.32}
${D} .av-one{padding:26px 20px 20px;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center}
${D} .av-one>img{width:112px;height:112px;margin:0 0 8px}${D} .av-one p{margin:0;color:#a6a39c;font-size:.92rem}
${D} .av-lines{align-self:stretch;margin:14px 0 0;border:1px solid #3a3a3a;border-radius:16px;background:#2a2a2a;text-align:left}
${D} .av-ln{display:grid;grid-template-columns:1fr 24px;align-items:center;gap:0 12px;padding:14px 16px;font-weight:700;font-size:.98rem;line-height:1.35}${D} .av-ln+.av-ln{border-top:1px solid #3a3a3a}
${D} .av-ck{width:24px;height:24px;display:block;flex:none}
${D} .av-pics{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px;margin-top:12px;padding:16px 10px;border-radius:12px;background:#191919;min-width:0}
${D} .av-pics img{display:block;width:auto;height:auto;max-width:min(180px,100%);max-height:110px;margin:0}${D} .av-pics.two img{max-width:46%}
${D} .av-nm{font-size:1.45rem;font-weight:700;line-height:1.3;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
${D} .av-pics .acct-av,.ach-pop.ach-pop .acct-av{width:auto;height:auto;flex:none}
${D} .av-pics.many{display:grid;grid-template-columns:repeat(4,44px);gap:10px}
${D} .av-btn{align-self:stretch;margin:14px 0 0;padding:13px 18px;border:0;border-radius:999px;background:#ffd166;color:#2a2003;font:700 1rem Inter,system-ui,sans-serif;cursor:pointer;width:auto;height:auto}
${D} .av-err{color:#ff8a80!important;min-height:0}${D} .av-err:empty{display:none}
${D} .av-got{padding:16px 20px 20px;display:grid;gap:18px}${D} .av-got .av-top{display:flex;align-items:center;gap:12px;text-align:left}${D} .av-got .av-top img{width:52px;height:52px;flex:none;margin:0}${D} .av-got .av-top b{display:block;font-weight:700;line-height:1.25}${D} .av-got small{color:#a6a39c;font-size:.85rem;font-weight:500}${D} .av-got .av-lines{margin-top:10px}
.ach-pop.ach-pop{box-sizing:border-box;position:fixed;inset:auto auto calc(14px + env(safe-area-inset-bottom)) 50%;margin:0;transform:translateX(-50%);z-index:96;width:max-content;max-width:min(400px,calc(100vw - 20px));height:auto;overflow:visible;display:flex;align-items:center;gap:10px;padding:8px 6px 8px 10px;border:1px solid #6b5a2c;border-radius:16px;background:#262626;box-shadow:0 12px 36px rgba(0,0,0,.6);color:#f3f1ec;font:600 .9rem/1.25 Inter,system-ui,var(--cjk,sans-serif),sans-serif;letter-spacing:normal;text-align:left;pointer-events:none;user-select:none;-webkit-user-select:none;animation:ach-pop .35s cubic-bezier(.2,.9,.25,1.15)}
@keyframes ach-pop{from{opacity:0;transform:translate(-50%,120%)}}@media (prefers-reduced-motion:reduce){.ach-pop.ach-pop{animation:none}}
.ach-pop.ach-pop>img{width:40px;height:40px;margin:0;flex:none}
.ach-pop .ap-t{min-width:0;flex:1 1 auto;display:block}.ach-pop .ap-t b{display:block;font-weight:700;overflow-wrap:anywhere}.ach-pop .ap-t small{display:block;color:#a6a39c;font-weight:500;font-size:.78rem}
.ach-pop .ap-p{display:flex;align-items:center;flex:none;gap:5px}.ach-pop .ap-p img{display:block;width:auto;height:auto;max-width:52px;max-height:38px;margin:0}.ach-pop .ap-p .acct-av+.acct-av{margin-left:-20px;box-shadow:0 0 0 2px #262626}
.ach-pop.many .ap-p img{max-width:38px;max-height:30px}.ach-pop.many .ap-t{min-width:122px}.ach-pop.many.many{gap:8px}.ach-pop .ap-n{font-size:1.25rem;font-weight:800;line-height:1.2}
.ach-pop.ach-pop button{pointer-events:auto;display:grid;place-items:center;flex:none;width:auto;height:36px;min-width:0;min-height:0;margin:0;border:0;border-radius:999px;font:700 .85rem Inter,system-ui,var(--cjk,sans-serif),sans-serif;cursor:pointer;box-shadow:none}
.ach-pop.ach-pop .go{padding:0 14px;background:#ffd166;color:#2a2003}.ach-pop.ach-pop .no{width:34px;padding:0;background:none;color:#a6a39c}.ach-pop button:focus-visible{outline:3px solid #ffd166;outline-offset:1px}
.ach-right{display:flex;gap:8px;flex:none}.iconbtn.achbtn svg{width:23px;height:23px}
.top>.ach-right{margin-left:8px}.top>.iconbtn{flex:none}.top>.ach-pad{flex:0 1 60px;height:1px}.top>.ach-pad~.t,.top>.ach-pad~.ttl{margin-left:auto;margin-right:auto}
/* online games: the emote button goes left of the trophy, and the name moves over to make room */
.ach-right .emote-btn{right:calc(100% + 60px)}.top:has(.ach-right .emote-btn:not([hidden]))>.ach-pad{display:none}.top:has(.emote-btn:not([hidden]))>.ach-right{margin-left:60px}
.top:has(.ach-right .emote-btn:not([hidden]))>.t{min-width:0;padding:0 4px 0 8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media (max-width:400px){.top:has(.ach-right .emote-btn:not([hidden]))>.t{padding:0 0 0 6px;font-size:.92rem}}
/* Solitaire turned sideways on a phone: these turn with it (its bottom is the left edge of the screen) */
body.rot dialog${D}{inset:auto;left:50%;top:50%;margin:0;transform:translate(-50%,-50%) rotate(90deg);width:min(480px,calc(100vh - 40px));max-height:calc(100vw - 24px)}
body.rot .ach-pop.ach-pop{inset:50% auto auto calc(10px + env(safe-area-inset-left));transform-origin:0 0;transform:rotate(90deg) translate(-50%,-100%);max-width:min(400px,calc(100vh - 20px));animation-name:ach-fade}@keyframes ach-fade{from{opacity:0}}`;
  document.head.appendChild(css);

  // ---------- what an achievement gives ----------
  // [[kind, [keys]], ...] in the order colors, fonts, backgrounds, shirts, then the game's own looks
  const KINDS = ['nc', 'nf', 'bg', 'sh'];
  const gives = id => [...KINDS, ...Object.keys(ACH.NAMES)].map(k => [k, Object.keys(ACH.UNLOCK[k]).filter(i => ACH.UNLOCK[k][i] === id)]).filter(x => x[1].length);
  const list = a => window.Lang && Lang.lang === 'zh' && !Lang.englishOnly ? a.map(T).join('、') : a.length < 3 ? a.join(' and ') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
  const say = (one, many, l) => T(l.length > 1 ? many : one).replace('{0}', () => list(l));
  function words(k, ks) {
    if (k === 'nc') return say('Unlocks {0} username color', 'Unlocks {0} username colors', ks.map(i => Acct.NC[i][0]));
    if (k === 'nf') return say('Unlocks {0} username font', 'Unlocks {0} username fonts', ks.map(i => Acct.NF[i][0]));
    if (k === 'bg') return ks.length > 12 ? T('Unlocks 16 gloop color avatar backgrounds') : say('Unlocks {0} avatar background', 'Unlocks {0} avatar backgrounds', ks.map(i => Acct.AVX.BG[i][0]));
    if (k === 'sh') return say('Unlocks {0} shirt color', 'Unlocks {0} shirt colors', ks.map(i => Acct.AVX.SHIRT[i][0]));
    return say('Unlocks {0}', 'Unlocks {0}', ks.map(i => ACH.NAMES[k][1][i]));
  }
  // p: whose name and avatar to draw it on
  const person = p => p || Acct.profile || { name: T('Player'), av: 0 };
  const face = (p, o, size) => { const av = person(p).av; return Acct.avatar(Acct.avEncode({ ...Acct.avDecode(av >= 97 && av <= 99 ? 0 : av), ...o }), size); };
  const nameIn = (p, k, i) => Acct.nameCss({ nc: k === 'nc' ? +i : i * 100 });
  function pics(k, ks, p, small) {
    if (k === 'nc' || k === 'nf') return ks.map(i => `<span class="notr ${small ? 'ap-n' : 'av-nm'}" style="${nameIn(p, k, i)}">${small ? 'Aa' : esc(person(p).name)}</span>`).join('');
    if (k === 'bg' || k === 'sh') return (small ? ks.slice(0, 3) : ks).map(i => face(p, { [k]: +i }, small ? 36 : ks.length > 12 ? 44 : ks.length > 3 ? 52 : 64)).join('');
    return (small ? ks.slice(0, 2) : ks).map(i => `<img src="/unl/${k}-${i}.webp" alt="">`).join('');
  }
  const line = (t, got, pic, n) => `<div class="av-ln"><span class="notr">${esc(t)}</span>${got ? CHECK() : '<span></span>'}${pic ? `<div class="av-pics${n > 12 ? ' many' : n === 2 ? ' two' : ''}">${pic}</div>` : ''}</div>`;
  const lines = (id, got, p) => '<div class="av-lines">' + line(T('Achievement badge'), got) + gives(id).map(([k, ks]) => line(words(k, ks), got, pics(k, ks, p), ks.length)).join('') + '</div>';

  // ---------- cards ----------
  const X = () => `<button class="av-x notr" type="button" aria-label="${esc(T('Close'))}">×</button>`;
  function card(label, html) {
    const d = document.createElement('dialog'), from = document.activeElement; d.className = 'achv'; d.setAttribute('aria-label', label); d.innerHTML = html;
    d.addEventListener('click', e => { if (e.target === d || e.target.closest('.av-x')) d.close(); });
    d.addEventListener('keydown', e => e.stopPropagation());   // typing here isn't a move in the game behind
    d.addEventListener('close', () => { d.remove(); if (from && from.isConnected && from.focus) from.focus({ preventScroll: true }); });
    document.body.appendChild(d); d.showModal(); d.scrollTop = 0; return d;
  }
  // one achievement. o: { got, who (their profile), action: { label, run } } (the developer's Give it)
  async function detail(id, o = {}) {
    await names(); const a = ACH.byId(id); if (!a) return null;
    const act = o.action, d = card(T(a.name), `${X()}<div class="av-one${o.got ? '' : ' off'}"><img src="/badge.svg" alt="${o.got ? 'Earned' : 'Not earned yet'}"><h3>${esc(a.name)}</h3><p>${esc(a.cat)}</p>${lines(id, o.got, o.who)}${act ? `<button class="av-btn" type="button">${esc(act.label)}</button><p class="av-err" aria-live="polite"></p>` : ''}</div>`);
    if (act) { const b = d.querySelector('.av-btn'); b.onclick = async () => { b.disabled = true; try { await act.run(); d.close(); } catch (e) { d.querySelector('.av-err').textContent = e.message; b.disabled = false; } }; }
    return d;
  }
  // several just earned: the View button on the pop-up
  async function got(ids) {
    await names();
    return card(T('Achievements unlocked'), `${X()}<div class="av-head"><h3>Achievements unlocked</h3></div><div class="av-got">` + ids.map(id => ACH.byId(id)).filter(Boolean).map(a => `<div><div class="av-top"><img src="/badge.svg" alt=""><div><b>${esc(a.name)}</b><small>${esc(a.cat)}</small></div></div>${lines(a.id, true)}</div>`).join('') + '</div>');
  }
  // one game's achievements: the trophy button
  async function game(cat) {
    await names(); const p = Acct.profile, have = (p && p.ach) || {}, l = ACH.LIST.filter(a => a.cat === cat);
    if (!l.length) return card(T('Achievements'), `${X()}<div class="av-head"><h3>Achievements</h3><div class="av-who"><span>No achievements for this game yet.</span></div></div>`);
    const d = card(T('Achievements'), `${X()}<div class="av-head"><h3>Achievements</h3><div class="av-who">${p ? `${Acct.avatar(p.av, 26)}<span class="notr" style="${Acct.nameCss(p)}">${esc(p.name)}</span>` : '<span>Sign in on the home screen to earn achievements.</span>'}<span class="av-cnt notr">${l.filter(a => have[a.id]).length}/${l.length}</span></div></div>`
      + `<ul class="av-grid">${l.map(a => `<li data-a="${a.id}" role="button" tabindex="0" class="${have[a.id] ? '' : 'off'}"><img src="/badge.svg" alt="${have[a.id] ? 'Earned' : 'Not earned yet'}"><span>${esc(a.name)}</span></li>`).join('')}</ul>`);
    const open = e => { const li = e.target.closest('li[data-a]'); if (li) detail(li.dataset.a, { got: !!have[li.dataset.a] }); };
    d.addEventListener('click', open); d.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('li')) { e.preventDefault(); open(e); } });
    return d;
  }

  // ---------- the pop-up ----------
  // Right away, wherever the player is. More earned while it's up join it: one shows its name and award, more than one a count and View.
  // Taps go through it to the game, except on its buttons.
  let pop = null, shown = [], till = 0, busy = false;
  const drop = () => { if (pop) pop.remove(); pop = null; shown = []; };
  async function check() {
    let q = Acct.achQueue(); if (busy || !q.length || !Acct.profile || document.hidden) return;
    if (q.includes('account')) {   // the first one has its own card, on the hub
      if (!Acct.achIntro) { q = q.filter(x => x !== 'account'); if (!q.length) return; }
      else { if (document.querySelector('dialog[open]')) return; Acct.achQueue(q.filter(x => x !== 'account')); Acct.achIntro(); return; }
    }
    busy = true; try { await names(); } catch (e) { busy = false; return; } busy = false;
    q = Acct.achQueue(); const now = q.filter(x => x !== 'account'); Acct.achQueue(q.filter(x => x === 'account'));
    shown = [...new Set([...shown, ...now.filter(id => ACH.byId(id))])]; if (!shown.length) return;
    const many = shown.length > 1, a = ACH.byId(shown[0]), g = shown.flatMap(gives), el = document.createElement('div');
    el.className = 'ach-pop notr' + (many ? ' many' : ''); el.setAttribute('role', 'status');
    el.innerHTML = `<img src="/badge.svg" alt=""><span class="ap-t"><b>${esc(many ? T('{0} achievements unlocked').replace('{0}', shown.length) : T(a.name))}</b>${many ? '' : `<small>${esc(T('Achievement unlocked'))}</small>`}</span>`
      + (g.length ? `<span class="ap-p">${g.slice(0, 2).map(([k, ks]) => pics(k, ks, null, true)).join('')}</span>` : '')
      + (many ? `<button class="go" type="button">${esc(T('View'))}</button>` : '') + `<button class="no" type="button" aria-label="${esc(T('Dismiss'))}">✕</button>`;
    const ids = shown; el.querySelector('.no').onclick = drop; if (many) el.querySelector('.go').onclick = () => { drop(); got(ids); };
    if (pop) { pop.remove(); el.style.animation = 'none'; } pop = el; till = Date.now() + (many ? 9000 : 6000); place();
  }
  // on top of everything, inside an open pop-up window if there is one (outside it, its buttons wouldn't work), and above an invite
  function place() {
    if (!pop) return; if (Date.now() > till) { drop(); return; }
    const d = [...document.querySelectorAll('dialog[open]')].pop(), home = d || document.body;
    if (pop.parentNode !== home) { if (pop.isConnected) pop.style.animation = 'none'; home.appendChild(pop); if (pop.showPopover) { pop.popover = 'manual'; try { pop.showPopover(); } catch (e) {} } }
    const o = document.querySelector('.acct-drop,.acct-toast'), y = o ? innerHeight - o.getBoundingClientRect().top + 8 : 0;
    pop.style.bottom = y > 0 && !document.body.classList.contains('rot') && y < innerHeight * .7 ? y + 'px' : '';
  }
  setInterval(() => { place(); }, 200); setInterval(check, 1200);

  // ---------- the trophy beside a game's ? ----------
  function button() {
    const seg = '/' + location.pathname.split('/')[1] + '/', g = Object.values(Acct.GAMES).find(x => x[1] === seg); if (!g) return;
    for (const q of document.querySelectorAll('.top #helpbtn,.top [data-howto],#ghelp')) {
      const b = document.createElement('button'); b.type = 'button'; b.className = q.className + ' achbtn'; b.setAttribute('aria-label', T('Achievements')); b.innerHTML = TROPHY; b.onclick = () => game(g[0]);
      if (q.parentNode.classList.contains('top')) {   // keep the game's name in the middle
        const w = document.createElement('span'), i = document.createElement('i'); w.className = 'ach-right'; i.className = 'ach-pad'; q.before(w); w.append(b, q); q.closest('.top').firstElementChild.after(i);
      } else q.before(b);
    }
  }
  window.AchView = { detail, got, game, check, gives };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', button); else button();
  if (window.Acct) check();
})();

// Emotes for online games: a smiley button just left of the "?" opens a small wheel of preset
// reactions. Picking one pops it up on the other players' screens with the sender's name.
// Preset emojis only (no typing), so there's nothing anyone can use to say something hurtful.
//
// A game's online link calls:
//   Emote.link(t, wrap, mine)  when an online match starts. t is the link ({send, close}),
//                              wrap(i) turns emote number i into the message the link sends.
//   Emote.take(m, name, self)  for each incoming message: returns true if it was an emote
//                              (shown with that player's name) so the game can skip it.
// The button hides itself again when the link closes.
(function () {
  const LIST = [['😊', 'Smile'], ['👏', 'Clap'], ['😮', 'Wow'], ['😢', 'Sad'], ['😂', 'Laugh']];
  const COOLDOWN = 1500;            // one emote every 1.5 s from each player
  let link = null, wrap = null, btn = null, wheel = null, shade = null, last = 0, built = false;
  const lastFrom = {};

  const css = `
.emote-anchor{position:relative;display:inline-flex}
.emote-btn{position:absolute;right:calc(100% + 8px);top:0;font-size:1.35rem;line-height:1;font-family:"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif;cursor:pointer;transition:opacity .2s,transform .15s}
.emote-btn[hidden]{display:none}
.emote-btn:active{transform:scale(.92)}
.emote-btn.cool{opacity:.45}
.emote-shade{position:fixed;inset:0;z-index:60}
.emote-shade[hidden],.emote-wheel[hidden]{display:none}
.emote-wheel{position:fixed;z-index:61;width:0;height:0}
.emote-wheel button{position:absolute;left:-26px;top:-26px;width:52px;height:52px;border-radius:50%;border:1px solid rgba(255,255,255,.14);background:#262626;
  box-shadow:0 8px 24px rgba(0,0,0,.5);font-size:1.7rem;line-height:1;padding:0;display:grid;place-items:center;cursor:pointer;color:inherit;
  font-family:"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif;transform:translate(0,0) scale(.3);opacity:0;
  transition:transform .22s cubic-bezier(.3,1.5,.5,1),opacity .15s}
.emote-wheel.open button{opacity:1}
.emote-wheel button:hover,.emote-wheel button:focus-visible{background:#333;outline:2px solid rgba(255,255,255,.5);outline-offset:1px}
.emote-pops{position:fixed;left:50%;top:76px;transform:translateX(-50%);z-index:59;display:flex;flex-direction:column;align-items:center;gap:8px;pointer-events:none}
.emote-pop{display:flex;align-items:center;gap:10px;padding:8px 16px 8px 10px;border-radius:999px;background:rgba(38,38,38,.94);border:1px solid rgba(255,255,255,.14);
  box-shadow:0 12px 30px rgba(0,0,0,.5);color:#f2f2f2;font:600 .95rem/1.2 system-ui,-apple-system,sans-serif;animation:emote-in .35s cubic-bezier(.3,1.6,.5,1) both}
.emote-pop b{font-size:2.3rem;line-height:1;font-weight:400;font-family:"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif;animation:emote-wiggle .6s .2s ease-in-out}
.emote-pop.out{animation:emote-out .35s ease-in both}
.emote-fly{position:fixed;z-index:62;pointer-events:none;font-size:1.8rem;line-height:1;font-family:"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif;animation:emote-fly .9s ease-out both}
@keyframes emote-in{from{opacity:0;transform:translateY(-14px) scale(.6)}to{opacity:1;transform:none}}
@keyframes emote-out{to{opacity:0;transform:translateY(-10px) scale(.9)}}
@keyframes emote-wiggle{25%{transform:rotate(-14deg) scale(1.15)}75%{transform:rotate(12deg) scale(1.15)}}
@keyframes emote-fly{from{opacity:1;transform:translate(-50%,-50%) scale(1)}to{opacity:0;transform:translate(-50%,40px) scale(1.6)}}
@media (prefers-reduced-motion:reduce){.emote-pop,.emote-pop b,.emote-fly,.emote-wheel button{animation:none;transition:none}}`;

  function build() {
    if (built) return !!btn;
    const help = document.getElementById('helpbtn');
    if (!help) return false;
    built = true;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    // the button sits just left of "?" without changing how the header is laid out
    const anchor = document.createElement('span'); anchor.className = 'emote-anchor';
    help.parentNode.insertBefore(anchor, help); anchor.appendChild(help);
    btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'iconbtn emote-btn'; btn.id = 'emotebtn'; btn.hidden = true;
    btn.setAttribute('aria-label', 'Send a reaction'); btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false');
    btn.textContent = '😊';
    anchor.insertBefore(btn, help);
    shade = document.createElement('div'); shade.className = 'emote-shade'; shade.hidden = true;
    wheel = document.createElement('div'); wheel.className = 'emote-wheel'; wheel.hidden = true; wheel.setAttribute('role', 'menu');
    LIST.forEach(([e, label], i) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = e; b.setAttribute('role', 'menuitem'); b.setAttribute('aria-label', label);
      b.onclick = ev => { ev.stopPropagation(); send(i, b); };
      wheel.appendChild(b);
    });
    document.body.append(shade, wheel);
    btn.onclick = () => (wheel.hidden ? openWheel() : closeWheel());
    shade.addEventListener('pointerdown', e => { e.preventDefault(); closeWheel(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !wheel.hidden) { closeWheel(); btn.focus(); } });
    addEventListener('resize', () => { if (!wheel.hidden) closeWheel(); });
    return true;
  }

  // the five reactions fan out in a quarter circle below and to the left of the button
  function openWheel() {
    if (Date.now() - last < COOLDOWN) return;
    const r = btn.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    wheel.style.left = cx + 'px'; wheel.style.top = cy + 'px';
    shade.hidden = false; wheel.hidden = false; btn.setAttribute('aria-expanded', 'true');
    const n = LIST.length, R = Math.min(104, Math.max(84, cx - 40));
    // screen y points down: angle 180° is straight left (-R,0) and 90° is straight down (0,+R)
    [...wheel.children].forEach((b, i) => {
      const a = Math.PI * (1 - 0.5 * i / (n - 1));
      b.style.transitionDelay = (i * 25) + 'ms';
      b.style.transform = 'translate(0,0) scale(.3)';
      b.dataset.to = `translate(${(Math.cos(a) * R).toFixed(1)}px,${(Math.sin(a) * R).toFixed(1)}px) scale(1)`;
    });
    requestAnimationFrame(() => requestAnimationFrame(() => {
      wheel.classList.add('open');
      for (const b of wheel.children) b.style.transform = b.dataset.to;
      wheel.children[0].focus({ preventScroll: true });
    }));
  }
  function closeWheel() {
    if (!wheel || wheel.hidden) return;
    wheel.classList.remove('open'); shade.hidden = true; btn.setAttribute('aria-expanded', 'false');
    for (const b of wheel.children) { b.style.transitionDelay = '0ms'; b.style.transform = 'translate(0,0) scale(.3)'; }
    setTimeout(() => { if (!wheel.classList.contains('open')) wheel.hidden = true; }, 180);
  }

  function send(i, from) {
    if (!link || link.closed) { closeWheel(); return; }
    const now = Date.now(); if (now - last < COOLDOWN) return;
    last = now;
    try { link.send(wrap(i)); } catch (e) {}
    // a quick float-away from the picked emoji so the sender sees it went
    const r = from.getBoundingClientRect(), f = document.createElement('div');
    f.className = 'emote-fly'; f.textContent = LIST[i][0];
    f.style.left = (r.left + r.width / 2) + 'px'; f.style.top = (r.top + r.height / 2) + 'px';
    document.body.appendChild(f); setTimeout(() => f.remove(), 950);
    closeWheel();
    btn.classList.add('cool'); setTimeout(() => btn && btn.classList.remove('cool'), COOLDOWN);
    if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {}
  }

  function pops() {
    let p = document.querySelector('.emote-pops');
    if (!p) { p = document.createElement('div'); p.className = 'emote-pops'; p.setAttribute('aria-live', 'polite'); document.body.appendChild(p); }
    return p;
  }
  function show(i, name) {
    const box = pops();
    while (box.children.length >= 3) box.firstChild.remove();
    const el = document.createElement('div'); el.className = 'emote-pop';
    const b = document.createElement('b'); b.textContent = LIST[i][0]; b.setAttribute('aria-hidden', 'true');
    const s = document.createElement('span'); s.textContent = (name || 'Opponent');
    const sr = document.createElement('span'); sr.textContent = ' sent ' + LIST[i][1].toLowerCase(); sr.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
    el.append(b, s, sr); box.appendChild(el);
    setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 360); }, 2400);
  }

  window.Emote = {
    LIST,
    link(t, wrapFn) {
      if (!build()) return;
      link = t; wrap = wrapFn; btn.hidden = false;
      const close = t.close;
      t.close = function () { if (link === t) Emote.hide(); return close.apply(this, arguments); };
    },
    hide() { link = null; closeWheel(); if (btn) btn.hidden = true; },
    // returns true when m was an emote (handled here); the game ignores it then
    take(m, name, self, key) {
      if (!m || m.t !== 'emote') return false;
      const i = m.e;
      if (self || !Number.isInteger(i) || i < 0 || i >= LIST.length) return true;
      const k = key == null ? 'opp' : String(key), now = Date.now();
      if (now - (lastFrom[k] || 0) < COOLDOWN - 300) return true;   // ignore anyone sending faster than the button allows
      lastFrom[k] = now;
      show(i, name);
      return true;
    },
  };
})();

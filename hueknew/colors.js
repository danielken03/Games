// Hue Knew?: the calendar for choosing a day's colors. Developer account only: index.html loads this file after the
// server says so, and the server checks the account again on every request (lib/fn/hue.js: cal, names, pick).
// Any color left empty is random, so days that are never touched need nothing.
(function () {
  let post, D, today = '', month = '', data = {}, day = '', seq = 0;
  const T = s => window.Lang ? Lang.t(s) : s, LOC = window.Lang && Lang.lang === 'zh' ? 'zh-CN' : 'en-US';
  const q = s => D.querySelector(s), fmt = (d, o) => new Date(d + 'T12:00:00Z').toLocaleDateString(LOC, { timeZone: 'UTC', ...o });
  const FIRST = '2026-12-25';

  const css = document.createElement('style');
  css.textContent = `.hc .mon{display:flex;align-items:center;justify-content:space-between;gap:8px}
.hc .mon b{font-family:var(--display);font-weight:800;font-size:1.15rem}
.hc .grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.hc .wd{text-align:center;font-size:.75rem;font-weight:700;color:var(--faint);padding:2px 0}
.hc .d{min-width:0;height:46px;border:1px solid transparent;border-radius:12px;background:var(--bg);color:var(--ink);padding:5px 0 0;display:flex;flex-direction:column;align-items:center;gap:5px;font-weight:600;font-size:.92rem;line-height:1.2;font-variant-numeric:tabular-nums}
.hc .d:hover{border-color:var(--line2)}
.hc .d.old{background:none;color:var(--faint)}
.hc .d.now{border-color:var(--accent)}
.hc .dots{display:flex;gap:3px;height:10px}
.hc .dots i{width:9px;height:9px;border-radius:50%;border:1px solid rgba(255,255,255,.3)}
.hc .dots i.r{border:1px dashed var(--faint)}
.hc .back1{align-self:flex-start;border:0;background:none;color:var(--muted);font-weight:600;padding:4px 0}
.hc .cr{display:grid;grid-template-columns:52px 1fr 40px;gap:10px;align-items:center;background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:8px 6px 8px 8px}
.hc .sw{position:relative;width:52px;height:52px;border-radius:12px;border:1px solid var(--line2);overflow:hidden}
.hc .sw.r{border:1.5px dashed var(--faint)}
.hc .sw input{position:absolute;inset:-8px;width:calc(100% + 16px);height:calc(100% + 16px);opacity:0;cursor:pointer}
.hc .hx{display:flex;align-items:center;font:700 1.15rem ui-monospace,Menlo,Consolas,monospace;color:var(--faint)}
.hc .hx input{width:100%;min-width:0;border:0;outline:0;background:none;color:var(--ink);font:inherit;letter-spacing:.08em;text-transform:uppercase;padding:4px 2px}
.hc .cr:focus-within{border-color:var(--accent)}
.hc .nm{color:var(--muted);font-size:.9rem;line-height:1.25;overflow-wrap:anywhere}
.hc .clr{width:36px;height:36px;border:0;background:none;color:var(--muted);font-size:1.3rem;border-radius:50%}
.hc .st{min-height:1.4em;text-align:center}`;
  document.head.appendChild(css);

  function shell() {
    D = document.createElement('dialog'); D.setAttribute('aria-labelledby', 'hct'); D.id = 'colorsdlg';
    D.innerHTML = '<div class="dlg hc"><button class="x" type="button" aria-label="Close">×</button><h3 id="hct">Choose colors</h3><div id="hcb" style="display:flex;flex-direction:column;gap:12px"></div></div>';
    document.body.appendChild(D);
    q('.x').onclick = () => D.close(); D.addEventListener('click', e => { if (e.target === D) D.close(); });
  }
  const shiftMonth = (m, n) => { const d = new Date(m + '-15T12:00:00Z'); d.setUTCMonth(d.getUTCMonth() + n); return d.toISOString().slice(0, 7); };

  async function showMonth(m) {
    const my = ++seq; month = m; day = '';
    try { data = await post({ op: 'cal', month: m }); } catch (e) {
      if (my === seq) q('#hcb').innerHTML = '<p>Loading the calendar didn\'t work. Try again.</p>'; return; }
    if (my !== seq) return;
    today = data.today;
    const lead = new Date(m + '-01T12:00:00Z').getUTCDay(), n = new Date(Date.UTC(+m.slice(0, 4), +m.slice(5), 0)).getUTCDate();
    let h = `<div class="mon"><button class="iconbtn" type="button" data-n="-1" aria-label="Previous month"${m <= FIRST.slice(0, 7) ? ' disabled style="opacity:.3"' : ''}>‹</button><b class="notr">${fmt(m + '-01', { month: 'long', year: 'numeric' })}</b><button class="iconbtn" type="button" data-n="1" aria-label="Next month">›</button></div><div class="grid notr">`;
    for (let i = 0; i < 7; i++) h += `<span class="wd">${fmt('2026-12-' + (20 + i), { weekday: 'narrow' })}</span>`;
    h += '<span></span>'.repeat(lead);
    for (let i = 1; i <= n; i++) {
      const d = m + '-' + String(i).padStart(2, '0'), cs = data.past[d] || data.picks[d];
      h += `<button type="button" class="d${d < today ? ' old' : d === today ? ' now' : ''}" data-d="${d}" aria-label="${fmt(d, { month: 'long', day: 'numeric' })}">${i}<span class="dots">${cs ? cs.map(c => c ? `<i style="background:#${c}"></i>` : '<i class="r"></i>').join('') : ''}</span></button>`;
    }
    q('#hcb').innerHTML = h + '</div><p class="mut">Tap a day to choose its colors. Days you leave alone get random ones.</p>';
    for (const b of D.querySelectorAll('[data-n]')) b.onclick = () => showMonth(shiftMonth(month, +b.dataset.n));
    for (const b of D.querySelectorAll('[data-d]')) b.onclick = () => showDay(b.dataset.d);
  }

  function showDay(d) {
    ++seq; day = d;
    const edit = d > today, cs = (data.past[d] || data.picks[d] || [null, null, null]).slice();
    const note = edit ? '' : d === today ? 'Today\'s game is already on, so its colors can\'t change.' : data.past[d] ? 'This day is over. These were its colors.' : 'There was no game on this day.';
    q('#hcb').innerHTML = `<button class="back1" type="button">← <span>Back to the calendar</span></button><b class="notr" style="font-size:1.1rem">${fmt(d, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}</b>${note ? `<p>${note}</p>` : ''}`
      + (edit || data.past[d] ? cs.map((c, i) => `<div class="cr" data-i="${i}"><span class="sw">${edit ? '<input type="color" aria-label="Pick a color">' : ''}</span><div><label class="hx notr">#<input maxlength="7" autocomplete="off" autocorrect="off" autocapitalize="characters" spellcheck="false" placeholder="RRGGBB" aria-label="${T(`Color ${i + 1} hex code`)}"${edit ? '' : ' readonly'}></label><div class="nm" aria-live="polite"></div></div>${edit ? '<button class="clr" type="button" aria-label="Make this one random">×</button>' : ''}</div>`).join('') : '')
      + (edit ? '<button class="btn" id="hcsave" type="button">Save colors</button><p class="st" aria-live="polite"></p>' : '');
    q('.back1').onclick = () => showMonth(month);
    const rows = [...D.querySelectorAll('.cr')];
    const st = (t, bad) => { const s = q('.st'); if (s) { s.textContent = t; s.style.color = bad ? 'var(--danger)' : ''; } };
    const clean = s => s.replace(/[^0-9a-f]/gi, '').slice(0, 6);
    rows.forEach((r, i) => {
      const inp = r.querySelector('.hx input'), pick = r.querySelector('[type=color]'), sw = r.querySelector('.sw'), nm = r.querySelector('.nm'); let ask = 0;
      const paint = async () => {
        const v = clean(inp.value), my = ++ask, full = v.length === 6;
        sw.style.background = full ? '#' + v : ''; sw.classList.toggle('r', !full);
        nm.classList.toggle('notr', full);
        if (!full) { nm.textContent = v ? '' : 'Random'; return; }
        if (pick) pick.value = '#' + v.toLowerCase();
        nm.textContent = '…'; await new Promise(z => setTimeout(z, 200)); if (my !== ask) return;
        try { const j = await post({ op: 'names', hexes: [v] }); if (my === ask) nm.textContent = j.names[0]; } catch (e) { if (my === ask) nm.textContent = ''; }
      };
      inp.value = cs[i] ? cs[i].toUpperCase() : '';
      inp.oninput = () => { inp.value = clean(inp.value).toUpperCase(); st(''); paint(); };
      if (pick) pick.oninput = () => { inp.value = pick.value.slice(1).toUpperCase(); st(''); paint(); };
      const x = r.querySelector('.clr'); if (x) x.onclick = () => { inp.value = ''; st(''); paint(); };
      paint();
    });
    const save = q('#hcsave');
    if (save) save.onclick = async () => {
      const v = rows.map(r => clean(r.querySelector('.hx input').value));
      const half = v.findIndex(h => h && h.length < 6);
      if (half >= 0) { st('Finish the code or clear it.', true); rows[half].querySelector('.hx input').focus(); return; }
      save.disabled = true; st('Saving…');
      try {
        const j = await post({ op: 'pick', day: d, colors: v.map(h => h || null) });
        if (j.colors.some(Boolean)) data.picks[d] = j.colors; else delete data.picks[d];
        if (day === d) st(j.colors.some(Boolean) ? 'Saved.' : 'Saved. This day is all random.');
      } catch (e) { if (day === d) st(e.srv ? e.message : 'That didn\'t send. Check your connection and try again.', true); }
      save.disabled = false;
    };
  }

  window.HueColors = {
    init(p) { post = p; },
    open() {
      if (!D) shell();
      q('#hcb').innerHTML = '<p>Loading…</p>'; D.showModal();
      // the server says what today is (Eastern time); start on that month
      const e = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit' }).formatToParts(new Date());
      const g = t => e.find(x => x.type === t).value; showMonth(g('year') + '-' + g('month'));
    },
  };
})();

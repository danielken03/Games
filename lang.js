// Site language. English is built in; other languages swap the page's text for translations
// from a dictionary (/i18n/<lang>.js), including text the games write while you play.
//
// The choice is saved as localStorage 'hub-lang' ('en' or 'zh'). Pick it from the hub's menu.
// Dictionary keys are the English text exactly as the page shows it (spaces collapsed). A key
// may use {0}, {1}... for parts that change (names, numbers); the translation uses the same.
// Mark anything that must never be translated (usernames, codes) with class "notr".
// Context: inside an element with data-trctx="ship", "ship:Battleship" is used before "Battleship";
// a translation can also write {0:ship} so that part is looked up the same way.
// Wordsea is an English word game, so it stays in English and shows a short notice instead.
(function () {
  const LANGS = { en: 'English', zh: '简体中文' };
  let lang = 'en';
  try { lang = localStorage.getItem('hub-lang') || 'en'; } catch (e) {}
  if (!LANGS[lang]) lang = 'en';
  if (/[?&]langharvest=1/.test(location.search)) { lang = "zh"; }
  const ENGLISH_ONLY = /^\/wordsea(\/|$)/.test(location.pathname);
  const L = window.Lang = {
    harvest: /[?&]langharvest=1/.test(location.search) ? new Set() : null,
    LANGS, lang, englishOnly: ENGLISH_ONLY,
    set(v) { try { localStorage.setItem('hub-lang', v); } catch (e) {} location.reload(); },
    // translate a string from code (for canvas text or messages built in JS)
    t(s) { return s; },
  };
  if (lang === 'en') return;
  if (ENGLISH_ONLY) { englishNotice(); return; }

  // Wordsea: say once that this game is in English, with a button to acknowledge it
  function englishNotice() {
    let seen = false; try { seen = localStorage.getItem('lang-en-ack') === '1'; } catch (e) {}
    if (seen) return;
    const go = () => {
      const d = document.createElement('dialog');
      d.setAttribute('aria-labelledby', 'lang-en-t');
      d.style.cssText = 'max-width:340px;width:calc(100% - 40px);border:1px solid rgba(255,255,255,.14);border-radius:22px;background:#232323;color:#f2f2f2;padding:22px;box-shadow:0 20px 60px rgba(0,0,0,.6);font:16px/1.5 system-ui,-apple-system,"PingFang SC","Noto Sans SC",sans-serif';
      d.innerHTML = '<h3 id="lang-en-t" lang="zh-Hans" style="margin:0 0 8px;font-size:1.35rem">这是一款英文游戏</h3>'
        + '<p lang="zh-Hans" style="margin:0 0 8px">Wordsea 是一款英文单词游戏，所以游戏中的所有内容都保持英文。</p>'
        + '<p lang="en" style="margin:0 0 16px;font-size:.88rem;color:#a9a9a9">Wordsea is an English word game, so everything in it stays in English.</p>'
        + '<button type="button" lang="zh-Hans" style="width:100%;padding:13px;border:0;border-radius:999px;background:#ffd166;color:#1d1d1d;font:700 1rem inherit;cursor:pointer">我知道了 · Got it</button>';
      const st = document.createElement('style'); st.textContent = 'dialog[aria-labelledby=lang-en-t]::backdrop{background:rgba(0,0,0,.55)}'; d.appendChild(st);
      d.querySelector('button').onclick = () => { try { localStorage.setItem('lang-en-ack', '1'); } catch (e) {} d.close(); d.remove(); };
      d.addEventListener('cancel', e => e.preventDefault());
      document.body.appendChild(d); d.showModal();
    };
    if (document.body) go(); else document.addEventListener('DOMContentLoaded', go);
  }

  const root = document.documentElement;
  root.lang = lang === 'zh' ? 'zh-Hans' : lang;
  const css = document.createElement('style');
  css.textContent = `html.lang-wait body{visibility:hidden}
:lang(zh){--cjk:"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif}
:lang(zh) body{word-break:normal;line-break:strict}`;
  document.head.appendChild(css);
  root.classList.add('lang-wait');
  const show = () => root.classList.remove('lang-wait');
  setTimeout(show, 1500);

  const INLINE = new Set(['B', 'STRONG', 'I', 'EM', 'KBD', 'BR', 'SPAN', 'A', 'SMALL', 'CODE', 'SUP', 'SUB', 'U', 'MARK', 'ABBR', 'Q', 'S']);
  const SKIP = new Set(['SCRIPT', 'STYLE', 'SVG', 'CANVAS', 'TEXTAREA', 'INPUT', 'SELECT', 'NOSCRIPT', 'TEMPLATE', 'IFRAME', 'svg']);
  const ATTRS = ['aria-label', 'placeholder', 'title', 'alt'];
  const norm = s => s.replace(/\s+/g, ' ').trim();
  const CJK = /[\u3400-\u9fff]/;
  let D = {}, P = [];                       // exact entries, and patterns with {n}
  const esc = s => s.replace(/[.*+?^$()|[\]\\]/g, '\\$&');
  function compile(dict) {
    D = {}; P = [];
    for (const k in dict) {
      if (/\{\d\}/.test(k)) {
        const order = [];
        const re = new RegExp('^' + esc(k).replace(/\\?\{(\d)\\?\}/g, (m, n) => { order.push(+n); return '(.+?)'; }) + '$');
        P.push([re, order, dict[k], k.length]);
      } else D[k] = dict[k];
    }
    P.sort((a, b) => b[3] - a[3]);          // longest (most specific) pattern first
  }
  function tr(s, ctx) {
    const k = norm(s);
    if (!k || !/[A-Za-z]/.test(k) || CJK.test(k)) return null;      // nothing to do, or already translated
    if (ctx && D[ctx + ':' + k] != null) return D[ctx + ':' + k];
    if (D[k] != null) return D[k];
    for (const [re, order, out] of P) {
      const m = k.match(re);
      // the changing parts get translated too when they can be ("Sudoku", "3 solved"...)
      if (!m) continue;
      const r = out.replace(/\{(\d)(?::(\w+))?\}/g, (x, n, c) => { const i = order.indexOf(+n); const v = i < 0 ? '' : m[i + 1]; const t = v.length < k.length ? tr(v, c || ctx) : null; return t != null ? t : v; });
      // a loose pattern (like "{0} · {1}") can split a line in the wrong place and change nothing; then keep looking,
      // so the line's own parts still get translated one by one
      if (r !== k) return r;
    }
    if (L.harvest) L.harvest.add(k);
    return null;
  }
  L.t = s => { const o = tr(String(s)); return o == null ? s : o; };

  const done = new WeakMap();               // element -> the translated html we wrote (so we can tell when a game rewrites it)
  const noTr = el => el.closest && el.closest('.notr,[data-notr],[contenteditable=""],[contenteditable=true]');
  // true when everything inside el is text or simple inline tags (b, i, span, br...), with some text
  function allInline(el) {
    for (const n of el.children) if (!INLINE.has(n.tagName) || n.classList.contains('notr') || !allInline(n)) return false;
    return true;
  }
  const LET = /[A-Za-z]/;
  // a sentence mixed with bold words etc.: some loose text of its own plus an inline part with text
  const inlineOnly = el => allInline(el) && [...el.childNodes].some(n => n.nodeType === 3 && LET.test(n.data)) && [...el.children].some(c => LET.test(c.textContent));
  const ctxOf = el => { const c = el && el.closest && el.closest('[data-trctx]'); return c ? c.dataset.trctx : null; };
  function attrs(el) {
    for (const a of ATTRS) {
      const v = el.getAttribute(a);
      if (v && /[A-Za-z]/.test(v)) { const o = tr(v, ctxOf(el)); if (o != null && o !== v) el.setAttribute(a, o); }
    }
  }
  function walk(node) {
    if (node.nodeType === 3) { textNode(node); return; }
    if (node.nodeType !== 1) return;
    const el = node;
    if (SKIP.has(el.tagName) || el.namespaceURI === 'http://www.w3.org/2000/svg') return;
    if (el.classList.contains('notr') || el.hasAttribute('data-notr')) return;
    attrs(el);
    if (el.tagName === 'OPTION') { textNode(el.firstChild); return; }
    if (el.children.length && inlineOnly(el)) {       // a sentence with bold words etc.: translate it whole
      const h = el.innerHTML;
      if (done.get(el) === h) return;
      const o = tr(h, ctxOf(el));
      if (o != null) { el.innerHTML = o; done.set(el, el.innerHTML); return; }
    }
    for (const c of [...el.childNodes]) walk(c);
  }
  function textNode(n) {
    if (!n || n.nodeType !== 3 || !/[A-Za-z]/.test(n.data)) return;
    const p = n.parentElement; if (p && noTr(p)) return;
    const o = tr(n.data, ctxOf(p));
    if (o != null && o !== n.data) {
      const lead = n.data.match(/^\s*/)[0], tail = n.data.match(/\s*$/)[0];
      n.data = lead + o + tail;
    }
  }
  function translateTitle() { const o = tr(document.title); if (o != null) document.title = o; }

  // when a game changes some text, re-check the whole sentence it belongs to
  function blockOf(n) {
    let el = n.nodeType === 1 ? n : n.parentElement;
    while (el && el.parentElement && el.parentElement !== document.body && el.parentElement.children.length && inlineOnly(el.parentElement)) el = el.parentElement;
    return el;
  }
  const mo = new MutationObserver(list => {
    const q = new Set();
    for (const m of list) {
      if (m.type === 'childList') m.addedNodes.forEach(n => q.add(n));
      else q.add(m.target);
    }
    for (const n of q) if (n.isConnected) { const b = n.nodeType === 3 || n.nodeType === 1 && !n.children.length ? blockOf(n) : n; if (b && !(b.closest && noTr(b))) walk(b); }
  });

  function start() {
    walk(document.body); translateTitle(); show();
    mo.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    new MutationObserver(translateTitle).observe(document.querySelector('title') || document.head, { childList: true, characterData: true, subtree: true });
  }
  L.ready = new Promise(res => {
    const s = document.createElement('script');
    s.src = '/i18n/' + lang + '.js?v=1';
    s.onload = () => { compile(window.LANG_DICT || {}); res(); };
    s.onerror = () => { show(); res(); };
    document.head.appendChild(s);
  });
  L.ready.then(() => { if (document.body) start(); else document.addEventListener('DOMContentLoaded', start); });
})();

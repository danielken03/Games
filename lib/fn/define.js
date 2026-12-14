// Word definitions for the word games (Wordsea's tap-to-define pop-up).
// GET /api/define?w=word -> { word, src: 'mw' | 'wikt' | null, entries: [{ hw, fl, defs: [..] }], base? }
//   1. Merriam-Webster's Collegiate Dictionary (free non-commercial key in the MW_DICT_KEY environment variable;
//      1,000 lookups a day). Nothing from it is stored: every lookup asks Merriam-Webster, as their terms expect.
//   2. If that has no entry, no key is set, or the daily limit is used up: the free Wiktionary-based
//      Free Dictionary API (dictionaryapi.dev). For "plural of X"-style entries it also fetches X.
//   3. If that has nothing either (it only carries part of Wiktionary, e.g. not THREEPS): Wiktionary itself,
//      through its definition endpoint, or failing that the English section of the rendered page (MediaWiki API).
// The key never reaches the browser.
const MAX_ENTRIES = 3, MAX_DEFS = 3;
const clean = s => String(s || '').replace(/\{[^}]*\}/g, '').replace(/\s+/g, ' ').trim();

async function getJSON(url, fetchImpl) {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 5000);
  try {
    const r = await fetchImpl(url, { signal: ctl.signal, headers: { 'User-Agent': 'games.kenndoesdev.com word lookup' } });
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; } finally { clearTimeout(t); }
}

// Merriam-Webster: keep only entries whose word forms ("stems") include the word asked about
async function fromMW(word, key, fetchImpl) {
  if (!key) return null;
  const j = await getJSON(`https://www.dictionaryapi.com/api/v3/references/collegiate/json/${word}?key=${encodeURIComponent(key)}`, fetchImpl);
  if (!Array.isArray(j) || !j.length || typeof j[0] !== 'object') return null; // a list of strings = only spelling suggestions
  const entries = [];
  for (const e of j) {
    if (!e || !e.meta || !Array.isArray(e.shortdef) || !e.shortdef.length) continue;
    const stems = (e.meta.stems || []).map(s => String(s).toLowerCase());
    const id = String(e.meta.id || '').split(':')[0].toLowerCase();
    if (id !== word && !stems.includes(word)) continue;
    if (/[\s-]/.test(id) && id !== word) continue; // skip phrases like "quale of life"
    entries.push({ hw: clean((e.hwi && e.hwi.hw || id).replace(/\*/g, '')), fl: clean(e.fl), defs: e.shortdef.slice(0, MAX_DEFS).map(clean).filter(Boolean) });
    if (entries.length >= MAX_ENTRIES) break;
  }
  return entries.length ? entries : null;
}

// Free Dictionary API (Wiktionary data)
async function fromWikt(word, fetchImpl) {
  const j = await getJSON(`https://api.dictionaryapi.dev/api/v2/entries/en/${word}`, fetchImpl);
  if (!Array.isArray(j)) return null;
  const entries = [];
  for (const e of j) for (const m of (e && e.meanings) || []) {
    const defs = (m.definitions || []).map(d => clean(d && d.definition)).filter(Boolean).slice(0, MAX_DEFS);
    if (defs.length) entries.push({ hw: clean(e.word || word), fl: clean(m.partOfSpeech), defs });
    if (entries.length >= MAX_ENTRIES) break;
  }
  return entries.length ? entries : null;
}
// Wiktionary itself (CC BY-SA). Wikimedia asks every client to send a descriptive User-Agent (getJSON does).
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", nbsp: ' ', apos: "'" };
const text = h => clean(String(h || '').replace(/<(ul|dl|ol|table|style|sup)\b[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, '')
  .replace(/&(#\d+|#x[0-9a-f]+|\w+);/gi, (m, e) => ENT[e.toLowerCase()] || (e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : +e.slice(1)) : m)));
const POS = /^(noun|verb|adjective|adverb|interjection|preposition|pronoun|conjunction|determiner|article|numeral|particle|contraction|prefix|suffix|phrase|proper noun|participle)$/i;
async function fromWiktionary(word, fetchImpl) {
  const entries = [];
  const j = await getJSON(`https://en.wiktionary.org/api/rest_v1/page/definition/${word}`, fetchImpl);
  if (j && Array.isArray(j.en)) {
    for (const m of j.en) {
      const defs = (m.definitions || []).map(d => text(d && d.definition)).filter(Boolean).slice(0, MAX_DEFS);
      if (defs.length) entries.push({ hw: word, fl: clean(m.partOfSpeech).toLowerCase(), defs });
      if (entries.length >= MAX_ENTRIES) break;
    }
    if (entries.length) return entries;
  }
  // fallback: the rendered page; take the English section's numbered definitions under each part-of-speech heading
  const p = await getJSON(`https://en.wiktionary.org/w/api.php?action=parse&page=${word}&prop=text&format=json&formatversion=2&redirects=1&disableeditsection=1`, fetchImpl);
  let html = p && p.parse && typeof p.parse.text === 'string' ? p.parse.text : (p && p.parse && p.parse.text && p.parse.text['*']) || '';
  const at = html.search(/id="English"/);
  if (at < 0) return null;
  html = html.slice(at + 10);
  const end = html.search(/<h2[\s>]/);
  if (end >= 0) html = html.slice(0, end);
  const re = /<h[3-5][^>]*>([\s\S]*?)<\/h[3-5]>|<ol>([\s\S]*?)<\/ol>/gi;
  let pos = null, m;
  while ((m = re.exec(html)) && entries.length < MAX_ENTRIES) {
    if (m[1] != null) { pos = text(m[1]); continue; }
    if (!pos || !POS.test(pos)) continue;
    // top-level list items only: drop nested lists (examples, quotations) first
    let body = m[2], prev;
    do { prev = body; body = body.replace(/<(ul|dl|ol)\b(?:(?!<\1\b)[\s\S])*?<\/\1>/gi, ''); } while (body !== prev);
    const defs = body.split(/<li\b[^>]*>/i).slice(1).map(text).filter(Boolean).slice(0, MAX_DEFS);
    if (defs.length) entries.push({ hw: word, fl: pos.toLowerCase(), defs });
    pos = null;
  }
  return entries.length ? entries : null;
}
const wiktAny = async (word, fetchImpl) => (await fromWikt(word, fetchImpl)) || fromWiktionary(word, fetchImpl);
const FORM_OF = /^(?:\(?[a-z ,]*\)?\s*)?(?:plural|alternative (?:form|spelling)|past tense|past participle|present participle|simple past|(?:third-person )?singular|comparative|superlative|obsolete (?:form|spelling)|archaic (?:form|spelling)|[a-z -]*form)[a-z ,-]* of ([a-z]+)\b/i;

module.exports = async (req, res, fetchImpl = globalThis.fetch) => {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Cache-Control', 'no-store');
  const q = new URL(req.url || '/', 'http://x').searchParams;
  const word = String((req.query && req.query.w) || q.get('w') || '').toLowerCase();
  if (!/^[a-z]{2,25}$/.test(word)) { res.statusCode = 400; return res.end(JSON.stringify({ error: 'Send one word, letters only.' })); }
  const out = { word, src: null, entries: [] };
  const mw = await fromMW(word, process.env.MW_DICT_KEY, fetchImpl);
  if (mw) { out.src = 'mw'; out.entries = mw; }
  else {
    const wk = await wiktAny(word, fetchImpl);
    if (wk) {
      out.src = 'wikt'; out.entries = wk;
      // "plural of quale" and the like: show what the base word means too
      const m = wk.every(e => e.defs.every(d => FORM_OF.test(d))) && FORM_OF.exec(wk[0].defs[0]);
      if (m && m[1].toLowerCase() !== word) {
        const base = m[1].toLowerCase();
        const bm = await fromMW(base, process.env.MW_DICT_KEY, fetchImpl);
        const b = bm || await wiktAny(base, fetchImpl);
        if (b) out.base = { word: base, src: bm ? 'mw' : 'wikt', entries: b };
      }
    }
  }
  res.statusCode = 200;
  res.end(JSON.stringify(out));
};

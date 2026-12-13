// Word definitions for the word games (Wordsea's tap-to-define pop-up).
// GET /api/define?w=word -> { word, src: 'mw' | 'wikt' | null, entries: [{ hw, fl, defs: [..] }], base? }
//   1. Merriam-Webster's Collegiate Dictionary (free non-commercial key in the MW_DICT_KEY environment variable;
//      1,000 lookups a day). Nothing from it is stored: every lookup asks Merriam-Webster, as their terms expect.
//   2. If that has no entry, no key is set, or the daily limit is used up: the free Wiktionary-based
//      Free Dictionary API (dictionaryapi.dev). For "plural of X"-style entries it also fetches X.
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
const FORM_OF = /^(?:\(?[a-z ,]*\)?\s*)?(?:plural|alternative (?:form|spelling)|past tense|past participle|present participle|simple past|(?:third-person )?singular|comparative|superlative|obsolete (?:form|spelling)|archaic (?:form|spelling)|[a-z -]*form)[a-z ,-]* of ([a-z]+)\b/i;

module.exports = async (req, res, fetchImpl = globalThis.fetch) => {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Cache-Control', 'no-store');
  const q = new URL(req.url || '/', 'http://x').searchParams;
  const word = String((req.query && req.query.w) || q.get('w') || '').toLowerCase();
  if (!/^[a-z]{2,15}$/.test(word)) { res.statusCode = 400; return res.end(JSON.stringify({ error: 'Send one word, letters only.' })); }
  const out = { word, src: null, entries: [] };
  const mw = await fromMW(word, process.env.MW_DICT_KEY, fetchImpl);
  if (mw) { out.src = 'mw'; out.entries = mw; }
  else {
    const wk = await fromWikt(word, fetchImpl);
    if (wk) {
      out.src = 'wikt'; out.entries = wk;
      // "plural of quale" and the like: show what the base word means too
      const m = wk.every(e => e.defs.every(d => FORM_OF.test(d))) && FORM_OF.exec(wk[0].defs[0]);
      if (m && m[1].toLowerCase() !== word) {
        const base = m[1].toLowerCase();
        const bm = await fromMW(base, process.env.MW_DICT_KEY, fetchImpl);
        const b = bm || await fromWikt(base, fetchImpl);
        if (b) out.base = { word: base, src: bm ? 'mw' : 'wikt', entries: b };
      }
    }
  }
  res.statusCode = 200;
  res.end(JSON.stringify(out));
};

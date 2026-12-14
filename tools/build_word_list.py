#!/usr/bin/env python3
"""Clean up words/enable.txt, the list of every word a player may play in Wordsea and WordBox (Dec 2026, owner's request).

The list started as ENABLE (public domain, from about 2000). This script:
  - removes ENABLE words that none of three references has: two Wiktionary-based lists and SCOWL
    (mostly odd -NESSES plurals and very rare words, which had no definition when tapped);
  - adds modern everyday words ENABLE never had (BLOG, EMOJI, SELFIE, PODCAST, EMAIL...): words in SCOWL size 60
    or below (common dictionary words, no names) that Wiktionary also has, minus anything crude.
Run it once on the original ENABLE file; it writes the cleaned list back to words/enable.txt (the path the games load).
Keep a copy of the original as words/src/enable-original.txt so it can be re-run.

Sources (install first, in any folder, then point NODE_MODULES at its node_modules):
  pip install --break-system-packages wordfreq
  npm install wordlist-english @kitschpatrol/dict-en-wiktionary @wordlist/english-wiktionary cspell-trie-lib
Run from the repo root:  NODE_MODULES=/path/to/node_modules python3 tools/build_word_list.py
Afterwards rebuild the bot levels:  python3 tools/build_word_levels.py
"""
import json, os, re, subprocess

SCOWL_MAX = 60
KEEP_ZIPF = 1.5
# hand-picked modern words to add even if a source misses them
EXTRA_ADD = set('app apps'.split())
# never add words containing these (crude); the bot block list is rebuilt from words/src/profanity.txt anyway
CRUDE = re.compile(r'fuck|shit|cunt|wank|twat|bollock|milf|slut|whore|piss|arse|tits|dick|cock|prick|bitch|bastard|jizz|spunk|porn|nigg|fag|dyke|tranny|retard')

NM = os.environ.get('NODE_MODULES', 'node_modules')   # the folder the npm packages were installed into
js = r"""
import fs from 'fs';import {createRequire} from 'module';
const NM=process.argv[1];const require=createRequire(NM+'/');const out={};
const T=await import(NM+'/cspell-trie-lib/dist/index.js');
const trie=T.importTrie(fs.readFileSync(NM+'/@kitschpatrol/dict-en-wiktionary/dict/en-wiktionary.trie','utf8').split('\n'));
out.wikt1=[...T.iteratorTrieWords(trie.root||trie)];
out.wikt2=JSON.parse(fs.readFileSync(NM+'/@wordlist/english-wiktionary/dist/data/wiktionary.json','utf8'));
const sc=require(NM+'/wordlist-english');out.scowl=Object.create(null);
for(const k of Object.keys(sc))if(/^english(\/american)?\/\d+$/.test(k)){const n=+k.split('/').pop();for(const w of sc[k])out.scowl[w]=Math.min(out.scowl[w]||99,n)}
out.any=[];for(const k of Object.keys(sc))if(/\/\d+$/.test(k))for(const w of sc[k])out.any.push(w);
process.stdout.write(JSON.stringify(out));
"""
src = 'words/src/enable-original.txt'
if not os.path.exists(src):
    os.replace('words/enable.txt', src)
data = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js, os.path.abspath(NM)]))
wikt = set()
for w in data['wikt1']:
    w = w.lstrip('~').lower()
    if re.fullmatch('[a-z]+', w): wikt.add(w)
wikt |= set(data['wikt2'])
scowl = {w: n for w, n in data['scowl'].items() if re.fullmatch('[a-z]+', w)}

enable = [w.strip() for w in open(src) if w.strip()]
# keep a word if any source has it (SCOWL in any spelling: American, British, Canadian, Australian),
# or if it turns up in real English text often enough (wordfreq), since every source has gaps
anyscowl = set(data['any'])
from wordfreq import zipf_frequency
keep = [w for w in enable if w in wikt or w in anyscowl or zipf_frequency(w, 'en') >= KEEP_ZIPF]
eset = set(enable)
add = sorted(w for w, n in scowl.items() if n <= SCOWL_MAX and w not in eset and 3 <= len(w) <= 15 and w in wikt and not CRUDE.search(w))
add = sorted(set(add) | EXTRA_ADD - eset)
final = sorted(set(keep) | set(add))
open('words/enable.txt', 'w').write('\n'.join(final) + '\n')
print(f'ENABLE {len(enable)}: removed {len(enable) - len(keep)}, added {len(add)}, now {len(final)} words')

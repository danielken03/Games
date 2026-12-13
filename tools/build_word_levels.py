#!/usr/bin/env python3
"""Build the bot vocabulary levels for Wordsea (and any other word game) from words/enable.txt.

  words/easy.txt     words the Easy bot may play (common everyday words)
  words/normal.txt   extra words the Normal bot may also play (wider, still familiar)
  words/blocked.txt  words no bot ever plays (profanity and slurs); players can still play them

Hard bots may play every word in enable.txt except blocked ones. Players can always play any word in enable.txt.

Sources (install first):
  pip install --break-system-packages wordfreq      word frequencies (data CC BY-SA 4.0, code Apache 2.0)
  npm install wordlist-english                       SCOWL size levels (MIT-style licence), keeps out names
  profanity: LDNOOBW English list (CC BY 4.0), saved as words/src/profanity.txt
Run from the repo root:  python3 tools/build_word_levels.py
"""
import json, subprocess, os, sys
from wordfreq import zipf_frequency

EASY_ZIPF, EASY_SCOWL = 3.5, 50
NORMAL_ZIPF, NORMAL_SCOWL = 2.5, 70
EASY_TWO = 'am an as at be by do go he hi if in is it me my no of oh on or ox so to up us we ah ha uh ya'.split()
NORMAL_TWO = EASY_TWO + 'ad ex ma pa yo ye eh er um hm mm aw ow lo pi ab ax id mu pe ad bi'.split()
# frequent but odd-looking to most people: never Easy (they can still be Normal)
EASY_SKIP = set('cox hes mas pas tor lea dos ins sic mar ken thy tho rev chi yea ole sri bob tom don lib mil ref'.split())
# slurs and crude words the profanity list misses, or that only ENABLE spells this way
EXTRA_BLOCK = set('jew jews jewed jewing wop wops fag fags faggot faggots dago dagos gook gooks spic spics kike kikes chink chinks honky honkies coon coons darky darkies nigger niggers'.split())
# more slurs the profanity list misses (Dec 2026: the Hard bot played YIDS); words with an everyday meaning (cracker, fairy) stay
EXTRA_BLOCK |= set('''yid yids gyp gyps gypped gypping gypsy gypsies squaw squaws spick spicks spik spiks mick micks kraut krauts
redskin redskins sheeny sheenies shylock shylocks shylocked shylocking dyke dykes homo homos retard retards retarded spaz spazzes
wog wogs golliwog golliwogs pickaninny pickaninnies honkie honkies peckerwood peckerwoods coolie coolies mulatto mulattos mulattoes
nancy nancies queer queers queered queering'''.split())

words = [w.strip() for w in open('words/enable.txt') if 2 <= len(w.strip()) <= 15]
wordset = set(words)

scowl_js = r"""const w=require('wordlist-english');const out={};
for(const n of [10,20,35,40,50,55,60,70])out[n]=[...w['english/'+n],...w['english/american/'+n]];
process.stdout.write(JSON.stringify(out))"""
lvl = {}
for n, ws in sorted(json.loads(subprocess.check_output(['node', '-e', scowl_js])).items(), key=lambda kv: int(kv[0])):
    for w in ws:
        if w.islower() and w not in lvl:
            lvl[w] = int(n)

bad = set()
for line in open('words/src/profanity.txt'):
    b = line.strip().lower()
    if b and ' ' not in b and b.isalpha():
        for suf in ('', 's', 'es', 'ed', 'ing'):
            if b + suf in wordset:
                bad.add(b + suf)
bad |= EXTRA_BLOCK & wordset

easy, normal = [], []
for w in words:
    if w in bad:
        continue
    if len(w) == 2:
        if w in EASY_TWO: easy.append(w)
        elif w in NORMAL_TWO: normal.append(w)
        continue
    z, s = zipf_frequency(w, 'en', wordlist='large'), lvl.get(w, 99)
    if z >= EASY_ZIPF and s <= EASY_SCOWL and w not in EASY_SKIP:
        easy.append(w)
    elif z >= NORMAL_ZIPF and s <= NORMAL_SCOWL:
        normal.append(w)

for name, ws in (('easy', easy), ('normal', normal), ('blocked', sorted(bad))):
    open(f'words/{name}.txt', 'w').write('\n'.join(ws) + '\n')
print(f'easy {len(easy)}, normal {len(normal)} more ({len(easy) + len(normal)} total), blocked {len(bad)}, hard {len(words) - len(bad)}')

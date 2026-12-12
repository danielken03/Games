"""Check a language dictionary (default i18n/zh.js) before pushing.

Every translation must keep the same {0}, {1}... placeholders and the same HTML tags as its
English key ({0:ship} counts as {0}). Run from the repo root:  python3 tools/check_i18n.py
"""
import json, re, sys
path = sys.argv[1] if len(sys.argv) > 1 else 'i18n/zh.js'
src = open(path, encoding='utf-8').read()
bad = n = 0
seen = set()
for line in src.splitlines():
    if not line.startswith('"'): continue
    k, v = json.loads('[' + line.rstrip(',').replace('":"', '","', 1) + ']')
    n += 1
    if k in seen: print('duplicate:', k); bad += 1
    seen.add(k)
    ph = lambda s: sorted(re.findall(r'\{\d\}', re.sub(r'\{(\d):\w+\}', r'{\1}', s)))
    if ph(k) != ph(v): print('placeholders differ:', k, '=>', v); bad += 1
    tags = lambda s: sorted(re.findall(r'</?[a-z]+', s))
    if tags(k) != tags(v): print('tags differ:', k, '=>', v); bad += 1
print(n, 'entries,', bad, 'problems')
sys.exit(1 if bad else 0)

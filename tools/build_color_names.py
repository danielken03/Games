"""Build lib/color-names.js for Hue Knew? from the color-name-list npm package (MIT, David Aerne).

    npm pack color-name-list && tar xzf color-name-list-*.tgz
    python3 tools/build_color_names.py package/dist/colornames.csv

Names with a word from words/blocked.txt or BRANDS (characters and brand names) are left out.
"""
import csv, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
blocked = {w.strip().lower() for w in open(os.path.join(ROOT, 'words/blocked.txt')) if w.strip()}
blocked |= {'nude', 'nudes', 'kinky', 'drunk', 'drunken', 'hooker', 'stripper', 'poop', 'pee', 'vomit', 'suicide', 'genocide', 'nazi', 'cocaine', 'heroin', 'negro', 'gypsy', 'oriental', 'squaw', 'eskimo', 'naked', 'flesh', 'lust', 'lusty', 'seductive', 'erotic', 'bdsm', 'kkk', 'ocd'}
BRANDS = re.compile(r"\b(yoda|jedi|sith|lightsaber|star wars|darth|vader|wookiee|chewbacca|ewok|tardis|pokemon|pok[eé]mon|pikachu|squirtle|charmander|bulbasaur|mario|luigi|yoshi|zelda|sonic|nintendo|sega|playstation|xbox|hulk|batman|superman|spider-?man|marvel|disney|elmo|barney|shrek|minions?|simpsons?|homer|marge|bart|smurfs?|hello kitty|barbie|lego|coca|cola|pepsi|starbucks|facebook|google|twitter|spotify|tiffany|ferrari|porsche|ikea|nutella|oreo|hobbit|gandalf|mordor|hogwarts|pac-?man|thundercats?|kermit|garfield|scooby|snoopy|warhammer|cup noodles|gameboy|game boy|tetris|wolverine|joker|thanos|groot|iron man)\b", re.I)
out = []
for name, hx in list(csv.reader(open(sys.argv[1], encoding='utf-8')))[1:]:
    ws = re.findall(r"[^\W\d_]+", name.lower())
    if any(w in blocked or (w.endswith('s') and w[:-1] in blocked) for w in ws) or BRANDS.search(name) or not re.fullmatch('#[0-9a-f]{6}', hx): continue
    out.append(hx[1:] + name.replace('|', ' ').replace('`', '’').replace('\\', '').replace('$', ''))
open(os.path.join(ROOT, 'lib/color-names.js'), 'w', encoding='utf-8').write(
    '// Color names for Hue Knew?, made by tools/build_color_names.py. From color-name-list, MIT License,\n// Copyright (c) 2017 David Aerne, https://github.com/meodai/color-names\n'
    '// one string: rrggbbName|rrggbbName|...\nmodule.exports = `' + '|'.join(out) + '`;\n')
print(len(out), 'names')

# Word lists

- `enable.txt`: every word a player may play (Wordsea, WordBox). Built by `tools/build_word_list.py` from the original
  ENABLE list (public domain, kept as `src/enable-original.txt`), Dec 2026: ENABLE words that no reference has were removed
  (no Wiktionary entry, not in any SCOWL list, and rare in real text per wordfreq), and modern everyday words ENABLE lacked
  (BLOG, EMOJI, SELFIE...) were added from SCOWL size 60 when Wiktionary also has them.
  - Wiktionary word lists: [@kitschpatrol/dict-en-wiktionary](https://github.com/kitschpatrol/dict-en-wiktionary) and
    [@wordlist/english-wiktionary](https://github.com/xyfir/wordlist) (MIT; Wiktionary content is CC BY-SA). Used only to check which words exist.
- `easy.txt`, `normal.txt`, `blocked.txt`: bot vocabulary levels, built by `tools/build_word_levels.py`.
  Easy bots play only `easy.txt`; Normal bots `easy.txt` + `normal.txt`; Hard bots anything in `enable.txt`
  except `blocked.txt`. Players can still play every word in `enable.txt`.
  - Word frequencies: [wordfreq](https://github.com/rspeer/wordfreq) by Robyn Speer (data CC BY-SA 4.0). The level files
    are derived from it and are shared under CC BY-SA 4.0.
  - Size levels that keep names and abbreviations out: [SCOWL](http://wordlist.aspell.net/) by Kevin Atkinson (MIT-style licence),
    via the `wordlist-english` npm package.
  - `src/profanity.txt`: the [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words)
    English list (CC BY 4.0), plus a few slurs added in the build script.

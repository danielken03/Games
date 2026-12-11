# Word lists

- `enable.txt`: ENABLE word list (public domain). Every word a player may play.
- `easy.txt`, `normal.txt`, `blocked.txt`: bot vocabulary levels, built by `tools/build_word_levels.py`.
  Easy bots play only `easy.txt`; Normal bots `easy.txt` + `normal.txt`; Hard bots anything in `enable.txt`
  except `blocked.txt`. Players can still play every word in `enable.txt`.
  - Word frequencies: [wordfreq](https://github.com/rspeer/wordfreq) by Robyn Speer (data CC BY-SA 4.0). The level files
    are derived from it and are shared under CC BY-SA 4.0.
  - Size levels that keep names and abbreviations out: [SCOWL](http://wordlist.aspell.net/) by Kevin Atkinson (MIT-style licence),
    via the `wordlist-english` npm package.
  - `src/profanity.txt`: the [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words)
    English list (CC BY 4.0), plus a few slurs added in the build script.

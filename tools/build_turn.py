import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
from build_c4base import register_api
# Builds a turn-based two-player game page from the Tic Tac Toe page (menu, online play, rooms, rematches)
# by swapping in the game's own CSS, markup, how-to and game code.
import sys
def build(name, slug, api, title_html, desc, css, game_html, howto, game_js, bots, out, icon):
    s = open(ROOT+'/tictactoe/index.html').read()
    def between(a, b, new):
        nonlocal s
        i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
    def rep(a, b):
        nonlocal s
        assert s.count(a) == 1, a[:80]; s = s.replace(a, b)
    between('/* game */', '/* how to */', css)
    between('  <!-- game -->', '</main>', game_html)
    between('<dialog id="howto"', '<script>', howto + '\n\n')
    between('// ---------- the game ----------', '// ---------- how to play ----------', game_js)
    rep('<title>Tic Tac Toe · Games</title>', '<title>' + name + ' · Games</title>')
    rep('content="Classic tic tac toe. Play a bot or challenge friends online."', 'content="' + desc + '"')
    rep('/tictactoe/icon.svg', '/' + slug + '/icon.svg')
    rep('<span class="t">Tic Tac Toe</span>', '<span class="t">' + name + '</span>')
    rep('<h1>Tic <span class="x">Tac</span> <span class="o">Toe</span></h1>', '<h1>' + title_html + '</h1>')
    rep("const API='/api/ttt';", "const API='/api/" + api + "';")
    rep("sessionStorage.getItem('ttt-pid')", "sessionStorage.getItem('" + api + "-pid')")
    rep("sessionStorage.setItem('ttt-pid',PID)", "sessionStorage.setItem('" + api + "-pid',PID)")
    rep("localStorage.getItem('ttt-bot')", "localStorage.getItem('" + api + "-bot')")
    rep("localStorage.setItem('ttt-bot',k)", "localStorage.setItem('" + api + "-bot',k)")
    i = s.index("const LINES="); j = s.index("// ---------- sound"); s = s[:i] + s[j:]
    rep('@media (prefers-reduced-motion:reduce){.draw,.winline line{animation:none;stroke-dashoffset:0}}', '')
    names = {'easy': 'Easy', 'normal': 'Normal', 'hard': 'Hard', 'extreme': 'Extreme'}
    seg = '\n'.join('        <button type="button" role="radio" id="bot%s" aria-checked="%s">%s</button>' % (b, 'true' if k == 0 else 'false', names[b]) for k, b in enumerate(bots))
    rep('''        <button type="button" role="radio" id="boteasy" aria-checked="true">Easy</button>
        <button type="button" role="radio" id="bothard" aria-checked="false">Hard</button>''', seg)
    rep("""function paintBot(){$('boteasy').setAttribute('aria-checked',botLevel==='easy'?'true':'false');$('bothard').setAttribute('aria-checked',botLevel==='hard'?'true':'false');
  $('playbot').textContent='Play '+(botLevel==='hard'?'Hard':'Easy')+' bot'}
for(const k of ['easy','hard'])""", "const BOTN={" + ','.join("%s:'%s'" % (b, names[b]) for b in bots) + "};if(!BOTN[botLevel])botLevel='easy';\n"
        "function paintBot(){for(const k in BOTN)$('bot'+k).setAttribute('aria-checked',botLevel===k?'true':'false');$('playbot').textContent='Play '+BOTN[botLevel]+' bot'}\n"
        "for(const k of Object.keys(BOTN))")
    import os
    os.makedirs(ROOT+'/' + slug, exist_ok=True)
    open(ROOT+'/' + slug + '/index.html', 'w').write(s)
    open(ROOT+'/' + slug + '/icon.svg', 'w').write(icon)
    register_api(name, api)

import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
# Builds a turn-based two-player game page from the Four in a Row page (folder connect4/) (menu, bots, online play, rooms,
# rematches, accounts) by swapping in the game's own CSS, markup, how-to and game code.
import os


def base():
    """The Four in a Row page without the parts that are only for Four in a Row."""
    s = open(ROOT+'/connect4/index.html').read()
    i = s.index('    <!-- c4 board -->'); j = s.index('<!-- /c4 board -->\n') + len('<!-- /c4 board -->\n'); s = s[:i] + s[j:]
    t = '<script src="/ach.js"></script>\n'; assert s.count(t) == 1
    return s.replace(t, '')


def build(name, slug, api, title_html, desc, css, game_html, howto, game_js, icon, extra_panel=''):
    s = base()

    def between(a, b, new):
        nonlocal s
        i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

    def rep(a, b):
        nonlocal s
        assert s.count(a) == 1, a[:80]; s = s.replace(a, b)
    between('/* game */', '/* how to */', css)
    between('  <!-- game -->', '</main>', game_html)
    between('<dialog id="howto"', '<script>', howto + '\n\n')
    between('// ---------- the game ----------', '// ---------- how to play ----------', game_js + '\n')
    rep('<title>Four in a Row · Games</title>', '<title>' + name + ' · Games</title>')
    rep('content="Four in a Row with drop-in pieces. Play a bot or challenge friends online."', 'content="' + desc + '"')
    rep('/connect4/icon.svg', '/' + slug + '/icon.svg')
    rep('<span class="t">Four in a Row</span>', '<span class="t">' + name + '</span>')
    rep('<h1>Four in a <span style="color:#e5484d">Ro</span><span style="color:#f5c542">w</span></h1>', '<h1>' + title_html + '</h1>')
    rep("const API='/api/c4';", "const API='/api/" + api + "';")
    rep("localStorage.getItem('c4-bot')", "localStorage.getItem('" + api + "-bot')")
    rep("localStorage.setItem('c4-bot',k)", "localStorage.setItem('" + api + "-bot',k)")
    if extra_panel:
        rep('    <div class="panel">\n      <h2>Play online</h2>', extra_panel + '    <div class="panel">\n      <h2>Play online</h2>')
    os.makedirs(ROOT+'/' + slug, exist_ok=True)
    open(ROOT+'/' + slug + '/index.html', 'w').write(s)
    open(ROOT+'/' + slug + '/icon.svg', 'w').write(icon)
    register_api(name, api)
    return s


def register_api(name, api):
    """A game's server code lives in lib/fn/<api>.js and is served by api/[name].js (one function for every route)."""
    open(ROOT + '/lib/fn/' + api + '.js', 'w').write("// %s multiplayer: see lib/mp-core.js\nmodule.exports = require('../mp-core')('%s:mp:');\n" % (name, api))
    d = ROOT + '/api/[name].js'; t = open(d).read(); line = "  '%s': require('../lib/fn/%s.js'),\n" % (api, api)
    if line not in t: t = t.replace('};\nmodule.exports', line + '};\nmodule.exports', 1); open(d, 'w').write(t)

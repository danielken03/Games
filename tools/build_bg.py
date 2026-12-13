import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import os,re,sys
pass
import bg_parts as P,build_c4base as B
s=open(ROOT+'/connect4/index.html').read()
def between(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
def rep(a,b):
    global s
    assert s.count(a)==1,a[:80];s=s.replace(a,b)
between('/* game */','/* how to */',P.CSS)
between('  <!-- game -->','</main>',P.GAME_HTML)
between('<dialog id="howto"','<script>',P.HOWTO+'\n\n')
between('// ---------- the game ----------','// ---------- how to play ----------',P.GAME_JS+'\n')
rep('<title>Four in a Row · Games</title>','<title>Backgammon · Games</title>')
rep('content="Four in a Row with drop-in pieces. Play a bot or challenge friends online."','content="Backgammon with tumbling dice. Play a bot or challenge friends online."')
rep('/connect4/icon.svg','/backgammon/icon.svg')
rep('<span class="t">Four in a Row</span>','<span class="t">Backgammon</span>')
rep('<h1>Four in a <span style="color:#e5484d">Ro</span><span style="color:#f5c542">w</span></h1>','<h1>Back<span style="color:#c98a4e">gammon</span></h1>')
rep("const API='/api/c4';","const API='/api/bg';")
rep("localStorage.getItem('c4-bot')","localStorage.getItem('bg-bot')")
rep("localStorage.setItem('c4-bot',k)","localStorage.setItem('bg-bot',k)")
rep('    <div class="panel">\n      <h2>Play online</h2>',P.THEME_PANEL+'    <div class="panel">\n      <h2>Play online</h2>')
os.makedirs(ROOT+'/backgammon',exist_ok=True)
open(ROOT+'/backgammon/index.html','w').write(s)
open(ROOT+'/backgammon/icon.svg','w').write(P.ICON)
B.register_api('Backgammon','bg')
print('built',len(s))

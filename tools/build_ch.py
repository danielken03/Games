# Builds chess/index.html from connect4/index.html and chess_parts.py. The rules are in chess/core.js.
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import board_common as C,build_c4base as B,chess_parts as P
FN=ROOT+'/lib/fn/chess.js';fn=open(FN).read()   # chess has its own server file (saved games): the shell's builder would replace it
s=B.build('Chess','chess','chess','Ch<span style="color:#c98a4e">ess</span>','Chess with every rule. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,C.JS_SHELL+P.GAME_JS,P.ICON,P.BOARD_PANEL)
open(FN,'w').write(fn)
def rep(a,b):
    global s
    assert s.count(a)==1,a[:80];s=s.replace(a,b)
rep('<script src="/rejoin.js"></script>\n','<script src="/rejoin.js"></script>\n<script src="/chess/core.js"></script>\n')
rep('''    <div class="panel">
      <h2>Play a bot</h2>''','''    <div class="panel" id="daypanel" hidden>
      <h2>Your private games</h2>
      <div id="daylist"></div>
    </div>
    <div class="panel">
      <h2>Play a bot</h2>''')
rep('''id="joinroom" type="button">Join room</button>
        </div>
''','''id="joinroom" type="button">Join room</button>
        </div>
        <p class="daynote">Private rooms give you 1 day for each move. Your game is saved, so you can leave and come back.</p>
''')
rep('<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/ach.js"></script>')
open(ROOT+'/chess/index.html','w').write(s)
print('ok',len(s))

import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import board_common as C,build_c4base as B,pool_parts as P
s=B.build('Pool','pool','pool','Po<span style="color:#2fa866">ol</span>','8-ball pool with rolling balls. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,C.JS_SHELL+P.GAME_JS,P.ICON,P.FELT_PANEL)
print('ok',len(s))

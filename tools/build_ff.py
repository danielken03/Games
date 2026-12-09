import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import board_common as C,build_c4base as B,ff_parts as P
s=B.build('Face Finder','facefinder','ff','Face <span style="color:#ffd166">Finder</span>','Ask yes-or-no questions to find your opponent\'s secret person. Play a bot or friends online.',P.CSS,P.GAME_HTML,P.HOWTO,C.JS_SHELL+P.GAME_JS,P.ICON)
print('ok',len(s))

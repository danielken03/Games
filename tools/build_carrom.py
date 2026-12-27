import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import board_common as C,build_c4base as B,carrom_parts as P
s=B.build('Carrom','carrom','carrom','Car<span style="color:#c8323a">rom</span>','Flick the striker and pocket your coins. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,C.JS_SHELL+P.GAME_JS,P.ICON,P.BOARD_PANEL)
f=ROOT+'/carrom/index.html';h=open(f).read();a='<script src="/account.js"></script>';assert h.count(a)==1
h=h.replace(a,a+'\n<script src="/ach.js"></script>');open(f,'w').write(h);s=h
print('ok',len(s))

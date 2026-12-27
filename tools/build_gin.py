import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
# Gin Rummy: built from the Four in a Row page like the other two-player games. The rules and bots are in tools/gin_core.js
# (also used by the node tests, tools/test_gin.js); the table and moves are in tools/gin_parts.py.
import board_common as C,build_c4base as B,gin_parts as P
shell=C.JS_SHELL
# online games deal from a shuffle seeded with the match id, so the shell keeps it in g
a="g={mode:'net',link:netLink(j.mid),seat:j.seat||'a',";assert shell.count(a)==1
shell=shell.replace(a,"g={mode:'net',link:netLink(j.mid),mid:j.mid,seat:j.seat||'a',")
a="if(m.t==='move'&&m.r===g.round){queue.push";assert shell.count(a)==1
shell=shell.replace(a,"if(m.t==='look')lookIn(m);\n  else "+a)
s=B.build('Gin Rummy','gin','gin','Gin <span style="color:#d8392f">Rummy</span>','Classic Gin Rummy to 100. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,shell+P.GAME_JS,P.ICON,P.CARD_PANEL)
f=ROOT+'/gin/index.html';h=open(f).read();a='<script src="/account.js"></script>';assert h.count(a)==1
h=h.replace(a,a+'\n<script src="/ach.js"></script>');open(f,'w').write(h);s=h
print('ok',len(s))

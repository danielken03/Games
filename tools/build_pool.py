import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import board_common as C,build_c4base as B,pool_parts as P
shell=C.JS_SHELL;_a="if(m.t==='move'&&m.r===g.round){queue.push";assert shell.count(_a)==1
shell=shell.replace(_a,"if(m.t==='look')lookIn(m);\n  else "+_a)
s=B.build('Pool','pool','pool','Po<span style="color:#2fa866">ol</span>','8-ball pool with rolling balls. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,shell+P.GAME_JS,P.ICON,P.FELT_PANEL)
# Pool sends and reads the opponent's aim through the relay's heartbeat value. Only Pool's copy of the shared loop changes.
f=ROOT+'/pool/index.html';h=open(f).read()
for a,b in [("snap:t.n%3===0?'1':undefined","snap:poolSnapOut(t)"),('<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/ach.js"></script>'),("t.n++;t.oppAge=j.oppAge;","t.n++;t.oppAge=j.oppAge;poolSnapIn(j.snap);")]:
    assert h.count(a)==1,a;h=h.replace(a,b)
open(f,'w').write(h);s=h
print('ok',len(s))

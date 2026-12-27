import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
# Curling: built from the Four in a Row page like the other two-player games. Physics, rules and bots are in tools/curling_core.js
# (also used by node tools/test_curling.js); drawing, throwing, sweeping and turns are in tools/curling_parts.py.
import board_common as C,build_c4base as B,curling_parts as P
def sub(s,a,b):
    assert s.count(a)==1,a;return s.replace(a,b)
shell=C.JS_SHELL
# the room's number of ends, live throws, and clearing the table when the player leaves
shell=sub(shell,"g={mode:'net',link:netLink(j.mid),","g={mode:'net',ends:netEnds(j),link:netLink(j.mid),")
shell=sub(shell,"if(m.t==='move'&&m.r===g.round){queue.push(m.m);drain()}","if(m.t==='live')liveIn(m);\n  else if(m.t==='look')lookIn(m);\n  else if(m.t==='move'&&m.r===g.round){if(!moveNow(m.m)){queue.push(m.m);drain()}}")
B.build('Curling','curling','curl','Cur<span style="color:#5ac8ff">ling</span>','Slide, curl and sweep your stones onto the rings. Play a bot or challenge friends online.',P.CSS,P.GAME_HTML,P.HOWTO,shell+P.GAME_JS,P.ICON)
f=ROOT+'/curling/index.html';h=open(f).read()
mk='        <button class="btn ghost" id="makeroom" type="button">Create private room</button>\n'
h=sub(h,mk,P.ENDS_PICK+mk)
# stone colours and types, between the bot and online panels; which are unlocked comes from ach.js
po='    <div class="panel">\n      <h2>Play online</h2>'
h=sub(h,po,P.STONE_PANEL+po)
h=sub(h,'<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/ach.js"></script>')
h=sub(h,"const j=await api('room');const w={code:j.code};","hostEnds=roomEnds;const j=await api('room',{meta:'e'+hostEnds});const w={code:j.code};")
h=sub(h,"$('note').textContent='';const w={t0:Date.now()};setWait(w);","$('note').textContent='';hostEnds=0;const w={t0:Date.now()};setWait(w);")
# live throw updates are only for show: they aren't numbered, resent or replayed
h=sub(h,"new Set(['emote','leave','timeout'])","new Set(['emote','leave','timeout','live'])")
open(f,'w').write(h);print('ok',len(h))

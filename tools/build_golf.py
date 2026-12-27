import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import build_c4base as B,golf_parts as P
s=B.build('Mini Golf','golf','golf','Mini <span style="color:#2fa866">Golf</span>','Mini golf: play the course solo for a best score, or play online with up to 4 players.',P.CSS,P.GAME_HTML,P.HOWTO,P.GAME_JS,P.ICON)
s=s.replace('<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/ach.js"></script>\n<script src="/times-lb.js"></script>',1)
# no bots in Mini Golf: the solo panel takes the bot panel's place
i=s.index('    <div class="panel">\n      <h2>Play a bot</h2>');j=s.index('    <div class="panel">',i+10);s=s[:i]+P.SOLO_PANEL+s[j:]
i=s.index('// ---------- bot difficulty ----------');j=s.index('// ---------- finding a match',i);s=s[:i]+s[j:]
s=s.replace("Online play unavailable · bots only","Online play unavailable · solo only")
# online for 2 to 4 players: a table lobby (lib/tables.js) instead of the shell's two-player queue
i=s.index('    <div class="panel">\n      <h2>Play online</h2>');j=s.index('    <a class="back"',i);s=s[:i]+P.ONLINE_PANEL+P.LOOK_PANEL+s[j:]
i=s.index('  <!-- game -->');s=s[:i]+P.LOBBY_HTML+s[i:]
i=s.index('// ---------- finding a match');j=s.index('// ---------- the game ----------',i);s=s[:i]+P.NET_JS+s[j:]
s=s.replace("async function hello(){if(document.hidden||$('menu').hidden)return;","async function hello(){if(document.hidden||$('menu').hidden&&$('lobby').hidden)return;")
open(ROOT+'/golf/index.html','w').write(s)
# the shell's builder writes a two-player relay route; Mini Golf uses a 2-to-4 player table instead
open(ROOT+'/lib/fn/golf.js','w').write("// Mini Golf tables: quick match and private rooms for 2 to 4 players (no bots online).\n// Everyone plays each hole at the same time; the table only passes moves along (see lib/tables.js).\nmodule.exports = require('../tables.js')({ prefix: 'golf:t:', game: 'golf', quickMax: 4, roomMax: 4, minStart: 2 });\n")
print('ok',len(s))

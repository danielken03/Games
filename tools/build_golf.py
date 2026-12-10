import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import build_c4base as B,golf_parts as P
s=B.build('Mini Golf','golf','golf','Mini <span style="color:#2fa866">Golf</span>','Mini golf: play the course solo for a best score, or race a friend online.',P.CSS,P.GAME_HTML,P.HOWTO,P.GAME_JS,P.ICON)
s=s.replace('<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/times-lb.js"></script>',1)
# no bots in Mini Golf: the solo panel takes the bot panel's place
i=s.index('    <div class="panel">\n      <h2>Play a bot</h2>');j=s.index('    <div class="panel">',i+10);s=s[:i]+P.SOLO_PANEL+s[j:]
i=s.index('// ---------- bot difficulty ----------');j=s.index('// ---------- finding a match',i);s=s[:i]+s[j:]
s=s.replace("Online play unavailable · bots only","Online play unavailable · solo only")
open(ROOT+'/golf/index.html','w').write(s);print('ok',len(s))

import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
import sys;pass
import build_c4base as B,golf_parts as P
s=B.build('Mini Golf','golf','golf','Mini <span style="color:#2fa866">Golf</span>','Mini golf: play the course solo for a best score, or race a bot or a friend.',P.CSS,P.GAME_HTML,P.HOWTO,P.GAME_JS,P.ICON)
s=s.replace('<script src="/account.js"></script>','<script src="/account.js"></script>\n<script src="/times-lb.js"></script>',1)
i=s.index('    <div class="panel">\n      <h2>Play a bot</h2>');s=s[:i]+P.SOLO_PANEL+s[i:]
open(ROOT+'/golf/index.html','w').write(s);print('ok',len(s))

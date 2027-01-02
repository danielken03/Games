"""Pictures of the game looks that achievements unlock (unl/<kind>-<key>.webp), for the card that opens when you tap an achievement.
They are photos of the real thing: each game's own picker (or its table), so run this again when a look is added or changed.
Username colors and fonts, avatar backgrounds and shirts aren't here: the hub draws those itself.
    ACCOUNT_FAKE=1 node tools/server.js "$PWD" 8800 &     then     python3 tools/build_unlock_pics.py [kind ...]
(needs playwright and pillow)"""
import io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'unl'); os.makedirs(OUT, exist_ok=True); B = 'http://localhost:8800'
A = json.loads(subprocess.check_output(['node', '-e', "const a=require('./ach.js');console.log(JSON.stringify({ids:a.LIST.map(x=>x.id),names:a.NAMES}))"], cwd=ROOT))
# kind: (page, the picture inside the picker's button for that key)
P = {
    'look': ('gloop', '#look{} .sw'), 'curlc': ('curling', '#colpicks [data-i="{}"] svg'), 'curls': ('curling', '#typepicks [data-i="{}"] svg'),
    'cue': ('pool', '#cuepick [data-c="{}"] svg'), 'ball': ('golf', '#ballpick [data-i="{}"] i'), 'grass': ('golf', '#grasspick [data-i="{}"] i'), 'tile': ('wordbox', '#tilepick [data-i="{}"] .cell'),
    'board': ('wordsea', '#th{} > *'), 'wtile': ('wordsea', '#tilepick [data-i="{}"] .rt'), 'eback': ('cards', '#backpick [data-i="{}"] .card'), 'gback': ('gofish', '#backpick [data-i="{}"] .card'),
    'gincard': ('gin', '#cardpick [data-i="{}"] .pair'), 'manboard': ('mancala', '#boardpick [data-b="{}"] svg'), 'ffframe': ('facefinder', '#framepick [data-f="{}"] .card'),
    'carboard': ('carrom', '#boardpick [data-b="{}"] canvas'), 'chboard': ('chess', '#boardpick [data-b="{}"] svg'), 'ccboard': ('chinesecheckers', '#boardpick [data-b="{}"] svg'),
    'c4board': ('connect4', '#boardpick [data-b="{}"] svg'), 'ckboard': ('checkers', '#boardpick [data-b="{}"] svg'), 'mjset': ('mahjong', '#setpick [data-b="{}"] .tb'),
    'jughand': ('juggling', '#handpick [data-b="{}"] canvas'),
    'blkcol': ('blocks', '#colpick [data-b="{}"] svg'),
    'suboard': ('sudoku', '#boardpick [data-b="{}"] .nmini'), 'solback': ('solitaire', '#backpick [data-b="{}"] .card'),
}
CLEAR = 'html,body,main,.panel,.panel button{background:transparent!important}.panel,.panel button{border-color:transparent!important;box-shadow:none!important}*{animation:none!important;transition:none!important}.acct-toast{display:none!important}'
def save(png, name):
    im = (png if isinstance(png, Image.Image) else Image.open(io.BytesIO(png))).convert('RGBA'); box = im.getbbox(); im = im.crop(box) if box else im
    im.thumbnail((360, 220), Image.LANCZOS); f = os.path.join(OUT, name + '.webp'); im.save(f, quality=88, method=6); print(name, im.size, os.path.getsize(f))
with sync_playwright() as pw:
    c = pw.chromium.launch().new_context(viewport={'width': 390, 'height': 900}, device_scale_factor=4, service_workers='block')
    c.route('**/*googleapis*/**', lambda r: r.abort())
    # a made-up player who has earned everything
    me = {'profile': {'name': 'Player', 'av': 1048576, 'anon': False, 'dev': False, 'nc': 0, 'ach': {i: '1' for i in A['ids']}, 'ncok': [], 'ncp': {}}, 'stats': {}, 'elo': {}, 'elon': {}}
    c.route('**/api/account', lambda r: r.fulfill(content_type='application/json', body=json.dumps(me)))
    c.add_init_script("localStorage.setItem('games-fakeauth','1');localStorage.setItem('games-fakeuser','{\"uid\":\"pics\"}');localStorage.setItem('howto-off',JSON.stringify(Object.fromEntries('gloop highfive blocks juggling curling pool golf wordbox wordsea cards gofish gin mancala facefinder carrom chess chinesecheckers connect4 checkers mahjong sudoku solitaire'.split(' ').map(g=>['/'+g+'/',1]))))")
    p = c.new_page(); want = sys.argv[1:]
    for kind, (_, keys) in A['names'].items():
        if want and kind not in want: continue
        if kind == 'dice':   # the dice art itself: a five and a six
            for k in keys:
                s = Image.open(os.path.join(ROOT, 'highfive', f'dice{k}.webp')).convert('RGBA'); w = s.width // 6; im = Image.new('RGBA', (w * 2 + 24, w))
                im.paste(s.crop((w * 4, 0, w * 5, w)), (0, 0)); im.paste(s.crop((w * 5, 0, w * 6, w)), (w + 24, 0)); save(im, 'dice-' + k)
            continue
        if kind == 'felt':   # Pool: the table itself, from a new game
            for k in keys:
                p.goto(B + '/pool/'); p.evaluate("k=>{localStorage.setItem('pool-felt',k);sessionStorage.clear()}", k); p.reload(); p.wait_for_timeout(900); p.click('#playbot'); p.wait_for_timeout(1500)
                p.add_style_tag(content='.acct-toast{display:none!important}'); im = Image.open(io.BytesIO(p.locator('canvas').first.screenshot())); save(im.crop((0, 0, im.width, int(im.height * .56))), 'felt-' + k)
                p.evaluate("sessionStorage.clear()")
            continue
        page, sel = P[kind]; p.goto(B + '/' + page + '/'); p.wait_for_timeout(1100); p.add_style_tag(content=CLEAR); p.wait_for_timeout(200)
        for k in keys:
            e = p.locator(sel.format(k)).first
            try:
                im = Image.open(io.BytesIO(e.screenshot(omit_background=True, timeout=5000))).convert('RGBA')
                save(im.rotate(28, Image.BICUBIC, expand=True) if kind == 'cue' else im, f'{kind}-{k}')
            except Exception as x: print('MISSING', kind, k, str(x)[:150].replace('\n', ' '))

"""Turn the avatar art (one 2048x2048 picture per hairstyle and emotion, brown hair, pale-blue
background) into the files the site uses: av/<style>-<emotion>.webp.

Each output is a 512x1024 sheet:
  top half    the picture, background removed (transparent), cropped to the avatar circle
  bottom half the colour maps: red = hair, green = skin, blue = shirt (how much of each pixel is which)
account.js recolours the hair and skin from these maps, so one picture serves every colour.

    python3 tools/build_avatars.py <folder with boy-messy/ boy-short/ girl-long/ girl-pigtails/>
    python3 tools/build_avatars.py --shirts      (add the shirt map to the sheets already in av/)
    python3 tools/build_avatars.py --one <picture.jpg> dev-me     (the developer's own picture, avatar 98)

The art itself isn't kept in the repo (it's large); only the sheets are.
"""
import os, sys
import numpy as np, cv2

STYLES = ['boy-messy', 'boy-short', 'girl-long', 'girl-pigtails']      # order = avatar code order
EMOS = ['general', 'happy', 'confused', 'crying', 'cool', 'love', 'disappointed',
        'shocked', 'angry', 'clapping', 'thumbsup']
OUT = 512
# the avatar circle in the art's coordinates: its bottom sits on the line where the bust is cut off,
# so the shirt runs off the bottom of the circle
CX, R = 1024, 950
CUT = 1748          # where the bust is cut off in the art
DROP = 110            # how far the circle's bottom sits below the cut (the shirt is carried down to fill it)
CY = CUT + DROP - R


def hsv(img):
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return h[..., 0].astype(np.int32), h[..., 1].astype(np.int32), h[..., 2].astype(np.int32)


def hair_colour(img):
    h, s, v = hsv(img)
    return (h >= 3) & (h <= 17) & (s >= 80) & (v >= 55) & (v <= 215)


def hair_prior(general):
    """Where the hair is, from the plain expression (its eyes aren't brown, unlike angry ones)."""
    m = hair_colour(general).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > 400
    m = keep[lab].astype(np.uint8)
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0


def process(img, prior, emo):
    H, W = img.shape[:2]
    border = np.concatenate([img[:40].reshape(-1, 3), img[-40:].reshape(-1, 3), img[:, :40].reshape(-1, 3), img[:, -40:].reshape(-1, 3)])
    bg = np.median(border, 0).astype(np.float32)
    f = img.astype(np.float32)

    size = 2 * R
    x0, y0 = CX - R, CY - R
    canvas = np.empty((size, size, 3), np.float32); canvas[:] = bg
    pri = np.zeros((size, size), bool)
    sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(W, x0 + size), min(H, y0 + size)
    canvas[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = f[sy0:sy1, sx0:sx1]
    pri[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = prior[sy0:sy1, sx0:sx1]
    # carry the shirt (and long hair) straight down past the cut line to the circle's bottom
    src = CUT - 6
    if y0 + size > src + 1:
        line = f[src, sx0:sx1]; keep = np.sqrt(((line - bg) ** 2).sum(1)) > 18
        lp = prior[src, sx0:sx1] & keep
        for y in range(src + 1 - y0, size):
            canvas[y, sx0 - x0:sx1 - x0][keep] = line[keep]
            pri[y, sx0 - x0:sx1 - x0] = lp
    dc = np.sqrt(((canvas - bg) ** 2).sum(2))

    # alpha: clear where it's background; at the edges, unmix the background from the nearest solid colour
    core = dc >= 24
    dist, lab = cv2.distanceTransformWithLabels((~core).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(core)                      # labels number the core pixels in scan order, from 1
    lut = np.zeros((len(ys) + 1, 3), np.float32); lut[1:] = canvas[ys, xs]
    fg = lut[lab]
    fb = fg - bg
    a = ((canvas - bg) * fb).sum(2) / np.maximum((fb * fb).sum(2), 1)
    a = np.clip(a, 0, 1)
    a[core] = 1
    a[(dc < 10)] = 0
    a[dist > 6] = 0                                # far from anything solid: background
    colour = np.where(core[..., None], canvas, fg)

    # colour maps
    cimg = np.clip(canvas, 0, 255).astype(np.uint8)
    h, s, v = hsv(cimg)
    hair = hair_colour(cimg) & pri & core
    skin = (((h <= 16) | (h >= 178)) & (s >= 8) & (s <= 135) & (v >= 150)) & ~hair & core
    if emo == 'disappointed':                      # the blue gloom over the face darkens with the skin
        skin |= (h >= 105) & (h <= 160) & (s >= 12) & (s <= 170) & (v >= 85) & ~pri & core

    # circle
    yy, xx = np.mgrid[0:size, 0:size]
    circ = (((xx - R + .5) ** 2 + (yy - R + .5) ** 2) <= R * R).astype(np.float32)
    a = a * circ

    def down(x):
        return cv2.resize(x, (OUT, OUT), interpolation=cv2.INTER_AREA)
    pm = down(colour * a[..., None]); al = down(a)
    rgb = pm / np.maximum(al[..., None], 1e-4)
    top = np.dstack([np.clip(rgb, 0, 255), np.clip(al * 255, 0, 255)]).round().astype(np.uint8)
    top[al < 1 / 255] = 0
    hm = down(hair.astype(np.float32) * a); sm = down(skin.astype(np.float32) * a)
    bot = np.zeros((OUT, OUT, 4), np.uint8)
    bot[..., 2] = np.clip(hm * 255, 0, 255).round()   # BGRA: red = hair
    bot[..., 1] = np.clip(sm * 255, 0, 255).round()   # green = skin
    bot[..., 3] = 255
    return np.vstack([top, bot])


def add_shirt(sheet):
    """The shirt is the white area under the head, closed in by the dark outline. The map runs a little into the
    outline, so no white rim is left (account.js multiplies, which keeps the outline dark)."""
    t = sheet[:OUT].astype(np.int32); a = t[..., 3]
    mx, mn = t[..., :3].max(2), t[..., :3].min(2)
    m = ((mn >= 185) & (mx - mn <= 14) & (a > 200)).astype(np.uint8); m[:425] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 4)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        keep[i] = area > 25 and y + h > 470          # reaches the lower part: shirt, not a sparkle or a tear
    k = keep[lab].astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))      # the grey folds
    k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    out = sheet.copy(); bot = out[OUT:]
    bot[..., 0] = np.where(bot[..., 2] > 40, 0, k * a)      # BGRA: blue = shirt, never over hair
    bot[..., 1] = np.where(k > 0, 0, bot[..., 1])           # specks of "skin" on the shirt's edge
    return out


def shirts():
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'av')
    for st in STYLES:
        for e in EMOS:
            p = os.path.join(d, f'{st}-{e}.webp')
            cv2.imwrite(p, add_shirt(cv2.imread(p, cv2.IMREAD_UNCHANGED)), [cv2.IMWRITE_WEBP_QUALITY, 101])


def main(src):
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'av')
    os.makedirs(out, exist_ok=True)
    for st in STYLES:
        prior = hair_prior(cv2.imread(os.path.join(src, st, 'general.jpg')))
        for e in EMOS:
            img = cv2.imread(os.path.join(src, st, e + '.jpg'))
            sheet = add_shirt(process(img, prior, e))
            p = os.path.join(out, f'{st}-{e}.webp')
            cv2.imwrite(p, sheet, [cv2.IMWRITE_WEBP_QUALITY, 101])   # 101 = lossless
            print(p, os.path.getsize(p) // 1024, 'KB')


def one(img_path, name):
    """A single fixed picture (no recolouring), e.g. the developer's own avatar: av/<name>.webp"""
    img = cv2.imread(img_path)
    sheet = process(img, np.zeros(img.shape[:2], bool), 'general')
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'av', name + '.webp')
    cv2.imwrite(p, sheet, [cv2.IMWRITE_WEBP_QUALITY, 101])
    print(p, os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__':
    # python3 tools/build_avatars.py --one picture.jpg dev-me   (the developer's own avatar)
    if sys.argv[1:] == ['--shirts']: shirts()
    elif len(sys.argv) > 3 and sys.argv[1] == '--one': one(sys.argv[2], sys.argv[3])
    else: main(sys.argv[1] if len(sys.argv) > 1 else '.')

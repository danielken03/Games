"""Draws two of Ena's card backs, 252 x 372 (a card's shape):
  cards/back-galaxy.webp  a night sky with a soft purple and blue nebula and stars
  cards/back-swirl.webp   Hue Knew?'s turquoise swirl, wound around the middle
    python3 tools/build_card_backs.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 252, 372
def save(n, img):
    p = os.path.join(R, 'cards', n); cv2.imwrite(p, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86]); print(p, os.path.getsize(p))
# Hue Knew?'s colors and swirl (tools/build_hue_card.py), wound around the middle of the card. Drawn at 2x, then halved
P = np.array([[30,170,190],[64,224,208],[127,255,212],[178,246,240],[135,206,235],[74,168,226],[30,170,190]], float)[:, ::-1]
x, y = np.meshgrid((np.arange(W * 2) + .5) / (W * 2) - .5, ((np.arange(H * 2) + .5) / (H * 2) - .5) * H / W)
u, v = x * 1.5, y * 1.5
t = 5.4 * np.exp(-(u * u + v * v) / .62 ** 2); C, N = np.cos(t), np.sin(t); u, v = u * C - v * N, u * N + v * C
a = u + .16 * np.sin(2.3 * v + 1.1); b = v + .14 * np.sin(2.1 * u + .4)
m = np.clip(.5 + .5 * np.sin(5.2 * a + 1.6 * b + .6), 0, .9999) * (len(P) - 1)
n = m.astype(int); f = m - n; e = (f * f * (3 - 2 * f))[..., None]
save('back-swirl.webp', cv2.resize((P[n] + (P[n + 1] - P[n]) * e).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA))
rng = np.random.default_rng(4)
def noise(sig):
    n = cv2.GaussianBlur(rng.normal(0, 1, (H * 2, W * 2)).astype(np.float32), (0, 0), sig)[H // 2:H // 2 + H, W // 2:W // 2 + W]; return n / n.std()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
band = np.exp(-(((xx - W * .5) * .72 + (yy - H * .5) * .62 + noise(38) * 24) / 62) ** 2)
cloud = np.clip(.5 + .32 * noise(20) + .16 * noise(8), 0, 1.3)
c1, c2 = np.array([205, 70, 150], np.float32), np.array([225, 130, 60], np.float32)      # BGR: purple, blue
mix = np.clip(.5 + .5 * noise(48), 0, 1)[..., None]
img = np.array([46, 20, 22], np.float32) + (band * cloud)[..., None] * (c1 * mix + c2 * (1 - mix)) * .85 + (band ** 3 * cloud ** 2)[..., None] * np.array([90, 60, 95], np.float32)
stars = np.zeros((H, W), np.float32)
for i in range(150):
    x, y = rng.uniform(0, W), rng.uniform(0, H); r = .7 if i > 24 else rng.uniform(1.2, 2.1)
    cv2.circle(stars, (int(x * 16), int(y * 16)), int(r * 16), float(rng.uniform(.45, 1)), -1, cv2.LINE_AA, 4)
glow = cv2.GaussianBlur(stars, (0, 0), 2.6)
save('back-galaxy.webp', img + np.clip(stars + glow * .9, 0, 1)[..., None] * 235)

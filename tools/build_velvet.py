"""Draws Gin Rummy's Red velvet card back (gin/velvet.webp): soft folds of deep red velvet with thin gold trim.
    python3 tools/build_velvet.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
W, H, K = 200, 280, 3; w, h = W * K, H * K; rng = np.random.default_rng(6)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / w, yy / w
n = lambda s: (lambda a: a / a.std())(cv2.GaussianBlur(rng.normal(0, 1, (h * 2, w * 2)).astype(np.float32), (0, 0), s)[h // 2:h // 2 + h, w // 2:w // 2 + w])
fold = .5 + .5 * np.sin(7.5 * (x + .42 * y) + .55 * n(150) + .8)                       # wide, lazy folds
sheen = np.clip(.30 + .62 * fold ** 1.6 + .035 * n(3), 0, 1)[..., None]
lo, hi = np.array([22, 4, 66], np.float32), np.array([52, 24, 186], np.float32)        # BGR
img = lo + (hi - lo) * sheen
gold = np.zeros((h, w), np.float32); S = lambda v: int(round(v * K))
def rrect(m, t, r):
    a, b, c, d = S(m), S(m), w - S(m), h - S(m); r = S(r); t = S(t)
    for p, q in (((a + r, b), (c - r, b)), ((a + r, d), (c - r, d)), ((a, b + r), (a, d - r)), ((c, b + r), (c, d - r))): cv2.line(gold, p, q, 1., t, cv2.LINE_AA)
    for (cx, cy), an in (((a + r, b + r), 180), ((c - r, b + r), 270), ((c - r, d - r), 0), ((a + r, d - r), 90)): cv2.ellipse(gold, (cx, cy), (r, r), an, 0, 90, 1., t, cv2.LINE_AA)
rrect(5, 6, 18); rrect(17, 1.6, 9)
cx, cy = w // 2, h // 2                                                                # a diamond in the middle, inside a thin ring
cv2.circle(gold, (cx, cy), S(38), 1., S(1.8), cv2.LINE_AA)
t = np.linspace(0, 1, 30); q = []
P = [(0, -27), (19, 0), (0, 27), (-19, 0)]
for i in range(4):
    a, b = np.array(P[i]), np.array(P[(i + 1) % 4]); c = (a + b) / 2 * .72
    q += [((1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * b) for u in t]
cv2.fillPoly(gold, [np.array([[cx + p[0] * K, cy + p[1] * K] for p in q], np.int32)], 1., cv2.LINE_AA)
g = (np.array([60, 160, 214], np.float32) + (np.array([150, 226, 255], np.float32) - np.array([60, 160, 214], np.float32)) * (.5 + .5 * np.sin(5 * (x + y)))[..., None])
img = img * (1 - gold[..., None]) + g * gold[..., None]
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gin', 'velvet.webp')
cv2.imwrite(p, np.clip(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(p, os.path.getsize(p))

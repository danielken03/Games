"""Draws the Grass avatar background (grass.webp): Mini Golf's green (#2f9e55) with mowing stripes and fine putting-green blades.
    python3 tools/build_grass.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
N = 256; rng = np.random.default_rng(5)
yy, xx = np.mgrid[0:N, 0:N]; d = np.hypot(xx - N / 2 + .5, yy - N / 2 + .5) / (N / 2)
bl = np.zeros((N, N), np.float32)
for y0 in np.sort(rng.uniform(-4, N + 6, 9000)):                      # short, upright blades, back to front
    x = rng.uniform(0, N); l = rng.uniform(4, 8); lean = rng.normal(0, 1.4); v = float(rng.normal(0, 1))
    cv2.line(bl, (int(x), int(y0)), (int(x + lean), int(y0 - l)), v, 1, cv2.LINE_AA)
stripe = np.where((yy // 32) % 2 == 0, 1.0, 0.0); stripe = cv2.GaussianBlur(stripe.astype(np.float32), (0, 0), 1.2)
base = np.array([85, 158, 47], np.float32)                            # BGR of the course's grass
img = base * (1 + .13 * (stripe - .5))[..., None] + bl[..., None] * np.array([7, 11, 7], np.float32)
alpha = np.clip((1 - d) * N / 2 + .5, 0, 1) * 255
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'grass.webp')
cv2.imwrite(p, np.dstack([np.clip(img, 0, 255), alpha]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 80]); print(p, os.path.getsize(p))

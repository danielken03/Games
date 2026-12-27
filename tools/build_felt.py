"""Draws the green felt avatar background (felt.webp): a circle of pool-table cloth with a light woven texture.
    python3 tools/build_felt.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
N = 256; rng = np.random.default_rng(8)
yy, xx = np.mgrid[0:N, 0:N]; d = np.hypot(xx - N / 2 + .5, yy - N / 2 + .5) / (N / 2)
fib = np.zeros((N, N), np.float32)
for _ in range(5200):                                   # short fibres lying mostly one way
    x, y = rng.uniform(0, N, 2); a = rng.normal(.6, .55); l = rng.uniform(3, 8)
    layer = float(rng.choice([-1, 1])) * rng.uniform(.4, 1)
    cv2.line(fib, (int(x), int(y)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), layer, 1, cv2.LINE_AA)
fine = cv2.GaussianBlur(rng.normal(0, 1, (N, N)).astype(np.float32), (0, 0), .8); soft = cv2.GaussianBlur(rng.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 14)
t = fib * 9 + fine / fine.std() * 5 + soft / soft.std() * 3
base = np.array([92, 146, 42], np.float32) * (1.1 - .26 * d ** 2)[..., None]     # BGR
img = np.clip(base + t[..., None] * np.array([.8, 1, .75]), 0, 255)
alpha = np.clip((1 - d) * N / 2 + .5, 0, 1) * 255
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'felt.webp')
cv2.imwrite(p, np.dstack([img, alpha]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82]); print(p, os.path.getsize(p))

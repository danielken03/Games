"""Draws the marble for Wordsea's Marble tiles (wordsea/marble.webp): white stone with a few soft grey veins.
    python3 tools/build_marble.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
N = 480; rng = np.random.default_rng(21)
def noise(s):
    n = cv2.GaussianBlur(rng.normal(0, 1, (N * 2, N * 2)).astype(np.float32), (0, 0), s)[N // 2:N // 2 + N, N // 2:N // 2 + N]
    return n / n.std()
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
def veins(ang, period, warp, width):
    t = (xx * np.cos(ang) + yy * np.sin(ang) + noise(45) * warp + noise(14) * warp * .22) / period
    return np.exp(-(np.abs(np.sin(np.pi * t)) / width) ** 2) * np.clip(.65 + .45 * noise(35), 0, 1)
v = .8 * veins(.9, 95, 34, .055) + .4 * veins(2.0, 150, 40, .035)
v = cv2.GaussianBlur(v, (0, 0), .9) + .25 * cv2.GaussianBlur(v, (0, 0), 7)
cloud = np.clip(noise(38) * .5 + .5, 0, 1)
img = np.array([245, 246, 247], np.float32) - cloud[..., None] * np.array([13, 14, 16], np.float32) - np.clip(v, 0, 1)[..., None] * np.array([92, 100, 108], np.float32)
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'wordsea', 'marble.webp')
cv2.imwrite(p, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84]); print(p, os.path.getsize(p))

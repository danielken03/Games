"""Draws Mahjong's red velvet table (mahjong/velvet.webp): the soft folds of Gin Rummy's velvet card back, wider and darker, with no gold.
    python3 tools/build_mj_velvet.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
W, H, K = 640, 560, 2; w, h = W * K, H * K; rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / w, yy / w
n = lambda s: (lambda a: a / a.std())(cv2.GaussianBlur(rng.normal(0, 1, (h * 2, w * 2)).astype(np.float32), (0, 0), s)[h // 2:h // 2 + h, w // 2:w // 2 + w])
fold = .5 + .5 * np.sin(9 * (x + .4 * y) + .6 * n(150) + .4)
sheen = np.clip(.20 + .55 * fold ** 1.7 + .03 * n(3), 0, 1)[..., None]
lo, hi = np.array([20, 4, 58], np.float32), np.array([48, 22, 168], np.float32)   # BGR
img = lo + (hi - lo) * sheen
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mahjong', 'velvet.webp')
cv2.imwrite(p, np.clip(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 80]); print(p, os.path.getsize(p))

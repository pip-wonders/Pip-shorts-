"""python3 earthmap.py -> earth.png, a 4096x2048 Earth texture with real coastlines for mset.earth() (needs: pip install global-land-mask)"""
from global_land_mask import globe
import cv2, numpy as np
H, W = 2048, 4096; LO, LA = np.meshgrid(np.linspace(-179.95, 179.95, W), np.linspace(89.95, -89.95, H)); L = globe.is_land(LA, LO).astype(np.float32); rs = np.random.RandomState(1)
def fb(s0, o=6):
    n = np.zeros((H, W), np.float32); a = 1
    for k in range(o): n += a * cv2.resize(rs.rand(s0 * 2 ** k, 2 * s0 * 2 ** k).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); a *= .55
    return (n - n.min()) / (n.max() - n.min())
n1, n2, al = fb(8), fb(16), np.abs(LA); c = lambda h: np.array([h >> 16 & 255, h >> 8 & 255, h & 255], np.float32); mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
g = mix(c(0x3f6b35), c(0x8f9a55), n2); g = mix(g, c(0xd9b67c), np.clip(np.exp(-((al - 24) / 11) ** 2) * n1 * 1.5, 0, 1)); g = mix(g, c(0xf2f5fa), np.clip((al - 52 + 14 * (n1 - .5) + 6 * (LA > 0)) / 10, 0, 1))
sea = mix(c(0x123f7e), c(0x3f9ec4), cv2.GaussianBlur(L, (0, 0), 9)); sea = mix(sea, c(0xeef4fb), np.clip((al - 70 + 10 * (n2 - .5)) / 5, 0, 1)); cv2.imwrite("earth.png", np.clip(mix(sea, g, cv2.GaussianBlur(L, (0, 0), .8)), 0, 255).astype(np.uint8)[..., ::-1])

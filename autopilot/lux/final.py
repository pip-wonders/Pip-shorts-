"""layers -> film: optical-flow in-betweens for the world, crisp characters on top, bloom, whip pans, captions"""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import sys, glob, json, math, subprocess; import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
os.chdir("/home/claude/PROJ"); sys.path.insert(0, ".")
import re; src = open("shots.py").read(); exec(re.search(r"^CUTS = .*$", src, re.M).group(0)); exec(re.search(r"^NAMES = .*$", src, re.M).group(0))
TM = json.load(open("timing.json")); END = TM["end"] + .35; FPS = 30; W, H = 1080, 1920; fr = lambda t: int(round(t * FPS)); NF = fr(END); ST = [fr(c) for c in CUTS] + [NF]; OUT = "Sydney_Opera_House_Its_An_Orange.mp4"
sc_ = open("ink.py").read(); a = sc_.index("def comp("); lx = open("lux.py").read(); b = lx.index("def bloom("); c = lx.index("\ndef hero_hoodie"); ns = {}; exec(lx[b:c], ns)
class L_: bloom = staticmethod(ns["bloom"])
g2 = {"lux": L_}; exec(sc_[a:], g2); comp = g2["comp"]
TINT = {"o": (1.0, .955, .90), "w": (.99, .94, .955), "s": (1.0, .94, .90)}
SET = {**{n: "o" for n in NAMES}, **{n: "w" for n in ("s01", "s02", "s17", "s21", "s25", "s29", "s30", "s31")}, **{n: "s" for n in ("s11", "s12", "s13", "s23", "s24", "s28")}}
WHIP = {i: (1 if k % 2 else -1) for k, i in enumerate(i for i in range(1, 31) if SET[NAMES[i]] != SET[NAMES[i - 1]] or NAMES[i] in ("s06", "s27"))}
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _f = {}
GX, GY = np.meshgrid(np.arange(648, dtype=np.float32), np.arange(1152, dtype=np.float32))
def env(n, f):
    ks = _f.get(("k", n))
    if ks is None:
        for k in [k for k in _f if k[1] != n]: del _f[k]
        ks = _f[("k", n)] = sorted(int(p[-9:-4]) for p in glob.glob(f"layers/{n}/env_*.png"))
    def rd(k):
        if ("i", n, k) not in _f: _f[("i", n, k)] = cv2.imread(f"layers/{n}/env_{k:05d}.png")
        return _f[("i", n, k)]
    f = min(max(f, ks[0]), ks[-1]); lo = max(k for k in ks if k <= f)
    if lo == f: return rd(lo)
    hi = min(k for k in ks if k > f); u = (f - lo) / (hi - lo); A, B = rd(lo), rd(hi)
    if ("f", n, lo) not in _f: ga, gb = cv2.cvtColor(A, 6), cv2.cvtColor(B, 6); _f[("f", n, lo)] = (dis.calc(ga, gb, None), dis.calc(gb, ga, None))
    F, G = _f[("f", n, lo)]
    a = cv2.remap(A, GX - F[..., 0] * u, GY - F[..., 1] * u, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.remap(B, GX - G[..., 0] * (1 - u), GY - G[..., 1] * (1 - u), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(a, 1 - u, b, u, 0)
def shot_frame(i, f):
    n = NAMES[i]; f = max(0, min(ST[i + 1] - ST[i] - 1, f)); e = env(n, f); c = cv2.imread(f"layers/{n}/ink_{f:05d}.png", -1); im = comp(e, c, TINT[SET[n]])
    g = im.astype(np.float32) / 255; g = np.clip(g + .055 * np.sin((g - .5) * math.pi) * 1.0, 0, 1); return (g * 255).astype(np.uint8)
def blurx(im, k):
    k = int(k) | 1; return cv2.blur(cv2.resize(im, (W, H // 4)), (k, 1)) if k > 3 else im
WORDS = [dict(w) for w in TM["words"]]; caps = []; k = 0
while k < len(WORDS):
    g = [WORDS[k]]
    while len(g) < 3 and k + 1 < len(WORDS) and WORDS[k + 1]["l"] == g[0]["l"] and not re.search(r"[.,?!…]$", g[-1]["w"]) and sum(len(x["w"]) + 1 for x in g) + len(WORDS[k + 1]["w"]) <= 13 and WORDS[k + 1]["t"] - g[-1]["e"] < .2: k += 1; g.append(WORDS[k])
    caps.append(g); k += 1
FT = lambda s: ImageFont.truetype("/home/claude/s3d/Poppins-Bold.ttf", s); FF = {s: FT(s) for s in (74, 80, 84)}; _c = {}
def caption(im, t):
    for k, g in enumerate(caps):
        t1 = min(g[-1]["e"] + .4, caps[k + 1][0]["t"] if k + 1 < len(caps) else 1e9)
        if g[0]["t"] <= t < t1:
            s = (74, 84, 80)[min(2, int((t - g[0]["t"]) * FPS / 1.5))]
            if (k, s) not in _c:
                tx = " ".join(w["w"] for w in g).strip(".,"); f = FF[s]; w = int(f.getlength(tx)) + 80; L = Image.new("RGBA", (w, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.text((w // 2, 91), tx, font=f, fill=(0, 0, 0, 150), stroke_width=11, stroke_fill=(0, 0, 0, 150), anchor="mm"); L = np.array(L); L = cv2.GaussianBlur(L, (0, 0), 6); L = Image.fromarray(L); d = ImageDraw.Draw(L); d.text((w // 2, 85), tx, font=f, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(18, 12, 20, 255), anchor="mm"); _c[(k, s)] = np.array(L)[..., [2, 1, 0, 3]]
            a = _c[(k, s)]; h, w = a.shape[:2]; x = max(0, (W - w) // 2); a = a[:, max(0, (w - W) // 2):][:, :W]; w = a.shape[1]; y = 1345 - h // 2; al = a[..., 3:] / 255.; im[y:y + h, x:x + w] = im[y:y + h, x:x + w] * (1 - al) + a[..., :3] * al; return im
    return im
def slide(im, off): h, w = im.shape[:2]; return cv2.warpAffine(im, np.float32([[1, 0, off], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REFLECT)
def frame(F):
    i = max(j for j in range(31) if ST[j] <= F); f = F - ST[i]; im = shot_frame(i, f); K = 4
    if i in WHIP and f < K:                                   # arriving half of a whip pan
        u = (f + 1) / (K + 1); off = int(W * .55 * (1 - u) ** 2) * WHIP[i]; im = blurx(slide(im, off), 360 * (1 - u) ** 1.3); im = cv2.resize(im, (W, H))
    if i + 1 in WHIP and ST[i + 1] - F <= K:                  # leaving half
        u = 1 - (ST[i + 1] - F - 1) / K; off = -int(W * .55 * u ** 2) * WHIP[i + 1]; im = cv2.resize(blurx(slide(im, off), 360 * u ** 1.3), (W, H))
    m = 1.028; im = cv2.warpAffine(im, np.float32([[m, 0, -W * (m - 1) / 2], [0, m, -H * (m - 1) / 2]]), (W, H), flags=cv2.INTER_CUBIC)
    return caption(im, F / FPS + .5 / FPS)
if __name__ == "__main__":
    if sys.argv[1] == "prev":
        ims = [cv2.resize(frame(fr(float(t))), (360, 640), interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(",")]
        while len(ims) % 6: ims.append(np.zeros((640, 360, 3), np.uint8))
        cv2.imwrite(sys.argv[3], cv2.vconcat([cv2.hconcat(ims[k:k + 6]) for k in range(0, len(ims), 6)]))
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; b = min(b, NF)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for F in range(a, b): p.stdin.write(np.ascontiguousarray(frame(F)).tobytes())
        p.stdin.close(); p.wait(); print("ok", a, b)

"""layers -> film: in-betweens, crisp ink characters, plasma / snow / streaks, bloom, whip pans, shake, grade, captions"""
import sys, os, glob, json, math, subprocess, re, random; import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
os.chdir("/home/claude/PROJECT"); cv2.setNumThreads(1)
src = open("shots.py").read(); exec(re.search(r"^CUTS = .*$", src, re.M).group(0)); exec(re.search(r"^NAMES = .*$", src, re.M).group(0))
TM = json.load(open("timing.json")); END = TM["end"] + .35; FPS = 30; W, H = 1080, 1920; fr = lambda t: int(round(t * FPS)); NF = fr(END); NS = len(NAMES); ST = [fr(c) for c in CUTS] + [NF]
SET = {n: "v" for n in NAMES}; SET.update({n: "r" for n in ("s13", "s14", "s15", "s16")}); SET.update({n: "k" for n in ("s19", "s22", "s23", "s25", "s27")})
TINT = {"v": (.965, .975, 1.0), "r": (1.0, .945, .87), "k": (.94, .965, 1.0)}
WHIP = {}; sg = 1
for i in range(1, NS):
    if NAMES[i] in ("s05", "s07", "s12", "s17", "s18", "s19", "s20", "s21", "s22", "s24", "s25", "s26", "s27", "s28", "s29"): WHIP[i] = sg; sg = -sg
VERT = {NAMES.index("s13")}                                   # drop down the chimney
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _f = {}; GX, GY = np.meshgrid(np.arange(648, dtype=np.float32), np.arange(1152, dtype=np.float32))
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
# ---------------------------------------------------------------- light effects (additive, drawn at 1/3 size)
w3, h3 = W // 3, H // 3; X3, Y3 = np.meshgrid(np.arange(w3, dtype=np.float32), np.arange(h3, dtype=np.float32)); rs = np.random.RandomState(3)
NZ = cv2.GaussianBlur(np.tile(rs.rand(256, 1024).astype(np.float32), (3, 3)), (0, 0), 2.2)[256:512, 1024:2048]; NZ = (NZ - NZ.min()) / (NZ.max() - NZ.min())
def lin(I, cols):
    """intensity 0..1+ -> BGR ramp"""
    xs = np.linspace(0, 1, len(cols)); I = np.clip(I, 0, 1); return np.dstack([np.interp(I, xs, [c[k] for c in cols]).astype(np.float32) for k in (2, 1, 0)])
HOT = [(0, 0, 0), (120, 22, 6), (255, 92, 16), (255, 186, 70), (255, 246, 214)]; BLUE = [(0, 0, 0), (8, 40, 110), (40, 130, 235), (150, 220, 255), (240, 252, 255)]; GREEN = [(0, 0, 0), (10, 60, 50), (60, 190, 150), (180, 255, 225), (255, 255, 255)]
def shock(p, q, r, amt, t, cols=HOT, tail=2.6, front=1.0):
    """glowing bow shock: nose p, body point q behind it, r gives the half width"""
    P, Q, R = [np.array([v[0] * w3, v[1] * h3], np.float32) for v in (p, q, r)]; u = P - Q; L = max(6., np.linalg.norm(u)); u /= L; Rr = max(8., np.linalg.norm(R - P)); dx, dy = X3 - P[0], Y3 - P[1]; a = dx * u[0] + dy * u[1]; b = -dx * u[1] + dy * u[0]
    d = a + b * b / (Rr * 2.1); s = np.abs(b) / Rr
    n = cv2.remap(NZ, ((-d / Rr * 150 + t * 900) % 1023).astype(np.float32), ((b / Rr * 70 + 128) % 255).astype(np.float32), cv2.INTER_LINEAR)
    shell = np.where(d > 0, np.exp(-d / (Rr * .10)), np.exp(d / (Rr * .20))) * np.exp(-(s / 1.75) ** 2) * front; flame = np.where(d < 0, np.exp(d / (Rr * tail)), 0) * np.exp(-((s - .95) / .55) ** 2) * (.15 + 1.5 * n ** 2)
    return lin((shell * (.8 + .35 * n) + .75 * flame) * amt, cols)
def star(p0, p1, u, t, L=.34):
    """shooting star streak from p0 to p1"""
    im = np.zeros((h3, w3), np.float32); h = np.array(p0) + (np.array(p1) - np.array(p0)) * u; d = np.array(p1) - np.array(p0); d = d / np.linalg.norm(d)
    for k in range(60): q = h - d * L * k / 60 * min(1, u * 3); cv2.circle(im, (int(q[0] * w3 * 8), int(q[1] * h3 * 8)), int(max(1, 5.0 * (1 - k / 60)) * 8), float((1 - k / 60) ** 1.8), -1, cv2.LINE_AA, 3)
    g = cv2.GaussianBlur(im, (0, 0), 1.2) + .8 * cv2.GaussianBlur(im, (0, 0), 9); return lin(g, GREEN)
def zips(f, seed, n, horiz=False):
    """red + white speed trails of someone far too fast to see"""
    r = random.Random(seed); im = np.zeros((h3, w3, 3), np.uint8)
    for k in range(n): y = r.uniform(.17, .52) * h3; s = r.choice((-1, 1)); x = (r.uniform(-.2, .6)) * w3; L = r.uniform(.4, .9) * w3; c = [(60, 50, 235), (245, 245, 255), (110, 210, 255)][k % 3]; cv2.line(im, (int(x), int(y)), (int(x + L), int(y - s * .10 * w3)), c, r.choice((1, 2, 3)), cv2.LINE_AA)
    return cv2.blur(im, (41, 3)).astype(np.float32) * 2.2
FL = [(rs.rand(), rs.rand(), rs.rand(), rs.rand()) for _ in range(230)]
def snowfall(im, t, wind=.035, amt=1.0, streak=None):
    """three depth layers of flakes; near ones big, soft and fast. streak=(dx,dy) turns them into flight lines"""
    for lo, hi, rad, sp, bl, al in ((0, 120, 2.0, .10, 0, .60), (120, 200, 4.2, .19, 1.2, .66), (200, 230, 12, .36, 6, .40)):
        L = np.zeros((H // 2, W // 2), np.uint8)
        for x, y, z, p in FL[lo:hi]:
            r_ = rad * (.7 + .6 * z) / 2
            if streak:
                q = (t * (1.1 + 1.9 * z) + p) % 1; cx, cy, dx, dy = .5 + (x - .5) * 2.2, .5 + (y - .5) * 2.0, *streak; ax, ay = cx + dx * (q - .5) * 2.4, cy + dy * (q - .5) * 2.4; ln = .10 + .10 * z; cv2.line(L, (int(ax * W / 2), int(ay * H / 2)), (int((ax - dx * ln) * W / 2), int((ay - dy * ln) * H / 2)), int(120 + 110 * z), max(1, int(r_ * .8)), cv2.LINE_AA)
            else: xx = (x + wind * t * (1 + rad / 5) + .012 * math.sin(t * 1.6 + p * 40)) % 1.1 - .05; yy = (y + t * sp * (.8 + .4 * z)) % 1.1 - .05; cv2.circle(L, (int(xx * W / 2 * 8), int(yy * H / 2 * 8)), int(r_ * 8), int(175 + 80 * p), -1, cv2.LINE_AA, 3)
        if bl: L = cv2.GaussianBlur(L, (0, 0), bl / 2)
        L = cv2.convertScaleAbs(cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR), alpha=al * amt); im = cv2.add(im, cv2.merge([L, L, cv2.convertScaleAbs(L, alpha=.93)]))
    return im
def addfx(im, fx): return cv2.add(im, cv2.resize(np.clip(fx, 0, 255), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.uint8))
def bloom(im, thr=.74, amt=.55):
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; hi = sm * np.clip((sm.max(2, keepdims=True) - thr) / (1 - thr), 0, 1) ** 1.5; g = .5 * cv2.GaussianBlur(hi, (0, 0), 2.6) + .34 * cv2.GaussianBlur(hi, (0, 0), 8) + .26 * cv2.GaussianBlur(hi, (0, 0), 24); return cv2.add(im, cv2.resize((np.clip(g * amt * 1.6, 0, 1) * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
def comp(e, ch, tint):
    """characters over the world: soft ground darkening, thin rim coloured by the light behind them, light wrap"""
    e = cv2.LUT(cv2.resize(e, (W, H), interpolation=cv2.INTER_CUBIC), LUTE); e = cv2.addWeighted(e, 1.35, cv2.GaussianBlur(e, (0, 0), 1.6), -.35, 0); e = bloom(e, .78, .5); a8 = ch[..., 3]
    if not a8.any(): return e
    q = lambda z, s: cv2.resize(cv2.GaussianBlur(cv2.resize(z, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)
    sh = np.roll(q(a8, 30), 18, 0); e = cv2.multiply(e, cv2.merge([cv2.convertScaleAbs(sh, alpha=-.42, beta=0) * 0 + (255 - (sh * .42).astype(np.uint8))] * 3), scale=1 / 255.)
    wrap = q(e, 40); a = a8.astype(np.float32)[..., None] / 255; c = ch[..., :3].astype(np.float32) * np.array(tint[::-1], np.float32); inner = np.clip(a - q(a8, 15).astype(np.float32)[..., None] / 255, 0, 1); c = c * .875 + .07 * wrap + inner * wrap * .32
    d = cv2.GaussianBlur(cv2.dilate(a8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), (0, 0), .9).astype(np.float32)[..., None] / 255 * .72; rim = np.clip(wrap.astype(np.float32) * .55 + 105, 0, 255); ef = e.astype(np.float32); ef = ef * (1 - d) + rim * d
    return np.clip(ef * (1 - a) + c * a, 0, 255).astype(np.uint8)
VG = (1 - .34 * ((((np.arange(W) / W - .5) ** 2)[None] + ((np.arange(H) / H - .5) ** 2)[:, None]) * 2) ** 1.3); VG = (np.dstack([VG] * 3) * 255).astype(np.uint8)
xs = np.arange(256) / 255.; LUTE = np.clip(xs ** 1.2 * 255, 0, 255).astype(np.uint8); LUT = np.clip((xs ** .96 + .05 * np.sin((xs - .5) * math.pi * 1.0) * np.sin(xs * math.pi)) * 255, 0, 255).astype(np.uint8)
def grade(im):
    im = cv2.LUT(cv2.multiply(im, VG, scale=1 / 255.), LUT); g = cv2.cvtColor(cv2.cvtColor(im, 6), 8); return cv2.addWeighted(im, 1.16, g, -.16, 0)
_o = {}
def ovl(n, f):
    if n not in _o: _o[n] = json.load(open(f"layers/{n}/ovl.json"))
    return _o[n][min(f, len(_o[n]) - 1)]
SM = lambda a, b, x: max(0., min(1., (x - a) / (b - a)))
def shot_frame(i, f):
    n = NAMES[i]; f = max(0, min(ST[i + 1] - ST[i] - 1, f)); t = f / FPS; T = CUTS[i] + t; e = env(n, f); s = SET[n]
    if n == "s17" and 7 <= f <= 15: e = cv2.add(e, cv2.resize(np.clip(zips(f, f, 16), 0, 255), (648, 1152)).astype(np.uint8))
    if n == "s01": e = cv2.add(e, cv2.resize(np.clip(zips(f, 50 + f // 2, 4) * .3, 0, 255), (648, 1152)).astype(np.uint8)) if f % 9 < 3 else e
    if n == "s24": e = cv2.add(e, cv2.resize(np.clip(star((1.02, .06), (.12, .30), SM(.28, .85, t), t) * (1 - SM(.75, 1.05, t)) * SM(.27, .3, t), 0, 255), (648, 1152)).astype(np.uint8))
    if n == "s25": o = ovl(n, f); e = cv2.add(e, cv2.resize(np.clip(shock(o["a"], o["b"], o["c"], .8, T, HOT, 3.4), 0, 255), (648, 1152)).astype(np.uint8))
    im = comp(e, cv2.imread(f"layers/{n}/ink_{f - f % 2:05d}.png", -1), TINT[s])
    if n == "s22": o = ovl(n, f); im = addfx(im, shock(o["p"], o["q"], o["r"], .75 * SM(.3, 2.0, t), T, BLUE, 1.6))
    if n == "s23": o = ovl(n, f); im = addfx(im, shock(o["p"], o["q"], o["r"], .35 + .75 * SM(0, .5, t), T, HOT, 3.0))
    if n == "s25": o = ovl(n, f); im = addfx(im, shock(o["p"], o["q"], o["r"], .85, T, HOT, 3.0))
    if n == "s27": o = ovl(n, f); im = addfx(im, shock(o["p"], o["q"], o["r"], .7 + .9 * SM(.2, .85, t), T, HOT, 5.0))
    if n == "s27" and t > .74: k = SM(.74, .82, t) * (1 - .55 * SM(.84, .96, t)); im = cv2.addWeighted(im, 1 - .8 * k, np.full_like(im, (205, 236, 255)), .8 * k, 0)
    if s == "k": sx = {"s22": (.8, .12), "s27": (.95, .1)}.get(n, (.62, .30)); im = snowfall(im, t * 2.6, amt=.8, streak=(-sx[0], -sx[1]))
    elif s == "v": im = snowfall(im, T)
    return grade(im)
def rate(im, k): return cv2.blur(im, (max(1, int(k) | 1), 1)) if k > 3 else im
WORDS = [dict(w) for w in TM["words"]]; caps = []; k = 0
while k < len(WORDS):
    g = [WORDS[k]]
    while len(g) < 3 and k + 1 < len(WORDS) and WORDS[k + 1]["l"] == g[0]["l"] and not re.search(r"[.,?!…]$", g[-1]["w"]) and sum(len(x["w"]) + 1 for x in g) + len(WORDS[k + 1]["w"]) <= 14 and WORDS[k + 1]["t"] - g[-1]["e"] < .25: k += 1; g.append(WORDS[k])
    caps.append(g); k += 1
FF = {s: ImageFont.truetype("/home/claude/s3d/Poppins-Bold.ttf", s) for s in (72, 84, 80)}; _c = {}
def caption(im, t):
    for k, g in enumerate(caps):
        t1 = min(g[-1]["e"] + .4, caps[k + 1][0]["t"] if k + 1 < len(caps) else 1e9)
        if g[0]["t"] <= t < t1:
            s = (72, 84, 80)[min(2, int((t - g[0]["t"]) * FPS / 1.5))]
            if (k, s) not in _c:
                tx = " ".join(w["w"] for w in g).rstrip(".,"); f = FF[s]; w = int(f.getlength(tx)) + 80; L = Image.new("RGBA", (w, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.text((w // 2, 91), tx, font=f, fill=(0, 0, 0, 160), stroke_width=11, stroke_fill=(0, 0, 0, 160), anchor="mm"); L = Image.fromarray(cv2.GaussianBlur(np.array(L), (0, 0), 6)); d = ImageDraw.Draw(L); d.text((w // 2, 85), tx, font=f, fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(18, 12, 24, 255), anchor="mm"); _c[(k, s)] = np.array(L)[..., [2, 1, 0, 3]]
            a = _c[(k, s)]; h, w = a.shape[:2]; x = max(0, (W - w) // 2); a = a[:, max(0, (w - W) // 2):][:, :W]; w = a.shape[1]; y = 1455 - h // 2; al = a[..., 3:] / 255.; im = im.copy(); im[y:y + h, x:x + w] = im[y:y + h, x:x + w] * (1 - al) + a[..., :3] * al; return im
    return im
def slide(im, off, v=False): return cv2.warpAffine(im, np.float32([[1, 0, 0 if v else off], [0, 1, off if v else 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
SHAKE = [(2.03, 14), (2.63, 14), (3.29, 16), (6.2, 12), (16.78, 30), (17.3, 16), (18.18, 8), (21.95, 8), (25.75, 16), (31.68, 14), (38.6, 18), (39.96, 26), (40.25, 16)]
def frame(F):
    i = max(j for j in range(NS) if ST[j] <= F); f = F - ST[i]; im = shot_frame(i, f); K = 4; T = F / FPS
    if i in WHIP and f < K: u = (f + 1) / (K + 1); im = rate(slide(im, int(W * .55 * (1 - u) ** 2) * WHIP[i]), 340 * (1 - u) ** 1.3)
    if i + 1 in WHIP and ST[i + 1] - F <= K: u = 1 - (ST[i + 1] - F - 1) / K; im = rate(slide(im, -int(W * .55 * u ** 2) * WHIP[i + 1]), 340 * u ** 1.3)
    if i in VERT and f < 3: u = (f + 1) / 4; im = cv2.blur(slide(im, int(H * .4 * (1 - u) ** 2), True), (1, int(260 * (1 - u)) | 1))
    if i + 1 in VERT and ST[i + 1] - F <= 3: u = 1 - (ST[i + 1] - F - 1) / 3; im = cv2.blur(slide(im, -int(H * .4 * u ** 2), True), (1, int(260 * u) | 1))
    dx = 5 * math.sin(T * 1.7) + 3 * math.sin(T * 3.9 + 1); dy = 5 * math.sin(T * 2.1 + 2) + 3 * math.sin(T * 4.3)
    for t0, a in SHAKE:
        q = T - t0
        if 0 <= q < .4: z = a * math.exp(-q * 11); dx += z * math.sin(q * 75); dy += z * math.cos(q * 88)
    if SET[NAMES[i]] == "k": dx += 4 * math.sin(T * 61); dy += 5 * math.cos(T * 53)
    m = 1.055; im = cv2.warpAffine(im, np.float32([[m, 0, -W * (m - 1) / 2 + dx], [0, m, -H * (m - 1) / 2 + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return caption(im, T + .5 / FPS)
if __name__ == "__main__":
    if sys.argv[1] == "prev":
        ims = [cv2.resize(frame(fr(float(t))), (360, 640), interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(",")]
        while len(ims) % 6: ims.append(np.zeros((640, 360, 3), np.uint8))
        cv2.imwrite(sys.argv[3], cv2.vconcat([cv2.hconcat(ims[k:k + 6]) for k in range(0, len(ims), 6)]))
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; b = min(b, NF); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "11M", "-maxrate", "15M", "-bufsize", "22M", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for F in range(a, b): p.stdin.write(cv2.cvtColor(frame(F), cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok", a, b)

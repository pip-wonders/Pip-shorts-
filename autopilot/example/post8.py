"""Upscale 540x960 -> 1080x1920 with handheld roll/jitter + zoom punches, short moving dissolves, 1-2 word captions, encode.
python3 post4.py preview t1,t2,...   |   python3 post4.py encode"""
import sys, json, re, subprocess, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir("/home/claude/PROJ")
TM = json.load(open("timing.json")); END = TM["end"]; FPS = 30; WORDS = TM["words"]
FONT = "/home/claude/s3d/Poppins-Bold.ttf"
YEL = (255, 214, 64); WHITE = (255, 255, 255); INK = (16, 12, 22)
NUMW = {"twenty", "twenty-five", "six", "hundred", "two", "twenty-four", "three", "twenty-three", "forty", "half", "five", "hundred-year-old"}
OUT = "Sweden_Drove_a_Whole_Church_Across_Town.mp4"
def fr(t): return int(round(t * FPS))
NFR = fr(END)

# ---------------------------------------------------------------- captions: 1-2 word groups
words = []
for j, w in enumerate(WORDS):
    if w["w"].strip('.,?!…—–"') == "":
        if words: words[-1] = dict(words[-1], brk=True)
        continue
    words.append(dict(w))
groups = []; i = 0
while i < len(words):
    g = [words[i]]; w0 = words[i]["w"]; b0 = w0.strip('.,?!"').lower()
    if (len(b0) <= 3 and not re.search(r'[.,?!…"]$', w0) and not words[i].get("brk") and i + 1 < len(words)
            and words[i + 1]["l"] == words[i]["l"] and len(w0) + len(words[i + 1]["w"]) <= 13 and words[i + 1]["t"] - words[i]["e"] < 0.25):
        g.append(words[i + 1]); i += 1
    groups.append(g); i += 1
caps = []
for k, g in enumerate(groups):
    t0 = g[0]["t"]; t1 = groups[k + 1][0]["t"] if k + 1 < len(groups) else g[-1]["e"] + 0.4
    caps.append((t0, min(t1, g[-1]["e"] + 0.45), g))

CAP_Y = []          # per-shot overrides: ((t0, t1), y)
def cap_y(t):
    for (a, b), y in CAP_Y:
        if a <= t < b: return y
    return 1300

F_CACHE = {}
def font(sz):
    if sz not in F_CACHE: F_CACHE[sz] = ImageFont.truetype(FONT, sz)
    return F_CACHE[sz]
C_CACHE = {}
def caption_img(k, step):
    key_ = (k, step)
    if key_ in C_CACHE: return C_CACHE[key_]
    g = caps[k][2]
    toks = []
    for w in g:
        s = w["w"].strip('.,?!…"—–').upper(); bare = w["w"].lower().strip('.,?!"…')
        if not s: continue
        toks.append((s, YEL if (any(c.isdigit() for c in s) or (bare in NUMW and w['w'] != 'win')) else WHITE))
    f = font(int(86 * (0.86 + 0.14 * step / 3)))
    sp = f.getlength(" "); widths = [f.getlength(s) for s, _ in toks]
    tw = int(sum(widths) + sp * (len(toks) - 1)) + 40; th = 150
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (s, c), wd in zip(toks, widths):
        d.text((x, th // 2), s, font=f, fill=c, stroke_width=9, stroke_fill=INK, anchor="lm"); x += wd + sp
    a = np.array(im)[:, :, [2, 1, 0, 3]].copy(); C_CACHE[key_] = a; return a

def draw_caption(img, t):
    for k, (t0, t1, g) in enumerate(caps):
        if t0 <= t < t1:
            step = min(3, int((t - t0) * FPS))
            a = caption_img(k, step); h, w = a.shape[:2]
            x0 = (1080 - w) // 2; y0 = cap_y(t) - h // 2
            x0c, y0c = max(0, x0), max(0, y0); x1c, y1c = min(1080, x0 + w), min(1920, y0 + h)
            sub = a[y0c - y0:y1c - y0, x0c - x0:x1c - x0]
            al = sub[:, :, 3:4].astype(np.float32) / 255.0
            roi = img[y0c:y1c, x0c:x1c].astype(np.float32)
            img[y0c:y1c, x0c:x1c] = (roi * (1 - al) + sub[:, :, :3].astype(np.float32) * al).astype(np.uint8)
            return

# ---------------------------------------------------------------- camera feel
CUTS = [2.2, 4.88, 6.54, 8.40, 9.94, 12.70, 15.10, 17.86, 19.08, 21.40, 21.92, 22.90, 24.56, 25.74, 27.16, 29.60, 32.56, 34.28, 35.54, 36.60, 37.84, 40.04, 43.24, 44.74, 47.72, 49.24, 51.42]
HARD = {25.74, 21.40, 21.92, 19.08, 2.2}
DISS = [(fr(c), 5) for c in CUTS if c not in HARD]
def W(word, n=1):
    c = 0
    for w in WORDS:
        if w["w"].lower().strip('.,?!"').startswith(word.lower()):
            c += 1
            if c == n: return w["t"]
PUNCH = [(5.06, 0.04), (6.78, 0.03), (13.72, 0.04), (20.1, 0.05), (21.42, 0.05), (22.0, 0.05), (23.55, 0.04), (W("Wait"), 0.06), (33.58, 0.04), (38.6, 0.05), (47.75, 0.03)]
def zoom(t):
    z = 1.035
    for tp, a in PUNCH:
        if t >= tp: z += a * math.exp(-(t - tp) / 0.16)
    return z
def shake(t):
    roll = 1.1 * (0.6 * math.sin(2 * math.pi * 0.13 * t + 1.0) + 0.4 * math.sin(2 * math.pi * 0.29 * t + 2.3))
    jx = 1.6 * (math.sin(2 * math.pi * 0.7 * t + 0.4) + 0.5 * math.sin(2 * math.pi * 1.3 * t + 1.9))
    jy = 1.6 * (math.sin(2 * math.pi * 0.55 * t + 2.2) + 0.5 * math.sin(2 * math.pi * 1.1 * t + 0.3))
    for tp, a in PUNCH:                                           # tiny kick on punches
        if 0 <= t - tp < 0.25: jx += 6 * a / 0.06 * math.exp(-(t - tp) / 0.06) * math.sin(80 * (t - tp))
    return roll, jx, jy

def warp(src, t, extra_zoom=1.0):
    roll, jx, jy = shake(t); z = zoom(t) * extra_zoom
    M = cv2.getRotationMatrix2D((270.0, 480.0), roll, 2.0 * z)
    M[0, 2] += 540 - 270 + jx; M[1, 2] += 960 - 480 + jy
    out = cv2.warpAffine(src, M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    bl = cv2.GaussianBlur(out, (0, 0), 1.6)
    return cv2.addWeighted(out, 1.5, bl, -0.5, 0)

SEPIA = (10**9, 10**9)
_lut = None
def grade(im, fi):
    if not (SEPIA[0] <= fi < SEPIA[1]): return im
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    g = np.clip((g - 0.04) * 1.08, 0, 1)
    out = np.stack([g * 0.78 + 0.06, g * 0.92 + 0.04, g * 1.02 + 0.03], 2)      # BGR warm sepia
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1.0 - 0.45 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.4
    out = out * np.clip(vig, 0.35, 1)[..., None]
    rng_ = np.random.default_rng(fi); out = out + rng_.normal(0, 0.025, (h, w, 1)).astype(np.float32)
    if fi % 7 == 0:                                                     # film scratch
        x0 = rng_.integers(40, w - 40); out[:, x0:x0 + 1] = out[:, x0:x0 + 1] * 0.6 + 0.35
    return np.clip(out * 255, 0, 255).astype(np.uint8)

_raw = {}
def raw(fi):
    fi = max(0, min(NFR - 1, fi))
    if fi not in _raw:
        if len(_raw) > 40: _raw.clear()
        im = cv2.imread(f"frames/f{fi:05d}.jpg")
        if im is None: raise FileNotFoundError(fi)
        _raw[fi] = grade(im, fi)
    return _raw[fi]

def frame(fi):
    t = fi / FPS
    img = warp(raw(fi), t)
    for c, n in DISS:
        if c <= fi < c + n:
            a = (fi - c + 1) / (n + 1)
            prev = warp(raw(c - 1), t, 1.0 + 0.012 * (fi - c + 1))     # held outgoing frame keeps drifting in
            img = cv2.addWeighted(prev, 1 - a, img, a, 0)
    draw_caption(img, t + 0.5 / FPS)
    if fi >= NFR - 4:                                                  # quick dip at the very end
        img = (img.astype(np.float32) * (NFR - fi) / 5).astype(np.uint8)
    return img

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [cv2.resize(frame(fr(tt)), (360, 640), interpolation=cv2.INTER_AREA) for tt in ts]
        for im, tt in zip(ims, ts): cv2.putText(im, f"{tt:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cols = min(len(ims), 6); rows = (len(ims) + cols - 1) // cols
        sh = np.zeros((640 * rows, 360 * cols, 3), np.uint8)
        for k, im in enumerate(ims): sh[(k // cols) * 640:(k // cols + 1) * 640, (k % cols) * 360:(k % cols + 1) * 360] = im
        cv2.imwrite(sys.argv[3] if len(sys.argv) > 3 else "post_preview.jpg", sh, [cv2.IMWRITE_JPEG_QUALITY, 88]); print("ok"); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                          "-i", "mix_norm.wav", "-c:v", "libx264", "-preset", "medium", "-b:v", "8M", "-maxrate", "10M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    for fi in range(NFR):
        p.stdin.write(frame(fi).tobytes())
        if fi % 300 == 0: print("encoded", fi, flush=True)
    p.stdin.close(); p.wait(); print("done")

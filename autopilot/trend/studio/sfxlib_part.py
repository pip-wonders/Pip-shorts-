import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
TM = json.load(open("/home/claude/PROJECT/timing.json")); S = TM["S"]; END = TM["end"] + .35
SR = 44100; N = int(END * SR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(7)
t = np.arange(N) / SR

def W(word, n=1):
    c = 0
    for w in TM["words"]:
        if w["w"].lower().strip(".,?!").startswith(word.lower()):
            c += 1
            if c == n: return w["t"]
    raise KeyError(word)

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N or j <= i or i < 0: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))
def env(n, a=0.1, r=0.3, shape=2.0):
    x = np.linspace(0, 1, n); e = np.minimum(1, x / max(a, 1e-4)) * np.minimum(1, (1 - x) / max(r, 1e-4)); return np.clip(e, 0, 1) ** shape
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], btype='band', output='sos'), x)
def lp(x, f, order=2): return sosfilt(butter(order, f / (SR / 2), btype='low', output='sos'), x)
def nz(n): return rng.standard_normal(n)
def whoosh(dur, f0=300, f1=2500, amp=0.5, a=0.5, r=0.4):
    n = int(dur * SR); x = nz(n); out = np.zeros(n); blk = 1024
    fs = np.geomspace(f0, f1, n // blk + 1)
    for k in range(0, n, blk):
        f = fs[k // blk]
        sos = butter(2, [max(40, f * 0.5) / (SR / 2), min(SR / 2 - 100, f * 1.6) / (SR / 2)], btype='band', output='sos')
        out[k:k + blk] = sosfilt(sos, x[k:k + blk])
    out /= (np.abs(out).max() + 1e-9); return out * env(n, a, r, 1.5) * amp
def thump(amp=0.6, f=55, dur=0.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (f + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 6)
def ping(f=1800, dur=0.9, amp=0.25):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.2 * np.sin(2 * np.pi * f * 3.02 * tt)) * np.exp(-tt * 5) * np.minimum(1, tt / 0.003)
def pop(f=600, amp=0.2):
    n = int(0.09 * SR); tt = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (f * (1 + 2.5 * np.exp(-tt * 60))) * tt) * np.exp(-tt * 45)
def tick(amp=0.15, f=3200):
    n = int(0.03 * SR); return amp * bp(nz(n), f * 0.7, f * 1.3) * np.exp(-np.arange(n) / SR * 200) * 4
def noise_bed(dur, lo, hi, amp, a=0.3, r=0.3):
    n = int(dur * SR); x = bp(nz(n), lo, hi); x /= (np.abs(x).max() + 1e-9); return x * env(n, a, r, 1) * amp
def shimmer(dur, amp=0.06, base=880):
    n = int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for k, f in enumerate([base, base * 1.5, base * 2, base * 2.5, base * 3]):
        out += np.sin(2 * np.pi * f * tt + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.7 + k * 0.23) * tt + k))
    return out / 5 * amp * env(n, 0.3 / dur, 0.4 / dur, 1)
def boing(t0, f0=180, f1=520, d=0.45, a=0.12):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (1 - np.exp(-tt * 8)) + 40 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt * 4)
    add(a * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, 0.4, 1), t0)
def ratchet(t0, d, rate=14, a=0.12):
    k = 0
    while k / rate < d: add(tick(a, 2600 + 300 * (k % 2)), t0 + k / rate); add(thump(a * 0.3, 140, 0.05), t0 + k / rate); k += 1
def click(t0, a=0.2, f=2400): add(tick(a, f), t0); add(thump(a * 0.5, 180, 0.08), t0)
def beep(t0, f=1800, d=0.07, a=0.05):
    n = int(d * SR); tt = np.arange(n) / SR; add(a * np.sign(np.sin(2 * np.pi * f * tt)) * env(n, 0.05, 0.3, 1), t0)
def alarm(t0, d, a=0.05):
    k = 0
    while k * 0.22 < d: beep(t0 + k * 0.22, 1400 if k % 2 == 0 else 1050, 0.16, a); k += 1
def sizzle(t0, d, a=0.06):
    n = int(d * SR); x = bp(nz(n), 3000, 11000); x /= np.abs(x).max(); cr = (rng.random(n) < 0.002) * rng.random(n) * 3
    add(a * (x * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * np.arange(n) / SR)) + bp(cr, 1500, 8000)) * env(n, 0.05, 0.15, 1), t0)
def crackle(t0, d, a=0.15):
    for k in range(int(d * 14)):
        tt = t0 + rng.random() * d; n = int(0.04 * SR); x = bp(nz(n), 1500, 9000); x /= np.abs(x).max()
        add(a * rng.uniform(0.3, 1) * x * np.exp(-np.arange(n) / SR * 120), tt, pan=rng.uniform(-0.6, 0.6))
def boom(t0, a=0.55):
    add(thump(a, 38, 2.2), t0); add(noise_bed(2.5, 30, 600, a * 0.5, 0.005, 0.9), t0); add(whoosh(1.8, 2000, 150, a * 0.35, 0.01, 0.9), t0)
def riser(t0, d, f0=200, f1=900, a=0.05):
    n = int(d * SR); add(a * np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * env(n, 0.3, 0.05, 1), t0)
    add(whoosh(d, 300, 5000, a * 2.0, 0.8, 0.05), t0)
def hum(t0, dur, f=110, amp=0.04):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * tt + h) / h for h in (1, 2, 3, 5)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.5 * tt))
    add(s * amp * env(n, 0.6 / dur, 0.6 / dur, 1), t0)
def poof(t0, a=0.18):
    add(whoosh(0.35, 3000, 600, a, 0.02, 0.7), t0); add(pop(900, a * 0.8), t0)
    for k in range(6): add(ping(2400 + k * 350, 0.25, 0.03), t0 + 0.05 + k * 0.05, pan=(k % 2 - 0.5))
def squish(t0, a=0.22):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    add(a * np.sin(2 * np.pi * np.cumsum(np.linspace(260, 70, n)) / SR) * np.exp(-tt * 6), t0); add(thump(0.4, 45, 0.5), t0)
def ding(t0, f=1568, a=0.12): add(ping(f, 1.4, a), t0); add(ping(f * 1.5, 1.2, a * 0.5), t0 + 0.06)
def swish(t0, a=0.08): add(whoosh(0.28, 800, 4000, a, 0.2, 0.6), t0)


# shared helpers from audio3
def note(m): return 440 * 2 ** ((m - 69) / 12)

def crunch(t0, a=0.07):
    n = int(0.09 * SR); x = bp(nz(n), 900, 5000); x /= np.abs(x).max() + 1e-9
    gr = (rng.random(n) < 0.01) * rng.random(n)
    add(a * (x * np.exp(-np.arange(n) / SR * 40) + bp(gr, 2000, 9000) * 0.8), t0, pan=rng.uniform(-0.3, 0.3))
def fwip(t0, d=0.3, a=0.09):
    add(whoosh(d, 900, 5000, a, 0.3, 0.5), t0)
    n = int(0.06 * SR); x = bp(nz(n), 1800, 7000); x /= np.abs(x).max() + 1e-9
    add(a * 0.8 * x * np.exp(-np.arange(n) / SR * 60), t0 + d)      # crease
    add(thump(a * 0.6, 140, 0.08), t0 + d)
def rustle(t0, d, a=0.05):
    n = int(d * SR); x = bp(nz(n), 1500, 8000); x /= np.abs(x).max() + 1e-9
    am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * np.arange(n) / SR + rng.random()))
    add(a * x * am * env(n, 0.1, 0.3, 1), t0)
def tagpop(t0, f=900, a=0.13): add(pop(f, a), t0); add(ping(f * 2.2, 0.35, a * 0.25), t0 + 0.02)
def clocktick(t0, a=0.025): add(tick(a, 2200), t0)
def wah(t0, a=0.09):
    for k, (f0, f1, d) in enumerate(((330, 310, 0.38), (294, 262, 0.75))):
        n = int(d * SR); tt = np.arange(n) / SR
        f = np.linspace(f0, f1, n) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
        ph = np.cumsum(f) / SR * 2 * np.pi
        s = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)
        add(a * lp(s, 1800 if k == 0 else 1200) * env(n, 0.08, 0.3, 1), t0 + k * 0.42)
def rumble(t0, d, a=0.12): add(lp(noise_bed(d, 30, 400, a, 0.2, 0.3), 300), t0)
def unroll(t0, d, a=0.05):
    n = int(d * SR); x = bp(nz(n), 1200, 6000); x /= np.abs(x).max() + 1e-9
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 22 * np.arange(n) / SR)
    add(a * x * am * env(n, 0.05, 0.2, 1), t0)


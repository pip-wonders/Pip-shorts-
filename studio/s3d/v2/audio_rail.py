import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; END = 60.0; N = int(END * SR)
L = np.zeros(N); Rch = np.zeros(N); rng = np.random.default_rng(17)
def inv(t): return t
def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); Rch[i:j] += s * np.sqrt(0.5 * (1 + pan))

def env(n, a=0.1, r=0.3, shape=2.0):
    t = np.linspace(0, 1, n); e = np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (1 - t) / max(r, 1e-4)); return np.clip(e, 0, 1) ** shape

def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype='band', output='sos'); return sosfilt(sos, x)

def lp(x, f, order=2):
    sos = butter(order, f / (SR / 2), btype='low', output='sos'); return sosfilt(sos, x)

def whoosh(dur, f0=300, f1=2500, amp=0.5, a=0.5, r=0.4):
    n = int(dur * SR); x = rng.standard_normal(n)
    # time-varying filter via blocks
    out = np.zeros(n); blk = 1024; zi = None
    fs = np.geomspace(f0, f1, n // blk + 1)
    for k in range(0, n, blk):
        f = fs[k // blk]; seg = x[k:k + blk]
        sos = butter(2, [max(40, f * 0.5) / (SR / 2), min(SR / 2 - 100, f * 1.6) / (SR / 2)], btype='band', output='sos')
        out[k:k + blk] = sosfilt(sos, seg)
    out /= (np.abs(out).max() + 1e-9)
    return out * env(n, a, r, 1.5) * amp

def thump(amp=0.6, f=55, dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (f + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 6)

def ping(f=1800, dur=0.9, amp=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return amp * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t) + 0.2 * np.sin(2 * np.pi * f * 3.02 * t)) * np.exp(-t * 5) * np.minimum(1, t / 0.003)

def pop(f=600, amp=0.2):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (f * (1 + 2.5 * np.exp(-t * 60))) * t) * np.exp(-t * 45)

def tick(amp=0.15, f=3200):
    n = int(0.03 * SR); x = rng.standard_normal(n); return amp * bp(x, f * 0.7, f * 1.3) * np.exp(-np.arange(n) / SR * 200) * 4

def noise_bed(dur, lo, hi, amp, a=1.0, r=1.0):
    n = int(dur * SR); x = bp(rng.standard_normal(n), lo, hi); x /= (np.abs(x).max() + 1e-9); return x * env(n, a / dur, r / dur, 1) * amp

def crickets(dur, amp=0.05):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for f, rate, ph in [(4300, 7.5, 0), (4700, 6.2, 1.3), (5100, 8.4, 2.1)]:
        chirp = (np.sin(2 * np.pi * rate * t + ph) > 0.6).astype(float); chirp = lp(chirp, 60)
        out += np.sin(2 * np.pi * f * t) * chirp * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t + ph))
    return out * amp * env(n, 0.8 / dur, 0.8 / dur, 1)

def scribble(dur, amp=0.12):
    n = int(dur * SR); t = np.arange(n) / SR; x = bp(rng.standard_normal(n), 2500, 7000)
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 9 * t) * np.sin(2 * np.pi * 3.3 * t); return x / np.abs(x).max() * mod * amp * env(n, 0.05, 0.05, 1)

def shimmer(dur, amp=0.06, base=880):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for k, f in enumerate([base, base * 1.5, base * 2, base * 2.5, base * 3]):
        out += np.sin(2 * np.pi * f * t + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.7 + k * 0.23) * t + k))
    return out / 5 * amp * env(n, 0.3 / dur, 0.4 / dur, 1)

def car_pass(dur=2.6, amp=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; c = dur / 2
    d = np.sqrt((t - c) ** 2 * 225 + 49); loud = 1 / (d / 7) ** 1.3
    dop = 1 + 0.08 * np.tanh(-(t - c) * 3)
    eng = np.sin(2 * np.pi * np.cumsum(95 * dop) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(190 * dop) / SR)
    tire = bp(rng.standard_normal(n), 300, 1800); tire /= np.abs(tire).max()
    return (eng * 0.4 + tire * 0.6) * loud * amp * env(n, 0.2, 0.2, 1)


def buzz(t0):
    for k, f in enumerate([180, 130]):
        n = int(0.16 * SR); tt = np.arange(n) / SR; add(0.12 * np.sign(np.sin(2*np.pi*f*tt)) * np.exp(-tt*4), t0 + k * 0.15)
def servo(t0, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; f = np.linspace(90, 160, n); ph = np.cumsum(f) / SR
    s = (2 * (ph % 1) - 1) * 0.05 + bp(rng.standard_normal(n), 800, 2500) * 0.02; add(s * env(n, 0.1, 0.1, 1), t0)
def stomp(t0, a=0.5): add(thump(a, 40, 0.5), t0); add(noise_bed(0.25, 60, 400, 0.15, 0.01, 0.2), t0)
def roar(t0, dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR; x = bp(rng.standard_normal(n), 120, 900); x /= np.abs(x).max()
    mod = 0.6 + 0.4 * np.sin(2*np.pi*23*tt); add(0.35 * x * mod * env(n, 0.15, 0.4, 1) + 0.12*np.sin(2*np.pi*np.cumsum(np.linspace(110, 70, n))/SR)*env(n,0.1,0.4,1), t0)
def birds(t0, dur):
    for i in range(int(dur * 4)):
        tt0 = t0 + rng.random() * dur; n = int(0.12 * SR); tt = np.arange(n)/SR; f = 2500 + 1200*np.sin(2*np.pi*18*tt) + rng.random()*800
        add(0.03*np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.1,0.5,1), tt0)
def hum(t0, dur, f=110, amp=0.04):
    n = int(dur * SR); tt = np.arange(n)/SR; s = sum(np.sin(2*np.pi*f*h*tt + h)/(h) for h in (1, 2, 3, 5)) * (0.7 + 0.3*np.sin(2*np.pi*0.5*tt))
    add(s * amp * env(n, 0.6/dur, 0.6/dur, 1), t0)
def shing(t0):
    n = int(0.6 * SR); tt = np.arange(n)/SR; s = sum(np.sin(2*np.pi*f*tt) for f in (3100, 4650, 6200)) / 3 * np.exp(-tt * 6)
    add(0.12 * s + whoosh(0.35, 3000, 9000, 0.15, 0.1, 0.5)[:n] if False else 0.12 * s, t0); add(whoosh(0.3, 2000, 8000, 0.18, 0.2, 0.6), t0 - 0.12)

def beep(t0, f=1800, d=0.07, a=0.06): n=int(d*SR); tt=np.arange(n)/SR; add(a*np.sign(np.sin(2*np.pi*f*tt))*env(n,0.05,0.3,1), t0)
def step(t0, a=0.12, lo=80, hi=600): n=int(0.12*SR); x=bp(rng.standard_normal(n), lo, hi); x/=np.abs(x).max()+1e-9; add(a*x*np.exp(-np.arange(n)/SR*35), t0); add(thump(a*0.6, 60, 0.15), t0)
def static(t0, d, a=0.05): n=int(d*SR); x=bp(rng.standard_normal(n), 1500, 9000); x/=np.abs(x).max(); add(a*x*env(n,0.02,0.05,1), t0)
def riser(t0, d, f0=200, f1=900, a=0.05): n=int(d*SR); add(a*np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,n))/SR)*env(n,0.3,0.05,1), t0)

def rumble(t0, d, a=0.15, lo=30, hi=160): n=int(d*SR); x=bp(rng.standard_normal(n), lo, hi); x/=np.abs(x).max(); add(a*x*env(n,0.3,0.3,1), t0)
def boing(t0, f0=180, f1=520, d=0.45, a=0.12): n=int(d*SR); tt=np.arange(n)/SR; f=f0+(f1-f0)*(1-np.exp(-tt*8))+40*np.sin(2*np.pi*14*tt)*np.exp(-tt*4); add(a*np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.02,0.4,1), t0)
def gulp(t0): n=int(0.3*SR); tt=np.arange(n)/SR; add(0.22*np.sin(2*np.pi*np.cumsum(np.linspace(420, 70, n))/SR)*np.exp(-tt*7), t0); add(thump(0.3, 50, 0.3), t0)

import json as _j, re as _re
_src = open('/home/claude/s3d/v2/timing_rail.js').read()
WORDS = _j.loads(_re.search(r'WORDS = (\[.*?\]);', _src).group(1)); S = _j.loads(_re.search(r'const S = (\[.*?\]);', _src).group(1))
def wi(rx, li): return next((w['t'] for w in WORDS if _re.match(rx, w['w']) and w['l'] == li), None)
t = np.arange(N) / SR

# ---------- music: a light train shuffle in G (boom-chicka), with drop-outs for the jokes
def music():
    out = np.zeros(N)
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    prog = [[43, 55, 59, 62], [48, 55, 60, 64], [50, 54, 57, 62], [43, 55, 59, 62]]   # G C D G
    beat = 60 / 108; bar = beat * 4
    for k in range(int(END / bar) + 2):
        s0 = k * bar; ch = prog[k % 4]
        for b in range(4):
            tb = s0 + b * beat; ps = int(tb * SR); pe = min(N, ps + int(0.45 * SR))
            if ps >= N: break
            pt = np.arange(pe - ps) / SR
            bm = ch[0] if b % 2 == 0 else ch[0] + 7          # root / fifth bass
            out[ps:pe] += 0.11 * np.exp(-pt * 7) * (np.sin(2*np.pi*note(bm)*pt) + 0.3*np.sin(2*np.pi*note(bm)*2*pt))
            if b % 2 == 1:                                     # chord pluck on 2 and 4
                for m in ch[1:]: out[ps:pe] += 0.03 * np.exp(-pt * 9) * (np.sin(2*np.pi*note(m)*pt) + 0.4*np.sin(2*np.pi*note(m)*2.002*pt))
            for sw in (0, 0.62):                               # shuffled brush "chicka"
                qs = int((tb + sw * beat) * SR); qe = min(N, qs + int(0.09 * SR))
                if qs >= N: continue
                nz = bp(rng.standard_normal(qe - qs), 2500, 9000); out[qs:qe] += (0.02 if sw else 0.03) * nz / (np.abs(nz).max() + 1e-9) * np.exp(-np.arange(qe - qs) / SR * 45)
        # little whistle melody every other bar
        if k % 2 == 1:
            mel = [ch[3] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 12]
            for j, m in enumerate(mel):
                ps = int((s0 + j * beat) * SR); pe = min(N, ps + int(beat * 0.9 * SR))
                if ps >= N: break
                pt = np.arange(pe - ps) / SR; out[ps:pe] += 0.018 * np.sin(2*np.pi*note(m)*pt + 0.4*np.sin(2*np.pi*5.5*pt)) * np.minimum(1, pt / 0.04) * np.exp(-pt * 2.5)
    return lp(out, 6000)
M = music()
mg = np.ones(N)
def gain_seg(a, b, g, ramp=0.08): global mg; w = np.clip((t - a) / ramp, 0, 1) * np.clip((b - t) / ramp, 0, 1); mg = mg * (1 - w) + g * w
s6 = S[6] + 1.66; gain_seg(s6 + 0.05, wi(r'^Boss', 6) - 0.05, 0.0, 0.05)      # "the trains went silent" -> real silence
gain_seg(S[9], S[10] + 0.3, 0.45, 0.4)                                      # tension in the sun-kink section
M = M * mg * np.clip(t / 1.2, 0, 1) * np.clip((END - t) / 1.5, 0, 1)

# ---------- sfx helpers
def clack(t0, a=0.32, pan=0.0):
    n = int(0.14 * SR); x = bp(rng.standard_normal(n), 700, 5000); x /= np.abs(x).max() + 1e-9; tt = np.arange(n) / SR
    add(a * x * np.exp(-tt * 55), t0, pan=pan); add(thump(a * 0.9, 70, 0.18), t0, pan=pan)
    add(a * 0.25 * np.sin(2*np.pi*1650*tt) * np.exp(-tt * 30), t0 + 0.004, pan=pan)
def horn(t0, d=0.7, a=0.16):
    n = int(d * SR); tt = np.arange(n) / SR; x = sum(np.sign(np.sin(2*np.pi*f*tt)) * w for f, w in ((311, 1), (370, 0.8), (466, 0.6)))
    add(a * lp(x, 2200) * env(n, 0.03, 0.15, 1), t0)
def sizzle(t0, d, a=0.06):
    n = int(d * SR); x = bp(rng.standard_normal(n), 3000, 11000); x /= np.abs(x).max(); cr = (rng.random(n) < 0.002) * rng.random(n) * 3
    add(a * (x * (0.6 + 0.4 * np.sin(2*np.pi*13*np.arange(n)/SR)) + bp(cr, 1500, 8000)) * env(n, 0.05, 0.15, 1), t0)
def creak(t0, d=0.8, f0=90, f1=60, a=0.14):
    n = int(d * SR); tt = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + 0.04 * np.sin(2*np.pi*7*tt)); ph = 2*np.pi*np.cumsum(f)/SR
    x = np.sign(np.sin(ph)) * (np.sin(2*np.pi*23*tt) > -0.2); add(a * lp(x, 900) * env(n, 0.2, 0.3, 1), t0)
def screech(t0, d, a=0.09):
    n = int(d * SR); tt = np.arange(n) / SR; f = 3100 + 250 * np.sin(2*np.pi*6*tt) + 300 * tt / d; x = np.sin(2*np.pi*np.cumsum(f)/SR) + 0.5*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)
    add(a * x * env(n, 0.05, 0.2, 1), t0); add(0.05 * bp(rng.standard_normal(n), 2000, 7000) / 3 * env(n, 0.05, 0.2, 1), t0)
def twang(t0, a=0.3):
    n = int(1.3 * SR); tt = np.arange(n) / SR; f = 70 + 160 * np.exp(-tt * 3); x = np.sin(2*np.pi*np.cumsum(f)/SR) * (1 + 0.5*np.sin(2*np.pi*9*tt))
    add(a * x * np.exp(-tt * 2.2), t0); add(thump(0.5, 45, 0.7), t0); add(noise_bed(0.6, 80, 1200, 0.2, 0.01, 0.5), t0)
def splash(t0, a=0.16):
    n = int(0.5 * SR); x = bp(rng.standard_normal(n), 400, 4000); x /= np.abs(x).max(); tt = np.arange(n) / SR; add(a * x * np.exp(-tt * 9), t0)
    for i in range(5): add(pop(500 + rng.random() * 700, 0.06), t0 + 0.05 + i * 0.06)
def clang(t0, a=0.22):
    n = int(1.2 * SR); tt = np.arange(n) / SR; x = sum(np.sin(2*np.pi*f*tt) * np.exp(-tt * dcy) * w for f, dcy, w in ((420, 3, 1), (1130, 5, 0.6), (2310, 8, 0.35), (3870, 12, 0.2)))
    add(a * x, t0); add(thump(0.35, 60, 0.3), t0)
def snap(t0, a=0.16): n = int(0.05 * SR); x = bp(rng.standard_normal(n), 1500, 7000); x /= np.abs(x).max(); add(a * x * np.exp(-np.arange(n) / SR * 90), t0); add(ping(2400, 0.15, a * 0.3), t0)
def stamp(t0, a=0.2): add(thump(a, 90, 0.15), t0); n = int(0.06 * SR); x = bp(rng.standard_normal(n), 300, 2500); add(a * 0.6 * x / (np.abs(x).max() + 1e-9) * np.exp(-np.arange(n) / SR * 60), t0)
def whir(t0, d, f=140, a=0.05):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2*np.pi*f*tt)) * 0.5 + np.sin(2*np.pi*f*2*tt); add(a * lp(x, 1500) * env(n, 0.15, 0.2, 1), t0)
def axles(cars):
    out = [-4.35, -2.45, 2.45, 4.35]; zc = -5.5 - 0.8
    for ty in cars:
        CL = 14 if ty == 'gondola' else 12.5; cz = zc - CL / 2
        for tq in (-CL / 2 + 2.2, CL / 2 - 2.2): out += [cz + tq - 0.95, cz + tq + 0.95]
        zc -= CL + 0.8
    return out
def clacks_for(t0, t1, zpos, ax, joints, a=0.3, pan=0.0):
    ts = np.arange(t0, t1, 1 / 600)
    for j in joints:
        for o in ax:
            d = zpos(ts - t0) + o - j; idx = np.where(np.sign(d[:-1]) != np.sign(d[1:]))[0]
            for i in idx: clack(ts[i], a, pan)

# ---------- 0 hook: horn, train charging past the gap, CLACKs from the real axle crossings, crane whoosh
horn(0.0, 0.75, 0.15); rumble(0, 2.4, 0.22, 25, 140); add(car_pass(2.2, 0.32), 0.0)
clacks_for(0, S[1], lambda u: -16 + 30 * u, axles(['box', 'gondola']), [1], 0.34)
add(ping(1760, 0.6, 0.12), wi(r'^tiny', 0) - 0.05); add(whoosh(1.4, 250, 3000, 0.25, 0.6, 0.3), wi(r'^thirty', 0) - 0.55)
for i in range(4): add(pop(700 + i * 120, 0.09), wi(r'^thirty', 0) + i * 0.12)
# 1 boss: cut swish, stomp, steam hiss
add(whoosh(0.3, 600, 2500, 0.12, 0.3, 0.5), S[1] - 0.12); stomp(wi(r'^rid', 1), 0.5); add(noise_bed(1.0, 3000, 9000, 0.04, 0.05, 0.5), wi(r'^rid', 1))
# 2 pip: gravel footsteps, wave pop, ding for NEW HIRE
for i in range(int((wi(r'^Pip', 2) - S[2] + 0.4) / 0.4)): step(S[2] - 0.1 + i * 0.4, 0.09, 200, 2500)
add(pop(800, 0.12), wi(r'^Pip', 2) + 0.15); add(ping(1568, 0.7, 0.1), wi(r'^First', 2)); add(ping(2093, 0.7, 0.07), wi(r'^First', 2) + 0.1); boing(wi(r'^railroad', 2) + 0.2, 220, 440, 0.4, 0.07)
# 3 railcar: crane whir, chain clinks, rail lands with a clang, label pops
whir(S[3] + 0.1, wi(r'^fit', 3) - S[3] + 0.3, 120, 0.05); [add(tick(0.04, 2600), S[3] + 0.3 + i * 0.27) for i in range(10)]
clang(wi(r'^fit', 3) + 0.25, 0.2); add(pop(600, 0.12), wi(r'^thirty', 3)); add(pop(700, 0.12), wi(r'^forty', 3))
# 4 clickety-clack: the approaching train hits the joints; then All / Day / Long cuts with distant clacks (+crickets at night)
rumble(S[4], 2.3, 0.2, 25, 150); horn(S[4] + 1.4, 0.45, 0.1)
clacks_for(S[4], 16.40, lambda u: -44 + 22 * u, axles(['box', 'box', 'gondola', 'box']), [-12, 1], 0.36)
for tc_ in (16.40, 16.94, 17.62): add(whoosh(0.25, 800, 3000, 0.1, 0.3, 0.5), tc_ - 0.1)
for k in range(12): clack(16.45 + k * 0.19 + (0.05 if k % 2 else 0), 0.16, pan=0.3)
add(crickets(0.95, 0.05), 17.62)
# 5 twitch + job: distant clacks, kettle steam, paper rustle, whip, red X stamps
for k in range(10): clack(S[5] + 0.1 + k * 0.22, 0.13, pan=-0.3)
n_ = int(1.2 * SR); add(0.05 * np.sin(2*np.pi*np.cumsum(np.linspace(1900, 2300, n_))/SR) * env(n_, 0.2, 0.3, 1), wi(r'^noise', 5) - 0.6)
add(scribble(0.35, 0.1), wi(r'^job', 5) - 0.15); add(whoosh(0.5, 300, 4000, 0.25, 0.4, 0.3), wi(r'^close', 5) - 0.1)
for i in range(7): stamp(wi(r'^every', 5) + i * 0.09, 0.14)
# 6 weld: torch crackle, glow chime down the line, then TRUE silence, then the happy flourish
sizzle(S[6] + 0.1, 1.55, 0.07); add(shimmer(1.2, 0.05, 1320), S[6] + 0.4); add(whoosh(0.9, 200, 1800, 0.12, 0.5, 0.3), S[6] + 0.7)
quiet = (t > s6 + 0.05) & (t < wi(r'^Boss', 6) - 0.05)
boing(wi(r'^Boss', 6) - 0.02, 200, 600, 0.35, 0.08); add(ping(1568, 0.6, 0.1), wi(r'^thrilled', 6)); add(ping(1976, 0.6, 0.08), wi(r'^thrilled', 6) + 0.1)
for i in range(6): add(pop(500 + (i % 2) * 200, 0.07), S[6] + 3.46 + 0.2 + i * 0.31)
# 7-8 summer + steel grows: heat riser, sizzle, groan of the stretching rail, ascending pings per inch
add(whoosh(1.4, 120, 900, 0.18, 0.6, 0.4), S[7]); riser(S[7] + 0.1, 1.3, 200, 1200, 0.05); sizzle(S[7], 1.5, 0.04)
creak(wi(r'^grows', 8) - 0.05, 1.6, 70, 52, 0.1); sizzle(S[8], 1.9, 0.03)
for i, tq in enumerate([wi(r'^inch', 8) - 0.4, wi(r'^ten', 8) - 0.25, wi(r'^degrees', 8) + 0.25]): add(ping(880 * 2 ** (i * 4 / 12), 0.5, 0.11), tq)
# 9 sun kink: strain creaks, the BWANG, brake screech, stop thud, coffee splash
for tq in (S[9] + 0.8, S[9] + 1.9, S[9] + 2.7): creak(tq, 0.7, 110, 75, 0.11)
rumble(S[9], 3.0, 0.08, 30, 120); twang(wi(r'^bent', 9) - 0.12, 0.28); add(whoosh(0.8, 150, 900, 0.2, 0.2, 0.6), wi(r'^bent', 9))
screech(42.5, 1.5, 0.08); rumble(42.5, 1.6, 0.18, 25, 140); add(thump(0.45, 50, 0.5), 44.0); splash(44.05)
add(ping(1175, 0.5, 0.08), wi(r'^sun', 9) - 0.05)
# 10 room to grow: calm, the rail end touches -> 'tink'
add(shimmer(2.5, 0.03, 660), S[10] + 0.2); add(ping(2637, 0.5, 0.12), wi(r'^grow', 10) + 0.05)
# 11 modern: whoosh, clamp snaps, ratchet run down the line
add(whoosh(0.5, 400, 3000, 0.15, 0.3, 0.4), S[11] - 0.05)
tcl = wi(r'^clamp', 11)
for i in range(4): snap(tcl + i * 0.18, 0.2)
for i in range(18): snap(tcl + 0.05 + i * 0.04, 0.05)
# 12 outro: crickets, groovy clickety-clack in time with the on-screen CLICK/CLACK, final chime
add(crickets(END - S[12], 0.035), S[12])
for k in range(int((END - S[12]) * 2.6)): clack(S[12] + (k + 0.5) / 2.6, 0.14 if k % 2 else 0.11, pan=0.2)
add(ping(1568, 1.2, 0.1), END - 2.3); add(ping(2093, 1.2, 0.08), END - 2.2); add(ping(2637, 1.4, 0.07), END - 2.1)

# ---------- voice + mix
raw = subprocess.run(['ffmpeg','-v','error','-i','/home/claude/rail/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
voice = np.zeros(N); voice[:min(N, len(vo))] = vo[:N]
envv = np.sqrt(np.maximum(0, lp(voice ** 2, 6))); envv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
duck = 1 - 0.5 * lp(envv, 3)
sfx_g = np.where(quiet, 0.0, 1.0); sfx_g = lp(sfx_g, 20)
L = L * duck * 0.8 * sfx_g + M * duck + voice; Rch = Rch * duck * 0.8 * sfx_g + M * duck + voice
mix = np.stack([L, Rch], 1); fade = np.clip((END - t) / 0.9, 0, 1)[:, None]; mix *= fade
mix = mix / np.abs(mix).max() * 0.95
with wave.open('/home/claude/s3d/v2/sound_rail.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', len(mix) / SR)

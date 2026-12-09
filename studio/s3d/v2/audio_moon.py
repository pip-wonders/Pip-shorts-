import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; END = 43.4; N = int(END * SR)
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
_src = open('/home/claude/s3d/v2/timing_moon.js').read()
WORDS = _j.loads(_re.search(r'WORDS = (\[.*?\]);', _src).group(1)); S = _j.loads(_re.search(r'const S = (\[.*?\]);', _src).group(1))
def wi(rx, li): return next((w['t'] for w in WORDS if _re.match(rx, w['w']) and w['l'] == li), None)
t = np.arange(N) / SR

# ---------- music: bouncy, curious space groove in C (pizzicato bass + bell melody)
def music():
    out = np.zeros(N)
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    prog = [[48, 60, 64, 67], [45, 57, 60, 64], [41, 57, 60, 65], [43, 55, 59, 62]]   # C Am F G
    beat = 60 / 112; bar = beat * 4
    for k in range(int(END / bar) + 2):
        s0 = k * bar; ch = prog[k % 4]
        for b in range(4):
            tb = s0 + b * beat; ps = int(tb * SR); pe = min(N, ps + int(0.4 * SR))
            if ps >= N: break
            pt = np.arange(pe - ps) / SR
            bm = ch[0] if b % 2 == 0 else ch[0] + 7
            out[ps:pe] += 0.11 * np.exp(-pt * 8) * (np.sin(2*np.pi*note(bm)*pt) + 0.25*np.sin(2*np.pi*note(bm)*2*pt))
            if b % 2 == 1:
                for m in ch[1:]: out[ps:pe] += 0.028 * np.exp(-pt * 10) * (np.sin(2*np.pi*note(m)*pt) + 0.4*np.sin(2*np.pi*note(m)*2.002*pt))
            qs = int((tb + 0.5 * beat) * SR); qe = min(N, qs + int(0.06 * SR))
            if qs < N: nz = bp(rng.standard_normal(qe - qs), 5000, 11000); out[qs:qe] += 0.015 * nz / (np.abs(nz).max() + 1e-9) * np.exp(-np.arange(qe - qs) / SR * 60)
        mel = [ch[3] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 14]
        for j, m in enumerate(mel):
            ps = int((s0 + j * beat + (beat * 0.5 if j % 2 else 0)) * SR); pe = min(N, ps + int(beat * 1.2 * SR))
            if ps >= N: break
            pt = np.arange(pe - ps) / SR; out[ps:pe] += 0.022 * (np.sin(2*np.pi*note(m)*pt) + 0.3*np.sin(2*np.pi*note(m)*3.01*pt)) * np.minimum(1, pt / 0.004) * np.exp(-pt * 3.5)
    pad = noise_bed(END, 200, 900, 0.015, 2, 2); out += pad
    return lp(out, 7000)
M = music()
def W_(rx, li): return wi(rx, li)
# --- SFX
add(shimmer(2.2, 0.05, 1320) if 'shimmer' in globals() else ping(1760, 1.5, 0.05), 0.2)
add(crickets(S[2] - 0.0, 0.035), 0.0)
add(pop(700, 0.25), W_(r'^Pip', 1)); add(ping(1568, 0.8, 0.08), W_(r'^Pip', 1) + 0.02)
tl = W_(r'^laced', 1); add(whoosh(0.35, 800, 3000, 0.18), tl - 0.1); add(pop(900, 0.25), tl + 0.05); add(pop(1100, 0.25), tl + 0.3); add(ping(2093, 0.9, 0.08), tl + 0.35)
add(whoosh(0.6, 300, 2000, 0.25), S[2] - 0.25); rumble(S[2], 3.6, 0.06)
t2 = W_(r'^239', 2)
for i in range(14): add(tick(0.12, 3000 + i * 60), t2 + i * 0.1)
add(ping(1568, 1.0, 0.12), t2 + 1.45); add(ping(2349, 1.0, 0.08), t2 + 1.5)
for k in range(int((S[4] - S[3]) / 0.4)): step(S[3] + 0.2 + k * 0.4, 0.07, 120, 900)
boing(W_(r'^sleep', 3), 300, 150, 0.4, 0.1); boing(W_(r'^snacks', 3), 260, 120, 0.45, 0.1)
add(thump(0.45, 50, 0.6), W_(r'^nine', 3)); add(ping(1318, 1.0, 0.1), W_(r'^nine', 3))
add(whoosh(0.4, 400, 2500, 0.2), S[4] - 0.15); boing(S[4] + 0.05, 500, 200, 0.5, 0.12)
tn = W_(r'^nine', 4)
for i in range(9): add(pop(600 + i * 70, 0.2), tn - 0.05 + i * 0.15)
add(ping(1046, 0.6, 0.05), W_(r'^birthdays', 4) + 0.3)
tc = W_(r'^car', 5); hum(tc - 0.5, S[6] - tc + 0.4, 70, 0.06); add(whoosh(1.2, 200, 1200, 0.18), W_(r'^highway', 5) - 0.3)
beep(tc - 0.6, 600, 0.15, 0.05); beep(tc - 0.38, 600, 0.15, 0.05)
add(thump(0.4, 55, 0.6), W_(r'^five', 5)); add(ping(1568, 1.0, 0.08), W_(r'^five', 5))
ta = W_(r'^Apollo', 6); rumble(ta - 0.2, S[7] - ta + 0.3, 0.3, 30, 200); roar(ta + 0.3, 2.2) if 'roar' in globals() else None
add(whoosh(2.0, 150, 1800, 0.3), ta + 0.4); add(thump(0.5, 45, 0.8), ta)
add(ping(1568, 1.0, 0.1), W_(r'^three', 6))
tL = W_(r'^Light', 7); riser(tL - 0.6, 0.6, 300, 1200, 0.05); add(whoosh(1.3, 1200, 6000, 0.25), tL)
add(ping(2637, 1.4, 0.14), tL + 1.33); add(ping(3136, 1.4, 0.09), tL + 1.36)
add(shimmer(3.0, 0.05, 1760) if 'shimmer' in globals() else ping(1760, 2, 0.05), S[8] + 0.3)
add(ping(1318, 1.2, 0.08), W_(r'^ago', 8))
add(crickets(END - S[9], 0.03), S[9])
tw = W_(r'^wave', 9); add(whoosh(0.4, 500, 2000, 0.12), tw)
tf = W_(r'^Follow', 9); add(pop(800, 0.25), tf); add(ping(1568, 1.2, 0.1), END - 2.3); add(ping(2093, 1.2, 0.08), END - 2.2); add(ping(2637, 1.4, 0.07), END - 2.1)
# --- duck from word timings (voice is mixed in later)
v = np.zeros(N)
for w in WORDS:
    a, b = int(w['t'] * SR), int(min(END, w['e'] + 0.08) * SR); v[a:b] = 1
envv = np.clip(lp(v, 4), 0, 1); duck = 1 - 0.55 * envv
L = (L * 0.8 + M) * duck; Rch = (Rch * 0.8 + M) * duck
mix = np.stack([L, Rch], 1); fade = np.clip((END - t) / 0.9, 0, 1)[:, None]; mix *= fade
mix = mix / np.abs(mix).max() * 0.5
with wave.open('/home/claude/s3d/v2/bed_moon.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', len(mix) / SR)

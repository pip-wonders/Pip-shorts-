import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; END = 54.45; N = int(END * SR)
import json as _j; _A, _B = _j.load(open('/tmp/anch.json'))
L = np.zeros(N); Rch = np.zeros(N); rng = np.random.default_rng(11)
def inv(t): return t
def add(sig, t0, gain=1.0, pan=0.0):
    t0 = float(np.interp(t0, _B, _A)); i = int(t0 * SR); j = min(N, i + len(sig))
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


def music():
    out = np.zeros(N); t = np.arange(N) / SR
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    bar = 60 / 96 * 4
    for k in range(int(END / bar) + 2):
        s = int(k * bar * SR); e = min(N, int((k + 1) * bar * SR + 0.6 * SR))
        if s >= N: break
        tt = np.arange(e - s) / SR; ch = prog[k % 4]
        pe = np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - bar) * 3)
        for m in ch:
            f = note(m - 12); out[s:e] += 0.035 * pe * (np.sin(2*np.pi*f*tt) + 0.35*np.sin(2*np.pi*f*2.003*tt) + 0.15*np.sin(2*np.pi*f*3.01*tt))
        step = bar / 8
        for j in range(8):
            ps = s + int(j * step * SR); pe2 = min(N, ps + int(0.6 * SR))
            if ps >= N: break
            pt = np.arange(pe2 - ps) / SR; m = ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12
            out[ps:pe2] += 0.03 * np.exp(-pt * 6) * np.sin(2*np.pi*note(m)*pt) * (1 if j % 2 == 0 else 0.6)
        for j in (0, 2):
            ps = s + int(j * bar / 4 * SR); pe2 = min(N, ps + int(0.3 * SR))
            if ps >= N: break
            pt = np.arange(pe2 - ps) / SR; out[ps:pe2] += 0.09 * np.exp(-pt*16) * np.sin(2*np.pi*(50 + 70*np.exp(-pt*30))*pt)
    out = lp(out, 5000)
    g = np.clip(t / 1.5, 0, 1) * np.clip((END - t) / 1.6, 0, 1)
    return out * g
M = music()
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
def murmur(t0, d):
    for i in range(int(d*5)): tt0=t0+rng.random()*d; n=int(0.09*SR); f=300+rng.random()*400; add(0.025*np.sin(2*np.pi*f*np.arange(n)/SR)*np.sin(np.pi*np.arange(n)/n), tt0, pan=rng.random()*1.6-0.8)

def sizzle(t0, d, a=0.06): n=int(d*SR); x=bp(rng.standard_normal(n), 2000, 8000); x/=np.abs(x).max(); add(a*x*(0.6+0.4*np.sin(2*np.pi*13*np.arange(n)/SR))*env(n,0.2,0.3,1), t0)
def rumble(t0, d, a=0.15, lo=30, hi=160): n=int(d*SR); x=bp(rng.standard_normal(n), lo, hi); x/=np.abs(x).max(); add(a*x*env(n,0.3,0.3,1), t0)
def flybuzz(t0, d, a=0.03): n=int(d*SR); tt=np.arange(n)/SR; f=220+30*np.sin(2*np.pi*3*tt); add(a*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(n,0.2,0.2,1), t0, pan=0.3)
# 1 hook: apple slams on table
add(whoosh(0.3, 3000, 600, 0.25, 0.3, 0.5), 0.0); add(thump(0.7, 70, 0.5), 0.32); add(pop(320, 0.25), 0.32); add(pop(420, 0.1), 0.55)
birds(0.2, 3.5); hum(0.9, 1.5, 220, 0.02)
# 2 leave
add(pop(900, 0.12), 2.7); add(ping(1320, 0.5, 0.06), 2.72)
for k in range(4): step(3.4 + k * 0.17, 0.07, 150, 1500)
for i in range(18): add(tick(0.08, 3200), 3.3 + 0.6 * (i / 18) ** 0.6)
# 3 rot time-lapse
add(whoosh(0.5, 400, 4000, 0.25, 0.6, 0.3), 3.85); add(shimmer(2.0, 0.03, 440), 3.93)
for i in range(30): add(tick(0.06, 2800 if i % 2 else 3400), 3.95 + 1.9 * i / 30)
flybuzz(4.6, 1.3); n=int(1.6*SR); x=bp(rng.standard_normal(n), 100, 500); x/=np.abs(x).max(); add(0.05*x*env(n,0.2,0.3,1), 4.2)
# 4 macro
add(whoosh(0.6, 4000, 300, 0.35, 0.2, 0.6), 5.75); add(thump(0.3, 50, 0.4), 5.92)
for i in range(14): add(pop(250 + rng.random()*250, 0.08), 6.0 + rng.random()*1.6)
for i in range(10): add(pop(900 + i * 80, 0.1), 6.7 + i * 0.16 + rng.random()*0.05); 
for i in range(4): add(ping(1500 + i * 300, 0.5, 0.06), 7.6 + i * 0.12)
# 5 soil + tree
add(whoosh(0.5, 500, 3500, 0.25, 0.5, 0.4), 9.1); birds(9.3, 6); add(thump(0.3, 60, 0.3), 9.95)
n=int(1.6*SR); add(0.05*np.sin(2*np.pi*np.cumsum(np.geomspace(120, 500, n))/SR)*env(n,0.3,0.2,1), 10.3)
for i in range(9): add(pop(700 + i * 60, 0.12), 11.8 + i * 0.05 + rng.random() * 0.3)
# 6 eat
add(whoosh(0.3, 800, 2600, 0.15, 0.4, 0.5), 12.85); add(pop(500, 0.12), 13.3)
for k in range(3): n=int(0.08*SR); x=bp(rng.standard_normal(n), 1500, 6000); x/=np.abs(x).max(); add(0.12*x*np.exp(-np.arange(n)/SR*40), 13.65 + k * 0.17)
add(shimmer(1.4, 0.05, 880), 14.0); add(ping(1760, 0.8, 0.1), 14.65)
# 7 red giant
add(whoosh(1.0, 3000, 300, 0.3, 0.2, 0.6), 15.3); hum(15.4, 4.2, 55, 0.05)
for i in range(30): add(tick(0.06, 2600), 15.45 + 1.5 * (i / 30) ** 0.8)
add(ping(1320, 0.8, 0.1), 17.0); rumble(17.0, 2.6, 0.18); riser(17.0, 2.6, 60, 200, 0.05)
# 8 engulf
rumble(19.6, 2.4, 0.25, 25, 120); sizzle(20.0, 1.9, 0.07); add(thump(0.8, 45, 1.2), 21.75); add(whoosh(0.8, 300, 5000, 0.4, 0.2, 0.6), 21.6)
# 9 blast
add(whoosh(2.8, 2500, 400, 0.3, 0.1, 0.4), 21.96); add(shimmer(2.9, 0.04, 660), 22.0); hum(22.0, 2.9, 110, 0.03)
# 10 new star
add(whoosh(1.3, 300, 2500, 0.2, 0.8, 0.1), 25.0); add(thump(0.5, 55, 0.6), 26.25); add(ping(1760, 1.0, 0.14), 26.27); add(ping(2640, 1.0, 0.08), 26.3)
for i in range(3): add(pop(700 + i * 200, 0.12), 26.6 + i * 0.1)
# 11 wait
add(whoosh(0.4, 2000, 500, 0.15, 0.3, 0.5), 27.3)
n=int(0.9*SR); tt=np.arange(n)/SR; add(0.06*np.sin(2*np.pi*np.cumsum(np.linspace(330, 180, n))/SR)*env(n,0.2,0.4,1), 28.15)
for i in range(30): add(tick(0.05, 3000), 27.6 + 1.9 * (i / 30) ** 0.8)
add(ping(1100, 0.6, 0.08), 29.55)
# 12 stars out: descending plinks
for i in range(14): add(ping(1800 * 0.93 ** i, 0.4, 0.05 * (1 - i / 16)), 30.1 + i * 0.17, pan=rng.random()*1.4-0.7)
hum(29.9, 2.7, 65, 0.04)
# 13 dark / iron
rumble(32.55, 6.6, 0.06, 30, 90); add(thump(0.5, 40, 0.8), 33.4); add(ping(880, 1.2, 0.06), 33.45)
for i in range(16): add(ping(3000 + rng.random()*2000, 0.15, 0.025), 35.9 + rng.random()*2.8, pan=rng.random()*1.6-0.8)
n=int(1.0*SR); tt=np.arange(n)/SR; add(0.08*sum(np.sin(2*np.pi*f*tt) for f in (520, 780, 1307))/3*np.exp(-tt*2.5), 38.0)
# 14 black hole
add(whoosh(0.7, 4000, 200, 0.35, 0.7, 0.1), 39.85); add(thump(0.9, 35, 1.4), 40.45)
n=int(1.4*SR); tt=np.arange(n)/SR; add(0.07*np.sin(2*np.pi*np.cumsum(np.linspace(80, 50, n))/SR)*env(n,0.2,0.4,1), 40.6)
sizzle(42.0, 2.2, 0.05); add(shimmer(2.2, 0.04, 1760), 42.0); add(pop(1500, 0.16), 43.3); add(ping(2600, 0.6, 0.08), 43.32)
# 15 recap cuts
for t0 in (43.63, 44.12, 44.61, 45.1, 45.59): add(whoosh(0.18, 800, 4000, 0.2, 0.3, 0.6), t0 - 0.08); add(pop(600, 0.12), t0)
add(whoosh(1.0, 2000, 200, 0.15, 0.1, 0.8), 46.1)
# 16 everything
add(ping(1320, 1.0, 0.12), 47.3); add(shimmer(4.2, 0.05, 880), 47.5)
for i in range(6): add(pop(800 + i * 120, 0.12), 48.7 + i * 0.12)
add(ping(1760, 1.0, 0.12), 50.15); add(ping(2640, 1.0, 0.08), 50.2)
# 17 wave
add(pop(900, 0.14), 52.1); add(ping(1320, 1.0, 0.14), 52.2); add(ping(1980, 1.0, 0.1), 52.35)

# ---- gag sounds (story time)
def clang(t0):
    n=int(1.2*SR); tt=np.arange(n)/SR; add(0.18*sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*(3+k)) for k,f in enumerate((523, 1187, 1873, 2711)))/2, t0); add(thump(0.3, 90, 0.2), t0)
def boing(t0, f0=180, f1=520, d=0.45, a=0.12): n=int(d*SR); tt=np.arange(n)/SR; f=f0+(f1-f0)*(1-np.exp(-tt*8))+40*np.sin(2*np.pi*14*tt)*np.exp(-tt*4); add(a*np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.02,0.4,1), t0)
def blech(t0): n=int(0.5*SR); tt=np.arange(n)/SR; f=160+60*np.sin(2*np.pi*9*tt); add(0.12*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(n,0.05,0.4,1)*0.5 + 0.05*bp(rng.standard_normal(n),300,1200)*env(n,0.05,0.4,1), t0)
blech(3.93 + 1.32); add(pop(500, 0.12), 3.93 + 1.2)
for t0 in (0.15, 0.55, 0.95, 1.3): add(pop(380, 0.14), 5.9 + t0); add(pop(300, 0.1), 5.9 + t0 + 0.09)
sizzle(19.0, 1.5, 0.05); boing(19.75, 400, 250, 0.3, 0.08)
for k in range(6): add(pop(1200 + k * 40, 0.04), 19.7 + k * 0.12)
boing(27.32 + 0.7, 120, 90, 0.9, 0.06)
clang(35.6 + 2.5); clang(35.6 + 2.75)
n=int(0.8*SR); tt=np.arange(n)/SR; add(0.1*np.sin(2*np.pi*np.cumsum(np.linspace(300, 1400, n))/SR)*env(n,0.1,0.2,1), 39.26 + 1.4)
boing(39.26 + 2.5, 600, 300, 0.25, 0.1)
for k in range(10): add(whoosh(0.12, 600, 1800, 0.06, 0.3, 0.5), 39.26 + 2.6 + k * 0.13)
t = np.arange(N) / SR
# music since there is no voice yet; dips for the dark era
raw = subprocess.run(['ffmpeg','-v','error','-i','/home/claude/apple/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
voice = np.zeros(N); voice[:min(N, len(vo))] = vo[:N]
envv = np.sqrt(np.maximum(0, lp(voice ** 2, 6))); envv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
duck = 1 - 0.5 * lp(envv, 3)
mg = 0.6 + 0.5 * np.clip((t - 49.2) / 1.2, 0, 1)
L = L * duck * 0.75 + M * duck * mg + voice; Rch = Rch * duck * 0.75 + M * duck * mg + voice
mix = np.stack([L, Rch], 1); fade = np.clip((END - t) / 0.9, 0, 1)[:, None]; mix *= fade
mix = mix / np.abs(mix).max() * 0.95
with wave.open('/home/claude/s3d/v2/sound_apple_vo.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', len(mix) / SR)

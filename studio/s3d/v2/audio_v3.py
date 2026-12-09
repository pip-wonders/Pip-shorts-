import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; END = 60.0; N = int(END * SR)
L = np.zeros(N); Rch = np.zeros(N); rng = np.random.default_rng(11)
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
# 1 hook
hum(0, 1.45, 140, 0.03); add(whoosh(1.3, 3000, 300, 0.25, 0.2, 0.4), 0.0)
for i in range(7): beep(0.1 + 0.9 * (i / 7) ** 0.7, 1600 + i * 80, 0.05, 0.05)
beep(1.1, 2400, 0.08, 0.08); beep(1.22, 2400, 0.08, 0.08)
# 2 eye
add(whoosh(0.4, 500, 3000, 0.3, 0.4, 0.4), 1.3); hum(1.4, 1.2, 70, 0.035); n=int(0.15*SR); add(0.05*bp(rng.standard_normal(n),200,800)*np.exp(-np.arange(n)/SR*25), 2.05)
# 3 moon
add(whoosh(0.4, 3000, 500, 0.2, 0.3, 0.5), 2.5); add(noise_bed(2.5, 60, 300, 0.035), 2.6)
for k in range(3): step(2.6 + k * 0.42, 0.1, 60, 400); add(noise_bed(0.5, 800, 3000, 0.02, 0.05, 0.4), 2.62 + k * 0.42)
add(whoosh(0.3, 900, 2500, 0.12, 0.4, 0.5), 3.6); add(pop(800, 0.12), 4.04)
# 4-5 city
add(whoosh(0.5, 400, 4000, 0.35, 0.6, 0.3), 4.85); add(whoosh(1.8, 4000, 300, 0.3, 0.3, 0.6), 5.05)
hum(5.05, 6.3, 82, 0.03); murmur(7.0, 2.0)
for t0, p in [(5.4, -0.5), (6.2, 0.6), (7.2, -0.3), (8.1, 0.5), (9.4, -0.6), (10.5, 0.4)]: add(car_pass(1.6, 0.14), t0, pan=p)
for k in range(5): step(7.0 + k * 0.48, 0.07, 150, 1500)
add(pop(700, 0.14), 7.25); add(ping(1500, 0.5, 0.07), 7.27)
# 6 compare
beep(9.5, 1100, 0.06, 0.05); beep(9.58, 1400, 0.06, 0.05)
n=int(1.2*SR); tt=np.arange(n)/SR; add(0.06*sum(np.sin(2*np.pi*f*tt) for f in (220, 330, 440, 660))/4*env(n,0.15,0.5,1), 10.15); add(whoosh(0.6, 300, 4000, 0.25, 0.4, 0.4), 10.1)
n=int(0.7*SR); tt=np.arange(n)/SR; add(0.05*np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(300, 160, n))/SR))*env(n,0.05,0.4,1), 10.85)
# 7 observatory
add(thump(0.35, 70, 0.3), 11.62); beep(11.64, 3000, 0.03, 0.05)
n=int(1.3*SR); x=bp(rng.standard_normal(n), 40, 200); x/=np.abs(x).max(); add(0.12*x*env(n,0.15,0.2,1), 11.75)
servo(12.25, 1.6); add(whoosh(0.4, 300, 2500, 0.25, 0.6, 0.3), 13.85); add(thump(0.3, 50, 0.4), 14.2)
# 8-13 scope + reactions
static(14.2, 0.15, 0.06); add(noise_bed(1.75, 200, 900, 0.03), 14.2); beep(14.4, 2400, 0.05, 0.04)
buzz(15.45); add(whoosh(0.35, 1000, 2600, 0.12, 0.4, 0.5), 15.98)
static(16.5, 0.12, 0.06); murmur(16.5, 1.1); buzz(16.93)
static(17.6, 1.15, 0.04); riser(17.6, 1.15, 150, 700, 0.05)
birds(18.75, 1.1); stomp(18.9, 0.4); stomp(19.12, 0.5); stomp(19.33, 0.6); roar(19.38, 0.7)
add(thump(0.4, 55, 0.4), 19.86); n=int(0.4*SR); add(0.08*np.sign(np.sin(2*np.pi*np.cumsum(np.geomspace(250, 900, n))/SR))*env(n,0.05,0.3,1), 19.88)
# 14 run
add(whoosh(0.6, 400, 3500, 0.3, 0.6, 0.3), 20.3); hum(20.4, 2.1, 220, 0.03); add(shimmer(2.1, 0.04, 1320), 20.4)
for k in range(4): step(21.9 + k * 0.17, 0.08, 300, 2500)
# 15 journey
add(whoosh(1.4, 2500, 300, 0.35, 0.2, 0.6), 22.45); add(shimmer(4.2, 0.04, 990), 22.5); hum(22.5, 4.2, 165, 0.025)
for i in range(40): add(tick(0.07, 2400 if i % 2 else 3000), 22.6 + 3.7 * (i / 40) ** 0.75)
add(ping(1760, 1.0, 0.16), 26.35); add(thump(0.45, 60, 0.5), 26.45); add(whoosh(0.5, 4000, 800, 0.3, 0.05, 0.7), 26.45)
# 16-17
n=int(0.35*SR); x=bp(rng.standard_normal(n), 600, 2400); x/=np.abs(x).max(); add(0.08*x*env(n,0.1,0.4,1), 27.3); add(pop(900, 0.15), 27.85)
add(whoosh(0.3, 800, 2400, 0.15, 0.4, 0.5), 28.75); add(ping(2200, 0.6, 0.16), 29.1); add(pop(1200, 0.18), 29.1)
for i in range(5): add(pop(700 + rng.random()*700, 0.1), 29.15 + rng.random()*0.5)
# 18-21 night
add(whoosh(0.5, 500, 4000, 0.3, 0.6, 0.3), 29.7); add(crickets(16.5, 0.04), 29.8); add(noise_bed(16.5, 200, 800, 0.022), 29.8)
for k in range(3): step(29.85 + k * 0.45, 0.06, 200, 2000)
add(whoosh(0.9, 2000, 600, 0.1, 0.3, 0.5), 30.2)
add(whoosh(0.4, 900, 2400, 0.12, 0.3, 0.5), 31.6); add(pop(800, 0.14), 33.7); add(shimmer(1.2, 0.05, 990), 33.6)
add(whoosh(0.3, 900, 3000, 0.2, 0.5, 0.4), 34.85); shing(35.05); add(pop(700, 0.15), 35.68); add(shimmer(3.0, 0.04, 1760), 35.3); add(pop(900, 0.13), 36.42)
add(whoosh(0.8, 400, 3000, 0.2, 0.5, 0.4), 37.3)
add(whoosh(1.6, 3000, 400, 0.25, 0.3, 0.6), 38.3); add(pop(850, 0.12), 39.25)
# 22-23
add(whoosh(0.4, 2000, 400, 0.2, 0.3, 0.5), 40.5); n=int(1.1*SR); x=bp(rng.standard_normal(n), 40, 220); x/=np.abs(x).max(); add(0.09*x*env(n,0.15,0.2,1), 40.7)
for k in range(3): step(40.6 + k * 0.42, 0.05, 200, 2000)
add(whoosh(0.35, 600, 2500, 0.15, 0.5, 0.4), 41.45); add(whoosh(0.35, 300, 2500, 0.2, 0.6, 0.3), 42.0); add(thump(0.25, 50, 0.3), 42.4)
for k in range(4): beep(42.6 + k * 0.25, 2000, 0.04, 0.035)
for k in range(3): beep(43.45 + k * 0.1, 2600, 0.05, 0.05)
n=int(0.4*SR); tt=np.arange(n)/SR; add(0.04*np.sin(2*np.pi*np.cumsum(np.linspace(220,180,n))/SR)*env(n,0.1,0.4,1), 44.45)
add(pop(800, 0.14), 45.1); add(ping(1320, 0.6, 0.08), 45.12)
# 24-25 finale
add(whoosh(1.0, 2000, 250, 0.25, 0.3, 0.6), 46.1); add(crickets(13.8, 0.03), 46.2)
n=int(0.3*SR); add(0.06*np.sign(np.sin(2*np.pi*np.cumsum(np.geomspace(250, 600, n))/SR))*env(n,0.05,0.4,1), 46.75); add(thump(0.25, 60, 0.3), 47.15)
add(whoosh(0.9, 2200, 700, 0.12, 0.3, 0.5), 48.8); add(shimmer(6, 0.035, 660), 48)
add(whoosh(0.4, 600, 2400, 0.15, 0.4, 0.4), 53.55); add(ping(1320, 1.0, 0.16), 54.2); add(ping(1980, 1.0, 0.12), 54.35)

raw = subprocess.run(['ffmpeg','-v','error','-i','/home/claude/alien/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
voice = np.zeros(N); voice[:min(N, len(vo))] = vo[:N]
envv = np.sqrt(np.maximum(0, lp(voice ** 2, 6))); envv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
duck = 1 - 0.55 * lp(envv, 3)
t = np.arange(N) / SR; mus_boost = 1 + 0.6 * np.clip((t - 50.3) / 1.5, 0, 1)
L = L * duck * 0.8 + M * duck * 0.75 * mus_boost + voice; Rch = Rch * duck * 0.8 + M * duck * 0.75 * mus_boost + voice
mix = np.stack([L, Rch], 1); fade = np.clip((END - t) / 0.9, 0, 1)[:, None]; mix *= fade
mix = mix / np.abs(mix).max() * 0.95
with wave.open('/home/claude/s3d/v2/sound_v3.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', len(mix) / SR)

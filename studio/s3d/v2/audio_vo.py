import numpy as np, wave
from scipy.signal import butter, sosfilt, lfilter

SR = 44100
import json
_T = json.load(open('/home/claude/s3d/v2/timing.json'))
_tab = None
B = [0, 3.98, 10.48, 18.78, 27.08, 35.02, 44.04, 50.54]
END = _T['end']
N = int(END * SR) + SR
L = np.zeros(N); Rch = np.zeros(N)
rng = np.random.default_rng(7)
_v = None
def inv(t_old):
    global _v
    if _v is None:
        import re
        js = open('/home/claude/s3d/v2/timing.js').read(); d = json.loads(js[js.index('{'):js.rstrip().rindex(';')])
        _v = np.array(d['table']['v']); globals()['_tn'] = np.arange(len(_v)) * d['table']['dt']
    return float(np.interp(t_old, _v, _tn))

def add(sig, t0, gain=1.0, pan=0.0):
    t0 = inv(t0)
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

# ---------------- music bed ----------------
def music():
    out = np.zeros(N); t = np.arange(N) / SR
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    bar = 60 / 92 * 4
    for k in range(int(END / bar) + 2):
        s = int(k * bar * SR); e = min(N, int((k + 1) * bar * SR + 0.6 * SR))
        if s >= N: break
        tt = np.arange(e - s) / SR; ch = prog[k % 4]
        pad_env = np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - bar) * 3)
        for m in ch:
            f = note(m - 12)
            out[s:e] += 0.035 * pad_env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.003 * tt) + 0.15 * np.sin(2 * np.pi * f * 3.01 * tt))
        step = bar / 8
        for j in range(8):
            ps = s + int(j * step * SR); pe = min(N, ps + int(0.6 * SR))
            if ps >= N: break
            pt = np.arange(pe - ps) / SR; m = ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12
            out[ps:pe] += 0.03 * np.exp(-pt * 6) * np.sin(2 * np.pi * note(m) * pt) * (1 if j % 2 == 0 else 0.6)
        for j in (0, 2):
            ps = s + int(j * bar / 4 * SR); pe = min(N, ps + int(0.3 * SR))
            if ps >= N: break
            pt = np.arange(pe - ps) / SR
            out[ps:pe] += 0.09 * np.exp(-pt * 16) * np.sin(2 * np.pi * (50 + 70 * np.exp(-pt * 30)) * pt)
    out = lp(out, 5000)
    # duck during big moments, fade in/out
    g = np.ones(N); g *= np.clip(t / 1.5, 0, 1); g *= np.clip((END - t) / 1.2, 0, 1)
    return out * g

M = music(); _M = M

# ---------------- events ----------------
add(crickets(4.6, 0.035), 0.0)
add(noise_bed(4.4, 200, 900, 0.03), 0.0)
add(whoosh(2.2, 200, 900, 0.22, 0.4, 0.5), 0.3, pan=-0.3)
add(whoosh(0.5, 800, 2500, 0.15, 0.4, 0.5), 2.05, pan=0.3)
add(whoosh(1.0, 300, 3500, 0.3, 0.7, 0.2), 3.55)
add(thump(0.45, 45), 4.43)
add(shimmer(6.0, 0.05, 660), 4.43)
for i in range(14): add(pop(500 + rng.random() * 500, 0.16), 7.45 + rng.random() * 1.3, pan=rng.random() * 1.6 - 0.8)
add(whoosh(0.5, 500, 4000, 0.45, 0.5, 0.3), 10.15, pan=0.6)
add(noise_bed(1.9, 300, 1500, 0.04), 10.48)
for i in range(5): add(ping(3200 + rng.random() * 900, 0.15, 0.05), 10.55 + i * 0.27, pan=-0.5)
n = int(1.1 * SR); tt = np.arange(n) / SR; add(0.05 * np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 420, n)) / SR) * env(n, 0.3, 0.2, 1), 10.6)
add(whoosh(0.95, 200, 5000, 0.55, 0.6, 0.15), 11.45)
add(whoosh(1.1, 3000, 250, 0.45, 0.1, 0.6), 12.3)
add(shimmer(1.6, 0.05, 990), 13.2)
add(whoosh(0.95, 300, 4500, 0.4, 0.8, 0.1), 13.95)
add(thump(0.4, 60), 14.75); add(ping(1500, 1.0, 0.12), 14.82)
add(whoosh(0.4, 600, 3000, 0.3, 0.5, 0.4), 15.2)
add(whoosh(1.0, 3000, 400, 0.3, 0.2, 0.6), 15.4)
add(whoosh(0.45, 900, 2800, 0.18, 0.3, 0.5), 16.0, pan=0.4)
add(ping(2600, 0.8, 0.2), 17.55); add(ping(3900, 0.6, 0.12), 17.58)
add(pop(900, 0.18), 18.1, pan=-0.4); add(pop(1000, 0.18), 18.4, pan=0.4)
add(thump(0.5, 50, 0.7), 18.78)
add(noise_bed(8.3, 150, 700, 0.045, 1.0, 0.5), 18.78)
add(scribble(1.0, 0.13), 18.78); add(scribble(0.5, 0.1), 19.9)
add(whoosh(1.9, 200, 3500, 0.4, 0.8, 0.15), 20.35)
for i in range(36):
    tt0 = 22.3 + 3.8 * (i / 36) ** 0.8
    add(tick(0.12 + 0.05 * (i % 2), 2600 if i % 2 else 3400), tt0)
for c in range(3): add(whoosh(1.2, 300, 1500, 0.12, 0.5, 0.5), 22.4 + c * 1.3, pan=(c - 1) * 0.5)
add(ping(1200, 1.2, 0.18), 25.9); add(ping(1800, 1.0, 0.1), 25.93)
add(whoosh(0.9, 400, 3000, 0.3, 0.7, 0.2), 26.25)
add(noise_bed(8.0, 60, 220, 0.06, 0.8, 0.8), 27.08)
for y in range(49):
    k = y / 48; tt0 = 27.08 + 0.4 + 3.5 * (0.5 - 0.5 * np.cos(np.pi * k))
    add(tick(0.06, 2200), tt0)
add(ping(1320, 1.0, 0.12), 30.98)
add(whoosh(1.6, 2500, 200, 0.4, 0.3, 0.6), 31.38)
add(whoosh(1.6, 2000, 150, 0.35, 0.4, 0.6), 32.95)
add(shimmer(2.0, 0.05, 1100), 33.0)
add(whoosh(0.35, 800, 4000, 0.3, 0.6, 0.3), 34.8)
cnt = 0
for i in range(70):
    tt0 = 35.02 + 0.55 + 2.3 * (i / 70) ** 0.85
    add(pop(700 + rng.random() * 900, 0.07), tt0 + rng.random() * 0.03, pan=rng.random() * 1.6 - 0.8)
add(ping(1760, 1.2, 0.2), 37.87); add(ping(2640, 1.0, 0.12), 37.9); add(thump(0.3, 70, 0.4), 37.87)
add(noise_bed(5.1, 80, 400, 0.04), 38.92)
add(pop(800, 0.15), 39.72); add(pop(650, 0.15), 41.12); add(pop(820, 0.12), 41.2); add(pop(980, 0.12), 41.28)
add(whoosh(2.0, 250, 1800, 0.25, 0.5, 0.5), 40.2)
add(whoosh(1.4, 300, 2600, 0.25, 0.6, 0.3), 42.4)
add(shimmer(1.2, 0.07, 1320), 42.8)
add(whoosh(0.35, 800, 4000, 0.3, 0.6, 0.3), 43.8)
add(crickets(6.5, 0.05), 44.04)
add(noise_bed(6.5, 200, 800, 0.035, 0.5, 1.5), 44.04)
add(car_pass(2.8, 0.3), 45.0, pan=0.2)
add(whoosh(1.6, 300, 1500, 0.2, 0.5, 0.5), 45.7)
add(whoosh(0.4, 900, 2400, 0.15, 0.3, 0.5), 48.05)
add(whoosh(1.4, 1500, 200, 0.3, 0.3, 0.6), 48.3)
n = int(2.4 * SR); tt = np.arange(n) / SR; sw = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) for m in [57, 64, 69, 72, 76]) / 5
add(sw * env(n, 0.3, 0.6, 1) * 0.07, 48.4)

# voice + ducking
import subprocess
raw = subprocess.run(['ffmpeg','-v','error','-i','/home/claude/vo/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
voice = np.zeros(N); voice[:min(N, len(vo))] = vo[:N]
envv = np.sqrt(np.maximum(0, lp(voice ** 2, 6))); envv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
duck = 1 - 0.55 * lp(envv, 3)
L = L * duck * 0.8 + _M * duck * 0.75 + voice; Rch = Rch * duck * 0.8 + _M * duck * 0.75 + voice
mix = np.stack([L, Rch], 1)[:int(END * SR)]
peak = np.abs(mix).max(); mix = mix / peak * 0.95
with wave.open('/home/claude/s3d/v2/sound_vo.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', mix.shape[0] / SR)

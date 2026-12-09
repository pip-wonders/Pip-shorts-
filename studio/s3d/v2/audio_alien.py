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

add(noise_bed(5.0, 80, 400, 0.04), 0.0); add(shimmer(4.5, 0.04, 880), 0.2); add(pop(800, 0.1), 4.04)
add(whoosh(0.6, 400, 3500, 0.35, 0.6, 0.3), 4.75)
hum(5.05, 9.0, 82, 0.03); add(car_pass(3.0, 0.12), 5.8, pan=0.2)
add(pop(700, 0.16), 7.2); add(ping(1500, 0.6, 0.08), 7.22)
add(pop(500, 0.12), 9.05); servo(11.6, 1.9); add(thump(0.3, 60, 0.4), 13.4)
add(whoosh(0.5, 300, 3000, 0.3, 0.6, 0.3), 13.7); add(thump(0.35, 50, 0.5), 14.2)
add(noise_bed(5.6, 2000, 6000, 0.012), 14.2)
for t0 in (14.25, 16.55, 18.8): add(ping(2400, 0.25, 0.05), t0)
buzz(15.45); buzz(16.93)
add(whoosh(0.4, 900, 2500, 0.15, 0.4, 0.5), 15.95); add(whoosh(0.35, 1200, 3000, 0.12, 0.4, 0.5), 16.2)
n = int(0.5*SR); add(0.06*np.sin(2*np.pi*np.cumsum(np.geomspace(300, 900, n))/SR)*env(n,0.1,0.3,1), 17.65)
birds(18.75, 1.1); stomp(18.95, 0.35); stomp(19.3, 0.45); stomp(19.62, 0.55); roar(19.55, 0.8)
n = int(0.4*SR); add(0.08*np.sign(np.sin(2*np.pi*np.cumsum(np.geomspace(250, 800, n))/SR))*env(n,0.05,0.3,1), 19.88); add(thump(0.3, 70, 0.3), 19.88)
hum(20.4, 9.4, 220, 0.025); add(shimmer(9.4, 0.04, 1320), 20.4)
add(whoosh(0.9, 300, 3000, 0.3, 0.7, 0.2), 20.3); add(whoosh(1.2, 2500, 300, 0.3, 0.3, 0.5), 22.45)
for i in range(40): add(tick(0.07, 2400 if i % 2 else 3000), 22.75 + 3.6 * (i / 40) ** 0.75)
add(ping(1760, 1.0, 0.16), 26.35); add(ping(2640, 0.8, 0.1), 26.38)
add(whoosh(0.4, 600, 3000, 0.25, 0.5, 0.3), 26.6); add(pop(900, 0.15), 27.85)
for i in range(6): add(pop(600 + rng.random()*800, 0.12), 28.8 + rng.random()*0.6, pan=rng.random()*1.6-0.8)
add(whoosh(0.6, 2000, 300, 0.25, 0.3, 0.5), 29.6); add(crickets(10.8, 0.04), 29.8); add(noise_bed(10.8, 200, 800, 0.025), 29.8)
add(whoosh(0.4, 800, 2200, 0.12, 0.3, 0.5), 31.7); add(pop(800, 0.14), 33.7); add(shimmer(1.2, 0.05, 990), 33.6)
add(whoosh(0.3, 900, 3000, 0.2, 0.5, 0.4), 34.8); shing(35.08); add(pop(700, 0.15), 35.75); add(pop(900, 0.13), 36.35)
add(whoosh(0.9, 2500, 300, 0.2, 0.3, 0.6), 38.25)
add(noise_bed(5.6, 60, 250, 0.05), 40.6); add(whoosh(0.5, 600, 2400, 0.2, 0.5, 0.4), 40.5)
for k in range(3): add(ping(1900, 0.12, 0.06), 43.45 + k * 0.1)
add(pop(800, 0.14), 45.05)
add(whoosh(1.0, 2000, 250, 0.25, 0.3, 0.6), 46.1); add(crickets(13.8, 0.035), 46.2); add(shimmer(7, 0.035, 660), 47)
add(whoosh(0.4, 600, 2400, 0.15, 0.4, 0.4), 53.55)
add(ping(1320, 1.0, 0.16), 54.2); add(ping(1980, 1.0, 0.12), 54.35)

raw = subprocess.run(['ffmpeg','-v','error','-i','/home/claude/alien/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
voice = np.zeros(N); voice[:min(N, len(vo))] = vo[:N]
envv = np.sqrt(np.maximum(0, lp(voice ** 2, 6))); envv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
duck = 1 - 0.55 * lp(envv, 3)
t = np.arange(N) / SR; mus_boost = 1 + 0.6 * np.clip((t - 50.3) / 1.5, 0, 1)
L = L * duck * 0.8 + M * duck * 0.75 * mus_boost + voice; Rch = Rch * duck * 0.8 + M * duck * 0.75 * mus_boost + voice
mix = np.stack([L, Rch], 1); fade = np.clip((END - t) / 0.9, 0, 1)[:, None]; mix *= fade
mix = mix / np.abs(mix).max() * 0.95
with wave.open('/home/claude/s3d/v2/sound_alien.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', len(mix) / SR)

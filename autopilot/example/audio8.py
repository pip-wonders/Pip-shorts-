"""Mix for the Kiruna church video: Nordic polka bed ~20 dB under the voice, SFX, voice compression."""
import numpy as np, wave, subprocess, json
exec(open("/home/claude/PROJ/sfxlib_part.py").read())

# ---------------------------------------------------------------- extra synths
def pluck(f, dur, amp, dk=9):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * np.exp(-tt * dk) * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 14) + 0.15 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 20))
def epiano(f, dur, amp):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * np.exp(-tt * 3.5) * (np.sin(2 * np.pi * f * tt + 0.6 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6)) + 0.2 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 8)) * np.minimum(1, tt / 0.004)
def clack(t0, a=0.12, f=2600):
    n = int(0.05 * SR); x = bp(nz(n), f * 0.6, f * 1.6); x /= np.abs(x).max() + 1e-9
    add(a * x * np.exp(-np.arange(n) / SR * 90), t0); add(thump(a * 0.4, 300, 0.05), t0)
def ballroll(t0, t_land, a=0.07):
    """rolling rattle that slows, then bounces among frets and settles"""
    d = t_land - t0; n = int(d * SR); x = bp(nz(n), 2500, 7000); x /= np.abs(x).max() + 1e-9
    tt = np.arange(n) / SR; ph = np.cumsum(np.linspace(9, 4, n)) / SR
    am = 0.55 + 0.45 * np.sin(2 * np.pi * ph) ** 2
    add(a * 0.7 * x * am * env(n, 0.05, 0.1, 1), t0)
    for k, dt in enumerate((0.0, 0.16, 0.29, 0.39, 0.46)):
        clack(t_land + dt, a * (1.4 - 0.22 * k), 2800 - 200 * k)
def chips(t0, n=8, a=0.07, spread=0.35):
    for k in range(n):
        tt = t0 + rng.random() * spread; clack(tt, a * rng.uniform(0.5, 1.0), rng.uniform(2200, 4200))
def coins(t0, d, n, a=0.06):
    for k in range(n):
        tt = t0 + (k / n) ** 0.7 * d + rng.random() * 0.02
        add(ping(rng.uniform(3200, 5200), 0.25, a * rng.uniform(0.3, 1.0)), tt, pan=rng.uniform(-0.5, 0.5))
        if k % 3 == 0: clack(tt, a * 0.5, 3500)
def kaching(t0, a=0.1):
    add(ping(2093, 0.9, a), t0); add(ping(2637, 0.9, a * 0.8), t0 + 0.07); add(ping(3136, 1.1, a * 0.7), t0 + 0.14)
    coins(t0 + 0.05, 0.35, 10, a * 0.5)
def laughs(t0, d, voices=5, a=0.05):
    """cartoon crowd 'ha-ha-ha': formant-filtered saw bursts"""
    for v in range(voices):
        f0 = rng.uniform(150, 320); rate = rng.uniform(5.0, 7.0); tv = t0 + rng.uniform(0, 0.15)
        k = 0
        while k / rate < d - 0.1:
            n = int(0.11 * SR); tt = np.arange(n) / SR
            f = f0 * (1.0 - 0.1 * k / (d * rate)) * (1 + 0.04 * np.sin(2 * np.pi * 7 * tt))
            ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
            s = bp(saw, 600, 1300) + 0.6 * bp(saw, 1000, 1800) + 0.3 * bp(nz(n), 1500, 4000) * 0.3
            add(a * s * env(n, 0.15, 0.5, 1) * (1 - 0.3 * k / (d * rate)), tv + k / rate, pan=rng.uniform(-0.7, 0.7))
            k += 1
def scratch(t0, a=0.12):
    """record scratch"""
    for k, (d, f0, f1) in enumerate(((0.12, 900, 2600), (0.16, 2600, 500))):
        n = int(d * SR); x = nz(n); out = np.zeros(n); fs = np.geomspace(f0, f1, n // 512 + 1)
        for j in range(0, n, 512):
            f = fs[j // 512]; sos = butter(2, [f * 0.6 / (SR / 2), min(SR / 2 - 100, f * 1.5) / (SR / 2)], btype='band', output='sos')
            out[j:j + 512] = sosfilt(sos, x[j:j + 512])
        out /= np.abs(out).max() + 1e-9; add(a * out * env(n, 0.1, 0.2, 1), t0 + k * 0.12)
def pencil(t0, d, a=0.025):
    n = int(d * SR); x = bp(nz(n), 2500, 9000); x /= np.abs(x).max() + 1e-9
    am = np.clip(np.sin(2 * np.pi * 9 * np.arange(n) / SR + rng.random() * 6), 0, 1) ** 2
    add(a * x * am * env(n, 0.05, 0.1, 1), t0, pan=rng.uniform(-0.4, 0.4))
def page(t0, a=0.05): add(whoosh(0.14, 1500, 6000, a, 0.2, 0.6), t0); add(tick(a * 0.6, 2500), t0 + 0.12)
def creak(t0, d=0.5, a=0.05, f0=180):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * tt))
    pulse = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    add(a * 3 * bp(pulse, 300, 2500) * env(n, 0.1, 0.2, 1), t0)
def flutter(t0, d, a=0.035):
    n = int(d * SR); x = bp(nz(n), 400, 2500); x /= np.abs(x).max() + 1e-9
    am = np.clip(np.sin(2 * np.pi * 22 * np.arange(n) / SR), 0, 1)
    add(a * x * am * env(n, 0.1, 0.2, 1), t0)
def steps(t0, d, rate=2.2, a=0.05, f=160):
    k = 0
    while k / rate < d:
        add(thump(a, f, 0.08), t0 + k / rate); add(tick(a * 0.3, 1200), t0 + k / rate); k += 1
def squeak(t0, a=0.04, f=1900):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    add(a * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.15 * np.sin(2 * np.pi * 30 * tt))) / SR) * env(n, 0.2, 0.4, 1), t0)
def clatter(t0, d, rate=11, a=0.05):
    k = 0
    while k / rate < d:
        clack(t0 + k / rate, a * (0.6 + 0.4 * (k % 2)), 1500 + 700 * (k % 3)); k += 1
def gasp(t0, a=0.06):
    n = int(0.35 * SR); x = bp(nz(n), 700, 3500); x /= np.abs(x).max() + 1e-9
    add(a * x * env(n, 0.15, 0.6, 1), t0)
def door_burst(t0, a=0.3):
    add(thump(a, 50, 1.0), t0); add(noise_bed(0.6, 60, 1200, a * 0.5, 0.005, 0.8), t0); clack(t0, a * 0.6, 900)
    add(whoosh(0.8, 3000, 300, a * 0.4, 0.02, 0.8), t0 - 0.05)
def sea(t0, d, a=0.02):
    n = int(d * SR); x = lp(nz(n), 900); x /= np.abs(x).max() + 1e-9
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * np.arange(n) / SR) ** 2
    add(a * x * am * env(n, 0.1, 0.1, 1), t0)
def murmur(t0, d, a=0.012):
    n = int(d * SR); x = bp(nz(n), 250, 1600); x /= np.abs(x).max() + 1e-9
    am = 0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 1.7 * np.arange(n) / SR))
    add(a * x * am * env(n, 0.03, 0.03, 1), t0)


# ---------------------------------------------------------------- extra synths for Pisa
def scrape(t0, d=0.18, a=0.05):
    n = int(d * SR); x = bp(nz(n), 900, 5000); x /= np.abs(x).max() + 1e-9
    add(a * x * env(n, 0.2, 0.4, 1), t0, pan=rng.uniform(-0.3, 0.3))
def plop(t0, a=0.06, f=220):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    add(a * np.sin(2 * np.pi * np.cumsum(np.linspace(f * 1.8, f, n)) / SR) * np.exp(-tt * 30), t0)
def clank(t0, a=0.05): add(ping(rng.uniform(1300, 1900), 0.35, a), t0); add(tick(a * 0.6, 2600), t0)
def groan(t0, d=1.0, a=0.12, f0=55):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 0.9 * tt)) * (1 + 0.15 * tt / d)
    ph = np.cumsum(f) / SR; s = (2 * (ph % 1) - 1)
    s = bp(s, 60, 900) + 0.4 * bp(nz(n), 200, 1200) * (np.sin(2 * np.pi * 7 * tt) > 0.6)
    s /= np.abs(s).max() + 1e-9; add(a * s * env(n, 0.15, 0.3, 1), t0)
def ring(t0, d, a=0.06):
    n = int(d * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1300 * tt) + np.sin(2 * np.pi * 1700 * tt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * tt)))
    add(a * s * env(n, 0.02, 0.05, 1), t0)
def whistle(t0, d=0.5, a=0.05):
    n = int(d * SR); tt = np.arange(n) / SR; f = 2600 * (1 + 0.04 * np.sign(np.sin(2 * np.pi * 28 * tt)))
    add(a * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.05, 0.2, 1), t0)
def hiss(t0, d, a=0.05):
    n = int(d * SR); x = bp(nz(n), 3000, 12000); x /= np.abs(x).max() + 1e-9; add(a * x * env(n, 0.1, 0.2, 1), t0)
def crickets(t0, d, a=0.015):
    k = 0
    while k * 0.11 < d:
        n = int(0.05 * SR); tt = np.arange(n) / SR
        add(a * np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 60 * tt) > 0) * env(n, 0.1, 0.3, 1), t0 + k * 0.11 + (0.35 if (k // 3) % 2 else 0), pan=0.4)
        k += 1
def motor(t0, d, f=110, a=0.05, wind_down=False):
    n = int(d * SR); tt = np.arange(n) / SR
    ff = f * (np.linspace(1, 0.2, n) if wind_down else (1 + 0.03 * np.sin(2 * np.pi * 3 * tt)))
    ph = np.cumsum(ff) / SR; s = 2 * (ph % 1) - 1; s = bp(s, 60, 2000); s /= np.abs(s).max() + 1e-9
    add(a * s * env(n, 0.05, 0.1 if not wind_down else 0.6, 1), t0)
def honk(t0, a=0.06):
    for k, f in enumerate((330, 262)):
        n = int(0.22 * SR); tt = np.arange(n) / SR; s = 2 * ((f * tt) % 1) - 1; s = bp(s, 200, 2500)
        add(a * s / (np.abs(s).max() + 1e-9) * env(n, 0.05, 0.2, 1), t0 + k * 0.25)
def cheer(t0, d=1.0, voices=6, a=0.035):
    for v in range(voices):
        n = int(d * SR); tt = np.arange(n) / SR; f0 = rng.uniform(220, 420)
        f = f0 * (1 + 0.25 * np.exp(-tt * 3)) * (1 + 0.03 * np.sin(2 * np.pi * 6 * tt))
        ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1; s = bp(s, 500, 2600)
        add(a * s / (np.abs(s).max() + 1e-9) * env(n, 0.05, 0.4, 1), t0 + rng.uniform(0, 0.1), pan=rng.uniform(-0.7, 0.7))
def shutter(t0, a=0.07): add(tick(a, 3800), t0); add(tick(a * 0.7, 2600), t0 + 0.05)
def vinyl(t0, d, a=0.01):
    n = int(d * SR); x = np.zeros(n); idx = rng.integers(0, n, int(d * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    add(a * 4 * bp(x, 1000, 8000) + a * 0.3 * bp(nz(n), 300, 3000) * 0.2, t0)




# ---------------------------------------------------------------- music: bouncy Nordic polka (accordion + oom-pah + glockenspiel)
def accordion(freqs, dur, amp):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        for det in (0.997, 1.003):
            ph = np.cumsum(np.full(n, f * det)) / SR; s += 2 * (ph % 1) - 1
    s = lp(s, 2200) * (1 + 0.08 * np.sin(2 * np.pi * 5.5 * tt))
    return amp * s / (len(freqs) * 2) * env(n, 0.04, 0.35, 1)
def glock(f, dur, amp):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * np.exp(-tt * 5) * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 12))
def music():
    out = np.zeros(N); bpm = 124; beat = 60 / bpm; bar = beat * 4
    prog = [[43, 67, 71, 74], [38, 66, 69, 74], [43, 67, 71, 74], [36, 64, 67, 72], [43, 67, 71, 74], [38, 66, 69, 72], [40, 64, 67, 71], [38, 66, 69, 74]]
    mel = [79, 81, 83, 79, 76, 78, 79, None, 74, 76, 78, 81, 79, 76, 74, None]
    for k in range(int(END / bar) + 2):
        s0 = k * bar
        if s0 >= END: break
        ch = prog[k % len(prog)]; tense = 19.0 <= s0 < 22.8; quiet = 22.9 <= s0 < 25.7
        for b in range(4):
            ps = int((s0 + b * beat) * SR)
            if ps >= N: continue
            if b % 2 == 0:   # oom
                root = ch[0] if b == 0 else ch[0] + 7
                pl = pluck(note(root - 12 if not tense else root - 13), beat * 0.9, 0.09, 6); pe = min(N, ps + len(pl)); out[ps:pe] += pl[:pe - ps]
            elif not quiet:  # pah
                pl = accordion([note(m) for m in ch[1:]], beat * 0.55, 0.05 if not tense else 0.03); pe = min(N, ps + len(pl)); out[ps:pe] += pl[:pe - ps]
            hs = ps; he = min(N, hs + int(0.06 * SR))
            if hs < N and not quiet:
                h = bp(nz(he - hs), 6000, 12000); out[hs:he] += 0.005 * h / (np.abs(h).max() + 1e-9) * np.exp(-np.arange(he - hs) / SR * 45)
        if not tense and not quiet:
            for j in range(8):
                m = mel[(k * 8 + j) % len(mel)]
                if m is None: continue
                ps = int((s0 + j * beat / 2) * SR)
                if ps >= N: continue
                pl = glock(note(m), 0.45, 0.018); pe = min(N, ps + len(pl)); out[ps:pe] += pl[:pe - ps]
        if tense:
            for j in range(4):
                ps = int((s0 + j * beat) * SR)
                if ps >= N: continue
                pl = pluck(note(ch[1] + (1 if j % 2 else 0)), 0.3, 0.02, 10); pe = min(N, ps + len(pl)); out[ps:pe] += pl[:pe - ps]
    return lp(out, 9000)

M = music()
mg = np.ones(N)
def gain_seg(a, b, g, ramp=0.08):
    global mg; w = np.clip((t - a) / ramp, 0, 1) * np.clip((b - t) / ramp, 0, 1); mg = mg * (1 - w) + g * w
gain_seg(25.68, 27.16, 0.0, 0.04)     # 'Wait... the whole town?'
gain_seg(22.9, 25.7, 0.6)             # office

def slosh(t0, d, a=0.04):
    n = int(d * SR); x = bp(nz(n), 200, 1400); x /= np.abs(x).max() + 1e-9
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 4.2 * np.arange(n) / SR) ** 2
    add(a * x * am * env(n, 0.1, 0.2, 1), t0)
def bubbles(t0, d, rate=0.07, a=0.03):
    k = 0
    while k * rate < d:
        plop(t0 + k * rate + rng.uniform(0, 0.03), a * rng.uniform(0.5, 1.0), rng.uniform(250, 600)); k += 1
def chalk(t0, d, a=0.03):
    n = int(d * SR); tt = np.arange(n) / SR; x = bp(nz(n), 2500, 7000); x /= np.abs(x).max() + 1e-9
    am = (np.sin(2 * np.pi * 6 * tt) > 0.2).astype(float)
    add(a * x * am * env(n, 0.05, 0.1, 1), t0)
def tweet(t0, a=0.02):
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = 3200 + 1200 * np.sin(2 * np.pi * 8 * tt)
    add(a * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.1, 0.3, 1), t0, pan=rng.uniform(-0.6, 0.6))
def typewriter(t0, d, a=0.04):
    k = 0
    while k * 0.07 < d:
        add(tick(a * rng.uniform(0.6, 1.0), rng.uniform(1800, 3000)), t0 + k * 0.07 + rng.uniform(0, 0.02)); k += 1
    add(ping(2093, 0.5, a), t0 + d)


def buzz(t0, d, a=0.03, f=180):
    n = int(d * SR); tt = np.arange(n) / SR; ff = f * (1 + 0.06 * np.sin(2 * np.pi * 5 * tt))
    ph = np.cumsum(ff) / SR; s = 2 * (ph % 1) - 1; s = bp(s, 150, 3000); s /= np.abs(s).max() + 1e-9
    add(a * s * (0.7 + 0.3 * np.sin(2 * np.pi * 30 * tt)) * env(n, 0.08, 0.15, 1), t0, pan=0.2)
def horn(t0, d=0.9, a=0.08, f=110):
    n = int(d * SR); tt = np.arange(n) / SR; s = 2 * ((f * tt) % 1) - 1 + 0.5 * (2 * ((f * 1.5 * tt) % 1) - 1)
    s = lp(s, 900); s /= np.abs(s).max() + 1e-9; add(a * s * env(n, 0.1, 0.25, 1), t0)
def waves(t0, d, a=0.015):
    n = int(d * SR); x = lp(nz(n), 700); x /= np.abs(x).max() + 1e-9
    add(a * x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * np.arange(n) / SR) ** 2) * env(n, 0.05, 0.05, 1), t0)
def gull(t0, a=0.02):
    n = int(0.3 * SR); tt = np.arange(n) / SR; f = 1400 * (1 + 0.4 * np.exp(-tt * 8))
    add(a * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.1, 0.4, 1), t0, pan=rng.uniform(-0.6, 0.6))
def splat(t0, a=0.06): add(lp(noise_bed(0.15, 200, 2500, a, 0.01, 0.8), 2500), t0); plop(t0, a * 0.6, 200)


def chip(t0, notes, step=0.07, a=0.035):
    for k, m in enumerate(notes):
        n = int(step * 1.6 * SR); tt = np.arange(n) / SR; f = note(m)
        s = np.sign(np.sin(2 * np.pi * f * tt)) * env(n, 0.02, 0.5, 1)
        add(a * lp(s, 6000), t0 + k * step)
def crack_sfx(t0, d=0.6, a=0.09):
    k = 0
    while k * 0.05 < d:
        add(tick(a * rng.uniform(0.5, 1.0), rng.uniform(900, 2600)), t0 + k * 0.05 + rng.uniform(0, 0.02)); k += 1
    add(thump(a * 1.1, 60, 0.5), t0); add(noise_bed(d, 80, 900, a * 0.5, 0.05, 0.6), t0)
def wind(t0, d, a=0.02):
    n = int(d * SR); x = bp(nz(n), 300, 1800); x /= np.abs(x).max() + 1e-9
    add(a * x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * np.arange(n) / SR) ** 2) * env(n, 0.1, 0.1, 1), t0)
def knock(t0, a=0.08): add(thump(a, 140, 0.12), t0); add(tick(a * 0.5, 900), t0)

# ---------------------------------------------------------------- SFX
murmur(0.0, 8.4, 0.012); motor(0.0, 9.9, 55, 0.025); creak(0.6, 0.6, 0.04, 160); creak(3.2, 0.7, 0.04, 150)
add(whoosh(0.35, 2500, 500, 0.06, 0.05, 0.7), 0.0)
swish(2.16, 0.07); creak(2.6, 0.8, 0.05, 140)
swish(4.84, 0.07); tagpop(5.04, 760); add(thump(0.12, 50, 0.4), 5.06)
swish(6.50, 0.07); tagpop(6.78, 980); ratchet(6.9, 0.7, 16, 0.04)
swish(8.36, 0.07); gasp(8.45, 0.06); ding(8.9, 1568, 0.04)
swish(9.90, 0.07); wind(9.94, 2.8, 0.025)
swish(12.66, 0.07); tagpop(13.70, 640); add(thump(0.14, 45, 0.6), 13.72)
swish(15.06, 0.07); buzz(15.1, 2.76, 0.035, 120); motor(15.1, 2.7, 60, 0.02)
for k in range(5): clank(15.6 + k * 0.45, 0.035)
tagpop(15.30, 900)
swish(17.82, 0.07); plop(17.9, 0.04, 500)
for k in range(4): add(ping(600 * 1.26 ** k, 0.4, 0.03), 17.92 + k * 0.24)
swish(19.04, 0.07); crack_sfx(19.5, 0.9, 0.09); boing(20.1, 200, 600, 0.35, 0.06)
swish(21.36, 0.06); crack_sfx(21.42, 0.4, 0.08)
swish(21.88, 0.06); crack_sfx(22.0, 0.6, 0.09)
swish(22.86, 0.07); add(thump(0.18, 90, 0.2), 23.55); clank(23.56, 0.04); add(pop(700, 0.08), 24.05)
swish(24.52, 0.07); pencil(24.62, 0.6, 0.035)
for k in range(6): add(pop(900 + 60 * k, 0.05), 25.35 + k * 0.06)
scratch(25.70, 0.12); gasp(26.2, 0.05)
swish(27.12, 0.07); add(whoosh(1.0, 400, 2800, 0.07, 0.5, 0.4), 27.7)
for k in range(9): add(pop(600 + 40 * k, 0.05), 28.15 + k * 0.08)
tagpop(28.60, 900)
swish(29.56, 0.07); motor(29.6, 2.96, 95, 0.04); honk(30.5, 0.05); tagpop(29.70, 880)
swish(32.52, 0.07); chip(33.5, [60, 64, 67, 72, 76, 79, 84], 0.06, 0.035); add(thump(0.14, 50, 0.5), 32.6)
swish(34.24, 0.07); add(whoosh(0.4, 700, 3000, 0.06, 0.3, 0.5), 34.3); tagpop(34.40, 820)
swish(35.50, 0.07); squeak(35.7, 0.05, 1600); horn(36.0, 0.4, 0.05, 110)
swish(36.56, 0.07); add(whoosh(0.7, 300, 1800, 0.08, 0.4, 0.4), 36.7); cheer(36.65, 0.9, 4, 0.03)
swish(37.80, 0.07); motor(37.9, 2.0, 55, 0.04); groan(38.2, 1.1, 0.08, 50); add(thump(0.25, 45, 0.9), 38.6); rumble(38.6, 1.2, 0.12); add(thump(0.2, 40, 0.8), 39.3)
swish(40.00, 0.07); creak(40.3, 1.2, 0.04, 120); steps(40.05, 2.25, 2.2, 0.035); tagpop(41.08, 760); ding(42.35, 1760, 0.04)
swish(43.20, 0.07); add(whoosh(1.3, 500, 2500, 0.05, 0.4, 0.4), 43.3); tagpop(43.30, 820); tagpop(43.92, 960)
swish(44.70, 0.07); murmur(44.74, 3.0, 0.022); shutter(45.4, 0.06); shutter(46.1, 0.06); tagpop(46.86, 1100); beep(46.9, 1400, 0.1, 0.04)
swish(47.68, 0.07); cheer(47.75, 1.4, 8, 0.04)
add(shimmer(1.2, 0.03, 1046), 47.8)
swish(49.20, 0.07); knock(49.95, 0.07); knock(50.15, 0.07); tagpop(50.38, 820)
swish(51.38, 0.07); beep(51.6, 2000, 0.06, 0.04); beep(51.75, 2400, 0.06, 0.04); motor(51.6, END - 51.6, 55, 0.025); creak(52.2, 0.8, 0.04, 140)
# ---------------------------------------------------------------- mix
vo = subprocess.run(["ffmpeg", "-v", "error", "-i", "/home/claude/PROJ/voice.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
voice = np.frombuffer(vo, np.float32).astype(np.float64)
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
# simple 3:1 compressor on the voice (RMS, 5 ms attack / 80 ms release)
lvl = np.sqrt(np.maximum(lp(voice ** 2, 30), 0) + 1e-12); db = 20 * np.log10(lvl + 1e-9)
thr = np.percentile(db[db > -60], 60) if np.any(db > -60) else -30
gr = np.where(db > thr, (db - thr) * (1 - 1 / 3), 0.0)
voice = voice * 10 ** (-gr / 20)
voice /= np.abs(voice).max() + 1e-9
envv = np.abs(voice); envv = lp(envv, 4); envv /= envv.max() + 1e-9
duck = 1 - 0.5 * np.clip(envv * 3, 0, 1)
fade = np.clip((END - t) / 0.35, 0, 1)
vrms = np.sqrt(np.mean(voice[envv > 0.1] ** 2)); mrms = np.sqrt(np.mean(M ** 2)) + 1e-9
music_gain = vrms * 10 ** (-20 / 20) / mrms                                                     # bed ~20 dB under voice
ML = M * mg * duck * music_gain * fade
outL = L * (1 - 0.3 * np.clip(envv * 3, 0, 1)) + ML + voice
outR = R * (1 - 0.3 * np.clip(envv * 3, 0, 1)) + ML + voice
pk = max(np.abs(outL).max(), np.abs(outR).max()); outL /= pk / 0.9; outR /= pk / 0.9
st = np.stack([outL, outR], 1)
with wave.open("/home/claude/PROJ/mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", END, "music_gain", round(music_gain, 3))

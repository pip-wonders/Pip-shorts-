"""Mix for the Kiruna church video: Nordic polka bed ~20 dB under the voice, SFX, voice compression."""
import numpy as np, wave, subprocess, json
exec(open("/home/claude/PROJECT/sfxlib_part.py").read())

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




mraw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "/home/claude/PROJECT/music.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)
M = np.pad(mraw, (0, max(0, N - len(mraw))))[:N]; mg = np.ones(N)
def gain_seg(a, b, g, ramp=0.12):
    global mg; w = np.clip((t - a) / ramp, 0, 1) * np.clip((b - t) / ramp, 0, 1); mg = mg * (1 - w) + g * w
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
import re
src = open("shots.py").read(); CUTS = eval(re.search(r"^CUTS = (.*)$", src, re.M).group(1))
WH = [CUTS[int(n) - 1] for n in "5 7 12 17 18 19 20 21 22 24 25 26 27 28 29".split()]
for c in CUTS[1:]:
    if c in WH: add(whoosh(.34, 500, 5200, .13, .55, .35), c - .2, pan=-.2); add(whoosh(.2, 3500, 700, .06, .1, .6), c + .05, pan=.3)
    else: add(whoosh(.16, 900, 3000, .03, .3, .5), c - .08)
def bells(t0, d, a=.02, rate=9):
    k = 0
    while k / rate < d:
        for f in (5200, 6900, 8300): add(ping(f * rng.uniform(.97, 1.03), .16, a * rng.uniform(.4, 1)), t0 + k / rate + rng.uniform(0, .02), pan=rng.uniform(-.5, .5))
        k += 1
def fire(t0, d, a=.05): n = int(d * SR); x = lp(nz(n), 2600); x /= np.abs(x).max() + 1e-9; add(a * x * (.7 + .3 * np.sin(2 * np.pi * 17 * np.arange(n) / SR)) * env(n, .15, .15, 1), t0)
SKY = [(22.62, 24.36), (29.22, 33.38), (34.78, 37.68), (39.1, 40.06)]; last = 0
for a_, b_ in SKY: wind(last, a_ - last, .006); wind(a_, b_ - a_, .055); last = b_
wind(last, END - last, .006)
for k in range(4): boing(.12 + .17 * k, 240 + 60 * k, 560 + 90 * k, .22, .045); add(thump(.09, 90, .2), .22 + .17 * k)
for c in (2.0, 2.6, 3.26): add(thump(.2, 70, .3), c + .06); add(pop(520, .09), c + .02); crunch(c + .08, .06); ding(c + .05, 2093, .025)
chalk(4.12, 1.05, .035); [add(tick(.04, 2400), 4.14 + .18 * k) for k in range(6)]; ding(5.35, 1568, .03); gasp(6.14, .07); add(thump(.13, 60, .4), 6.14); [squeak(6.5 + .13 * k, .015, 1500) for k in range(5)]
unroll(7.24, 1.9, .06); rustle(7.4, 1.5, .03); add(pop(500, .05), 7.95); gasp(8.0, .03); slosh(10.0, .6, .02); add(shimmer(.7, .02, 880), 10.3)
ratchet(11.3, 1.7, 15, .02); add(whoosh(1.7, 500, 1500, .03, .2, .5), 11.2); pencil(13.18, .45, .05); add(pop(700, .06), 13.6)
for k in range(12): clocktick(13.98 + .22 * k, .085); add(ping(1900 if k % 2 else 1500, .08, .012), 13.98 + .22 * k)
gasp(15.75, .04); add(thump(.42, 48, .6), 16.77); crunch(16.77, .13); bells(16.7, .4, .03); clatter(16.8, .3, 14, .05)
add(whoosh(.2, 3000, 400, .12, .1, .6), 17.14); add(thump(.2, 80, .3), 17.31); crunch(17.33, .05); [add(pop(420 + 45 * k, .055), 17.74 + .032 * k) for k in range(12)]; [crunch(18.3 + .09 * k, .13) for k in range(4)]; add(whoosh(.3, 700, 5000, .10, .3, .5), 18.68); add(shimmer(.5, .03, 1174), 18.75); crackle(17.2, 2.0, .025)
squeak(19.33, .03, 900); [add(whoosh(.10, 1500, 7000, .06, .3, .5), 19.42 + .045 * k, pan=(-1) ** k * .6) for k in range(6)]; [add(pop(380 + 30 * (k % 7), .04), 19.48 + .012 * k) for k in range(14)]; ding(19.55, 2093, .035); gasp(20.08, .05)
bells(20.95, 1.5, .018); riser(21.6, 1.0, 160, 700, .045); add(whoosh(1.7, 250, 3800, .16, .2, .4), 22.58); boom(22.62, .22); bells(22.7, 1.6, .02, 12); cheer(22.9, .8, 2, .02)
[clack(24.45 + .3 * k, .03, 1800) for k in range(3)]; ratchet(24.5, .8, 12, .02); add(whoosh(.42, 700, 6500, .15, .3, .4), 25.38); [add(tick(.05, 2600), 25.4 + .025 * k) for k in range(14)]; add(ping(1760, .8, .06), 25.78); clack(25.76, .13, 1300); boing(26.0, 200, 420, .3, .03)
wah(27.75, .045); add(thump(.09, 120, .2), 27.6); creak(28.3, .5, .02, 160)
riser(29.4, 2.2, 90, 420, .05); [add(pop(rng.uniform(700, 1500), .022), 29.4 + 1.9 * (k / 44) ** .7) for k in range(44)]; hum(29.3, 2.3, 70, .06)
add(whoosh(.5, 300, 5000, .2, .1, .6), 31.6); boom(31.66, .3); fire(31.66, 1.75, .13); alarm(31.8, .9, .012); crackle(31.7, 1.6, .05)
add(whoosh(.8, 5500, 700, .06, .4, .5), 33.62, pan=-.3); add(shimmer(1.0, .05, 1318), 33.66)
fire(34.8, 2.85, .05); add(whoosh(1.6, 250, 3800, .14, .55, .3), 35.2); honk(35.9, .05); bells(35.2, 2.0, .02, 12); add(whoosh(.5, 3500, 350, .14, .15, .7), 37.05)
creak(37.75, .7, .05, 230); boing(38.6, 420, 120, .35, .10); add(whoosh(.35, 900, 6500, .16, .2, .5), 38.58); cheer(38.65, .4, 2, .02)
fire(39.1, .95, .16); riser(39.1, .78, 300, 1500, .05); crackle(39.2, .7, .08); poof(39.86, .24); boom(39.88, .26)
add(whoosh(.2, 2400, 500, .06, .4, .4), 40.05); clack(40.25, .12, 900); add(thump(.12, 110, .2), 40.25); clack(40.44, .05, 1000); sizzle(40.3, .65, .035); wah(40.32, .06)
slosh(41.3, .7, .015); ding(45.28, 2637, .045); add(shimmer(.9, .05, 1568), 45.2); [clack(46.22 + .075 * k, .035, 3400 + 300 * (k % 2)) for k in range(13)]; slosh(46.2, 1.0, .03); squeak(46.3, .02, 1300); squeak(46.62, .02, 1250)
creak(47.5, .8, .02, 140); hum(47.4, 1.6, 98, .03); wind(48.2, 1.0, .02); add(thump(.26, 58, .6), 49.02); ding(49.72, 1046, .02); slosh(49.95, .6, .05); bells(50.3, .3, .02)
# ---------------------------------------------------------------- mix
vo = subprocess.run(["ffmpeg", "-v", "error", "-i", "/home/claude/PROJECT/voice.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music_gain = vrms * 10 ** (-15.5 / 20) / mrms                                                     # bed ~20 dB under voice
ML = M * mg * duck * music_gain * fade
outL = L * (1 - 0.3 * np.clip(envv * 3, 0, 1)) + ML + voice
outR = R * (1 - 0.3 * np.clip(envv * 3, 0, 1)) + ML + voice
pk = max(np.abs(outL).max(), np.abs(outR).max()); outL /= pk / 0.9; outR /= pk / 0.9
st = np.stack([outL, outR], 1)
with wave.open("/home/claude/PROJECT/mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", END, "music_gain", round(music_gain, 3))

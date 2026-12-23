"""Shrink pauses in the voiceover, then speed it up with rubberband (pitch kept)."""
import numpy as np, subprocess, wave, sys
SR = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "voice_raw.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
win = 441
env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
loud = env > 10 ** (-38 / 20)
# find silent runs
runs = []; i = 0; n = len(x)
while i < n:
    if not loud[i]:
        j = i
        while j < n and not loud[j]: j += 1
        runs.append((i, j)); i = j
    else: i += 1
KEEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.14
out = []; pos = 0; fade = int(0.012 * SR)
for a, b in runs:
    dur = (b - a) / SR
    if a == 0:                     # leading silence -> 0.03 s
        pos = max(0, b - int(0.03 * SR)); continue
    if b >= n:                     # trailing
        out.append(x[pos:a + int(0.05 * SR)]); pos = n; break
    if dur > KEEP + 0.03:
        keep = int(KEEP * SR)
        seg = x[pos:a + keep // 2].copy()
        out.append(seg); pos = b - keep // 2
out.append(x[pos:])
y = np.concatenate(out)
print("tightened", round(len(x) / SR, 2), "->", round(len(y) / SR, 2))
with wave.open("voice_tight.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())

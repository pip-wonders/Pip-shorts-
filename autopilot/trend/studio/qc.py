"""python3 qc.py FILE.mp4 -> brightness, movement, sync, unexpected jumps, and a contact sheet at /tmp/qc.jpg"""
import sys, json, re, difflib, subprocess, numpy as np, cv2
F = sys.argv[1]; C = eval(re.search(r"^CUTS = (.*)$", open("shots.py").read(), re.M).group(1)); c = cv2.VideoCapture(F); p = None; d = []; Y = []; i = 0; J = []
while 1:
    ok, x = c.read()
    if not ok: break
    y = cv2.cvtColor(cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA), 6)
    if p is not None:
        q = cv2.absdiff(y, p).mean(); d.append(q)
        if q > 26 and min(abs(i / 30 - k) for k in C) > .2: J.append((round(i / 30, 2), round(float(q), 1)))
    if i % 15 == 0: Y.append((y.mean(), (y < 20).mean() * 100))
    p = y; i += 1
print("seconds", round(i / 30, 2), "| movement %.1f (want 8+) | brightness %.0f, black pixels %.0f%%" % (np.mean(d), *np.mean(Y, 0))); print("jumps away from cuts (each must be a deliberate pop or flash):", J)
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", F, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
from faster_whisper import WhisperModel
s, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(a, word_timestamps=True); h = [w for x in s for w in x.words]; T = json.load(open("timing.json"))["words"]; n = lambda q: re.sub("[^a-z0-9]", "", q.lower())
m = difflib.SequenceMatcher(a=[n(w["w"]) for w in T], b=[n(w.word) for w in h], autojunk=False); o = [h[b.b + k].start - T[b.a + k]["t"] for b in m.get_matching_blocks() for k in range(b.size)]; print("words heard in the mix", len(o), "of", len(T), "| caption offset", round(float(np.median(o)), 2), "s")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", F, "-vf", "fps=2/3,scale=250:-1,tile=9x4", "-frames:v", "1", "/tmp/qc.jpg"])

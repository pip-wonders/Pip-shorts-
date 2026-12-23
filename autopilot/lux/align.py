import json, re
from faster_whisper import WhisperModel
SCRIPT = open("script.txt").read().strip()
m = WhisperModel("small.en", device="cpu", compute_type="int8")
import subprocess, numpy as np
pcm=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","voice.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
segs, _ = m.transcribe(pcm, word_timestamps=True, initial_prompt="This roof won the contest. Pip, boss, Sydney Harbour, mold, orange, peel.")
hw = [w for s in segs for w in s.words]
print("heard", len(hw), "words")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# script words with line index
sw = []
for li, line in enumerate(SCRIPT.split("\n")):
    for w in line.split():
        sw.append((w.replace("...", "…").replace("…", ""), li))
# align with difflib on normalized tokens
import difflib
a = [norm(w) for w, _ in sw]; b = [norm(w.word) for w in hw]
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
times = [None] * len(sw)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1): times[i1 + k] = (hw[j1 + k].start, hw[j1 + k].end)
    elif tag == "replace" and j2 > j1:
        t0, t1 = hw[j1].start, hw[j2 - 1].end; n = i2 - i1
        for k in range(n): times[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
# fill gaps by interpolation
for i in range(len(times)):
    if times[i] is None:
        p = next(times[j][1] for j in range(i - 1, -1, -1) if times[j]) if i else 0
        q = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), p + 0.3)
        times[i] = (p, max(p + 0.15, q)); print("filled", sw[i][0])
words = [{"w": w, "t": round(t[0], 3), "e": round(t[1], 3), "l": li} for (w, li), t in zip(sw, times)]
S = []
for wd in words:
    if len(S) <= wd["l"]: S.append(wd["t"])
json.dump({"words": words, "S": S, "end": round(words[-1]["e"] + 0.35, 2)}, open("timing.json", "w"), indent=0)
print("line starts", S)
print("mismatches", sum(1 for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"))

import sys, cv2, numpy as np, os, glob
d = sys.argv[1]; cuts = [float(x) for x in sys.argv[2].split(",")]
fs = sorted(glob.glob(d + "/f*.jpg")); prev = None; out = []
cutf = set(); 
for c in cuts:
    f = int(round(c*30)); cutf.update(range(f-2, f+3))
missing = []
for i, f in enumerate(fs):
    im = cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_4)
    if im is None: missing.append(f); continue
    if prev is not None:
        dv = float(np.mean(cv2.absdiff(im, prev)))
        if dv > 14 and i not in cutf: out.append((i, round(i/30, 2), round(dv, 1)))
    prev = im
    m = float(im.mean())
    if m < 6: out.append((i, round(i/30,2), "DARK %.1f" % m))
print("frames", len(fs), "unreadable", missing[:5])
for o in out: print(o)

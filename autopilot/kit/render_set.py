"""python3 render_set.py SET f_start f_end [w h spp]  -> frames/f#####.jpg (global frame numbers, end exclusive)"""
import sys, os, time; sys.path.insert(0, "/home/claude/PROJ"); os.chdir("/home/claude/PROJ")
import bpy
from core import *
setname = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
w, h, spp = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (540, 960, 6)
sc = reset(); setup_render(sc, w, h, spp)
if os.environ.get("THREADS"):
    sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ["THREADS"])
t = time.time(); __import__(setname + "_shots").build_all(); print("build", round(time.time() - t, 1), flush=True)
os.makedirs("frames", exist_ok=True)
# skip frames already done
todo = [f for f in range(a, b) if not os.path.exists(f"frames/f{f:05d}.jpg")]
if not todo: print("nothing to do"); sys.exit()
# render contiguous runs as animations (keeps persistent data warm)
runs = []; s0 = todo[0]; prev = s0
for f in todo[1:]:
    if f != prev + 1: runs.append((s0, prev)); s0 = f
    prev = f
runs.append((s0, prev))
sc.render.filepath = "/home/claude/PROJ/frames/f#####"
sc.render.use_file_extension = True
t0 = time.time(); n = 0
for s0, s1 in runs:
    sc.frame_start = s0; sc.frame_end = s1
    bpy.ops.render.render(animation=True)
    n += s1 - s0 + 1
    print(f"done {s0}-{s1}  avg {(time.time() - t0) / n:.1f}s/frame", flush=True)

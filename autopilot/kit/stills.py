"""python3 stills.py SET t1,t2,... out.jpg [w h spp]"""
import sys, os, time; sys.path.insert(0, "/home/claude/PROJ"); os.chdir("/home/claude/PROJ")
import bpy
from core import *
setname = sys.argv[1]; times = [float(x) for x in sys.argv[2].split(",")]; out = sys.argv[3]
w, h, spp = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (216, 384, 4)
sc = reset(); setup_render(sc, w, h, spp)
t = time.time()
mod = __import__(setname + "_shots"); mod.build_all()
print("build", round(time.time() - t, 1), flush=True)
os.makedirs("/tmp/st", exist_ok=True); paths = []
for i, tt in enumerate(times):
    sc.frame_set(fr(tt)); p = f"/tmp/st/{setname}_{i}.jpg"; sc.render.filepath = p
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"{tt:6.2f} {time.time()-t:5.1f}s", flush=True); paths.append(p)
from PIL import Image, ImageDraw
ims = [Image.open(p) for p in paths]; n = len(ims); cols = min(n, 7); rows = (n + cols - 1) // cols
W_, H_ = ims[0].size
sh = Image.new("RGB", (W_ * cols, H_ * rows))
for k, im in enumerate(ims):
    ImageDraw.Draw(im).text((4, 4), f"{times[k]:.2f}", fill=(255, 255, 0))
    sh.paste(im, ((k % cols) * W_, (k // cols) * H_))
sh.save(out, quality=88)

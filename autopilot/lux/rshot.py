"""rshot.py env|ink|still SHOT [w h spp]  -> layers/<shot>/env_#####.png (key frames) or ink_#####.png (every frame, posed on twos)"""
import sys, os, time, json, math; sys.path.insert(0, "/home/claude/PROJ"); os.chdir("/home/claude/PROJ")
import bpy; from core import *
from mathutils import Vector
mode, name = sys.argv[1:3]; w, h, spp = map(int, sys.argv[3:6]); th = os.environ.get("TH")
sc = reset(); setup_render(sc, w, h, spp, blur=False); import ink; ink.patch(); import shots
if th: sc.render.threads_mode = "FIXED"; sc.render.threads = int(th)
c = sc.cycles; c.max_bounces = 5; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.sample_clamp_indirect = 3; c.use_light_tree = True; c.adaptive_threshold = .03; c.seed = 3
if mode == 'ink': sc.render.use_persistent_data = True; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BLACKMAN_HARRIS'
random.seed(1); c0, t0, c1, t1, lens, foc, opt = getattr(shots, name)(); i = shots.NAMES.index(name); T0 = shots.CUTS[i]; T1 = shots.CUTS[i + 1] if i + 1 < len(shots.CUTS) else END + .35; N = fr(T1) - fr(T0)
for o in bpy.data.objects:
    r = o
    while r.parent: r = r.parent
    if r.name.split(".")[0] in ("pip", "boss", "builder", "wk0", "wk1", "wk2"): o["ink"] = 1
if opt.get("poster"):
    import luxset as L; p = next(o for o in bpy.data.objects if o.name.startswith("pin")); [setattr(q, "hide_render", True) for q in p.children_recursive]; text("yr", "1957", .3, L.flat(0xb8281e), p, loc=(0, -.03, .012), rot=(0, 0, 0), extrude=.002)
lux_ = sys.modules["lux"]; 
if mode != "ink": lux_.haze_all()
finalize(); cam = Cam(lens); cam.focus.location = foc; cam.ob.data.dof.aperture_fstop = opt.get("f", 4.0)
def camat(f):
    u = f / max(1, N - 1); cam.ob.location = Vector(c0).lerp(Vector(c1), u); cam.tg.location = Vector(t0).lerp(Vector(t1), u)
def water(f):
    m = bpy.data.materials.get("lxWater")
    if m: m.node_tree.nodes["Flow"].inputs["Location"].default_value = (f / 30 * .35, f / 30 * .22, f / 30 * .3)
D = f"layers/{name}"; os.makedirs(D, exist_ok=True)
if mode == "still":
    import cv2; f = int(N * (float(sys.argv[6]) if len(sys.argv) > 6 else .7)); sc.frame_set(f); camat(f); water(f); sc.render.image_settings.file_format = "PNG"; a = time.time()
    ink.OCC = True; ink.set_pass("env"); sc.render.filepath = f"/tmp/{name}e.png"; bpy.ops.render.render(write_still=True); b = time.time(); ink.set_pass("ink"); sc.render.filepath = f"/tmp/{name}i.png"; bpy.ops.render.render(write_still=True)
    cv2.imwrite(f"/tmp/st_{name}.png", ink.comp(cv2.imread(f"/tmp/{name}e.png"), cv2.imread(f"/tmp/{name}i.png", -1))); print("STILL", name, N, round(b - a, 1), round(time.time() - b, 1)); sys.exit()
ink.OCC = name not in ('s01','s02','s12','s13','s17','s21','s24','s25','s28','s29','s30','s31')
ink.set_pass(mode); sc.render.image_settings.file_format = "PNG"
if mode == "env":
    st_ = 3 if opt.get("dense") else 6; n = max(2, math.ceil((N - 1) / st_) + 1); fs = sorted({round(k * (N - 1) / (n - 1)) for k in range(n)})
    have = sorted(int(x[4:9]) for x in os.listdir(D) if x.startswith("env_")); fs = [f for f in fs if not any(abs(f - q) <= 1 for q in have)]
else: fs = range(N)
s = time.time()
for f in fs:
    p = f"{D}/{mode}_{f:05d}.png"
    if os.path.exists(p): continue
    sc.frame_set(f if mode == "env" else f - f % 2); camat(f); water(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("OK", name, mode, len(fs), round(time.time() - s, 1))

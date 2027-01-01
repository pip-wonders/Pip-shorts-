"""rshot.py env|ink|still SHOT [w h spp]  -> layers/<shot>/env_#####.png (key frames) or ink_#####.png (every frame, posed on twos)"""
import sys, os, time, json, math; sys.path.insert(0, "/home/claude/PROJECT"); os.chdir("/home/claude/PROJECT")
import bpy; from core import *
from mathutils import Vector
mode, name = sys.argv[1:3]; w, h, spp = map(int, sys.argv[3:6]); th = os.environ.get("TH")
sc = reset(); setup_render(sc, w, h, spp, blur=False); import ink; ink.patch(); import shots
if th: sc.render.threads_mode = "FIXED"; sc.render.threads = int(th)
c = sc.cycles; c.max_bounces = 3; c.glossy_bounces = 2; c.diffuse_bounces = 1; c.sample_clamp_indirect = 3; c.use_light_tree = False; c.adaptive_threshold = .05; c.seed = 3; c.samples = min(spp, 6)
if mode == 'ink': sc.render.use_persistent_data = True; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BLACKMAN_HARRIS'
INK = tuple(getattr(shots, 'INK_ROOTS', ('pip', 'iprop'))); random.seed(1); c0, t0, c1, t1, lens, foc, opt = getattr(shots, name)(); i = shots.NAMES.index(name); T0 = shots.CUTS[i]; T1 = shots.CUTS[i + 1] if i + 1 < len(shots.CUTS) else END + .35; N = fr(T1) - fr(T0)
for o in bpy.data.objects:
    r = o
    hit = r.name.split(".")[0] in INK
    while r.parent and not hit: r = r.parent; hit = r.name.split(".")[0] in INK
    if r.name.split(".")[0] in INK: o["ink"] = 1
lux_ = sys.modules["lux"]; 
if mode != "ink": lux_.haze_all([m.name for m in bpy.data.materials if m.get('nohaze')])
finalize(); cam = Cam(lens); cam.focus.location = foc; cam.ob.data.dof.aperture_fstop = opt.get("f", 4.0)
def camat(f):
    if opt.get('track'): a_, b_ = opt['track'](f / 30); cam.ob.location = a_; cam.tg.location = b_; return
    u = f / max(1, N - 1); cam.ob.location = Vector(c0).lerp(Vector(c1), u); cam.tg.location = Vector(t0).lerp(Vector(t1), u)
def water(f):
    m = bpy.data.materials.get("lxWater")
    if m: m.node_tree.nodes["Flow"].inputs["Location"].default_value = (f / 30 * .35, f / 30 * .22, f / 30 * .3)
D = f"layers/{name}"; os.makedirs(D, exist_ok=True)
if mode == "still":
    import cv2; f = int(N * (float(sys.argv[6]) if len(sys.argv) > 6 else .7)); sc.frame_set(f); camat(f); water(f); bpy.context.view_layer.update(); sc.render.image_settings.file_format = "PNG"; a = time.time()
    ink.OCC = True; ink.set_pass("env"); sc.render.filepath = f"/tmp/{name}e.png"; bpy.ops.render.render(write_still=True); b = time.time(); ink.set_pass("ink"); sc.render.filepath = f"/tmp/{name}i.png"; bpy.ops.render.render(write_still=True)
    cv2.imwrite(f"/tmp/st_{name}.png", ink.comp(cv2.imread(f"/tmp/{name}e.png"), cv2.imread(f"/tmp/{name}i.png", -1))); print("STILL", name, N, round(b - a, 1), round(time.time() - b, 1)); sys.exit()
ink.OCC = True; ink.OCC_FAR = bool(opt.get('occ_far'))
sc.render.use_motion_blur = bool(opt.get("mb")) and mode == "env"; sc.render.motion_blur_shutter = opt.get("sh", .8); (([(camat(q), cam.ob.keyframe_insert("location", frame=q), cam.tg.keyframe_insert("location", frame=q)) for q in range(N + 1)]) if opt.get("mb") and mode == "env" else None); sc.frame_set(0); camat(0); bpy.context.view_layer.update(); ink.set_pass(mode); sc.render.image_settings.file_format = "PNG"
if mode == "env":
    st_ = opt.get("step", 9); n = max(2, math.ceil((N - 1) / st_) + 1); fs = sorted({round(k * (N - 1) / (n - 1)) for k in range(n)})
    have = sorted(int(x[4:9]) for x in os.listdir(D) if x.startswith("env_")); fs = [f for f in fs if not any(abs(f - q) <= 1 for q in have)]
    if os.environ.get('FS'): a_, b_, c_ = map(int, os.environ['FS'].split(':')); fs = list(range(a_, min(b_, N), c_))
else: fs = range(int(os.environ.get('K', 0)), N, 1 if opt.get('ones') else int(os.environ.get('KS', 2)))
if mode == "env" and opt.get("ovl"):
    from bpy_extras.object_utils import world_to_camera_view as w2c; o2 = []
    for f in range(N): sc.frame_set(f); camat(f); bpy.context.view_layer.update(); o2.append({k: [q.x, 1 - q.y] for k, q in ((k, w2c(sc, cam.ob, v())) for k, v in opt["ovl"].items())})
    json.dump(o2, open(f"{D}/ovl.json", "w"))
s = time.time()
for f in fs:
    p = f"{D}/{mode}_{f:05d}.png"
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    sc.frame_set(f if mode == "env" or opt.get("ones") else f - f % 2); camat(f); water(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("OK", name, mode, len(fs), round(time.time() - s, 1))

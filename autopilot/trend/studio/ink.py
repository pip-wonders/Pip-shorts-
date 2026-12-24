"""INK characters: flat 2D cel look (two-tone, ink line) rendered as their own crisp transparent layer over the realistic 3D world."""
import bpy, math
from mathutils import Vector
import core, lux, pip as _pip, cast as _cast
from core import hexc
OCC_FAR = False; OCC = True; _I = {}; LDIR = Vector((-0.55, -0.55, 0.63)).normalized()

def ink(c, shade=0.70, step=0.02, light=None, name=""):
    k = (c, shade, step, name)
    if k in _I: return _I[k]
    m = bpy.data.materials.new("INK_%06x%s" % (c, name)); t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    g = N("ShaderNodeNewGeometry"); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = LDIR; L(g.outputs["Normal"], d.inputs[0])
    r = N("ShaderNodeValToRGB"); r.color_ramp.interpolation = "LINEAR"; e = r.color_ramp.elements; col = hexc(c)
    sh = tuple(col[i] * shade ** 2 * (0.92, 0.92, 1.12)[i] for i in range(3)) + (1,); hi = tuple(min(1, x * 1.0) for x in col[:3]) + (1,)
    e[0].position, e[0].color = 0.40 + step - 0.012, sh; e[1].position, e[1].color = 0.40 + step + 0.012, hi
    a = N("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.5; a.inputs[2].default_value = 0.5; L(d.outputs["Value"], a.inputs[0]); L(a.outputs[0], r.inputs[0])
    em = N("ShaderNodeEmission"); L(r.outputs[0], em.inputs[0]); o = N("ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; _I[k] = m
    return m

def tohex(c):
    f = lambda x: max(0, min(255, int(round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))))
    return f(c[0]) << 16 | f(c[1]) << 8 | f(c[2])

def patch():
    """Pip + cast are built with ink materials; environment helpers keep the realistic ones"""
    t = lambda name, color, flat=0.5, rough=0.6: ink(tohex(color), 0.86 if "skin" in name.lower() else 0.70)
    for mod in (_pip, _cast): mod.toon = t; mod.pbr = lambda *a, **k: ink(0x17131c, 0.9); mod.emis = lambda n, c, s=1, light=False: ink(tohex(c), 1.0)
    _cast._M.clear()

def hoodie(p, c=0x2f62e8):
    old = lux.cloth, lux.metal; n = "shoe%d" % c
    lux.cloth = lambda c_, s=0: ink(c_); lux.metal = lambda c_=0, r=0: ink(0xd9dbe2)
    if n not in bpy.data.materials: m = ink(0xe23a2c, name="sh"); m.name = n
    try: lux.hero_hoodie(p, c)
    finally: lux.cloth, lux.metal = old
    for q in ("hoodRoll", "hoodBag", "sleeve", "cuff", "shoe", "sole", "hem"):
        for o in p.root.children_recursive:
            if o.name.split(".")[0] == q and o.type == "MESH": core_outline(o, 0.022)
            elif o.name.split(".")[0] == q and o.type == "CURVE" and q == "hoodRoll": pass

core_outline = core.add_outline
def mark(p, objs=()):
    for o in [*p.root.children_recursive, *objs]: o["ink"] = 1

SKIP = ("icic", "bulb", "wire", "glow", "mtn", "moonS", "flame", "wl", "wb", "orn", "airS", "tsnow", "lin", "lsq", "tx", "dot", "gl", "rein", "far", "bank")
def occ(o):
    if o.name.split(".")[0] in SKIP: return False
    c = bpy.context.scene.camera.matrix_world.translation; b = [o.matrix_world @ Vector(v) for v in o.bound_box]; lo = Vector([min(v[i] for v in b) for i in range(3)]); hi = Vector([max(v[i] for v in b) for i in range(3)]); q = Vector([max(lo[i], min(hi[i], c[i])) for i in range(3)])
    return (q - c).length < (45 if o.name[:2] in ('ch', 'rs', 'ri') else 17 if not OCC_FAR else 80)
def is_ink(o): return bool(o.get("ink"))

def set_pass(which):
    """'env': characters invisible to camera but still cast shadows/reflections. 'ink': only characters, world is a hold-out."""
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "FONT"): continue
        if which == "env": o.is_holdout = False; o.visible_camera = not is_ink(o)
        else: o.is_holdout = not is_ink(o); o.visible_camera = True
    sc.render.film_transparent = which == "ink"
    if which == "ink":
        sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0
        sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 12; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
        blk = bpy.data.materials.new("holdblk"); keep = ("dt", "de", "modesty", "dc", "sheet", "sl", "sm", "ls", "lsh", "lb", "jb", "pc", "roll", "ruler", "coin", "crump", "stk", "mgb", "shellHalf", "rib", "foot", "me", "la", "slc", "mp", "mr", "cs", "sg", "sgk", "web", "end")
        for o in bpy.data.objects:
            if is_ink(o) or o.type not in ("MESH", "CURVE", "FONT"): continue
            if OCC and occ(o):
                if o.data.users == 1 or True:
                    for i in range(len(o.data.materials)): o.data.materials[i] = blk
            else: o.hide_render = True
        w = bpy.context.scene.world; w.node_tree.nodes.clear()
        for l in [o for o in bpy.data.objects if o.type == "LIGHT"]: l.hide_render = True
        sc.camera.data.dof.use_dof = False

def comp(env, ch, tint=(1, 1, 1), edge=True, amt=0.55, thr=0.72):
    """env BGR (any size) + character RGBA(BGRA) -> pop: bloom on world, soft contact darkening, cream sticker edge, light wrap"""
    import cv2, numpy as np
    H, W = ch.shape[:2]; e = cv2.resize(env, (W, H), interpolation=cv2.INTER_CUBIC) if env.shape[:2] != (H, W) else env
    e = lux.bloom(e, thr, amt).astype(np.float32); a = ch[..., 3:].astype(np.float32) / 255; c = ch[..., :3].astype(np.float32) * np.array(tint[::-1], np.float32)
    k = W / 1080; am = a[..., 0]
    if am.max() > 0:
        qb = lambda z, sg: cv2.resize(cv2.GaussianBlur(cv2.resize(z, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sg / 4), (W, H), interpolation=cv2.INTER_LINEAR); s = qb(am, 26 * k); s = np.roll(s, int(14 * k), 0)[..., None]; e *= 1 - 0.38 * s
        wrap = qb(e, 30 * k); inner = np.clip(a - qb(am, 16 * k)[..., None], 0, 1); c = c * (1 - 0.14) + 0.14 * wrap * 1.1 + inner * wrap * 0.35
        if edge:
            r = max(1, int(round(4.2 * k))); d = cv2.dilate(am, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)); d = cv2.GaussianBlur(d, (0, 0), 0.8 * k)[..., None]
            e = e * (1 - d) + np.array((206, 226, 240), np.float32) * np.array(tint[::-1], np.float32) * d
    return np.clip(e * (1 - a) + c * a, 0, 255).astype(np.uint8)

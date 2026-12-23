"""LUX look kit: PBR procedural materials, dusk light, haze, bloom helpers (all procedural, no image files)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from core import *
import pip as _pip, cast as _cast

HAZE = dict(col=(0.36, 0.20, 0.27), near=45.0, far=520.0, maxf=0.86)
_L = {}

class NT:
    """tiny node-graph helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.t = s.m.node_tree; s.p = s.t.nodes["Principled BSDF"]
        s.tc = s.t.nodes.new("ShaderNodeTexCoord")
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, b in kw.items(): setattr(x, a, b)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def map(s, scale=(1, 1, 1), src="Object"):
        m = s.n("ShaderNodeMapping"); m.inputs["Scale"].default_value = scale
        s.l(s.world() if src == "World" else s.tc.outputs[src], m.inputs[0]); return m.outputs[0]
    def world(s): return s.n("ShaderNodeNewGeometry").outputs["Position"]
    def noise(s, vec, scale, detail=5, rough=0.55, dist=0.0):
        x = s.n("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough; x.inputs["Distortion"].default_value = dist; s.l(vec, x.inputs["Vector"]); return x.outputs["Fac"]
    def ramp(s, fac, stops):
        r = s.n("ShaderNodeValToRGB"); e = r.color_ramp.elements
        e[0].position, e[0].color = stops[0][0], stops[0][1]; e[1].position, e[1].color = stops[-1][0], stops[-1][1]
        for p, c in stops[1:-1]: e.new(p).color = c
        s.l(fac, r.inputs[0]); return r.outputs[0]
    def math(s, op, a, b=0.0, c=None):
        x = s.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def mix(s, f, a, b, blend="MIX"):
        x = s.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[2]
    def bump(s, h, strength, dist, prev=None):
        b = s.n("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
        s.l(h, b.inputs["Height"])
        if prev is not None: s.l(prev, b.inputs["Normal"])
        return b.outputs[0]
    def out(s, col=None, rough=None, nrm=None, **kw):
        for k, v in (("Base Color", col), ("Roughness", rough), ("Normal", nrm), *kw.items()):
            if v is None: continue
            k = k.replace("_", " ")
            if isinstance(v, (int, float, tuple)): s.p.inputs[k].default_value = v
            else: s.l(v, s.p.inputs[k])
        return s.m

def cached(f):
    def g(*a, **k):
        key_ = (f.__name__, a, tuple(sorted(k.items())))
        if key_ not in _L: _L[key_] = f(*a, **k)
        return _L[key_]
    return g

BLK, WHT = (0, 0, 0, 1), (1, 1, 1, 1)

@cached
def planks(c1=0x2e1a12, c2=0x7a4a2c, wet=True, axis=0):
    """timber: stretched grain + knots + per-plank tint + grooves (bump) + puddles (roughness map in world space)"""
    s = NT("lxPlank"); sc = [9.0, 9.0, 9.0]; sc[axis] = 0.55
    v = s.map(tuple(sc)); g = s.noise(v, 1.6, 9, 0.62, 1.1); f = s.noise(v, 9.0, 4, 0.6)
    oi = s.n("ShaderNodeObjectInfo").outputs["Random"]
    col = s.ramp(g, [(0.28, hexc(c1)), (0.5, hexc((c1 + c2) // 2 if False else 0x55321f)), (0.74, hexc(c2))])
    tint = s.ramp(oi, [(0.0, (0.55, 0.52, 0.52, 1)), (1.0, (1.25, 1.1, 1.0, 1))]); col = s.mix(1.0, col, tint, "MULTIPLY")
    big = s.noise(s.world(), 0.9, 4, 0.55); pud = s.ramp(big, [(0.47, BLK), (0.52, WHT)]) if wet else None
    h = s.math("ADD", g, s.math("MULTIPLY", f, 0.35))
    rough = s.math("MULTIPLY_ADD", f, 0.25, 0.45)
    if wet:
        col = s.mix(pud, col, s.mix(1.0, col, (0.42, 0.42, 0.48, 1), "MULTIPLY"))
        rough = s.mix(pud, rough, (0.05, 0.05, 0.05, 1)); h = s.math("MULTIPLY", h, s.math("SUBTRACT", 1.0, s.math("MULTIPLY", pud, 0.85)))
    return s.out(col, rough, s.bump(h, 0.9, 0.035))

@cached
def stone(c1=0x2b2a2c, c2=0x6d665f, scale=1.0, moss=0.0, wet=False):
    s = NT("lxStone"); v = s.tc.outputs["Object"]; a = s.noise(v, 1.4 * scale, 9, 0.65); b = s.noise(v, 14 * scale, 5, 0.6)
    col = s.ramp(s.math("MULTIPLY_ADD", b, 0.35, s.math("MULTIPLY", a, 0.7)), [(0.3, hexc(c1)), (0.72, hexc(c2))])
    if moss:
        up = s.n("ShaderNodeSeparateXYZ"); s.l(s.n("ShaderNodeNewGeometry").outputs["Normal"], up.inputs[0])
        k = s.ramp(s.math("MULTIPLY_ADD", a, 0.9, s.math("MULTIPLY", up.outputs["Z"], 0.35)), [(0.62 - 0.2 * moss, BLK), (0.78 - 0.2 * moss, WHT)])
        col = s.mix(k, col, s.ramp(b, [(0.3, hexc(0x1f2a14)), (0.7, hexc(0x5a6a2c))]))
    vor = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vor.inputs["Scale"].default_value = 2.2 * scale; s.l(v, vor.inputs["Vector"])
    h = s.math("ADD", s.math("MULTIPLY", b, 0.4), s.math("ADD", a, s.math("MULTIPLY", s.math("MINIMUM", vor.outputs["Distance"], 0.06), 5)))
    return s.out(col, s.math("MULTIPLY_ADD", b, 0.3, 0.15 if wet else 0.55), s.bump(h, 0.8, 0.09))

@cached
def granite():
    """precast podium cladding: vertical ribs + panel joints + aggregate speckle + rain streaks"""
    s = NT("lxGranite"); w = s.world(); sp = s.n("ShaderNodeSeparateXYZ"); s.l(w, sp.inputs[0])
    ag = s.noise(w, 9.0, 4, 0.7); st = s.noise(s.map((1.2, 1.2, 0.06), "World"), 1.0, 5)
    col = s.mix(1.0, s.ramp(ag, [(0.35, hexc(0x7d5a4c)), (0.68, hexc(0xb99784))]), s.ramp(st, [(0.35, (0.55, 0.5, 0.5, 1)), (0.65, (1.05, 1, 1, 1))]), "MULTIPLY")
    xy = s.math("ADD", sp.outputs["X"], sp.outputs["Y"])
    j = s.math("GREATER_THAN", s.math("FRACT", s.math("MULTIPLY", xy, 0.8)), 0.06); jz = s.math("GREATER_THAN", s.math("FRACT", s.math("MULTIPLY", sp.outputs["Z"], 0.42)), 0.04)
    k = s.math("MULTIPLY", j, jz); col = s.mix(k, (0.05, 0.035, 0.03, 1), col)
    return s.out(col, 0.7, s.bump(s.math("ADD", s.math("MULTIPLY", k, 2.0), s.math("MULTIPLY", ag, 0.25)), 0.7, 0.05))

@cached
def shell_tiles():
    """glossy cream + matte tiles laid in chevron lids along the ribs (UV: u across ribs, v along rib)"""
    s = NT("lxTiles"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["UV"], sp.inputs[0]); u, v = sp.outputs["X"], sp.outputs["Y"]
    ribf = s.math("FRACT", u); tri = s.math("ABSOLUTE", s.math("SUBTRACT", ribf, 0.5))       # chevron
    vv = s.math("SUBTRACT", v, s.math("MULTIPLY", tri, 1.1))
    lid = s.math("LESS_THAN", s.math("FRACT", vv), 0.045); seam = s.math("GREATER_THAN", tri, 0.465); edge = s.math("MAXIMUM", lid, seam)
    tu = s.math("MULTIPLY", s.math("ADD", u, s.math("MULTIPLY", v, 1.0)), 7.0); tv = s.math("MULTIPLY", s.math("SUBTRACT", v, u), 7.0)
    g = s.math("MAXIMUM", s.math("LESS_THAN", s.math("FRACT", tu), 0.09), s.math("LESS_THAN", s.math("FRACT", tv), 0.09))
    cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("FLOOR", tu), cb.inputs[0]); s.l(s.math("FLOOR", tv), cb.inputs[1])
    wn = s.n("ShaderNodeTexWhiteNoise"); s.l(cb.outputs[0], wn.inputs[0]); r = wn.outputs["Value"]
    col = s.ramp(r, [(0.0, hexc(0xe2d8c4)), (1.0, hexc(0xfaf6ec))]); col = s.mix(g, col, hexc(0xc4b9a6)); col = s.mix(edge, col, hexc(0xa8977e))
    grime = s.noise(s.world(), 0.35, 5); col = s.mix(1.0, col, s.ramp(grime, [(0.3, (0.82, 0.78, 0.74, 1)), (0.6, WHT)]), "MULTIPLY")
    rough = s.mix(edge, s.ramp(r, [(0.0, (0.12,) * 3 + (1,)), (1.0, (0.32,) * 3 + (1,))]), (0.6, 0.6, 0.6, 1))
    h = s.math("SUBTRACT", s.math("MULTIPLY", r, 0.35), s.math("ADD", s.math("MULTIPLY", g, 0.5), edge))
    return s.out(col, rough, s.bump(h, 0.5, 0.03), Coat_Weight=0.3, Coat_Roughness=0.15)

@cached
def concrete():
    s = NT("lxConc"); a = s.noise(s.world(), 1.1, 7); b = s.noise(s.world(), 12, 4)
    return s.out(s.ramp(a, [(0.3, hexc(0x8d7d6a)), (0.7, hexc(0xcbb999))]), 0.75, s.bump(s.math("ADD", a, s.math("MULTIPLY", b, 0.4)), 0.5, 0.04))

@cached
def lit_glass(strength=5.0):
    """glass wall at night: warm interior glow with floors/foyer shapes, dark bronze mullions, glossy reflections (UV)"""
    s = NT("lxGlass"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["UV"], sp.inputs[0]); u, v = sp.outputs["X"], sp.outputs["Y"]
    m = s.math("MAXIMUM", s.math("LESS_THAN", s.math("FRACT", s.math("MULTIPLY", u, 16)), 0.10), s.math("LESS_THAN", s.math("FRACT", s.math("MULTIPLY", v, 9)), 0.06))
    n = s.noise(s.world(), 0.8, 3); glowc = s.ramp(s.math("MULTIPLY_ADD", n, 0.5, s.math("MULTIPLY", v, -0.45)), [(0.0, hexc(0xc4541a)), (0.25, hexc(0xffa040)), (0.5, hexc(0xffd58a))])
    e = s.mix(m, glowc, (0.012, 0.008, 0.006, 1)); st = s.math("MULTIPLY", s.math("SUBTRACT", 1.15, v), strength)
    return s.out((0.02, 0.012, 0.01, 1), 0.06, s.bump(m, 0.6, 0.05), Emission_Color=e, Emission_Strength=st)

@cached
def water(col=0x0a2230):
    s = NT("lxWater"); w = s.n("ShaderNodeMapping"); w.name = "Flow"; w.inputs["Scale"].default_value = (0.5, 1.0, 1.0); s.l(s.world(), w.inputs[0])
    a = s.noise(w.outputs[0], 0.35, 3, 0.5, 0.6); b = s.noise(w.outputs[0], 1.7, 4, 0.55, 0.4); c = s.noise(w.outputs[0], 7.0, 2)
    h = s.math("ADD", a, s.math("ADD", s.math("MULTIPLY", b, 0.22), s.math("MULTIPLY", c, 0.03)))
    return s.out(hexc(col), 0.045, s.bump(h, 0.42, 0.5), Specular_IOR_Level=0.9)

@cached
def cloth(c, scale=70.0):
    s = NT("lxCloth"); v = s.tc.outputs["Object"]; w = s.n("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale; s.l(v, w.inputs["Vector"])
    w2 = s.n("ShaderNodeTexWave", bands_direction="Z"); w2.inputs["Scale"].default_value = scale; s.l(v, w2.inputs["Vector"])
    f = s.noise(v, 5, 5); col = s.mix(1.0, hexc(c), s.ramp(f, [(0.3, (0.72, 0.72, 0.78, 1)), (0.7, (1.1, 1.1, 1.1, 1))]), "MULTIPLY")
    h = s.math("ADD", s.math("MULTIPLY", s.math("ADD", w.outputs["Fac"], w2.outputs["Fac"]), 0.3), f)
    return s.out(col, 0.85, s.bump(h, 0.35, 0.012), Sheen_Weight=0.5, Sheen_Roughness=0.4)

@cached
def skin(c):
    s = NT("lxSkin"); f = s.noise(s.tc.outputs["Object"], 45, 3)
    return s.out(hexc(c), 0.42, s.bump(f, 0.06, 0.004), Subsurface_Weight=0.35, Subsurface_Radius=(0.16, 0.08, 0.05), Subsurface_Scale=0.5, Coat_Weight=0.12, Coat_Roughness=0.3)

@cached
def hair(c):
    s = NT("lxHair"); g = s.noise(s.map((26, 26, 3)), 1.0, 6, 0.6, 0.4)
    return s.out(s.mix(1.0, hexc(c), s.ramp(g, [(0.3, (0.55, 0.5, 0.45, 1)), (0.7, (1.35, 1.25, 1.1, 1))]), "MULTIPLY"), 0.45, s.bump(g, 0.7, 0.02), Coat_Weight=0.15)

@cached
def metal(c=0x1b1c20, rough=0.38, rust=0.0):
    s = NT("lxMetal"); a = s.noise(s.tc.outputs["Object"], 6, 7, 0.65); col = hexc(c); r = s.math("MULTIPLY_ADD", a, 0.3, rough - 0.15)
    if rust: k = s.ramp(a, [(0.62 - rust * 0.3, BLK), (0.72 - rust * 0.3, WHT)]); col = s.mix(k, col, hexc(0x6a3216)); r = s.mix(k, r, (0.85,) * 3 + (1,))
    return s.out(col, r, s.bump(a, 0.25, 0.01), Metallic=0.8 if not rust else 0.35)

@cached
def orange_mat():
    s = NT("lxOrange"); v = s.tc.outputs["Object"]; vo = s.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60; s.l(v, vo.inputs["Vector"]); a = s.noise(v, 5, 4)
    return s.out(s.ramp(a, [(0.3, hexc(0xe06a08)), (0.7, hexc(0xff9a1c))]), 0.34, s.bump(vo.outputs["Distance"], 0.45, 0.006), Subsurface_Weight=0.25, Subsurface_Radius=(0.1, 0.04, 0.01), Subsurface_Scale=0.3, Coat_Weight=0.3)

@cached
def leaf(c1=0x23381a, c2=0x6d8a35):
    s = NT("lxLeaf"); r = s.n("ShaderNodeObjectInfo").outputs["Random"]; n = s.noise(s.world(), 1.5, 3)
    return s.out(s.ramp(s.math("MULTIPLY_ADD", r, 0.4, s.math("MULTIPLY", n, 0.6)), [(0.25, hexc(c1)), (0.7, hexc(c2))]), 0.4, Transmission_Weight=0.12)

@cached
def windows_mat(c, seed=0):
    """tower facade: random lit windows"""
    s = NT("lxTower"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.world(), sp.inputs[0]); xy = s.math("ADD", s.math("ADD", sp.outputs["X"], sp.outputs["Y"]), 1000.0)
    a, b = s.math("MULTIPLY", xy, 0.62), s.math("MULTIPLY", sp.outputs["Z"], 0.42)
    cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("FLOOR", a), cb.inputs[0]); s.l(s.math("FLOOR", b), cb.inputs[1]); cb.inputs[2].default_value = seed
    wn = s.n("ShaderNodeTexWhiteNoise"); s.l(cb.outputs[0], wn.inputs[0]); r = wn.outputs["Value"]
    w = s.math("MULTIPLY", s.math("GREATER_THAN", s.math("FRACT", a), 0.3), s.math("GREATER_THAN", s.math("FRACT", b), 0.35))
    on = s.math("MULTIPLY", w, s.math("GREATER_THAN", r, 0.58))
    return s.out(s.mix(w, hexc(c), (0.03, 0.04, 0.07, 1)), 0.35, Emission_Color=s.ramp(r, [(0.58, hexc(0xff9a45)), (0.8, hexc(0xffd79a)), (1.0, hexc(0xbfd8ff))]), Emission_Strength=s.math("MULTIPLY", on, 2.6))

def lux_pip():
    """Pip and extras pick up real cloth / skin / hair instead of flat toon + black outline"""
    def t(name, color, flat=0.5, rough=0.6):
        k = ("lx", name)
        if k in _L: return _L[k]
        r, g, b = [int(round(255 * (c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))) for c in color[:3]]; hx = (max(0, min(255, r)) << 16) | (max(0, min(255, g)) << 8) | max(0, min(255, b)); n = name.lower()
        m = skin(hx) if any(q in n for q in ("skin", "cheek")) else hair(hx) if any(q in n for q in ("hair", "mst", "brd")) else cloth(hx) if any(q in n for q in ("shirt", "hat", "beret", "cap", "vest", "tie", "apr", "band", "bow")) else None
        if m is None: s = NT("lx_" + name); m = s.out(color, rough)
        _L[k] = m; return m
    for mod in (_pip, _cast): mod.toon = t; mod.add_outline = lambda ob, thick=0.03: ob
    import core
    core.add_outline = lambda ob, thick=0.03: ob
    _cast._M.clear()

def dusk_world(strength=1.0):
    w = bpy.data.worlds.new("dusk"); bpy.context.scene.world = w; t = w.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements
    st = [(0.0, 0x4a3350), (0.02, 0xf08a4a), (0.09, 0xd8687a), (0.22, 0x7a4a86), (0.45, 0x2c2f66), (1.0, 0x0d1536)]
    e[0].position, e[0].color = st[0][0], hexc(st[0][1]); e[1].position, e[1].color = st[-1][0], hexc(st[-1][1])
    for p, c in st[1:-1]: e.new(p).color = hexc(c)
    L(sp.outputs["Z"], r.inputs[0])
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 9.0); L(tc.outputs["Generated"], mp.inputs[0])
    cl = N("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 1.7; cl.inputs["Detail"].default_value = 8; cl.inputs["Roughness"].default_value = 0.6; L(mp.outputs[0], cl.inputs["Vector"])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (0.75, 0.75, 0.75, 1); L(cl.outputs["Fac"], cr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(cr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexc(0xf0907e)
    bg = N("ShaderNodeBackground"); bg.inputs[1].default_value = strength; L(mx.outputs[2], bg.inputs[0]); o = N("ShaderNodeOutputWorld"); L(bg.outputs[0], o.inputs[0])
    return w

def haze_all(skip=()):
    """aerial perspective on every material (distance fog for camera + reflection rays), thicker near the water"""
    for m in bpy.data.materials:
        t = m.node_tree
        if t is None or m.name in skip or t.nodes.get("HZ"): continue
        o = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if o is None or not o.inputs[0].links: continue
        src = o.inputs[0].links[0].from_socket; N, L = t.nodes.new, t.links.new
        lp = N("ShaderNodeLightPath"); mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = HAZE["near"]; mr.inputs[2].default_value = HAZE["far"]; mr.inputs[4].default_value = HAZE["maxf"]
        cd = N("ShaderNodeCameraData"); L(cd.outputs["View Distance"], mr.inputs[0]); ml = N("ShaderNodeMath"); ml.operation = "MULTIPLY"; L(mr.outputs[0], ml.inputs[0]); L(lp.outputs["Is Camera Ray"], ml.inputs[1])
        em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*HAZE["col"], 1); mx = N("ShaderNodeMixShader"); mx.name = "HZ"
        L(ml.outputs[0], mx.inputs[0]); L(src, mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])

def bloom(img, thr=0.72, amt=0.55):
    """emissive bloom + gentle vignette on a BGR uint8 frame"""
    import cv2, numpy as np
    f = img.astype(np.float32) / 255; h, w = f.shape[:2]; sm = cv2.resize(f, (w // 4, h // 4), interpolation=cv2.INTER_AREA); lum = sm.max(2, keepdims=True); hi = sm * np.clip((lum - thr) / (1 - thr), 0, 1) ** 1.5; g = 0; q = w // 4
    for s, k in ((q / 110, 0.5), (q / 36, 0.32), (q / 12, 0.25)): g = g + k * cv2.GaussianBlur(hi, (0, 0), s)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); out = 1 - (1 - np.clip(f, 0, 1)) * (1 - np.clip(g * amt * 1.6, 0, 1)); y, x = np.ogrid[0:h, 0:w]; r = ((x / w - .5) ** 2 + (y / h - .5) ** 2).astype(np.float32) * 2
    return (np.clip(out * (1 - 0.42 * r[..., None] ** 1.3), 0, 1) * 255).astype(np.uint8)

def hero_hoodie(p, c=0x2f55d8, scarf=None):
    """replaces Pip's plain capsule details with a modelled hoodie: hood folds, drawstrings, zip, kangaroo pocket, ribbed hem + cuffs, sneakers"""
    sp = p.spine
    for o in list(sp.children):
        if o.name.split(".")[0] in ("zip", "pocket", "hood", "collar"): o.hide_render = True; o["perm_hidden"] = 1
    m = cloth(c); r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255; dk = cloth((int(r * .62) << 16) | (int(g * .62) << 8) | int(b * .7)); w = cloth(0xe9e4d8, 90.0); mt = metal(0xc8c8cc, 0.25)
    rr = 0.29; surf = lambda x, z, o=0.0: Vector((x, -math.sqrt(max(1e-4, (rr + o) ** 2 - x * x - max(0, z - .43) ** 2 - max(0, .13 - z) ** 2)), z))
    tube("hoodRoll", [Vector((0.235 * math.sin(a), 0.03 - 0.235 * math.cos(a) * (0.9 if math.cos(a) > 0 else 1.25), 0.565 + 0.075 * (1 - math.cos(a)) / 2)) for a in [2 * math.pi * i / 24 for i in range(25)]], 0.062, m, sp)
    h = sphere("hoodBag", 0.2, m, sp, loc=(0, 0.25, 0.5), scale=(1.15, 0.62, 1.05), seg=32, ring=16); h.rotation_euler = (0.35, 0, 0)
    tube("zipTape", [surf(0, z, 0.002) for z in [0.0 + .05 * i for i in range(11)]], 0.013, dk, sp)
    for i in range(26): box("zt", (0.022, 0.012, 0.006), mt, sp, loc=surf(0, 0.0 + i * 0.019, 0.012))
    box("zpull", (0.022, 0.012, 0.05), mt, sp, loc=surf(0, 0.455, 0.022), bevel=0.004)
    for s in (-1, 1):
        tube("string", [surf(s * .075, .52, .035), surf(s * .085, .45, .03), surf(s * .078, .37, .022), surf(s * .088, .31, .02)], 0.0105, w, sp); cyl("aglet", 0.012, 0.04, mt, sp, loc=surf(s * .088, .295, .02), seg=10)
        pk = [(0.03, 0.02), (0.205, 0.02), (0.205, 0.09), (0.12, 0.2), (0.03, 0.2)]; tube("pseam", [surf(s * x, z, .006) for x, z in pk + pk[:1]], 0.007, dk, sp, smooth_pts=False)
        i = 0 if s < 0 else 1; sh, el, hand = p.arms[i]
        cyl("sleeve", 0.075, 0.26, m, sh, loc=(0, 0, -0.10), r2=0.105, seg=24); sphere("shcap", 0.103, m, sh, loc=(0, 0, 0.015), seg=24, ring=12); torus("cuff", 0.066, 0.02, dk, sh, loc=(0, 0, -0.225), seg=24, rseg=10)
        hip, kn = p.legs[i]; sm = NT("shoe%d" % c).out(hexc(0xd23b2e), 0.45, Coat_Weight=0.2) if "shoe%d" % c not in bpy.data.materials else bpy.data.materials["shoe%d" % c]
        sphere("shoe", 0.098, sm, kn, loc=(0, -0.055, -0.345), scale=(0.85, 1.45, 0.72), seg=24, ring=14); sphere("sole", 0.102, w, kn, loc=(0, -0.055, -0.378), scale=(0.88, 1.47, 0.36), seg=24, ring=12)
    for k in range(3): torus("hem", 0.262 - .018 * k, 0.028, dk, sp, loc=(0, 0, 0.028 - 0.04 * k), seg=40, rseg=10)
    for e_ in p.eyes: sphere("shine2", 1, emis("sh2", (1, 1, 1, 1), 1.5), e_[2], loc=(-0.02, -0.028, -0.035), scale=(0.009, 0.006, 0.009), seg=8, ring=6)

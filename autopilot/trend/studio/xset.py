"""Christmas Eve world: one snowy street (houses, plaza, parked sleigh), a fireplace room, and the sky above the clouds."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import lux; from lux import *
from core import *
V = Vector
def flat(c, rough=.5, **k):
    n = "fl%06x" % c
    return bpy.data.materials.get(n) or NT(n).out(hexc(c), rough, **k)
def glowm(c, st, sample=False):
    n = "gl%06x_%g" % (c, st)
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = NT(n).out((0, 0, 0, 1), .4, Emission_Color=hexc(c), Emission_Strength=st)
    if not sample: m.cycles.emission_sampling = "NONE"
    return m

# ------------------------------------------------------------------ materials
@cached
def snow():
    s = NT("xSnow"); w = s.world(); a = s.noise(w, .55, 6); b = s.noise(w, 5.5, 6, .62); c = s.noise(w, 60, 2, .7)
    col = s.ramp(s.math("MULTIPLY_ADD", b, .45, s.math("MULTIPLY", a, .55)), [(.3, hexc(0xa9bfe4)), (.55, hexc(0xe3ebfa)), (.75, hexc(0xffffff))])
    rough = s.ramp(c, [(.60, (.62,) * 3 + (1,)), (.70, (.12,) * 3 + (1,))])
    h = s.math("ADD", s.math("MULTIPLY", b, .8), s.math("MULTIPLY", c, .16))
    return s.out(col, rough, s.bump(h, .55, .07))
@cached
def packed():
    """plaza: trodden icy cobbles showing through snow"""
    s = NT("xPacked"); w = s.world(); vo = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = 3.0; s.l(w, vo.inputs["Vector"])
    vc = s.n("ShaderNodeTexVoronoi"); vc.inputs["Scale"].default_value = 3.0; s.l(w, vc.inputs["Vector"]); a = s.noise(w, .8, 7, .6, .5); b = s.noise(w, 9, 5)
    edge = s.ramp(vo.outputs["Distance"], [(.02, BLK), (.09, WHT)]); k = s.ramp(s.math("MULTIPLY_ADD", b, .3, s.math("MULTIPLY", a, .8)), [(.42, BLK), (.53, WHT)])
    st = s.mix(edge, hexc(0x22252f), s.mix(vc.outputs["Color"], hexc(0x4b4a58), hexc(0x7d7884))); col = s.mix(k, st, s.ramp(b, [(.3, hexc(0xb4c6e8)), (.7, hexc(0xf6f9ff))]))
    rough = s.mix(k, s.ramp(b, [(.35, (.07,) * 3 + (1,)), (.65, (.4,) * 3 + (1,))]), (.6,) * 3 + (1,))
    h = s.math("ADD", s.math("MULTIPLY", edge, .5), s.math("ADD", s.math("MULTIPLY", k, .7), s.math("MULTIPLY", b, .3)))
    return s.out(col, rough, s.bump(h, .8, .05))
@cached
def brick(c1=0x5a2f24, c2=0x8a4c38):
    s = NT("lxBrick"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.world(), sp.inputs[0]); cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("ADD", sp.outputs["X"], sp.outputs["Y"]), cb.inputs[0]); s.l(sp.outputs["Z"], cb.inputs[1])
    b = s.n("ShaderNodeTexBrick"); s.l(cb.outputs[0], b.inputs["Vector"]); b.inputs["Scale"].default_value = 3.2; b.inputs["Mortar Size"].default_value = 0.018; b.inputs["Mortar Smooth"].default_value = 0.4; b.inputs["Color1"].default_value = hexc(c1); b.inputs["Color2"].default_value = hexc(c2); b.inputs["Mortar"].default_value = hexc(0x3c332d)
    n = s.noise(s.world(), 9, 6); col = s.mix(1.0, b.outputs["Color"], s.ramp(n, [(0.3, (.6, .58, .58, 1)), (.7, (1.2, 1.15, 1.1, 1))]), "MULTIPLY")
    return s.out(col, 0.85, s.bump(s.math("SUBTRACT", s.math("MULTIPLY", n, 0.5), s.math("MULTIPLY", b.outputs["Fac"], 1.4)), 0.8, 0.03))

@cached
def siding(c):
    s = NT("xSide"); v = s.map((1.1, 1.1, 14)); g = s.noise(v, 1.6, 7, .6, .6); f = s.noise(s.world(), 3.0, 6, .65); r = s.n("ShaderNodeObjectInfo").outputs["Random"]
    base = s.mix(1.0, hexc(c), s.ramp(g, [(.3, (.62, .6, .62, 1)), (.7, (1.2, 1.15, 1.1, 1))]), "MULTIPLY"); base = s.mix(1.0, base, s.ramp(r, [(0, (.8, .8, .82, 1)), (1, (1.12, 1.1, 1.08, 1))]), "MULTIPLY")
    k = s.ramp(f, [(.62, BLK), (.66, WHT)]); col = s.mix(k, base, s.ramp(g, [(.3, hexc(0x4e3a2c)), (.7, hexc(0x8f735a))]))
    return s.out(col, s.mix(k, (.42,) * 3 + (1,), (.85,) * 3 + (1,)), s.bump(s.math("SUBTRACT", g, s.math("MULTIPLY", k, .5)), .6, .02))
@cached
def shingles():
    s = NT("xShing"); s2 = s.noise(s.world(), 4, 5); return s.out(s.ramp(s2, [(.3, hexc(0x2a2430)), (.7, hexc(0x5a4a55))]), .7, s.bump(s2, .6, .04))
@cached
def ice():
    s = NT("xIce"); return s.out(hexc(0xcfe6ff), .08, None, Specular_IOR_Level=.9, Emission_Color=hexc(0x6fa8ff), Emission_Strength=.18, Coat_Weight=.6)
@cached
def carpaint(c, chip=.0):
    """sleigh lacquer: clearcoat, fine scratches in roughness, chips down to primer"""
    s = NT("xPaint"); v = s.tc.outputs["Object"]; a = s.noise(v, 5, 7, .68); b = s.noise(s.map((40, 3, 40)), 1, 4)
    k = s.ramp(a, [(.70 - chip, BLK), (.72 - chip, WHT)]); col = s.mix(k, s.mix(1.0, hexc(c), s.ramp(a, [(.3, (.78, .74, .76, 1)), (.7, (1.12, 1.1, 1.1, 1))]), "MULTIPLY"), hexc(0x8a7a6a))
    return s.out(col, s.math("MULTIPLY_ADD", b, .35, .14), s.bump(s.math("SUBTRACT", s.math("MULTIPLY", b, .08), s.math("MULTIPLY", k, .4)), .4, .01), Coat_Weight=.8, Coat_Roughness=.08)
@cached
def needles():
    s = NT("xNeed"); n = s.noise(s.tc.outputs["Object"], 9, 6, .7); r = s.n("ShaderNodeObjectInfo").outputs["Random"]
    return s.out(s.ramp(s.math("MULTIPLY_ADD", r, .25, s.math("MULTIPLY", n, .8)), [(.3, hexc(0x0f2a24)), (.75, hexc(0x3d6d4a))]), .7, s.bump(n, 1.0, .08))
@cached
def winmat():
    s = NT("xWin"); n = s.noise(s.world(), 1.8, 3); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["Generated"], sp.inputs[0])
    c = s.ramp(s.math("MULTIPLY_ADD", n, .6, s.math("MULTIPLY", sp.outputs["Z"], .4)), [(.2, hexc(0xb8481a)), (.5, hexc(0xffa443)), (.8, hexc(0xffe0a0))])
    m = s.out((.02, .012, .01, 1), .08, None, Emission_Color=c, Emission_Strength=4.2); m.cycles.emission_sampling = "NONE"; return m

# ------------------------------------------------------------------ sky
def night(strength=1.0, aurora=1.0, stars=1.0):
    w = bpy.data.worlds.new("night"); bpy.context.scene.world = w; t = w.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    def M(op, a, b=0.0, c=None):
        x = N("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L(v, x.inputs[i])
        return x.outputs[0]
    def R(f, st):
        r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = st[0]; e[1].position, e[1].color = st[-1]
        for p, c in st[1:-1]: e.new(p).color = c
        L(f, r.inputs[0]); return r.outputs[0]
    def X(f, a, b, bl="MIX"):
        m = N("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = bl
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)): m.inputs[i].default_value = v
            else: L(v, m.inputs[i])
        return m.outputs[2]
    tc = N("ShaderNodeTexCoord"); G = tc.outputs["Generated"]; sp = N("ShaderNodeSeparateXYZ"); L(G, sp.inputs[0]); z = sp.outputs["Z"]
    sky = R(z, [(0, hexc(0x5b6aa8)), (.06, hexc(0x55639f)), (.2, hexc(0x33458c)), (.45, hexc(0x1c2c6b)), (1, hexc(0x101a48))])
    vo = N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 95; L(G, vo.inputs["Vector"]); sc = N("ShaderNodeSeparateColor"); L(vo.outputs["Color"], sc.inputs[0])
    st = M("MULTIPLY", M("LESS_THAN", vo.outputs["Distance"], M("MULTIPLY_ADD", M("POWER", sc.outputs[0], 6), .11, .035)), M("MULTIPLY", M("POWER", sc.outputs[1], 3), 2.6 * stars)); st = M("MULTIPLY", st, M("GREATER_THAN", z, .05))
    # aurora curtains: vertical streaks hung on two warped bands
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, .12); L(G, mp.inputs[0]); n1 = N("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 22; n1.inputs["Detail"].default_value = 4; L(mp.outputs[0], n1.inputs["Vector"])
    mp2 = N("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1, 1, .0); L(G, mp2.inputs[0]); n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.6; n2.inputs["Detail"].default_value = 3; n2.inputs["Distortion"].default_value = .8; L(mp2.outputs[0], n2.inputs["Vector"])
    au = None
    for base, wid, k in ((.10, .34, 1.0), (.33, .30, .55)):
        d = M("DIVIDE", M("SUBTRACT", z, M("MULTIPLY_ADD", n2.outputs["Fac"], .38, base - .06)), wid); cur = M("MULTIPLY", R(d, [(0, BLK), (.05, WHT), (.3, (.42,) * 3 + (1,)), (1, BLK)]), k); au = cur if au is None else M("ADD", au, cur)
    au = M("MULTIPLY", au, M("POWER", n1.outputs["Fac"], 1.5)); acol = R(z, [(.05, hexc(0x3dffb0)), (.33, hexc(0x36d6c4)), (.62, hexc(0x8f62ff))])
    full = X(1.0, sky, X(1.0, acol, au, "MULTIPLY"), "ADD") if aurora else sky
    fin = X(1.0, full, st, "ADD"); lp = N("ShaderNodeLightPath"); bg = N("ShaderNodeBackground"); L(X(lp.outputs["Is Camera Ray"], full, fin), bg.inputs[0]); bg.inputs[1].default_value = strength; o = N("ShaderNodeOutputWorld"); L(bg.outputs[0], o.inputs[0])
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    # tame the aurora amount
    return w
def moon(loc=(-60, 300, 150), r=17):
    s = NT("xMoon"); a = s.noise(s.tc.outputs["Object"], .09 * 17 / r, 6, .6, .4); m = s.out((0, 0, 0, 1), 1, None, Emission_Color=s.ramp(a, [(.4, hexc(0xb9b4c0)), (.6, hexc(0xfff6dc))]), Emission_Strength=1.9); m.cycles.emission_sampling = "NONE"
    o = sphere("moonS", r, m, loc=loc, seg=64, ring=32); o.visible_diffuse = o.visible_shadow = False; m["nohaze"] = 1; return o

# ------------------------------------------------------------------ props
def snowcap(name, L_, W_, th, parent, loc=(0, 0, 0), rot=(0, 0, 0), seed=0, nu=22, nv=12):
    """soft thick snow slab, rounded at the edges, lumpy, slightly overhanging"""
    P = []; 
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            u, v = 2 * i / nu - 1, 2 * j / nv - 1; e = (1 - abs(u) ** 7) * (1 - abs(v) ** 5); n = noise.noise(V((u * L_ * .7 + seed * 9, v * W_ * .9, seed))) * .4 + noise.noise(V((u * L_ * 2.2, v * W_ * 2.2 + seed * 3, 5))) * .14
            row.append(V((u * L_ / 2 * (1 + .012 * n), v * W_ / 2 + .05 * noise.noise(V((u * L_ * 1.6, seed, 2))), th * (1 + n) * max(0, e) ** .45 - .02)))
        P.append(row)
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in P]
    for i in range(nu):
        for j in range(nv): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    o = mesh_ob(name, bm, snow(), parent, loc); o.rotation_euler = rot; return o
def icicles(parent, a, b, n, seed=0, k=1.0):
    r = random.Random(seed); bm = bmesh.new(); a, b = V(a), V(b)
    for i in range(n):
        p = a.lerp(b, (i + r.random() * .8) / n); L_ = k * r.uniform(.06, .16) * (2.4 if r.random() < .22 else 1); q = .014 + L_ * .09; ring = [bm.verts.new(p + V((q * math.cos(t), q * math.sin(t), 0))) for t in [math.pi * j / 3 for j in range(6)]]; mid = [bm.verts.new(p + V((q * .55 * math.cos(t), q * .55 * math.sin(t), -L_ * .5))) for t in [math.pi * j / 3 for j in range(6)]]; tip = bm.verts.new(p + V((0, 0, -L_)))
        for j in range(6): bm.faces.new((ring[j], mid[j], mid[(j + 1) % 6], ring[(j + 1) % 6])); bm.faces.new((mid[j], tip, mid[(j + 1) % 6]))
    mesh_ob("icic", bm, ice(), parent)
LC = [0xff4a3a, 0xffc24a, 0x49e07a, 0x4aa8ff, 0xff6ad0]
def bulbs(parent, pts, st=9.0, r=.034, k0=0):
    tube("wire", pts, .008, flat(0x101612, .6), parent, res=1, smooth_pts=False)
    for i, p in enumerate(pts):
        m = glowm(LC[(i + k0) % 5], st); o = sphere("bulb", r, m, parent, loc=V(p) + V((0, 0, -.045)), scale=(1, 1, 1.45), seg=8, ring=6); o.visible_shadow = False
def window(parent, loc, w=.8, h=.95, rz=0, shut=None, seed=0):
    g = empty("win", loc, parent); g.rotation_euler = (0, 0, rz); f = siding(0xe9e2d2)
    box("wglow", (w, .02, h), winmat(), g, loc=(0, .05, 0)); 
    for s in (-1, 1): box("wfr", (.075, .13, h + .14), f, g, loc=(s * (w / 2 + .02), -.02, 0), bevel=.012); box("wfr", (w + .2, .13, .075), f, g, loc=(0, -.02, s * (h / 2 + .02)), bevel=.012)
    box("wmu", (.034, .05, h), f, g, loc=(0, .0, 0)); [box("wmu", (w, .05, .034), f, g, loc=(0, .0, z)) for z in (-h / 6, h / 6)]
    box("wsill", (w + .3, .24, .06), f, g, loc=(0, -.07, -h / 2 - .07), bevel=.015); snowcap("wsnow", w + .24, .22, .09, g, (0, -.08, -h / 2 - .045), seed=seed, nu=10, nv=6); snowcap("wsnow", w + .12, .1, .06, g, (0, -.05, h / 2 + .05), seed=seed + 1, nu=10, nv=5)
    if shut:
        for s in (-1, 1):
            q = empty("sh", (s * (w / 2 + .27), -.05, 0), g); [box("slat", (.36, .045, h / 8 - .012), siding(shut), q, loc=(0, 0, -h / 2 + (k + .5) * h / 8), rot=(.3, 0, 0), bevel=.008) for k in range(8)]; [box("slf", (.045, .07, h), siding(shut), q, loc=(x, 0, 0)) for x in (-.19, .19)]
def wreath(parent, loc, r=.24):
    g = empty("wreath", loc, parent); rr = random.Random(4)
    for k in range(46): a = k * 2.4; o = sphere("wl", .06, needles(), g, loc=(r * math.cos(a), rr.uniform(-.05, .02), r * math.sin(a)), scale=(.5, .5, 1.5), seg=8, ring=6); o.rotation_euler = (rr.uniform(-.6, .6), -a + rr.uniform(-.7, .7), 0)
    for k in range(9): a = k * .7; sphere("wb", .028, flat(0xd8261e, .2), g, loc=(r * math.cos(a), -.08, r * math.sin(a)), seg=10, ring=8)
    for s in (-1, 1): o = sphere("wbow", .09, cloth(0xc81f28), g, loc=(s * .08, -.09, -r), scale=(1.1, .4, .7), seg=16, ring=10); o.rotation_euler = (0, s * .4, 0)
def house(loc, yaw=0, w=4.2, d=5.0, h=2.7, c=0x9a3b34, trim=0xe9e2d2, seed=1, shut=0x2d5a50, lights=True, pitch=.95, door=True):
    """gable faces local -Y. boards, corner posts, recessed windows, door, brick chimney, thick snow, icicles, string lights"""
    r = random.Random(seed); g = empty("house", loc); g.rotation_euler = (0, 0, yaw); m = siding(c); tr = siding(trim); rh = w / 2 * pitch
    box("core", (w - .08, d - .08, h), flat(0x2a2024, .9), g, loc=(0, 0, h / 2)); box("plinth", (w + .16, d + .16, .42), stone(0x3a3844, 0x8a8490, 1.6), g, loc=(0, 0, .2), bevel=.04)
    n = int((h - .4) / .2)
    for k in range(n):
        z = .5 + k * .2
        for sy in (-1, 1): box("bd", (w, .05, .19), m, g, loc=(0, sy * d / 2, z), rot=(sy * -.09, 0, 0), bevel=.008)
        for sx in (-1, 1): box("bd", (.05, d, .19), m, g, loc=(sx * w / 2, 0, z), rot=(0, sx * .09, 0), bevel=.008)
    for k in range(int(rh / .2)):
        ww = w * (1 - (k + .75) * .2 / rh)
        if ww > .1: [box("bd", (ww, .05, .19), m, g, loc=(0, sy * d / 2, h + .1 + k * .2), rot=(sy * -.09, 0, 0), bevel=.008) for sy in (-1, 1)]
    bm = bmesh.new(); q = [bm.verts.new((x, y, z)) for y in (-d / 2 + .04, d / 2 - .04) for x, z in ((-w / 2, h), (w / 2, h), (0, h + rh))]; bm.faces.new((q[0], q[1], q[2])); bm.faces.new((q[5], q[4], q[3])); mesh_ob("gab", bm, flat(0x2a2024, .9), g, smooth=False)
    for sx in (-1, 1):
        for sy in (-1, 1): box("post", (.16, .16, h - .1), tr, g, loc=(sx * w / 2, sy * d / 2, h / 2 + .1), bevel=.015)
    a = math.atan2(rh, w / 2); sl = math.hypot(rh, w / 2) + .42
    for sx in (-1, 1):
        e = empty("slope", (sx * (w / 4 + .12), 0, h + rh / 2 - .12 * pitch * 1.0 + .1), g); e.rotation_euler = (0, sx * a, 0)
        box("roof", (sl, d + .7, .1), shingles(), e, bevel=.02); snowcap("rsnow", sl + .06, d + .82, .2 + .06 * r.random(), e, (0, 0, .05), seed=seed * 3 + sx, nu=16, nv=26); icicles(e, (sx * (sl / 2), -d / 2 - .3, -.04), (sx * (sl / 2), d / 2 + .3, -.04), 26, seed)
        for y in (-d / 2 - .33, d / 2 + .33): box("barge", (sl, .07, .2), tr, e, loc=(0, y, -.03), bevel=.012)
    snowcap("ridge", .5, d + .8, .16, g, (0, 0, h + rh + .16), seed=seed, nu=8, nv=26)
    if lights:
        P = lambda u: V(((abs(u) * -1 if u < 0 else u) * (w / 2 + .32), -d / 2 - .4, h + rh * (1 - abs(u)) - .22 - .3 * abs(u))); bulbs(g, [P(-1 + k / 11) for k in range(23)], k0=seed)
    # chimney
    cx, cy = w * .24, .3; ct = h + rh + .55; box("chim", (.86, .86, ct - h), brick(0x6a3428, 0xa05a44), g, loc=(cx, cy, (ct + h) / 2), bevel=.02); box("chl", (1.04, 1.04, .15), stone(0x4a4650, 0x9a929a, 2), g, loc=(cx, cy, ct), bevel=.03); box("chin", (.6, .6, .06), flat(0x0b090c, .9), g, loc=(cx, cy, ct + .06))
    for dx, dy, L1, W1 in ((0, .43, 1.06, .22), (0, -.43, 1.06, .22), (.43, 0, .22, .8), (-.43, 0, .22, .8)): snowcap("chs", L1, W1, .13, g, (cx + dx, cy + dy, ct + .06), seed=seed + dx, nu=10, nv=6)
    y = -d / 2 - .03
    if door:
        dx = -w * .22; box("dfr", (1.12, .14, 2.05), tr, g, loc=(dx, y, 1.3), bevel=.02); [box("dpl", (.215, .1, 1.86), siding(0x2f5d4c if c != 0x3d6a5c else 0x8a2f2c), g, loc=(dx - .33 + k * .22, y - .05, 1.27), bevel=.012) for k in range(4)]; sphere("knob", .04, metal(0xd8a63a, .25), g, loc=(dx + .33, y - .14, 1.2), seg=14, ring=10); wreath(g, (dx, y - .15, 1.65)); box("step", (1.4, .7, .24), stone(0x4a4650, 0x9a929a, 2), g, loc=(dx, y - .35, .12), bevel=.03); snowcap("sts", 1.36, .3, .06, g, (dx, y - .55, .23), seed=seed, nu=8, nv=5); window(g, (w * .22, y, 1.62), .95, 1.05, 0, shut, seed)
    window(g, (0, y, h + rh * .3), .62, .66, 0, None, seed + 5)
    for yy in (-d * .25, d * .22):
        for sx in (-1, 1): window(g, (sx * (w / 2 + .03), yy, 1.62), .85, 1.0, sx * math.pi / 2, shut, seed + 7)
    g["ct"] = ct; g["cx"] = cx; g["cy"] = cy; return g
def pine(loc, H=4.5, seed=1, lit=False):
    r = random.Random(seed); g = empty("pine", loc); cyl("trk", H * .035, H * .3, planks(0x2a1a12, 0x5d4230, False, 2), g, loc=(0, 0, H * .12), seg=12); T = 7
    for k in range(T):
        u = k / T; R_ = H * .27 * (1 - u) ** .85 + .06; z0 = H * (.16 + .78 * u); hh = H * .24 * (1 - .4 * u); N = 26
        for which in (0, 1):
            bm = bmesh.new(); top = bm.verts.new((0, 0, z0 + hh)); rows = []
            for j in (1, 2, 3):
                row = []
                for i in range(N):
                    a = 2 * math.pi * i / N + k; q = j / 3; spk = (1.0 if i % 2 else .72) + .12 * noise.noise(V((a * 2, k * 3 + seed, 0))); rr = R_ * q * (1 if j < 3 else spk) * (1 if not which else .93 * (.94 if i % 2 else .8)); row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z0 + hh * (1 - q ** .8) - .12 * R_ * q * q + (.055 * (1.2 - q) + .02 if which else 0))))
                rows.append(row)
            for i in range(N):
                bm.faces.new((top, rows[0][i], rows[0][(i + 1) % N]))
                for a_, b_ in ((0, 1), (1, 2)):
                    if which and b_ == 2 and noise.noise(V((i * .9, k * 2.1, seed))) < -.05: continue
                    bm.faces.new((rows[a_][i], rows[b_][i], rows[b_][(i + 1) % N], rows[a_][(i + 1) % N]))
            mesh_ob("tier" if not which else "tsnow", bm, needles() if not which else snow(), g)
        if lit and k < T - 1:
            for i in range(9 - k): a = i * 2 * math.pi / (9 - k) + k * .5; o = sphere("bulb", .045, glowm(LC[(i + k) % 5], 10), g, loc=(R_ * .93 * math.cos(a), R_ * .93 * math.sin(a), z0 - .03), seg=8, ring=6); o.visible_shadow = False
    if lit: star(g, (0, 0, H * 1.09), .26)
    return g
def star(parent, loc, r):
    bm = bmesh.new(); f = bm.verts.new((0, -r * .3, 0)); b = bm.verts.new((0, r * .3, 0)); p = [bm.verts.new(((r if i % 2 == 0 else r * .42) * math.sin(i * math.pi / 5), 0, (r if i % 2 == 0 else r * .42) * math.cos(i * math.pi / 5))) for i in range(10)]
    for i in range(10): bm.faces.new((f, p[i], p[(i + 1) % 10])); bm.faces.new((b, p[(i + 1) % 10], p[i]))
    return mesh_ob("starT", bm, glowm(0xffd36a, 7), parent, loc, smooth=False)
def lamp(loc, power=150):
    g = empty("lampP", loc); m = metal(0x1c2422, .42); cyl("lb", .2, .4, m, g, loc=(0, 0, .2), r2=.1); cyl("lp", .055, 3.0, m, g, loc=(0, 0, 1.6)); torus("lr", .1, .035, m, g, loc=(0, 0, .55), seg=20, rseg=8); torus("lr", .09, .03, m, g, loc=(0, 0, 2.9), seg=20, rseg=8)
    for k in range(6): a = k * math.pi / 3; tube("lc", [V((.13 * math.cos(a), .13 * math.sin(a), 3.08)), V((.2 * math.cos(a), .2 * math.sin(a), 3.55))], .013, m, g, smooth_pts=False)
    b = cyl("lglass", .1, .4, glowm(0xffb45a, 11), g, loc=(0, 0, 3.31), r2=.16, seg=6); b.visible_shadow = False; cyl("lcap", .27, .2, m, g, loc=(0, 0, 3.66), r2=.05, seg=6); s = snowcap("lsn", .5, .5, .16, g, (0, 0, 3.66), seed=3, nu=8, nv=8); wreath(g, (0, -.1, 2.5), .17)
    light("POINT", V(loc) + V((0, 0, 3.3)), power, (1, .62, .3), .18, name="lampL"); return g
def gift(loc, s=(.4, .4, .34), c=0x2e7d5a, rb=0xf0c24a, rz=0, parent=None):
    g = empty("gift", loc, parent); g.rotation_euler = (0, 0, rz); box("gb", s, paper_(c), g, loc=(0, 0, s[2] / 2), bevel=.015); r = cloth(rb); box("gr", (s[0] * .17, s[1] * 1.02, s[2] * 1.02), r, g, loc=(0, 0, s[2] / 2), bevel=.004); box("gr", (s[0] * 1.02, s[1] * .17, s[2] * 1.02), r, g, loc=(0, 0, s[2] / 2), bevel=.004)
    for a in (-1, 1): torus("gbow", s[0] * .15, s[0] * .045, r, g, loc=(a * s[0] * .15, 0, s[2] + s[0] * .09), rot=(math.pi / 2, 0, 0), seg=18, rseg=8)
    return g
@cached
def paper_(c):
    s = NT("xWrap"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["Object"], sp.inputs[0]); q = s.math("ADD", sp.outputs["X"], s.math("ADD", sp.outputs["Z"], sp.outputs["Y"])); k = s.math("GREATER_THAN", s.math("FRACT", s.math("MULTIPLY", q, 7)), .72); n = s.noise(s.tc.outputs["Object"], 14, 3)
    return s.out(s.mix(k, hexc(c), hexc(0xf4ead4)), .33, s.bump(n, .25, .01), Coat_Weight=.3)
def sleigh(loc=(0, 0, 0), yaw=0, load=True):
    """faces local -Y. lacquered curved body, gold trim, sprung runners, tufted seat, sack of presents. seat top z=1.05"""
    g = empty("sleigh", loc); g.rotation_euler = (0, 0, yaw); red = carpaint(0xc01722, .03); gold = metal(0xe0a83a, .2); W2 = .82
    prof = [(1.25, .52), (1.42, 1.0), (1.38, 1.5), (1.2, 1.86), (1.02, 1.93), (.92, 1.72), (.82, 1.36), (.55, 1.14), (.1, 1.08), (-.45, 1.12), (-.85, 1.3), (-1.15, 1.62), (-1.4, 1.7), (-1.52, 1.52), (-1.42, 1.28), (-1.2, .86), (-.95, .52)]
    def smooth(p, n=6):
        out = []; N = len(p)
        for i in range(N):
            a, b, c, d = [V((0, *p[(i + k) % N])) for k in (-1, 0, 1, 2)]
            for j in range(n): t = j / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        return out
    S_ = smooth(prof)
    for s in (-1, 1):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p + V((s * W2, 0, 0))) for p in (S_ if s < 0 else S_[::-1])]); o = mesh_ob("sside", bm, red, g, smooth=False); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .08; so.offset = 0; bv = o.modifiers.new("b", "BEVEL"); bv.width = .02; bv.segments = 3; bv.limit_method = "ANGLE"
        tube("strim", [p + V((s * (W2 + .03), 0, 0)) for p in S_ + S_[:1]], .032, gold, g, res=2, smooth_pts=False)
        for k, (cy, cz, r0) in enumerate(((.85, 1.02, .2), (.2, .84, .15), (-.62, .9, .18))):       # scroll work
            tube("scr", [V((s * (W2 + .055), cy + r0 * (1 - t) * math.cos(9 * t), cz + r0 * (1 - t) * math.sin(9 * t))) for t in [i / 26 for i in range(24)]], .016, gold, g, res=1)
        run = [V((s * .72, 1.75, .13)), V((s * .72, 1.2, .07)), V((s * .72, 0, .06)), V((s * .72, -1.3, .07)), V((s * .72, -1.95, .22)), V((s * .72, -2.25, .6)), V((s * .72, -2.12, .92)), V((s * .72, -1.9, .88)), V((s * .72, -1.92, .7))]; tube("runner", run, .05, gold, g)
        for y in (-.9, .1, 1.05): tube("strut", [V((s * .72, y - .16, .08)), V((s * .74, y, .36)), V((s * .74, y + .05, .56))], .034, metal(0x2a2c33, .35), g)
    def skin_(name, pts, m, w=W2 * 2 - .02, th=.07):
        bm = bmesh.new(); a = [bm.verts.new((-w / 2, p.y, p.z)) for p in pts]; b = [bm.verts.new((w / 2, p.y, p.z)) for p in pts]
        for i in range(len(pts) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        o = mesh_ob(name, bm, m, g); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = th; return o
    skin_("sback", S_[0:26], red); skin_("sfront", S_[66:98], red); box("sfloor", (W2 * 2, 2.2, .08), planks(0x3a2216, 0x7a4e30, False, 1), g, loc=(0, .1, .56))
    cu = cloth(0x5a1420, 40.); box("seat", (1.5, .72, .3), cu, g, loc=(0, .78, .92), bevel=.1); box("sbk", (1.5, .2, .85), cu, g, loc=(0, 1.16, 1.38), rot=(-.12, 0, 0), bevel=.09)
    for x in (-.5, -.17, .17, .5):
        for z in (1.2, 1.5): sphere("btn", .03, gold, g, loc=(x, 1.035 - (z - 1.38) * -.12, z), seg=10, ring=8)
    for s in (-1, 1): cyl("slm", .07, .2, glowm(0xffc060, 14), g, loc=(s * .92, -1.18, 1.42), r2=.1, seg=8); cyl("slc", .13, .08, gold, g, loc=(s * .92, -1.18, 1.56), r2=.03, seg=8); cyl("slb", .1, .05, gold, g, loc=(s * .92, -1.18, 1.3), seg=8)
    if load:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.72)
        for v in bm.verts:
            n = noise.noise(v.co * 1.7) * .16 + noise.noise(v.co * 4.5) * .05; v.co *= 1 + n
            if v.co.z > .35: k = (v.co.z - .35); v.co.x *= 1 - .75 * k; v.co.y *= 1 - .75 * k; v.co.z += k * .5
        o = mesh_ob("sack", bm, cloth(0x7a5232, 22.), g, (0, 1.72, 1.5)); o.scale = (1.05, .72, 1.12); torus("sktie", .27, .035, flat(0xc9a56a, .9), g, loc=(0, 1.72, 2.36), seg=24, rseg=8)
        r = random.Random(3)
        for k, (x, y, z, s, c) in enumerate(((-.5, 1.6, 2.02, .4, 0x2e7d5a), (.48, 1.66, 2.0, .44, 0x2f62b8), (-.02, 1.6, 2.4, .36, 0xc83a4a), (.3, 1.8, 2.42, .3, 0xe0a030), (-.38, 1.9, 2.4, .3, 0x7a4ab0))): q = gift((x, y, z), (s, s, s * .85), c, [0xf0c24a, 0xf4ead4, 0xf0c24a, 0xc02030, 0xf4ead4][k], r.uniform(-.7, .7), g); q.rotation_euler = (r.uniform(-.35, .35), r.uniform(-.35, .35), r.uniform(-.7, .7))
    return g

# ------------------------------------------------------------------ the street
def gz(x, y):
    """ground height: flat trodden street, drifts by the houses, sleigh ruts"""
    k = ss(2.3, 4.2, abs(x)); n = noise.noise(V((x * .35, y * .35, 1))) * .5 + .5; z = k * (.16 + .34 * n) + .035 * noise.noise(V((x * 1.4, y * 1.4, 7))) + .012 * noise.noise(V((x * 6, y * 6, 3)))
    for rx in (-1.55, -.3): z -= .05 * math.exp(-((x - rx - .25 * math.sin(y * .18)) / .09) ** 2) * (1 - k)
    return z
def street(lamps=True, near=True, exposure=1.55, wide=0.0, key=1.0):
    """camera looks along +Y. houses both sides, big pine at the end, mountains, aurora, moon"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; night(.95); lux.HAZE.update(col=(.10, .15, .36), near=16., far=170., maxf=.72); moon((34, 300, 158), 15)
    s = light("SUN", (0, 0, 60), 3.4, (.62, .76, 1.0), 1.2, name="moonK"); s.rotation_euler = (math.radians(52), 0, math.radians(146))
    grid_mesh("ground", 13, 34, 150, 390, gz, packed(), loc=(0, 11, 0)); 
    for sx in (-1, 1): grid_mesh("bank", 60, 130, 60, 130, lambda x, y: .45 + 1.2 * ss(4, 30, abs(x)) * (noise.noise(V((x * .1, y * .1, sx))) + .7), snow(), loc=(sx * 36.4, 45, -.02))
    grid_mesh("far", 13, 60, 30, 100, gz, snow(), loc=(0, 57.9, 0))
    grid_mesh("bankS", 3.0, 34, 40, 200, lambda x, y: gz(x + 5.0, y + 11) + .03, snow(), loc=(5.0, 11, 0)); grid_mesh("bankS", 3.0, 34, 40, 200, lambda x, y: gz(x - 5.0, y + 11) + .03, snow(), loc=(-5.0, 11, 0))
    H = []; cols = [0x9a3b34, 0x3d6a5c, 0xc08a3a, 0x4a5f8a, 0x8a4a6a, 0x9a3b34, 0x3d6a5c, 0xc08a3a]
    for i in range(6):
        for sx in (-1, 1):
            if not near and i == 0: continue
            k = i * 2 + (sx > 0); y = 6.5 + i * 6.4 + (1.6 if sx > 0 else 0); H.append(house((sx * (5.6 + wide + .25 * (i % 2)), y, .12), -sx * -math.pi / 2 * -1 if False else (math.pi / 2 if sx > 0 else -math.pi / 2) * -1, w=4.3 + .5 * (k % 3), d=4.4, h=2.6 + .35 * (k % 2), c=cols[(k * 3 + i) % 8], seed=k + 1, shut=[0x2d5a50, 0x6a2a30, 0x2f3f6a][k % 3]))
    for x, y, h, k in ((-3.6, 2.4, 3.4, 1), (3.9, 3.2, 4.2, 2), (-8, 1, 6, 3), (9, 0, 6.5, 4), (3.7, 21, 4, 5), (-3.7, 16.5, 3.6, 6)): pine((x, y, .1), h, k)
    pine((.2, 47, 0), 13, 9, True); r = random.Random(8)
    for k in range(46): a = r.choice((-1, 1)); pine((a * r.uniform(12, 46), r.uniform(8, 95), .8), r.uniform(5, 10), 10 + k % 7)
    mountains()
    if lamps:
        for x, y in ((-2.75, 4.4), (2.75, 9.5), (-2.75, 16), (2.75, 23)): lamp((x, y, 0), 170)
    for y, z0 in ((8.0, 4.6), (14.5, 4.7), (21, 4.8), (28, 4.8)):
        n = 26; bulbs(None, [V((lerp(-4.2, 4.2, i / n), y, z0 - 1.0 * math.sin(math.pi * i / n))) for i in range(n + 1)], 11., .05, int(y))
    light("AREA", (-2.6, -2.8, 4.2), 120 * key, (1, .74, .48), 2.2, target=(0, 2, 1.0), name="keyW"); light("AREA", (3.5, -1.5, 3.0), 45 * key, (.5, .66, 1.), 2.5, target=(0, 2, 1), name="fillC")
    return H
def mountains(y=150, z=0):
    for q, (dy, h, sd) in enumerate(((0, 34, 1), (60, 62, 5))):
        def f(x, yy): r_ = 1 - abs(noise.noise(V((x * .022 + sd, yy * .03, sd)))) * 2.0; e = 1 - (abs(yy) / 45) ** 2; return max(0, e) * h * (max(0, r_) ** 1.5 * .75 + .3 + .16 * noise.noise(V((x * .09, yy * .09, sd))) + .06 * noise.noise(V((x * .3, yy * .3, sd))))
        s = NT("xMtn"); geo = s.n("ShaderNodeNewGeometry"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(geo.outputs["Normal"], sp.inputs[0]); n = s.noise(s.world(), .12, 8, .65); k = s.ramp(s.math("MULTIPLY_ADD", n, .5, s.math("MULTIPLY", sp.outputs["Z"], .7)), [(.52, BLK), (.62, WHT)])
        grid_mesh("mtn", 420, 90, 260, 60, f, s.out(s.mix(k, hexc(0x2c3350), hexc(0xe6eeff)), .8, s.bump(n, .8, .8)), loc=(0, y + dy, z))

# ------------------------------------------------------------------ fireplace room
def room():
    sc = bpy.context.scene; sc.view_settings.exposure = .85; night(.6); lux.HAZE.update(col=(.2, .1, .08), near=30., far=200., maxf=.3); r = random.Random(5)
    for k in range(16): box("flr", (.42, 7, .08), planks(0x4a2a18, 0x9a6238, False, 1), loc=(-3.2 + k * .425, 0, -.04), bevel=.008)
    wl = siding(0x3f6258)
    for k in range(18): box("wall", (.4, .1, 4.4), wl, loc=(-3.5 + k * .41, 2.5, 2.2), bevel=.015)
    box("wains", (7.4, .14, .14), planks(0x3a2014, 0x6e4228, False, 0), loc=(0, 2.43, 1.15), bevel=.03); box("skirt", (7.4, .14, .22), planks(0x3a2014, 0x6e4228, False, 0), loc=(0, 2.43, .11), bevel=.03)
    for x in (-3.4, 3.4): box("wallS", (.1, 7, 4.4), wl, loc=(x, 0, 2.2))
    b = brick(0x7a3a2c, 0xb0664c); X = -.55
    for sx in (-1, 1): box("fpS", (.55, .8, 1.46), b, loc=(X + sx * 1.02, 2.15, .73))
    box("fpT", (2.6, .82, .5), b, loc=(X, 2.15, 1.72)); box("fpU", (1.9, .6, 2.6), b, loc=(X, 2.28, 3.2)); box("fpB", (1.5, .06, 1.6), flat(0x120c0a, .95), loc=(X, 2.36, .8)); box("hearth", (2.9, 1.2, .1), stone(0x4a4448, 0x8d8488, 2), loc=(X, 1.75, .05), bevel=.02); box("mantel", (3.0, .98, .14), planks(0x3a2014, 0x7d4c2c, False, 0), loc=(X, 2.05, 2.03), bevel=.03)
    for k, c in enumerate((0xc81f28, 0x2e7d5a, 0xe9e2d2, 0xc81f28)):
        x = X - .95 + k * .62; g = empty("stock", (x, 1.56, 1.86)); capsule("sk", .11, .4, cloth(c), g, loc=(0, 0, -.28)); o = capsule("skf", .1, .16, cloth(c), g, loc=(.09, 0, -.53), rot=(0, math.pi / 2, 0)); cyl("skc", .135, .13, cloth(0xf4efe4 if c != 0xe9e2d2 else 0x2f62b8), g, loc=(0, 0, -.05))
    for k in range(5): cyl("log", .08, .85, planks(0x1a0f0a, 0x5a3620, False, 2), loc=(X + r.uniform(-.1, .1), 2.1 + .1 * (k % 3), .2 + .12 * (k // 3)), rot=(0, math.pi / 2, r.uniform(-.3, .3)), seg=12)
    for k in range(13):
        h = r.uniform(.28, .7); f = sphere("flame", .11, glowm([0xff7a1a, 0xffb02a, 0xffe07a][k % 3], [9, 12, 16][k % 3]), loc=(X + r.uniform(-.34, .34), 2.15 + r.uniform(-.1, .1), .3 + h * .42), scale=(.7, .5, h * 4.2), seg=12, ring=10); f.visible_shadow = False
        for t in range(0, 9): key(f, "scale", t * .1, V((.7 * r.uniform(.8, 1.2), .5, h * 4.2 * r.uniform(.75, 1.25))))
    light("POINT", (X, 1.75, .65), 190, (1, .5, .18), .3, name="fireL"); light("AREA", (1.8, -2.8, 3.6), 130, (1, .76, .5), 1.6, target=(-.2, 1.5, 1), name="keyR"); light("AREA", (-2.8, -2, 2.6), 50, (.55, .65, 1), 2, target=(0, 1.5, 1), name="fillR")
    t = pine((1.75, 1.6, 0), 3.2, 4, True)
    for o in list(t.children):
        if o.name.startswith("tsnow"): o.hide_render = True
    for k in range(34): a = k * 2.4; u = (k + .5) / 34; q = 3.2 * .235 * (1 - u) ** .85; sphere("orn", .06, metal([0xd8262a, 0xe0a83a, 0x3a78d0][k % 3], .12), t, loc=(q * math.cos(a), q * math.sin(a), .5 + 2.35 * u), seg=14, ring=10)
    cyl("rug", 1.35, .03, cloth(0x8a2430, 30.), loc=(.1, .3, .015), seg=64); cyl("rug", 1.17, .034, cloth(0xe2d3b0, 30.), loc=(.1, .3, .018), seg=64); cyl("rug", 1.05, .038, cloth(0x2d5a50, 30.), loc=(.1, .3, .021), seg=64)
    bulbs(None, [V((X - 1.5 + 3.0 * i / 16, 1.52, 2.16 - .06 * math.sin(i * 1.6))) for i in range(17)], 10., .035); return X
def presents(n=9, x=1.5, y=.6, seed=2):
    r = random.Random(seed); out = []
    for k in range(n): s = r.uniform(.3, .55); out.append(gift((x + r.uniform(-1.0, .75), y + r.uniform(-.35, .5), 0 if k < n * .6 else r.uniform(.32, .5)), (s, s * r.uniform(.7, 1.1), s * r.uniform(.6, 1.0)), [0x2e7d5a, 0xc8323a, 0x2f62b8, 0xe0a030, 0x7a4ab0][k % 5], [0xf0c24a, 0xf4ead4][k % 2], r.uniform(-.8, .8)))
    return out

# ------------------------------------------------------------------ above the clouds
def sky(speed=46., exposure=1.35, glow=0.0):
    """moonlit cloud sea sliding under the sleigh; local time drives it"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; night(1.0, stars=1.2); lux.HAZE.update(col=(.12, .18, .42), near=70., far=260., maxf=.8); moon((46, 300, 118), 21)
    s = light("SUN", (0, 0, 60), 3.0, (.66, .78, 1.0), 1.2, name="moonK"); s.rotation_euler = (math.radians(58), 0, math.radians(150))
    m = NT("xCloud"); n = m.noise(m.tc.outputs["Object"], .5, 7, .62); m.out(m.ramp(n, [(.3, hexc(0x8ea4dc)), (.7, hexc(0xffffff))]), 1., m.bump(n, .7, .6), Emission_Color=hexc(0x5a78c8), Emission_Strength=.10)
    def f(x, y):
        z = 0
        for a, q in ((3.0, .085), (1.6, .21), (.8, .5)): z += a * (1 - abs(noise.noise(V((x * q, y * q, a))) * 2.2))
        return z * .8
    T = 3.2; L_ = 250 + speed * T; g = empty("cloudG"); o = grid_mesh("cloudS", 130, L_, 150, int(L_ / 1.05), f, m.m, loc=(0, 235 - L_ / 2, -8.6)); o.parent = g; rr = random.Random(2)
    n = int(6 + speed * T / 12)
    for k in range(n):
        y = 60 - (speed * T + 55) * k / n; sx = 1 if k % 2 else -1; r_ = rr.uniform(1.6, 3.4); q = empty("cl", (sx * rr.uniform(6.5, 13), y, rr.uniform(-4.5, 1.0)), g)
        for j in range(11): b = sphere("cb", r_ * rr.uniform(.3, .62), m.m, q, loc=(rr.gauss(0, r_ * .8), rr.gauss(0, r_ * .5), rr.uniform(-.1, .35) * r_), scale=(1.1, 1, .72), seg=20, ring=12)
    for k, (cx, y, z, r_) in enumerate(((-20, 95, 2, 6), (24, 120, 4, 8), (-34, 170, 9, 10))):
        q = empty("clF", (cx, y, z)); rr = random.Random(k)
        for j in range(14): b = sphere("cb", r_ * rr.uniform(.3, .65), m.m, q, loc=(rr.gauss(0, r_ * .8), rr.gauss(0, r_ * .5), rr.uniform(-.1, .4) * r_), scale=(1.1, 1, .72), seg=24, ring=14)
    key(g, "location", 0, V((0, 0, 0))); key(g, "location", 4, V((0, speed * 4, 0)))
    for fc in fcurves_of(g):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    light("AREA", (-3.4, -5.5, 4), 330, (1, .78, .55), 2.5, target=(0, 0, .8), name="keyF"); light("AREA", (4, -3, .5), 120, (.5, .66, 1), 2.5, target=(0, 0, .8), name="fillF"); return g

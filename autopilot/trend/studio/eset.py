"""elevator world: shaft cut open, car, machine room, brake, jaws, lobby, rooftop"""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import lux; from lux import *
from core import *
V = Vector
_nc = [0]
def flat(c, rough=.5, **k):
    n = "fl%06x_%g" % (c, rough); return bpy.data.materials.get(n) or NT(n).out(hexc(c), rough, **k)
def glowm(c, st, sample=False):
    n = "gl%06x_%g" % (c, st)
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = NT(n).out((0, 0, 0, 1), .4, Emission_Color=hexc(c), Emission_Strength=st)
    if not sample: m.cycles.emission_sampling = "NONE"
    return m
def amb(c, st, exposure=1.0):
    w = bpy.data.worlds.new("amb"); bpy.context.scene.world = w; t = w.node_tree; t.nodes.clear(); b = t.nodes.new("ShaderNodeBackground"); b.inputs[0].default_value = hexc(c); b.inputs[1].default_value = st; o = t.nodes.new("ShaderNodeOutputWorld"); t.links.new(b.outputs[0], o.inputs[0]); bpy.context.scene.view_settings.exposure = exposure; lux.HAZE.update(col=(.10, .13, .22), near=20., far=90., maxf=.8)
@cached
def paint(c, chip=.1, rough=.32):
    """old enamel on steel: chips down to dark metal + rust halo, dirt"""
    s = NT("xPaint"); v = s.tc.outputs["Object"]; a = s.noise(v, 4, 8, .7); b = s.noise(s.map((30, 30, 2)), 1, 4); k = s.ramp(a, [(.70 - chip, BLK), (.715 - chip, WHT)]); h = s.ramp(a, [(.64 - chip, BLK), (.70 - chip, WHT)])
    base = s.mix(1.0, hexc(c), s.ramp(b, [(.3, (.72, .7, .7, 1)), (.7, (1.1, 1.1, 1.1, 1))]), "MULTIPLY"); col = s.mix(k, s.mix(h, base, hexc(0x7a4426)), hexc(0x2c2a2e))
    return s.out(col, s.math("MULTIPLY_ADD", b, .3, rough - .1), s.bump(s.math("SUBTRACT", s.math("MULTIPLY", b, .15), s.math("MULTIPLY", k, .5)), .5, .012), Coat_Weight=.35, Coat_Roughness=.15)
@cached
def wall(c1=0x6b3a2c, c2=0x9a5a42):
    s = NT("shBrick"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.world(), sp.inputs[0]); cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("ADD", sp.outputs["X"], sp.outputs["Y"]), cb.inputs[0]); s.l(sp.outputs["Z"], cb.inputs[1])
    b = s.n("ShaderNodeTexBrick"); s.l(cb.outputs[0], b.inputs["Vector"]); b.inputs["Scale"].default_value = 2.1; b.inputs["Mortar Size"].default_value = .018; b.inputs["Mortar Smooth"].default_value = .4; b.inputs["Color1"].default_value = hexc(c1); b.inputs["Color2"].default_value = hexc(c2); b.inputs["Mortar"].default_value = hexc(0x55483f)
    n = s.noise(s.world(), 7, 6); st = s.noise(s.map((2.2, 2.2, .16), "World"), 1, 5); col = s.mix(1.0, b.outputs["Color"], s.ramp(n, [(.3, (.6, .58, .58, 1)), (.7, (1.25, 1.2, 1.15, 1))]), "MULTIPLY"); col = s.mix(1.0, col, s.ramp(st, [(.35, (.42, .4, .4, 1)), (.6, (1.05, 1, 1, 1))]), "MULTIPLY")
    return s.out(col, .82, s.bump(s.math("SUBTRACT", s.math("MULTIPLY", n, .5), s.math("MULTIPLY", b.outputs["Fac"], 1.4)), .8, .035))
@cached
def conc(c1=0x6a665f, c2=0xb0a898):
    s = NT("shConc"); a = s.noise(s.world(), .9, 8, .62); b = s.noise(s.world(), 14, 4); st = s.noise(s.map((2.5, 2.5, .12), "World"), 1, 5)
    return s.out(s.mix(1.0, s.ramp(a, [(.3, hexc(c1)), (.7, hexc(c2))]), s.ramp(st, [(.36, (.5, .48, .46, 1)), (.6, WHT)]), "MULTIPLY"), .8, s.bump(s.math("ADD", a, s.math("MULTIPLY", b, .4)), .55, .04))
@cached
def check(c1=0x1f1c22, c2=0xe9e2d2, sc=2.2):
    s = NT("chk"); v = s.n("ShaderNodeTexChecker"); v.inputs["Scale"].default_value = sc; s.l(s.tc.outputs["Object"], v.inputs["Vector"]); a = s.noise(s.tc.outputs["Object"], 3, 8, .6, 1.2); col = s.mix(v.outputs["Fac"], hexc(c1), hexc(c2)); col = s.mix(1.0, col, s.ramp(a, [(.35, (.7, .68, .66, 1)), (.6, WHT)]), "MULTIPLY"); return s.out(col, s.math("MULTIPLY_ADD", a, .3, .02), s.bump(a, .05, .01), Coat_Weight=.4)
@cached
def ropem(sc=34.):
    s = NT("ropeM"); m = s.map((1, 1, .42)); w = s.n("ShaderNodeTexWave", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = sc; s.l(m, w.inputs["Vector"]); f = w.outputs["Fac"]
    return s.out(s.ramp(f, [(.1, hexc(0x2c2a2c)), (.6, hexc(0xa9a8ae)), (1, hexc(0xd8d6da))]), .3, s.bump(f, .9, .03), Metallic=.75)
@cached
def damask(c1=0x7c2030, c2=0x9c3a40):
    s = NT("dam"); v = s.n("ShaderNodeTexVoronoi", feature="SMOOTH_F1"); v.inputs["Scale"].default_value = 3.4; v.inputs["Randomness"].default_value = 0; s.l(s.tc.outputs["Object"], v.inputs["Vector"]); n = s.noise(s.tc.outputs["Object"], 40, 3); k = s.ramp(v.outputs["Distance"], [(.20, WHT), (.23, BLK), (.33, BLK), (.36, WHT), (.40, BLK)]); return s.out(s.mix(k, hexc(c1), hexc(c2)), s.mix(k, (.75,) * 3 + (1,), (.35,) * 3 + (1,)), s.bump(s.math("ADD", k, s.math("MULTIPLY", n, .3)), .3, .01), Sheen_Weight=.4)
def brass(r=.22): return metal(0xe0a83a, r)
def steel(c=0x8d9098, r=.3): return metal(c, r)
FL = 4.6; CX, CY = -1.24, .35; BX = 1.86; HW = 3.1; WY = 1.95
def lampw(loc, power=60, c=(1, .66, .36)):
    g = empty("wl_", loc); b = box("lbk", (.34, .08, .5), paint(0x3d4a46), g, bevel=.02); o = capsule("lgl", .1, .18, glowm(0xffb866, 9), g, loc=(0, -.12, 0), seg=14); o.visible_shadow = False
    for z in (-.12, 0, .12): torus("lcg", .13, .012, steel(0x55585e), g, loc=(0, -.12, z), seg=16, rseg=6)
    if power: light("POINT", V(loc) + V((0, -.35, 0)), power, c, .12, name="lampL")
def shaft(z0, z1, lz=None, new=False, doors=True, base=7, lp=75):
    """cut-open shaft between z0 and z1; camera looks along +Y. lz = (from, to) range that gets real lamps"""
    H = z1 - z0; zc = (z0 + z1) / 2; W_ = wall() if not new else conc(0x9fb0ba, 0xe6eef2); C = conc() if not new else conc(0x8fa0aa, 0xd6e0e6); st = paint(0x3f5a58, .06) if not new else steel(0xc8ced4, .25); rl = steel(0xb4b6bc, .2)
    box("bw", (2 * HW + 3.4, .4, H), W_, loc=(0, WY + .2, zc))
    for x in (-HW - .3, HW + 1.0): box("sw", (.6, 4.6, H), C, loc=(x, -.1, zc), bevel=.03)
    for x in (CX - 1.56, CX + 1.56, BX - 1.2, BX + 1.2): box("rlA", (.07, .34, H), rl, loc=(x, .45, zc)); box("rlB", (.2, .06, H), rl, loc=(x, .62, zc))
    r = random.Random(5)
    for x, y, q in ((-2.98, 1.7, .05), (-2.85, 1.75, .035), (2.98, 1.7, .06), (.55, 1.82, .03)): tube("cnd", [V((x, y, z0)), V((x, y, z1))], q, paint(0x56616a, .1) if x > 0 else metal(0x9a5a34, .35), res=2, smooth_pts=False)
    for k in range(math.floor(z0 / FL), math.ceil(z1 / FL) + 1):
        z = k * FL
        box("bnd", (2 * HW + 2, .26, .42), C, loc=(0, WY - .08, z), bevel=.03); box("ibA", (2 * HW + 2, .34, .07), st, loc=(0, 1.74, z + .26)); box("ibB", (2 * HW + 2, .34, .07), st, loc=(0, 1.74, z - .14)); box("ibC", (2 * HW + 2, .06, .36), st, loc=(0, 1.62, z + .06))
        for x in (CX - 1.56, CX + 1.56, BX - 1.2, BX + 1.2):
            for zz in (z + .06, z + FL / 2): box("brk", (.34, .8, .14), st, loc=(x, 1.0, zz), bevel=.015); [cyl("bb", .035, .06, steel(0x55585e), loc=(x + dx, .56, zz), rot=(math.pi / 2, 0, 0), seg=8) for dx in (-.11, .11)]
        if doors:
            box("dfr", (2.3, .12, 3.2), st, loc=(CX, WY - .04, z + 1.85), bevel=.02)
            for s in (-1, 1): box("dlf", (.98, .08, 2.95), paint(0x8a7a52, .04) if not new else steel(0xd0d6da, .2), loc=(CX + s * .5, WY - .12, z + 1.75), bevel=.02); box("dlr", (.8, .04, .1), st, loc=(CX + s * .5, WY - .18, z + 1.2)); box("dlr", (.8, .04, .1), st, loc=(CX + s * .5, WY - .18, z + 2.5))
        text("num", str(base + k), 1.25, flat(0xf0e2bc if not new else 0x2f7fd0, .8), loc=(BX, WY - .03, z + 2.35), extrude=.004)
        zz = z + 3.9; lampw((.30, WY - .1, zz), lp if lz and lz[0] <= zz <= lz[1] else 0, (1, .66, .36) if not new else (.75, .9, 1))
def shaftlight(z, k=1.0, new=False):
    light("AREA", (-4.5, -9, z + 4.5), 900 * k, (1, .86, .68) if not new else (.92, .97, 1), 4, target=(-.3, .5, z), name="keyW"); light("AREA", (4.5, -6, z - 3), 260 * k, (.42, .62, 1), 3, target=(.6, .5, z + 1), name="rimC")
def car(loc=(0, 0, 0), new=False, ropes=26, face=True, light_=60, broken=False):
    """open-fronted car. origin = centre of the floor. inside 2.7 x 2.1 x 3.25"""
    g = empty("car", loc); W2, D2, H = 1.36, 1.05, 3.3; wood = planks(0x3a1c10, 0x9a5a30, False, 2); br = brass() if not new else steel(0xe2e6ea, .15); fr = paint(0x7a2a26, .07) if not new else steel(0xb8bec6, .22)
    box("cfl", (2 * W2, 2 * D2, .14), check() if not new else check(0xb8c4cc, 0xf2f6f8), g, loc=(0, 0, -.07), bevel=.01); box("cfe", (2 * W2 + .1, .08, .2), br, g, loc=(0, -D2, -.08), bevel=.015)
    if not new:
        for k in range(9): box("cpn", (2 * W2 / 9 - .02, .06, 1.25), wood, g, loc=(-W2 + (k + .5) * 2 * W2 / 9, D2, .68), bevel=.012)
        box("cup", (2 * W2, .05, H - 1.4), damask(), g, loc=(0, D2 + .01, 1.4 + (H - 1.4) / 2)); box("cmd", (2 * W2, .1, .09), wood, g, loc=(0, D2 - .02, 1.36), bevel=.02)
    else:
        for k in range(3): box("cpn", (2 * W2 / 3 - .03, .06, H), steel(0xd6dde2, .16), g, loc=(-W2 + (k + .5) * 2 * W2 / 3, D2, H / 2), bevel=.02); box("led", (.05, .03, H - .3), glowm(0x58c8ff, 6), g, loc=(-W2 + (k + .5) * 2 * W2 / 3, D2 - .05, H / 2))
    tube("crl_", [V((-W2 + .12, D2 - .16, 1.12)), V((W2 - .12, D2 - .16, 1.12))], .035, br, g, smooth_pts=False); [sphere("crk", .05, br, g, loc=(x, D2 - .1, 1.12), seg=12, ring=8) for x in (-1.1, 0, 1.1)]
    for s in (-1, 1): box("csw", (.06, 2 * D2, H), wood if not new else steel(0xc4ccd2, .2), g, loc=(s * W2, 0, H / 2), bevel=.01); box("cst", (.14, .3, H + .7), fr, g, loc=(s * (W2 + .1), .1, H / 2 + .05), bevel=.02); box("cfp", (.13, .12, H), br, g, loc=(s * (W2 - .02), -D2, H / 2), bevel=.02); tube("csr", [V((s * (W2 - .1), -D2 + .2, 1.12)), V((s * (W2 - .1), D2 - .16, 1.12))], .03, br, g, smooth_pts=False)
    box("ccl", (2 * W2, 2 * D2, .1), flat(0xd8cdb4 if not new else 0xf4f8fa, .5), g, loc=(0, 0, H + .02)); box("chd", (2 * W2 + .1, .12, .3), br, g, loc=(0, -D2, H - .02), bevel=.02)
    for x in (-.65, .65): c = cyl("clt", .3, .05, glowm(0xffe0a8 if not new else 0xe8f6ff, 5), g, loc=(x, -.1, H - .06), seg=28); c.visible_shadow = False; torus("clr", .32, .03, br, g, loc=(x, -.1, H - .05), seg=28, rseg=8)
    # button panel + floor indicator on the back wall
    box("bpl", (.36, .04, .95), br, g, loc=(.98, D2 - .06, 1.95), bevel=.02); [cyl("bbt", .055, .04, glowm(0xffc860, 4) if k == 5 else flat(0xf4ead4, .3), g, loc=(.98 + (-.09 if k % 2 else .09), D2 - .09, 1.62 + .16 * (k // 2)), rot=(math.pi / 2, 0, 0), seg=16) for k in range(9)]
    if light_: a = light("POINT", (0, -.35, H - .45), light_, (1, .82, .58) if not new else (.9, .96, 1), .3, name="carL"); a.parent = g
    # sling, hitch, roof gear, safeties
    box("xhd", (2 * W2 + .5, .34, .3), fr, g, loc=(0, .1, H + .55), bevel=.03); box("xft", (2 * W2 + .5, .34, .26), fr, g, loc=(0, .1, -.32), bevel=.03); box("roof", (2 * W2 + .06, 2 * D2, .06), paint(0x4a4a50), g, loc=(0, 0, H + .1)); box("fan", (.6, .6, .3), paint(0x5c6a70), g, loc=(-.8, -.4, H + .28), bevel=.03); box("jbx", (.4, .3, .22), paint(0x8a8a50), g, loc=(.75, -.6, H + .24), bevel=.02)
    for s in (-1, 1):
        box("saf", (.3, .46, .42), paint(0xd8a02a, .05), g, loc=(s * (W2 + .12), .1, -.36), bevel=.03)
        for z in (-.62, H + .75): cyl("rol_", .13, .1, flat(0x22242a, .5), g, loc=(s * (W2 + .16), -.12, z), rot=(math.pi / 2, 0, 0), seg=18)
    box("htc", (.8, .3, .12), steel(0x55585e), g, loc=(0, .1, H + .76), bevel=.02)
    if ropes:
        for k in range(6): x = (k - 2.5) * .11; tube("rpc", [V((x, .1, H + .8)), V((x, .1, H + .8 + ropes))], .026, ropem(), g, res=2, smooth_pts=False); cyl("skt", .045, .22, br, g, loc=(x, .1, H + .9), r2=.028, seg=12)
    return g
def indicator(g, seq, sc=1.0, loc=(0, 1.0, 2.72), arrow=1, c=0xff7a2a):
    """seq = [(t, text)]: floor display with an arrow, on the back wall"""
    e = empty("ind", loc, g); e.scale = (sc,) * 3; box("inb", (1.15, .06, .62), brass(), e, bevel=.03); box("ins", (1.0, .05, .48), flat(0x120c0c, .2), e, loc=(0, -.03, 0), bevel=.01)
    bm = bmesh.new(); s = arrow; bm.faces.new([bm.verts.new(v) for v in ((-.36, -.062, -.13 * s), (-.12, -.062, -.13 * s), (-.24, -.062, .15 * s))]); mesh_ob("arr", bm, glowm(c, 5), e, smooth=False)
    for k, (t, s_) in enumerate(seq):
        o = text("tnum", s_, .4, glowm(c, 5), e, loc=(.17, -.062, -.01), extrude=.002); key(o, "hide_render", 0, k > 0)
        if k: key(o, "hide_render", t, False, constant=True)
        if k + 1 < len(seq): key(o, "hide_render", seq[k + 1][0], True, constant=True)
    return e
def bweight(loc, ropes=26):
    """carrier for Barb: position empty + her 3D ropes"""
    g = empty("bwt", loc)
    for k in range(6): x = (k - 2.5) * .11; tube("rpb", [V((x, .1, 3.2)), V((x, .1, 3.2 + ropes))], .026, ropem(), g, res=2, smooth_pts=False)
    return g
def wheel(loc, R=1.55, c=0x2f6a5a, parent=None, w=.8, grooves=6):
    """grooved traction sheave, axis along Y"""
    g = empty("whl", loc, parent); q = empty("whr", (0, 0, 0), g); pm = paint(c, .05); st = steel(0xb8bac0, .16)
    for k in range(grooves + 1): torus("wgr", R, .045, st, q, loc=(0, (k / grooves - .5) * w, 0), rot=(math.pi / 2, 0, 0), seg=72, rseg=10)
    n = 72; bm = bmesh.new(); rr = [[bm.verts.new((r_ * math.cos(a), y, r_ * math.sin(a))) for a in [2 * math.pi * i / n for i in range(n)]] for r_, y in ((R - .02, -w / 2), (R - .02, w / 2), (R - .3, w / 2), (R - .3, -w / 2))]
    for j in range(4):
        for i in range(n): bm.faces.new((rr[j][i], rr[j][(i + 1) % n], rr[(j + 1) % 4][(i + 1) % n], rr[(j + 1) % 4][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mesh_ob("wrm", bm, pm, q, smooth=False)
    for k in range(6): a = k * math.pi / 3; box("wsp", (R - .35, .2, .24), pm, q, loc=((R - .1) / 2 * math.cos(a), 0, (R - .1) / 2 * math.sin(a)), rot=(0, -a, 0), bevel=.05); cyl("wbt", .05, .06, st, q, loc=((R - .16) * math.cos(a + .5), -w / 2, (R - .16) * math.sin(a + .5)), rot=(math.pi / 2, 0, 0), seg=6)
    cyl("whb", .34, w + .2, pm, q, rot=(math.pi / 2, 0, 0), seg=32); cyl("whc", .2, w + .34, brass(), q, rot=(math.pi / 2, 0, 0), seg=24); cyl("whk", .12, w + .4, steel(0x55585e), q, rot=(math.pi / 2, 0, 0), seg=6)
    return g, q
def overrope(g, R, w=.8, n=6, down=8, m=None, r=.05):
    """ropes lying in the grooves, over the wheel and down both sides"""
    for k in range(n):
        y = ((k + .5) / n - .5) * w; q = R + r * .5; pts = [V((-q, y, -down))] + [V((-q * math.cos(a), y, q * math.sin(a))) for a in [math.pi * i / 28 for i in range(29)]] + [V((q, y, -down))]; tube("rpo", pts, r, m or ropem(), g, res=3, smooth_pts=False)
def machine(exposure=.9):
    """rooftop machine room: brick, big window with city glow, cabinets, pipes"""
    amb(0x54658c, .55, exposure); box("mfl", (14, 12, .3), conc(0x55504a, 0x94897a), loc=(0, 2, -.15)); box("mbw", (14, .4, 9), wall(0x6b4030, 0x9a6448), loc=(0, 5.2, 4.5)); box("msw", (.4, 12, 9), conc(), loc=(-5.2, 2, 4.5)); box("msw", (.4, 12, 9), conc(), loc=(5.2, 2, 4.5))
    # arched steel window with night glow
    box("wgl", (2.6, .1, 3.2), NT("cityg").out((.01, .01, .02, 1), .1, None, Emission_Color=hexc(0x4a78d8), Emission_Strength=1.1), loc=(-2.0, 4.98, 5.0)); [box("wmu", (.07, .12, 3.2), paint(0x2c3a38), loc=(-2.0 + x, 4.92, 5.0)) for x in (-1.3, -.65, 0, .65, 1.3)]; [box("wmu", (2.6, .12, .07), paint(0x2c3a38), loc=(-2.0, 4.92, z)) for z in (3.4, 4.2, 5, 5.8, 6.6)]
    box("cab", (1.7, .7, 3.3), paint(0x6d7d78, .05), loc=(2.7, 4.6, 1.65), bevel=.04); [box("cbv", (1.2, .04, .05), flat(0x1c2222), loc=(2.7, 4.23, .5 + .1 * k)) for k in range(6)]; [cyl("cbl", .06, .06, glowm(c, 6), loc=(2.3 + .28 * k, 4.22, 2.7), rot=(math.pi / 2, 0, 0), seg=14) for k, c in enumerate((0x49e07a, 0xffc24a, 0xff4a3a))]; box("dngr", (.7, .03, .5), flat(0xf0b22c, .5), loc=(2.7, 4.23, 1.9), bevel=.01); text("tx", "HANDS OFF", .11, flat(0x1a1616), loc=(2.7, 4.2, 1.9))
    for x, z, q in ((-4.5, 4.7, .09), (-4.2, 4.75, .06), (4.6, 4.8, .1)): tube("mpp", [V((x, z, 0)), V((x, z, 9))], q, metal(0x9a5a34, .3), res=3, smooth_pts=False)
    tube("mpp", [V((-5, 4.75, 7.4)), V((5, 4.75, 7.4))], .11, paint(0x8a3a2c), res=3, smooth_pts=False); [box("bmc", (.3, 12, .45), paint(0x3f5a58), loc=(x, 2, 8.2)) for x in (-3, 0, 3)]
    r = random.Random(3)
    for k in range(5): box("crt", (.6, .5, .45), planks(0x4a2e1c, 0x9a6a40, False, 0), loc=(-3.9 + r.uniform(0, .9), 3.4 + r.uniform(-.8, .8), .22 + .45 * (k > 2)), rot=(0, 0, r.uniform(-.5, .5)), bevel=.02)
    cyl("can", .16, .4, paint(0xc8362c), loc=(2.0, 1.2, .2), seg=20); tube("cnp", [V((2.0, 1.2, .4)), V((1.85, 1.1, .6)), V((1.65, 1.0, .75))], .02, steel(), res=2)
    lampw((.9, 4.9, 4.4), 260); light("AREA", (-4, -4, 7), 700, (1, .84, .62), 3.5, target=(0, 2, 2), name="keyW"); light("AREA", (4.4, -1, 4), 260, (.45, .65, 1), 2.5, target=(0, 2, 2), name="rimC")
def motor(loc=(.2, 2.4, 0), rz=0):
    g = empty("mtr", loc); g.rotation_euler = (0, 0, rz); gr = paint(0x2f6a5a, .05); box("bed", (4.4, 1.5, .4), paint(0x3a3f44), g, loc=(0, 0, .2), bevel=.04)
    for x in (-1.0, 1.0): box("ped", (.5, .9, 1.5), gr, g, loc=(x * .0 + x * .55, .75, 1.1), bevel=.05)
    wg, q = wheel((0, 0, 2.1), 1.55, 0xa8322a, g); overrope(wg, 1.55, down=6); cyl("mtb", .85, 1.5, gr, g, loc=(0, 1.45, 2.1), rot=(math.pi / 2, 0, 0), seg=40); [torus("mtf", .87, .035, gr, g, loc=(0, .85 + .14 * k, 2.1), rot=(math.pi / 2, 0, 0), seg=40, rseg=8) for k in range(9)]
    return g, q
def spark_light(loc, t0, t1, e=900):
    l = light("POINT", loc, e, (1, .55, .18), .2, name="spk")
    for t, v in ((0, 0), (max(0, t0 - .03), 0), (t0 + .03, e), (t0 + .15, e * .6), (t0 + .25, e), (t1, e * .25)): key(l.data, "energy", t, v)
    return l
def rooftop(exposure=1.0):
    """roof terrace at night: gravel, parapet, string lights, skyline, water tank"""
    night_(1.0); bpy.context.scene.view_settings.exposure = exposure; lux.HAZE.update(col=(.12, .15, .32), near=25., far=220., maxf=.75); box("rfl", (24, 30, .3), conc(0x4c4a50, 0x8a8480), loc=(0, -5, -.15)); [box("pav", (1.15, 1.15, .06), conc(0x5a5660, 0x9a94a0), loc=(-6 + 1.25 * i, -3 + 1.25 * j, .02), bevel=.02) for i in range(11) for j in range(8)]; box("prp", (24, .5, 1.1), wall(), loc=(0, 8.5, .55)); box("prc", (24, .7, .14), conc(), loc=(0, 8.5, 1.15), bevel=.03)
    r = random.Random(11)
    for k in range(46): x = r.uniform(-60, 60); y = r.uniform(28, 120); h = r.uniform(10, 34) * (.7 + y / 160); w = r.uniform(5, 10); box("far_", (w, w, h + 20), windows_mat([0x2a3048, 0x3a3444, 0x263c50][k % 3], k % 3), loc=(x, y, h / 2 - 16))
    for sx in (-1, 1): [box("wst", (.12, .12, 3.0), planks(0x3a2416, 0x7a5434, False, 2), loc=(sx * 4.2 + dx, 6.8 + dy, 1.5)) for dx in (-.7, .7) for dy in (-.6, .6)] if sx > 0 else None
    cyl("wtk", 1.15, 2.2, planks(0x4a2c1a, 0x9a6a40, False, 2), loc=(4.2, 6.8, 4.1), seg=22, smooth=False); cyl("wtr", 1.35, .9, paint(0x3a4a50), loc=(4.2, 6.8, 5.65), r2=.05, seg=22); [torus("wtb", 1.17, .03, steel(0x55585e), loc=(4.2, 6.8, z), seg=40, rseg=6) for z in (3.3, 4.1, 4.9)]
    box("acu", (1.7, 1.3, 1.2), paint(0x8d9896, .04), loc=(-3.5, 6.6, .6), bevel=.05); [torus("acf", .42 - .1 * k, .02, steel(0x33363c), loc=(-3.5, 5.93, .65), rot=(math.pi / 2, 0, 0), seg=30, rseg=6) for k in range(4)]
    LC = (0xffc860, 0xff7a5a, 0x6ad0ff)
    for y, z0 in ((4.6, 5.3), (7.6, 5.6)):
        P = [V((lerp(-6, 6, i / 22), y, z0 - 1.0 * math.sin(math.pi * ((i / 11) % 1)))) for i in range(23)]; tube("wire", P, .012, flat(0x101612), res=1, smooth_pts=False)
        for i, p in enumerate(P): o = sphere("bulb", .085, glowm(LC[i % 3], 9), loc=p + V((0, 0, -.1)), scale=(1, 1, 1.3), seg=10, ring=8); o.visible_shadow = False
    light("AREA", (-4, -4, 7), 900, (1, .82, .58), 3.2, target=(0, 1.5, 1), name="keyW"); light("AREA", (5, 0, 5), 420, (.42, .62, 1), 3, target=(0, 1.5, 1.5), name="rimC")
def night_(strength=1.0):
    import xset; return xset.night(strength, 0, 1.2)
def seesaw(loc=(0, 1.5, 0)):
    g = empty("see", loc); st = paint(0xd8a02a, .06)
    for s in (-1, 1): tube("sla", [V((-.5, s * .4, 0)), V((0, s * .4, .95)), V((.5, s * .4, 0))], .07, st, g, smooth_pts=False)
    cyl("sax", .09, 1.0, steel(), g, loc=(0, 0, .95), rot=(math.pi / 2, 0, 0)); q = empty("sebm", (0, 0, 1.0), g); box("sbr", (6.2, .5, .12), planks(0x7a2a1e, 0xc8583a, False, 0), q, loc=(0, 0, .06), bevel=.03)
    for s in (-1, 1): box("spad", (1.0 if s < 0 else 2.3, .7, .08), cloth(0x2f5a8a), q, loc=(s * (2.5 if s < 0 else 1.9), 0, .16), bevel=.03); tube("sha", [V((s * (1.8 if s < 0 else .55), 0, .1)), V((s * (1.75 if s < 0 else .5), 0, .75))], .035, steel(), q, smooth_pts=False)
    return g, q
def lobby(exposure=1.0):
    """old hotel lobby in front of the open car"""
    amb(0x6a5a58, .5, exposure); box("lfl", (14, 12, .2), check(0x2a2024, 0xe2d6c0, 1.0), loc=(0, 0, -.1)); pn = planks(0x3a1c10, 0x8a4c28, False, 2); br = brass()
    for sx in (-1, 1):
        box("lwl", (5.4, .3, 7), damask(0x1f4a44, 0x357064), loc=(sx * 4.35, 2.6, 3.5)); [box("lpn", (.5, .1, 1.3), pn, loc=(sx * (1.95 + .56 * k), 2.42, .8), bevel=.03) for k in range(8)]; box("lcr", (5.4, .16, .12), pn, loc=(sx * 4.35, 2.4, 1.52), bevel=.03)
        box("ljm", (.3, .5, 3.9), br, loc=(sx * 1.65, 2.45, 1.95), bevel=.05)
    box("lwt", (3.6, .3, 3.2), damask(0x1f4a44, 0x357064), loc=(0, 2.6, 5.5)); box("lhd", (3.6, .5, .4), br, loc=(0, 2.45, 3.9), bevel=.05); box("lcl", (14, 12, .2), flat(0xcabfa4, .7), loc=(0, 0, 7))
    c = car((0, 3.85, .02), ropes=0, light_=90)
    dg = empty("dial", (0, 2.3, 4.75)); cyl("dlf_", .55, .06, br, dg, rot=(math.pi / 2, 0, 0), seg=48); cyl("dli", .48, .08, flat(0xf4ead4, .4), dg, rot=(math.pi / 2, 0, 0), seg=48); [box("dlt", (.03, .02, .1), flat(0x201814), dg, loc=(.4 * math.sin(a), -.045, .4 * math.cos(a)), rot=(0, a, 0)) for a in [(-1.3 + .325 * k) for k in range(9)]]; box("dlh", (.035, .02, .4), flat(0xc8262a), dg, loc=(-.12, -.055, .14), rot=(0, -.7, 0))
    for sx in (-1, 1):
        cyl("pot", .34, .6, br, loc=(sx * 2.7, 1.9, .3), r2=.42, seg=28); r = random.Random(4 + sx)
        for k in range(15): a = r.uniform(0, 6.28); L = r.uniform(.9, 1.5); d = V((math.cos(a), math.sin(a), 0)); tube("pal", [V((sx * 2.7, 1.9, .6)), V((sx * 2.7, 1.9, .6)) + d * L * .3 + V((0, 0, L * .8)), V((sx * 2.7, 1.9, .6)) + d * L * .75 + V((0, 0, L * .75))], .035, leaf(0x1f3d1c, 0x5a8a3a), res=1)
        lampw((sx * 2.3, 2.38, 2.75), 90)
    light("AREA", (-4, -5, 6), 700, (1, .84, .62), 3, target=(0, 1, 1.5), name="keyW"); light("AREA", (4.5, -2, 4), 200, (.55, .7, 1), 2.5, target=(0, 1, 1.5), name="rimC"); return c

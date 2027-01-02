"""Power line world: a huge bare stranded wire high over a snowy neighbourhood, pole with insulator, meters, Phyllis's insides (living room with a flat slide), the real slide, eagle pole"""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import lux; from lux import *
from core import *
import xset as X, wset as WS, eset as ES
from xset import flat, snow, siding, V
from eset import glowm, paint, brass, steel
R = .88                 # top of the wire
GZ = -36.
def T_(parent, s, size, m, loc, rot=(math.pi / 2, 0, 0), ex=.01, name="tx"): return text(name, s, size, m if not isinstance(m, int) else flat(m, .8), parent, loc=loc, rot=rot, extrude=ex)
@cached
def alu():
    s = NT("bAlu"); v = s.tc.outputs["Object"]; a = s.noise(s.map((.25, 3, 3)), 2.2, 7, .65); b = s.noise(v, 9, 4)
    return s.out(s.ramp(a, [(.32, hexc(0x6f757e)), (.55, hexc(0xb4bac2)), (.75, hexc(0xe6e9ee))]), s.math("MULTIPLY_ADD", b, .3, .16), s.bump(s.math("ADD", a, s.math("MULTIPLY", b, .4)), .35, .03), Metallic=.85)
def wire(x0=-46, x1=46, parent=None, loc=(0, 0, 0), n=11, r0=.67, r=.21, pitch=15., name="pwr", rz=0, res=3, step=.55):
    g = empty(name + "G", loc, parent); g.rotation_euler = (0, 0, rz); m = alu(); cyl(name + "c", r0 - .04, x1 - x0, m, g, loc=((x0 + x1) / 2, 0, 0), rot=(0, math.pi / 2, 0), seg=20)
    N = int((x1 - x0) / step)
    for k in range(n):
        ph = 2 * math.pi * k / n; tube(name, [V((x0 + (x1 - x0) * i / N, r0 * math.cos(ph + 2 * math.pi * (x0 + (x1 - x0) * i / N) / pitch), r0 * math.sin(ph + 2 * math.pi * (x0 + (x1 - x0) * i / N) / pitch))) for i in range(N + 1)], r, m, g, res=res, smooth_pts=False)
    return g
def mini(loc, yaw, s, c, seed):
    r = random.Random(seed); g = empty("mini", loc); g.rotation_euler = (0, 0, yaw); g.scale = (s,) * 3; w, d, h = 5.2, 6.4, 3.0 + .6 * (seed % 2); rh = 2.5; wl = siding(c); tr = flat(0xf1ebdc, .7)
    box("mcore", (w, d, h), wl, g, loc=(0, 0, h / 2)); bm = bmesh.new(); q = [bm.verts.new((x, y, z)) for y in (-d / 2, d / 2) for x, z in ((-w / 2, h), (w / 2, h), (0, h + rh))]; bm.faces.new((q[0], q[1], q[2])); bm.faces.new((q[5], q[4], q[3])); mesh_ob("mgab", bm, wl, g, smooth=False); a = math.atan2(rh, w / 2); sl = math.hypot(rh, w / 2) + .5
    for sx in (-1, 1): box("mrf", (sl, d + .8, .34), snow(), g, loc=(sx * (w / 4 + .1), 0, h + rh / 2 + .12), rot=(0, sx * a, 0), bevel=.14); box("mrt", (sl, d + .7, .12), flat(0x4a3a3c, .8), g, loc=(sx * (w / 4 + .1), 0, h + rh / 2 - .1), rot=(0, sx * a, 0))
    gl = glowm(0xffb85c, 2.6)
    for x in (-1.5, 1.5): box("mwf", (1.25, .1, 1.35), tr, g, loc=(x, -d / 2 - .03, 1.75)); box("mwg", (1.0, .12, 1.1), gl, g, loc=(x, -d / 2 - .05, 1.75))
    box("mdr", (.95, .12, 1.95), flat([0x2f5d4c, 0x8a2f2c, 0x2f4a7a][seed % 3], .5), g, loc=(0, -d / 2 - .05, 1.05)); box("mwf", (1.0, .1, 1.0), tr, g, loc=(0, -d / 2 - .03, h + .8)); box("mwg", (.8, .12, .8), gl, g, loc=(0, -d / 2 - .05, h + .8))
    for y in (-1.7, 1.7):
        for sx in (-1, 1): box("mwg", (.12, 1.1, 1.2), gl, g, loc=(sx * (w / 2 + .03), y, 1.75))
    box("mch", (.8, .8, 2.2), X.brick(0x6a3428, 0xa05a44), g, loc=(1.2, 1.2, h + rh)); box("mcs", (.95, .95, .2), snow(), g, loc=(1.2, 1.2, h + rh + 1.15), bevel=.08); return g
def townz(x, y): return 1.2 * noise.noise(V((x * .03, y * .03, 2))) + .25 * noise.noise(V((x * .2, y * .2, 5)))
def town(exposure=1.05, sun=(56, 0, -40), e=4.6, near=True):
    """gold winter morning, seen from up on the wire"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; WS.day([(0, 0xffe2bc), (.05, 0xffc790), (.15, 0xffb09a), (.34, 0x8fb4f0), (1, 0x2f6cd0)], 1.0, 0xfff0e0, .85, .55); lux.HAZE.update(col=(.72, .62, .80), near=60., far=420., maxf=.66)
    s = light("SUN", (0, 0, 50), e, (1, .84, .62), 1.2, name="sunB"); s.rotation_euler = tuple(math.radians(a) for a in sun)
    grid_mesh("grnd", 420, 330, 110, 90, lambda x, y: townz(x, y + 110), snow(), loc=(0, 110, GZ)); r = random.Random(4); cs = [0xa3342c, 0x3d6a7c, 0xd09a3a, 0x5a7f5a, 0x8a4a6a, 0xe6dcc4, 0x4a5f8a]
    rd = NT("bRoad"); n = rd.noise(rd.world(), .7, 6); rd.out(rd.ramp(n, [(.35, hexc(0x55525c)), (.6, hexc(0xa9a8b4))]), .7); box("road", (420, 8, .5), rd.m, loc=(0, 21, GZ + .55)); box("road", (8, 240, .5), rd.m, loc=(-16, 120, GZ + .6))
    k = 0
    for j, y in enumerate((8, 36, 58, 82, 108, 138)):
        for i in range(-4 - j, 5 + j):
            x = i * 15.5 + r.uniform(-2, 2) + (7 if j % 2 else 0)
            if abs(x + 16) < 9: continue
            k += 1; mini((x, y, GZ + townz(x, y)), r.uniform(-.12, .12) + (math.pi if y == 8 and False else 0), r.uniform(1.25, 1.5), cs[k % 7], k)
            if j < 4: X.pine((x + 7.7, y + r.uniform(-4, 4), GZ + townz(x, y)), r.uniform(7, 11), k % 9 + 1)
    for k in range(26): X.pine((r.uniform(-150, 150), r.uniform(150, 220), GZ), r.uniform(12, 20), 20 + k % 5)
    X.mountains(250, GZ)
    for x in (-60, 60, 120, -120): cyl("fpl", .8, 32, flat(0x4a3424, .9), loc=(x, 29, GZ + 16), seg=10); box("fpa", (.8, 9, .8), flat(0x4a3424, .9), loc=(x, 29, GZ + 29))
    for dy in (-3.6, 0, 3.6): tube("fwr", [V((x, 29 + dy, GZ + 30.2 - 2.4 * math.sin(math.pi * ((x + 180) % 60) / 60))) for x in range(-180, 181, 6)], .11, flat(0x3a3c44, .5), res=1, smooth_pts=False)
def insul(loc, parent=None, h=2.3, c=0x7a3418):
    """glossy brown porcelain post insulator, top at loc"""
    g = empty("insG", loc, parent); s = NT("bPorc") if "bPorc" not in bpy.data.materials else None
    if s: n = s.noise(s.tc.outputs["Object"], 2, 4); s.out(s.ramp(n, [(.3, hexc(0x4a1c0e)), (.7, hexc(0x8a3c1c))]), .08, None, Coat_Weight=.8, Coat_Roughness=.04)
    m = bpy.data.materials["bPorc"]; cyl("inc", .62, h, m, g, loc=(0, 0, -h / 2), seg=32)
    for k in range(4): cyl("ind", 1.28 - .05 * k, .3, m, g, loc=(0, 0, -.35 - k * .55), r2=.72, seg=48)
    cyl("inh", .55, .5, steel(0x8a8d94, .3), g, loc=(0, 0, .0), seg=24); cyl("inb", .8, .25, steel(0x6a6d74, .4), g, loc=(0, 0, -h), seg=24); return g
PX = 10.6
def pole(x=PX, bracket=True):
    """wood pole behind the wire, crossarm, insulator holding the wire, grounded steel arm + copper ground wire"""
    w = planks(0x3a2618, 0x9a7048, False, 2); w2 = planks(0x3a2618, 0x9a7048, False, 1); st = steel(0x9a9ea6, .3); y = 3.1
    cyl("pol", 1.75, 52, w, loc=(x, y, -11), r2=1.5, seg=40); X.snowcap("psn", 3.3, 3.3, .7, None, (x, y, 15.0), seed=3, nu=14, nv=14); box("arm", (1.5, 13, 1.5), w2, loc=(x, 3.2, -4.1), bevel=.1); X.snowcap("asn", 1.5, 8, .35, None, (x, 6.2, -3.35), seed=5, nu=8, nv=20); insul((x, 0, -.95)); [cyl("blt", .28, .5, st, loc=(x + dx, 1.3, -4.1), rot=(math.pi / 2, 0, 0), seg=6) for dx in (0,)]
    for q in (-.5, .5): torus("clp", .98, .16, st, loc=(x + q, 0, 0), rot=(0, math.pi / 2, 0), seg=32, rseg=8)
    if bracket:
        for z in (6.4, 7.5): torus("bnd", 1.68, .17, st, loc=(x, y, z), seg=40, rseg=8)
        box("brk", (.5, 2.6, 1.3), st, loc=(x - 1.3, 1.5, 6.95), bevel=.06); box("brk", (2.1, .5, .8), st, loc=(x - 2.0, .1, 6.95), bevel=.06); cyl("bkn", .62, .5, paint(0xd8382c, .04), loc=(x - 3.1, .1, 6.95), rot=(0, math.pi / 2, 0), seg=28)
        cu = metal(0xe07a3a, .22); tube("cug", [V((x - 1.3, .15, 6.3)), V((x - 1.0, 1.0, 5.2)), V((x - .8, 1.35, 3.8)), V((x - .8, 1.3, -4)), V((x - .8, 1.25, -36))], .17, cu, res=3); [box("stp", (.7, .14, .28), st, loc=(x - .8, 1.2, z)) for z in (3, 0, -7, -11)]
def meter(loc, seq, rz=0, s=1.0, c=0xff8a2a, strap=True):
    """brass box with a glowing number. seq=[(t, text)]"""
    g = empty("met", loc); g.rotation_euler = (0, 0, rz); g.scale = (s,) * 3; box("mtb", (2.5, .5, 1.55), brass(.25), g, bevel=.1); box("mts", (2.16, .1, .86), flat(0x140c0a, .15), g, loc=(0, -.23, .17), bevel=.03); T_(g, "VOLTS", .26, 0x2a1a10, (0, -.262, -.52)); [cyl("mtk", .07, .08, steel(0x6a6d74), g, loc=(sx * 1.1, -.26, sz * .63), rot=(math.pi / 2, 0, 0), seg=10) for sx in (-1, 1) for sz in (-1, 1)]
    for k, (t, q) in enumerate(seq):
        o = T_(g, q, .72, glowm(c, 5), (0, -.30, .15), name="tnum"); 
        key(o, "hide_render", 0, k > 0 or t > 0)
        if t > 0: key(o, "hide_render", t, False, constant=True)
        if k + 1 < len(seq): key(o, "hide_render", seq[k + 1][0], True, constant=True)
    return g
def sleeve(t0, t1):
    """black rubber hose that gets pulled off the wire"""
    g = empty("slv"); m = NT("bRub"); n = m.noise(m.tc.outputs["Object"], 3, 5); m.out(m.ramp(n, [(.3, hexc(0x121317)), (.7, hexc(0x2b2d33))]), .45, m.bump(n, .2, .03)); cyl("rubC", 1.16, 30, m.m, g, loc=(15, 0, 0), rot=(0, math.pi / 2, 0), seg=56); torus("rubR", 1.08, .14, m.m, g, rot=(0, math.pi / 2, 0), seg=56, rseg=12); [torus("rubR", 1.16, .05, m.m, g, loc=(1.6 * k, 0, 0), rot=(0, math.pi / 2, 0), seg=48, rseg=8) for k in range(1, 9)]
    T_(g, "RUBBER", .62, 0xf0c24a, (3.6, -1.17, 0.05), ex=.02); key(g, "location", 0, V((-5.2, 0, 0))); key(g, "location", t0, V((-5.2, 0, 0))); key(g, "location", t1, V((9, 0, 0))); return g
def inside(exposure=1.0):
    """inside Phyllis: an old lady's living room with a perfectly flat playground slide from one foot to the other"""
    ES.amb(0xffd0a8, .55, exposure); lux.HAZE.update(col=(.3, .14, .08), near=30., far=200., maxf=.3)
    for k in range(20): box("flr", (.5, 8, .1), planks(0x4a2a18, 0xa86c40, False, 1), loc=(-4.9 + k * .52, 0, -.05), bevel=.01)
    box("wal", (11, .2, 7), ES.damask(0x8a3a4a, 0xb0596a), loc=(0, 3.0, 3.4)); [box("wal", (.2, 9, 7), ES.damask(0x8a3a4a, 0xb0596a), loc=(sx * 4.2, -1, 3.4)) for sx in (-1, 1)]; wd = planks(0x3a2014, 0x7d4c2c, False, 0)
    for k in range(18): box("wns", (.46, .1, 1.25), planks(0x3a2014, 0x7d4c2c, False, 2), loc=(-4.1 + k * .48, 2.9, .62), bevel=.02)
    box("wnt", (9, .2, .14), wd, loc=(0, 2.85, 1.3), bevel=.03); cyl("rug", 2.3, .05, cloth(0x2d5a6a, 30.), loc=(0, .4, .02), seg=64); cyl("rug", 2.05, .056, cloth(0xe8d8b0, 30.), loc=(0, .4, .023), seg=64); cyl("rug", 1.75, .062, cloth(0x2d5a6a, 30.), loc=(0, .4, .026), seg=64)
    st = steel(0xd0d5dc, .14); rd = paint(0xe0402e, .0); yl = paint(0xf6bf2c, .0); Z = 1.35; Y = 1.15
    box("sld", (3.5, .9, .07), st, loc=(0, Y, Z), bevel=.02)
    box("slr", (3.6, .09, .34), rd, loc=(0, Y + .48, Z + .12), bevel=.04); box("slr", (3.6, .09, .15), rd, loc=(0, Y - .48, Z - .03), bevel=.03)
    for s in (-1, 1):
        for y in (Y - .46, Y + .46): tube("lad", [V((s * 1.78, y, Z + .75)), V((s * 1.78, y, Z + .1)), V((s * 1.98, y, 0))], .055, yl, smooth_pts=False)
        for k in range(4): tube("lad", [V((s * (1.94 - .045 * k), Y - .46, .28 + .3 * k)), V((s * (1.94 - .045 * k), Y + .46, .28 + .3 * k))], .04, yl, smooth_pts=False)
        cyl("slg", .05, Z, yl, loc=(s * .9, Y, Z / 2), seg=12)
        g = empty("sgnG", (s * 1.12, 2.78, 3.62)); box("sgn", (1.95, .1, 1.1), wd, g, bevel=.05); box("sgi", (1.75, .12, .92), flat(0xf7efdc, .6), g, loc=(0, -.01, 0), bevel=.02); T_(g, "LEFT FOOT" if s > 0 else "RIGHT FOOT", .255, 0x3a2030, (0, -.085, .2)); T_(g, "7,000 V", .4, 0xd0301e, (0, -.085, -.19)); [tube("sgr", [V((x, -.02, .5)), V((0, .02, 1.0))], .012, wd, g, smooth_pts=False) for x in (-.6, .6)]
    # lamp, yarn, heart picture
    cyl("lmb", .2, .06, brass(), loc=(-1.75, 2.35, .05), seg=28); g = empty("yn", (1.2, -.55, .0))
    for (x, y, q, c) in ((1.15, -.35, .3, 0xd8506a), (1.62, -.2, .25, 0x3a8a9a), (1.4, -.75, .22, 0xf0b03a)):
        m = cloth(c, 24.); sphere("yrn", q, m, loc=(x, y, q + .05), seg=28, ring=16); rr = random.Random(int(q * 100)); [setattr(torus("yrt", q * 1.0, .022, m, loc=(x, y, q + .05), seg=36, rseg=6), "rotation_euler", (rr.uniform(0, 3), rr.uniform(0, 3), 0)) for _ in range(9)]
    light("AREA", (-2.5, -4.2, 5.2), 330, (1, .84, .62), 2.5, target=(0, 1, 1.4), name="keyI"); light("AREA", (3.5, -3, 3), 110, (.75, .8, 1), 2.5, target=(0, 1, 1.5), name="filI"); light("POINT", (0, 1.9, 5.2), 120, (1, .7, .4), .3, name="lmpI")
SD = V((0, -.77, -.64)).normalized(); SP0 = V((0, 32, 9))
def chute():
    """steep steel playground slide from the sky to the ground; rides along SD"""
    st = steel(0xd0d5dc, .16); g = empty("cht", SP0); q = V((0, 0, 1)).rotation_difference(-SD); g.rotation_mode = "QUATERNION"; g.rotation_quaternion = q
    L = 80; bm = bmesh.new(); N = 14; rows = []
    for z in [14 - L * i / 40 for i in range(41)]: rows.append([bm.verts.new((1.25 * math.sin(a), -1.25 * math.cos(a) * 1.0, z)) for a in [math.pi * (.5 + k / N) for k in range(N + 1)]])
    for i in range(40):
        for k in range(N): bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    o = mesh_ob("chm", bm, st, g); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .08
    for s in (-1, 1): cyl("chr", .17, L, paint(0xe0402e, .0), g, loc=(s * 1.3, 0, 14 - L / 2), seg=14)
    for k in range(27): torus("chb", 1.36, .11, paint(0xf6bf2c, .0), g, loc=(0, 0, 13 - 3 * k), seg=24, rseg=8, arc=math.pi)
    return g
def eaglepole(t_sp, t_cv):
    """crossarm side-on; insulators slide apart, orange covers drop on"""
    w = planks(0x3a2618, 0x9a7048, False, 0); cyl("pol", 1.5, 40, planks(0x3a2618, 0x9a7048, False, 2), loc=(0, .6, -21.4), seg=36); box("arm", (21, 1.7, 1.7), w, loc=(0, 0, -.9), bevel=.12); [X.snowcap("asn", 3.0, 1.6, .3, None, (x, 0, -.08), seed=x, nu=14, nv=8) for x in (-9.2, 9.2)]
    out = []; om = paint(0xff8a1e, .0)
    for s in (-1, 1):
        g = insul((s * 4.3, 0, 2.3)); wire(-30, 30, g, (0, 0, .7), rz=math.pi / 2, step=1.2); [torus("clp", .98, .15, steel(0x9a9ea6, .3), g, loc=(0, q, .7), rot=(math.pi / 2, 0, 0), seg=28, rseg=8) for q in (-.5, .5)]
        for t, x in ((0, 4.3), (t_sp, 4.3), (t_sp + .45, 8.3), (t_sp + .6, 8.0), (4, 8.0)): key(g, "location", t, V((s * x, 0, 2.3)))
        c = empty("cov", (0, 0, 26), g); cyl("cvt", 1.25, 7, om, c, loc=(0, 0, .7), rot=(math.pi / 2, 0, 0), seg=40); cyl("cvb", 1.5, 1.9, om, c, loc=(0, 0, -.5), r2=1.15, seg=40); [torus("cvr", 1.27, .07, om, c, loc=(0, y, .7), rot=(math.pi / 2, 0, 0), seg=40, rseg=8) for y in (-3.4, -2, 2, 3.4)]
        d = .0 if s < 0 else .12
        for t, z in ((0, 26), (t_cv + d - .08, 26), (t_cv + d + .22, -.15), (t_cv + d + .32, .12), (t_cv + d + .42, 0)): key(c, "location", t, V((0, 0, z)))

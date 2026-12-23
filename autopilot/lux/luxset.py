"""LUX set: Sydney Opera House at dusk seen from a wet timber wharf. Shell geometry is the real construction:
every half-shell is a fan of great-circle ribs from one foot, all cut from spheres of the SAME radius."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import lux; from lux import *
from core import *
R_ALL = 25.0
from core import add_outline as core_outline

def slerp(a, b, t):
    w = a.angle(b); 
    return a.copy() if w < 1e-6 else (a * math.sin((1 - t) * w) + b * math.sin(t * w)) / math.sin(w)

def grid(name, P, UV, m, parent=None, thick=0.0, inner=None, flip=False):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); V_ = [[bm.verts.new(p) for p in row] for row in P]
    for i in range(len(P) - 1):
        for j in range(len(P[0]) - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if flip: q.reverse()
            try: f = bm.faces.new([V_[a][b] for a, b in q])
            except ValueError: continue
            for lp, (a, b) in zip(f.loops, q): lp[uvl].uv = UV[a][b]
            f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    if inner: me.materials.append(inner)
    if thick:
        s = ob.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = -1; s.use_rim = True
        if inner: s.material_offset = 1; s.material_offset_rim = 0
    return ob

def shell(g, x, y, h, yaw=0.0, wide=0.44, glass=True, R=R_ALL, lit=5.0):
    """apex leans forward (-Y), ridge falls away behind, each half stands on one narrow foot"""
    e = empty("shell", (x, y, 0), g); e.rotation_euler = (0, 0, yaw)
    A = Vector((0, -0.42 * h, h)); B = Vector((0, 0.62 * h, 0.40 * h)); w = wide * h; cs = None
    for sx in (-1, 1):
        F = Vector((sx * w, 0.12 * h, 0)); a, b = B - A, F - A; n = a.cross(b); cc = A + (n.cross(a) * b.length_squared + b.cross(n) * a.length_squared) / (2 * n.length_squared)
        d = math.sqrt(max(0.01, R * R - (cc - A).length_squared)); n.normalize(); c = min((cc + n * d, cc - n * d), key=lambda q: q.z); cs = c
        rr = math.hypot(A.y - c.y, A.z - c.z); aA, aB = math.atan2(A.z - c.z, A.y - c.y), math.atan2(B.z - c.z, B.y - c.y)
        nu, nv = 40, 40; P, UV = [], []; nr = max(3, round(h * 0.42))
        for i in range(nu + 1):
            t = i / nu; an = lerp(aA, aB, t); r0 = Vector((0, c.y + rr * math.cos(an), c.z + rr * math.sin(an))) - c; row, ur = [], []; L = r0.angle(F - c) * R
            for j in range(nv + 1):
                k = j / nv * 0.985; row.append(c + slerp(r0, F - c, k)); ur.append((t * nr, k * L / 1.9))
            P.append(row); UV.append(ur)
        grid("shellHalf", P, UV, shell_tiles(), e, 0.32, concrete(), flip=(sx > 0))
        for i in range(0, nu + 1, 5): tube("rib", [p + (c - p).normalized() * 0.42 for p in P[i][::4]], 0.13, concrete(), e, res=1)
        box("foot", (0.9, 1.3, 0.9), concrete(), e, loc=(F.x * 0.985, F.y, 0.35), bevel=0.12)
        if sx < 0: ML = P[0]
    if glass:
        G, U = [], []
        for j in range(2, len(ML)):
            p = ML[j]; t = j / (len(ML) - 1); row, ur = [], []
            for i in range(17):
                s = i / 16; q = Vector((lerp(p.x, -p.x, s) * 0.97, p.y + 0.10 * h * (1 - 0.4 * t) - math.sin(math.pi * s) * 0.20 * h * t ** 2, p.z - 0.02 * h)); row.append(q); ur.append((s * (0.25 + 0.75 * t), 1 - t))
            G.append(row); U.append(ur)
        grid("glass", G, U, lit_glass(lit), e)
    return e, cs

def opera(loc=(0, 0, 0), yaw=0.0):
    g = empty("operaLux", loc); g.rotation_euler = (0, 0, yaw); PZ = 4.2; top = empty("top", (0, 0, PZ), g); gr = granite()
    box("podium", (46, 78, PZ), gr, g, loc=(0, 14, PZ / 2)); box("podLip", (47, 79, 0.35), concrete(), g, loc=(0, 14, PZ), bevel=0.08); box("broadwalk", (56, 90, 1.2), gr, g, loc=(0, 12, 0.6))
    strip = NT("podStrip").out((0, 0, 0, 1), 0.3, Emission_Color=hexc(0xffb060), Emission_Strength=7.0)
    for s in (-1, 1): box("podWin", (0.1, 60, 0.7), strip, g, loc=(s * 23.05, 14, 2.9))
    box("podWinF", (36, 0.1, 0.7), strip, g, loc=(0, -25.05, 2.9))
    for x, k in ((-11.0, 1.0), (10.5, 0.84)):
        for y, h in ((-17.0, 9.5), (-8.5, 14.5), (2.5, 20.5)): shell(top, x, y * (0.95 if k < 1 else 1), h * k, lit=6.0 if h < 15 else 4.0)
        shell(top, x, 21.0, 12.5 * k, yaw=math.pi)
    for y, h, r in ((40, 6.5, 0), (45, 5.0, math.pi)): shell(top, -15, y, h, yaw=r)
    lampM = NT("lampW").out((0, 0, 0, 1), 0.3, Emission_Color=hexc(0xffd9a0), Emission_Strength=22.0)
    for k in range(14):
        for s in (-1, 1): sphere("bwLamp", 0.28, lampM, g, loc=(s * 26.5, -30 + k * 6.4, 3.2), seg=12, ring=8); cyl("bwPole", 0.06, 2.0, metal(), g, loc=(s * 26.5, -30 + k * 6.4, 2.1), seg=6)
    return g

def bridge(loc, yaw=0.0, L=420):
    g = empty("bridgeLux", loc); g.rotation_euler = (0, 0, yaw); st = metal(0x3a3b44, 0.6); a = L * 0.36
    f = lambda y, hh, z0: z0 + hh * (1 - (y / a) ** 2)
    for s in (-1, 1):
        N = 28; ys = [-a + 2 * a * i / N for i in range(N + 1)]; T = [Vector((s * 7, y, f(y, 62, 38))) for y in ys]; Bt = [Vector((s * 7, y, f(y, 78, 4))) for y in ys]
        tube("top", T, 1.3, st, g, res=1); tube("bot", Bt, 1.3, st, g, res=1)
        for i in range(N + 1):
            tube("vt", [T[i], Bt[i]], 0.5, st, g, res=0, smooth_pts=False)
            if i < N: tube("dg", [T[i], Bt[i + 1]] if i < N / 2 else [Bt[i], T[i + 1]], 0.42, st, g, res=0, smooth_pts=False)
            if Bt[i].z > 34: tube("hg", [Bt[i], Vector((s * 7, ys[i], 30))], 0.3, st, g, res=0, smooth_pts=False)
        for y in (-a - 6, a + 6): box("pylon", (7, 11, 62), stone(0x5b5048, 0x94846f, 0.1), g, loc=(s * 11, y, 31), bevel=0.6)
    box("deck", (20, L * 1.5, 2.4), st, g, loc=(0, 0, 30)); em = NT("brL").out((0, 0, 0, 1), 0.4, Emission_Color=hexc(0xffc070), Emission_Strength=30.0)
    for k in range(60): sphere("bl", 0.55, em, g, loc=(-10.4, -L * 0.72 + k * L * 0.0245, 33), seg=8, ring=6)
    return g

def globe_lamp(loc, h=3.4, parent=None, power=170):
    g = empty("globeLamp", loc, parent); m = metal(0x1a2320, 0.4); cyl("base", 0.17, 0.35, m, g, loc=(0, 0, 0.17), r2=0.09); cyl("pole", 0.055, h, m, g, loc=(0, 0, h / 2)); torus("ring", 0.09, 0.03, m, g, loc=(0, 0, h * 0.35), seg=24, rseg=8); cyl("cup", 0.1, 0.16, m, g, loc=(0, 0, h), r2=0.17)
    gl = NT("globeGlass").out((1, 0.9, 0.75, 1), 0.25, Emission_Color=hexc(0xffb765), Emission_Strength=9.0) if "globeGlass" not in bpy.data.materials else bpy.data.materials["globeGlass"]
    s = sphere("globe", 0.27, gl, g, loc=(0, 0, h + 0.3)); s.visible_shadow = False; light("POINT", Vector(loc) + Vector((0, 0, h + 0.3)), power, (1.0, 0.66, 0.34), 0.25, name="globeL"); return g

def bollard(loc, r=0.24, h=0.75):
    w = planks(0x1d130e, 0x5a3a26, False, 2); cyl("pile", r, h + 2.4, w, loc=(loc[0], loc[1], loc[2] + (h - 2.4) / 2), seg=20, r2=r * 0.93); s = NT("rope") if "rope" not in bpy.data.materials else None
    m = bpy.data.materials["rope"]
    if s: wv = s.n("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 14; wv.bands_direction = "DIAGONAL"; s.l(s.tc.outputs["Object"], wv.inputs["Vector"]); s.out(s.ramp(wv.outputs["Fac"], [(0.2, hexc(0x5a4024)), (0.8, hexc(0xc9a56a))]), 0.9, s.bump(wv.outputs["Fac"], 1.0, 0.02))
    for k in range(4): torus("coil", r * 1.04, 0.045, m, loc=(loc[0], loc[1], loc[2] + h * 0.5 + k * 0.075), rot=(random.uniform(-.06, .06), random.uniform(-.06, .06), 0), seg=32, rseg=10)

def gull(loc, rz=0.0, s=1.0):
    g = empty("gull", loc); g.rotation_euler = (0, 0, rz); g.scale = (s,) * 3; w = cloth(0xf1efe9, 30.0); gy = cloth(0x8d949e, 30.0); red = NT("beak").out(hexc(0xd8481c), 0.35) if "beak" not in bpy.data.materials else bpy.data.materials["beak"]; bk = metal(0x0a0a0c, 0.2)
    sphere("b", 0.17, w, g, loc=(0, 0, 0.3), scale=(0.75, 1.45, 0.8)).rotation_euler = (0.22, 0, 0); sphere("hd", 0.095, w, g, loc=(0, -0.2, 0.5)); sphere("nk", 0.09, w, g, loc=(0, -0.16, 0.42), scale=(1, 1, 1.3)); cyl("bk", 0.028, 0.14, red, g, loc=(0, -0.34, 0.485), rot=(math.pi / 2 + .1, 0, 0), r2=0.004)
    for x in (-1, 1):
        o = sphere("wg", 0.15, gy, g, loc=(x * 0.1, 0.07, 0.33), scale=(0.35, 1.75, 0.62)); o.rotation_euler = (0.2, 0, 0); sphere("ey", 0.015, bk, g, loc=(x * 0.07, -0.265, 0.52), seg=10, ring=6); cyl("lg", 0.011, 0.2, red, g, loc=(x * 0.05, 0, 0.1), seg=6); box("ft", (0.07, 0.09, 0.012), red, g, loc=(x * 0.05, -0.03, 0.006))
    cone = cyl("tl", 0.07, 0.24, bk, g, loc=(0, 0.33, 0.24), rot=(-math.pi / 2 + .25, 0, 0), r2=0.02); cone.scale = (1, 0.4, 1); return g

def branch(loc, n=260, spread=(1.7, 1.2, 0.9), seed=3, c=(0x7a2410, 0xe8702a)):
    r = random.Random(seed); bark = planks(0x1a100c, 0x4a3022, False, 0); L_ = leaf(*c); col = collection("leafC%d" % seed); bm = bmesh.new()
    pts = [(-0.05, 0, 0), (0.05, 0.02, 0), (0.09, 0.12, 0.012), (0.0, 0.3, -0.02), (-0.09, 0.12, 0.012)]; bm.faces.new([bm.verts.new(p) for p in pts]); lf = mesh_ob("leafP%d" % seed, bm, L_, coll=col, smooth=False)
    root = Vector(loc)
    for b in range(9):
        a = r.uniform(-0.5, 0.5); p = [root]; d = Vector((math.cos(a) * (-1 if loc[0] > 0 else 1), r.uniform(-.5, .5), r.uniform(-.35, .12)))
        for k in range(6): d += Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), -0.09)); p.append(p[-1] + d.normalized() * spread[0] / 5.0 * r.uniform(.7, 1.1))
        tube("tw", p, 0.017, bark, res=1)
        for k in range(n // 9):
            q = r.choice(p[1:]).lerp(r.choice(p[2:]), r.random() * .25); o = bpy.data.objects.new("lf", lf.data); link(o); o.location = q + Vector((r.gauss(0, .09), r.gauss(0, .09), r.gauss(-.05, .09))); o.rotation_euler = (r.uniform(-2.4, -.7), r.uniform(-.7, .7), r.uniform(0, 6.3)); o.scale = (r.uniform(.4, .8),) * 3

def wharf():
    sc = bpy.context.scene; sc.view_settings.exposure = 0.55; rnd = random.Random(4); dusk_world(1.15)
    sun = light("SUN", (0, 0, 60), 3.4, (1.0, 0.60, 0.40), 2.0, name="sunKey"); sun.rotation_euler = (math.radians(66), 0, math.radians(38))      # low warm sun, raking across the shells
    box("water", (4000, 4000, 0.1), water(), loc=(0, 0, -0.05))
    op = opera((5.0, 90.0, 0), math.radians(-70))
    for x, y, z, e, c in ((-34, 60, 3, 16000, (1, .74, .5)), (30, 48, 3, 26000, (1, .84, .68)), (-2, 44, 3, 22000, (1, .86, .72))): light("AREA", (x, y, z), e, c, 9, target=(4, 88, 14), name="flood")
    bridge((-120, 330, 0), math.radians(-68)); cols = [0x4a4350, 0x5c4f58, 0x3c3c4c, 0x6a5a5c]
    for k in range(46):
        h = rnd.uniform(22, 84) * (1.35 if k % 5 == 0 else 1); w = rnd.uniform(11, 20); box("tower", (w, w, h), windows_mat(cols[k % 4], k % 4), loc=(-60 + k * 6.6 + rnd.uniform(-3, 3), rnd.uniform(330, 420), h / 2))
    box("shore", (700, 60, 3), stone(0x15181a, 0x2f3a2a, 0.1), loc=(120, 330, 1.5))
    # ---- wharf: individual worn planks, joists, piles, kerb, lamps
    WZ = 1.25; pm = planks(); r = random.Random(9)
    for k in range(34):
        b = box("plank", (9.0, 0.262, 0.09), pm, loc=(r.uniform(-.06, .06), -4.8 + k * 0.285, WZ - 0.045 + r.uniform(-.008, .008)), bevel=0.014, rot=(r.uniform(-.012, .012), r.uniform(-.002, .002), r.uniform(-.004, .004)), seg=2)
        for x in (-2.7, -0.9, 0.9, 2.7):
            for dx in (-.05, .05): cyl("nail", 0.012, 0.01, metal(0x2a2320, 0.5, 0.6), loc=(x + dx, -4.8 + k * 0.285, WZ + 0.003), seg=8)
    box("kerb", (9.2, 0.26, 0.24), planks(0x2a1a12, 0x6a4530, False, 0), loc=(0, 4.95, WZ + 0.1), bevel=0.03); box("joist", (9, 0.3, 0.5), pm, loc=(0, 4.9, WZ - 0.36))
    for x in (-2.35, 0.55, 2.5): bollard((x, 5.25, WZ), 0.23, 0.8)
    globe_lamp((-2.0, 3.6, WZ), 3.5); globe_lamp((2.75, 1.2, WZ), 3.7, power=130)
    gull((0.55, 5.25, WZ + 0.8), math.radians(35), 1.15)
    branch((-3.3, 3.6, 7.0), n=700, spread=(2.6, 1.2, .9), seed=3); branch((3.5, 3.4, 7.5), n=800, spread=(2.9, 1.2, .9), seed=5)
    for k in range(16): o = rock_mesh("rk", r.uniform(.5, 1.2), stone(moss=0.7, wet=True), k, loc=(r.uniform(-5, 5), 6.6 + r.uniform(0, 2.6), -0.1)); o.rotation_euler = (0, 0, r.uniform(0, 6))
    # crate of oranges
    cr = empty("crate", (1.25, 2.2, WZ)); cr.rotation_euler = (0, 0, 0.32); wd = planks(0x5a3c22, 0xa87b48, False, 0)
    for z in (0.1, 0.27, 0.44):
        for s in (-1, 1): box("cs", (0.92, 0.025, 0.13), wd, cr, loc=(0, s * 0.3, z), bevel=0.006); box("ce", (0.025, 0.6, 0.13), wd, cr, loc=(s * 0.45, 0, z), bevel=0.006)
    for k in range(22): sphere("or", 0.105, orange_mat(), cr, loc=(-.34 + (k % 5) * .17 + r.uniform(-.02, .02), -.2 + (k // 5) * .14, 0.46 + r.uniform(-.02, .05)), seg=24, ring=12)
    light("AREA", (2.6, -1.8, WZ + 2.8), 150, (1.0, 0.72, 0.5), 1.6, target=(-0.82, 1.7, WZ + 1.5), name="pipKey"); light("AREA", (-2.4, 3.6, WZ + 2.4), 260, (1.0, 0.52, 0.27), 1.2, target=(-0.82, 1.7, WZ + 1.6), name="pipRim"); light("AREA", (-3.0, -2.2, WZ + 2.2), 80, (0.5, 0.55, 1.0), 3, target=(-0.82, 1.7, WZ + 1.3), name="pipFill")
    return dict(WZ=WZ, op=op)

# ------------------------------------------------------------------------------------------------ office at night
@cached
def brick(c1=0x5a2f24, c2=0x8a4c38):
    s = NT("lxBrick"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.world(), sp.inputs[0]); cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("ADD", sp.outputs["X"], sp.outputs["Y"]), cb.inputs[0]); s.l(sp.outputs["Z"], cb.inputs[1])
    b = s.n("ShaderNodeTexBrick"); s.l(cb.outputs[0], b.inputs["Vector"]); b.inputs["Scale"].default_value = 3.2; b.inputs["Mortar Size"].default_value = 0.018; b.inputs["Mortar Smooth"].default_value = 0.4; b.inputs["Color1"].default_value = hexc(c1); b.inputs["Color2"].default_value = hexc(c2); b.inputs["Mortar"].default_value = hexc(0x3c332d)
    n = s.noise(s.world(), 9, 6); col = s.mix(1.0, b.outputs["Color"], s.ramp(n, [(0.3, (.6, .58, .58, 1)), (.7, (1.2, 1.15, 1.1, 1))]), "MULTIPLY")
    return s.out(col, 0.85, s.bump(s.math("SUBTRACT", s.math("MULTIPLY", n, 0.5), s.math("MULTIPLY", b.outputs["Fac"], 1.4)), 0.8, 0.03))

@cached
def paper(c=0xf0e6cf, gridc=None):
    s = NT("lxPaper"); n = s.noise(s.tc.outputs["Object"], 3, 6); f = s.noise(s.tc.outputs["Object"], 60, 3); col = s.mix(1.0, hexc(c), s.ramp(n, [(0.3, (.86, .8, .7, 1)), (.6, WHT)]), "MULTIPLY")
    if gridc is not None:
        sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["Object"], sp.inputs[0]); g = None
        for ax in "XY": k = s.math("LESS_THAN", s.math("FRACT", s.math("MULTIPLY", sp.outputs[ax], 14)), 0.05); g = k if g is None else s.math("MAXIMUM", g, k)
        col = s.mix(s.math("MULTIPLY", g, 0.35), col, hexc(gridc))
    return s.out(col, 0.8, s.bump(s.math("ADD", n, s.math("MULTIPLY", f, .2)), 0.25, 0.01))

def flat(c, rough=0.5, **k):
    n = "fl%06x" % c
    return bpy.data.materials.get(n) or NT(n).out(hexc(c), rough, **k)
def glowm(c, st):
    n = "gl%06x_%g" % (c, st)
    return bpy.data.materials.get(n) or NT(n).out((0, 0, 0, 1), 0.4, Emission_Color=hexc(c), Emission_Strength=st)

def sail_lines(parent, m, r=0.006, s=1.0, z=0.004, loc=(0, 0, 0), sails=((-.42, .24), (-.22, .34), (.04, .48), (.36, .30))):
    g = empty("sails", loc, parent); g.scale = (s,) * 3
    for x, h in sails:
        top = Vector((x - .30 * h, h, z)); foot = Vector((x + .05 * h, 0, z)); back = Vector((x + .62 * h, .0, z))
        tube("sl", [top.lerp(back, t) + Vector((.30 * h * math.sin(math.pi * t) * .8, .34 * h * math.sin(math.pi * t), 0)) for t in [i / 12 for i in range(13)]], r, m, g); tube("sm", [top.lerp(foot, t) + Vector((-.09 * h * math.sin(math.pi * t) * -1.6, 0, 0)) for t in [i / 8 for i in range(9)]], r, m, g)
    tube("sb", [Vector((-.62, 0, z)), Vector((0, .006, z)), Vector((.66, 0, z))], r, m, g); tube("sb2", [Vector((-.66, -.07, z)), Vector((.7, -.065, z))], r * .8, m, g, smooth_pts=False); return g

def desk_lamp(loc, rz=0.0, power=60):
    g = empty("dlamp", loc); g.rotation_euler = (0, 0, rz); br = metal(0xa8803a, 0.28); gr = NT("bankG").out(hexc(0x0d5a38), 0.12, Emission_Color=hexc(0x1fae68), Emission_Strength=0.35, Coat_Weight=0.6) if "bankG" not in bpy.data.materials else bpy.data.materials["bankG"]
    cyl("lb", 0.13, 0.035, br, g, loc=(0, 0, 0.018)); tube("ls", [Vector((0, 0.02, 0)), Vector((0, 0.05, .25)), Vector((0, 0, .42))], 0.014, br, g); sh = cyl("lsh", 0.115, 0.42, gr, g, loc=(0, -0.02, .45), rot=(0, math.pi / 2, 0), seg=32); sh.scale = (0.75, 1, 1); b = cyl("lbulb", .04, .3, glowm(0xffc67a, 30), g, loc=(0, -0.02, .395), rot=(0, math.pi / 2, 0)); b.visible_shadow = False; sh.visible_shadow = False
    p = g.matrix_basis @ Vector((0, -.03, .34)); light("AREA", p, power, (1, .72, .42), .3, target=(p.x, p.y - .1, 0), name="deskL")

def office(mess=0):
    sc = bpy.context.scene; sc.view_settings.exposure = 0.6; dusk_world(0.7); r = random.Random(3)
    box("floor", (9, 7, .1), planks(0x24150e, 0x5e3a24, False, 0), loc=(0, 0, -.05))
    for x0, x1 in ((-4.5, -1.95), (.15, 4.5)): box("wall", (x1 - x0, .3, 4.2), brick(), loc=((x0 + x1) / 2, 2.45, 2.1))
    box("wallu", (2.1, .3, 1.1), brick(), loc=(-.9, 2.45, .55)); box("wallt", (2.1, .3, .7), brick(), loc=(-.9, 2.45, 3.85))
    for x in (-4.5, 4.5): box("wallS", (.3, 7, 4.2), brick(), loc=(x, 0, 2.1))
    fr_ = planks(0x3a2416, 0x6e482c, False, 2)
    for x in (-1.95, -1.25, -.55, .15): box("wf", (.07, .16, 2.45), fr_, loc=(x, 2.34, 2.3), bevel=.01)
    for z in (1.1, 1.95, 2.75, 3.5): box("wf", (2.2, .15, .07), fr_, loc=(-.9, 2.34, z), bevel=.01)
    box("sill", (2.4, .34, .07), fr_, loc=(-.9, 2.2, 1.08), bevel=.015); pt = empty("pot", (.02, 2.18, 1.115)); cyl("potb", .09, .17, flat(0xb4552e, .7), pt, loc=(0, 0, .085), r2=.12)
    for k in range(26): o = sphere("pl", .075, leaf(0x1d4a20, 0x5a9a3c), pt, loc=(r.gauss(0, .1), r.gauss(0, .06), .27 + abs(r.gauss(0, .1))), scale=(.45, .1, 1), seg=8, ring=6); o.rotation_euler = (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6))
    box("water", (900, 900, .1), water(), loc=(0, 480, -14)); bridge((-20, 210, -14), math.radians(-82), 330)
    for k in range(20): box("tw", (13, 13, 60), windows_mat(0x4a4350, k % 4), loc=(-120 + k * 13, 330 + r.uniform(-20, 20), r.uniform(-30, 8)))
    # desk
    D = empty("desk", (0, 0.25, 0)); wd = planks(0x3a1f12, 0x7d4a2a, False, 0); box("dt", (3.3, 1.35, .08), wd, D, loc=(0, 0, .9), bevel=.02); box("de", (3.34, .05, .13), planks(0x2a160d, 0x5a3420, False, 0), D, loc=(0, -.68, .87), bevel=.012)
    box('modesty', (1.9, .05, .84), wd, D, loc=(0, .3, .43))
    for x in (-1.25, 1.25):
        box("dc", (.72, 1.2, .84), wd, D, loc=(x, 0, .43), bevel=.02)
        for z in (.18, .45, .7): box("dr", (.6, .03, .22), planks(0x43261a, 0x8a5433, False, 0), D, loc=(x, -.61, z), bevel=.012); sphere("kn", .024, metal(0xa8803a, .3), D, loc=(x, -.64, z), seg=16, ring=10)
    T = .945; pm = paper(0xf0e6cf); ik = flat(0x1b2340, .7)
    sh = box("sheet", (1.25, .86, .006), pm, loc=(-.05, .08, T)); sh.rotation_euler = (0, 0, .04); sail_lines(sh, ik, .0065, .95, loc=(0, -.2, 0))
    desk_lamp((1.05, .55, T), -.25); mg = empty("mug", (-1.15, .02, T)); cyl("mgb", .062, .13, flat(0xc8322a, .25), mg, loc=(0, 0, .065), seg=32); torus("mgh", .042, .011, flat(0xc8322a, .25), mg, loc=(.075, 0, .07), rot=(math.pi / 2, 0, 0), seg=20, rseg=8); cyl("mgc", .054, .004, flat(0x2a140a, .1), mg, loc=(0, 0, .128)); jr = empty("jar", (.68, .52, T)); cyl("jb", .06, .14, metal(0x6a7078, .3), jr, loc=(0, 0, .07))
    for k in range(6): cyl("pc", .0085, .24, flat([0xe8b51e, 0x2f62e8, 0xd23b2e][k % 3]), jr, loc=(r.uniform(-.03, .03), r.uniform(-.03, .03), .17), rot=(r.uniform(-.2, .2), r.uniform(-.2, .2), 0), seg=6)
    for k in range(4): cyl("roll", .035, r.uniform(.7, .95), paper(0xe6dcc4), loc=(-.95 + .06 * k, .62 + .02 * k, T + .035 + (.05 if k == 3 else 0)), rot=(0, math.pi / 2, .1 * k - .1), seg=20)
    ru = box("ruler", (.62, .045, .008), planks(0x9a7436, 0xd4ab62, False, 0), loc=(.42, -.28, T)); ru.rotation_euler = (0, 0, -.35)
    # wall: pinned plans, clock, shelf
    for x, z, w, h, a in ((.78, 2.55, .82, .6, .03), (1.62, 2.72, .62, .78, -.05), (.82, 1.88, .62, .46, -.04), (1.55, 1.86, .74, .5, .05)):
        p = box("pin", (w, h, .006), paper(0xe9dfc8) if z > 2 else paper(0x1f4a86, 0x9fc4ee), loc=(x, 2.285, z)); p.rotation_euler = (math.pi / 2, a, 0); sail_lines(p, ik if z > 2 else flat(0xdfeaff), .006, w * .72, loc=(0, -h * .22, 0)); sphere("tk", .016, flat(0xd23b2e, .3), p, loc=(0, h * .45, .012), seg=12, ring=8)
    box("shelf", (2.0, .32, .05), fr_, loc=(3.2, 2.14, 2.2)); x = 2.35
    while x < 4.0: w = r.uniform(.045, .1); h = r.uniform(.25, .4); box("bk", (w, .22, h), flat(r.choice([0x7a2f28, 0x2f4a5a, 0x4a5a34, 0xb08a4a, 0x3a2f4a]), .6), loc=(x + w / 2, 2.12, 2.225 + h / 2), bevel=.008); x += w + .006
    if mess:
        for k in range(mess): o = rock_mesh("crump", r.uniform(.045, .085), pm, k + 3, sub=3, flat=.9, rough=.9, loc=(r.uniform(-1.4, 1.4), r.uniform(-.3, .75), T + .05) if k % 2 else (r.uniform(-2.2, 2.2), r.uniform(-1.5, -.55), .06)); o.rotation_euler = (r.random() * 6,) * 3
        for x, n in ((-1.32, 60), (1.42, 90)):
            for k in range(n // 3): q = box("stk", (.34, .46, .012), pm, loc=(x + r.uniform(-.015, .015), .35 + r.uniform(-.015, .015), T + .008 + k * .0135)); q.rotation_euler = (0, 0, r.uniform(-.06, .06))
    light("AREA", (-.9, 2.0, 2.5), 90, (.62, .5, 1.0), 2.0, target=(-.4, -.6, .8), name="winL"); light("AREA", (2.2, -2.6, 3.4), 130, (1, .74, .5), 1.4, target=(0, 1, 1.2), name="keyL"); light("AREA", (.3, -2.6, .9), 26, (1, .7, .5), 1.6, target=(0, 0, .5), name="lowL"); light("AREA", (-3.2, -2.5, 2.8), 50, (.5, .55, 1), 2.5, target=(0, 1, 1), name="fillL"); light("POINT", (1.1, 1.8, 3.4), 60, (1, .6, .3), .2, name="wallL")
    return dict(T=T)

# ------------------------------------------------------------------------------------------------ building site at golden hour
def crane(loc, yaw=0.0, H=34, J=30):
    g = empty("crane", loc); g.rotation_euler = (0, 0, yaw); y = metal(0xe0a01c, .45, .25); w = .75
    def lat(p, q, n, ax, ay):
        for sx in (-1, 1):
            for sy in (-1, 1): tube("ch", [p + ax * sx * w + ay * sy * w, q + ax * sx * w + ay * sy * w], .1, y, g, res=1, smooth_pts=False)
        for i in range(n):
            a, b = p.lerp(q, i / n), p.lerp(q, (i + 1) / n)
            for f1, f2 in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): tube("br", [a + ax * f1[0] * w + ay * f1[1] * w, b + ax * f2[0] * w + ay * f2[1] * w], .05, y, g, res=0, smooth_pts=False)
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); lat(Vector((0, 0, 0)), Vector((0, 0, H)), 15, X, Y); lat(Vector((-9, 0, H + .8)), Vector((J, 0, H + .8)), 18, Y, Z); box("cw", (3, 2, 2.2), concrete(), g, loc=(-8, 0, H - .4)); box("cab", (1.8, 1.7, 2), flat(0xe0a01c, .4), g, loc=(1.6, -1.2, H - .6), bevel=.1); box("cabw", (1.2, .05, 1), glowm(0xffd08a, 4), g, loc=(1.7, -2.07, H - .4)); return g

def segment(m=None, L=3.2):
    """precast Y-shaped rib segment"""
    g = empty("segment"); m = m or concrete(); pts = [Vector((L * (i / 10 - .5), 0, .42 * math.sin(math.pi * i / 10))) for i in range(11)]
    for s in (-1, 1): tube("sg", [p + Vector((0, s * .32, .16)) for p in pts], .17, m, g, res=2)
    tube("sgk", pts, .15, m, g, res=2)
    for i in range(0, 11, 2): box("web", (.1, .7, .14), m, g, loc=pts[i] + Vector((0, 0, .1)))
    for x in (pts[0], pts[-1]): box("end", (.16, .96, .48), m, g, loc=x + Vector((0, 0, .08)), bevel=.03)
    return g

def site(roof=1.0, molds=0, far=False):
    sc = bpy.context.scene; sc.view_settings.exposure = 0.95; dusk_world(1.25); r = random.Random(6); sun = light("SUN", (0, 0, 60), 4.2, (1, .62, .36), 1.6, name="sunS"); sun.rotation_euler = (math.radians(68), 0, math.radians(42))
    s = NT("mud"); w = s.world(); a = s.noise(w, .5, 6); f = s.noise(w, 7, 5); pud = s.ramp(a, [(.50, BLK), (.53, WHT)]); col = s.mix(pud, s.ramp(f, [(.3, hexc(0x4a3022)), (.7, hexc(0x94694a))]), hexc(0x2a1c16)); mud = s.out(col, s.mix(pud, (.8,) * 3 + (1,), (.04,) * 3 + (1,)), s.bump(s.math("MULTIPLY", s.math("ADD", f, a), s.math("SUBTRACT", 1.0, pud)), 1.0, .09))
    box("mud", (90, 60, .2), mud, loc=(0, 20, -.1)); box("water", (3000, 3000, .1), water(), loc=(0, 0, -.6)); bridge((-120, 320, 0), math.radians(-68))
    for k in range(34): h = r.uniform(18, 55); box("tw", (14, 14, h), windows_mat([0x4a4350, 0x5c4f58, 0x3c3c4c][k % 3], k % 4), loc=(-50 + k * 7, r.uniform(330, 400), h / 2))
    g = empty("half", (4, 44, 3.0)); g.rotation_euler = (0, 0, math.radians(-66)); box("pod", (40, 60, 6), granite(), g, loc=(0, 8, -3))
    if roof > 0:
        for y, h, k in ((-14, 12, 1.0), (-2, 18, roof)): 
            e, c = shell(g, 0, y, h, glass=False)
            if y == -2 or roof < .9:
                for o in list(e.children):
                    if o.name.startswith("shellHalf"): o.hide_render = True
    for q in range(11): x = -15 + q * 3.1; tube("scv", [Vector((x, 25.5, 0)), Vector((x, 25.5, 9))], .055, metal(0x8a8f96, .35, .2), res=1, smooth_pts=False); tube("scv", [Vector((x, 24.2, 0)), Vector((x, 24.2, 9))], .055, metal(0x8a8f96, .35, .2), res=1, smooth_pts=False)
    for z in (2.6, 5.2, 7.8):
        box("scd", (31.5, 1.3, .08), planks(0x4a3020, 0x9a6e44, False, 0), loc=(.5, 24.85, z))
        for y in (24.2, 25.5): tube("sch", [Vector((-15.2, y, z + 1)), Vector((16.2, y, z + 1))], .045, metal(0x8a8f96, .35, .2), res=1, smooth_pts=False)
    crane((17, 42, 0), math.radians(168), 36, 32); fm = metal(0x24262a, .4)
    for x, y in ((-5.2, 11), (6.4, 9)):
        cyl("fp", .07, 5, fm, loc=(x, y, 2.5)); [box("fh", (.5, .16, .4), glowm(0xffe2b0, 26), loc=(x + d, y - .1, 5.0), bevel=.03) for d in (-.32, .32)]; light("SPOT", (x, y - .3, 5), 900, (1, .78, .5), .25, target=(x * .2, y - 6, 0), name="fl").data.spot_size = 1.7
    # barrels, planks, sandbags, cones
    for x, y, c in ((-3.4, 4.6, 0x2a5a7a), (-3.95, 5.3, 0x9a3a24), (4.2, 5.0, 0x2a5a7a)):
        m = metal(c, .4, .45); cyl("bar", .3, .88, m, loc=(x, y, .44), seg=40); [torus("brg", .305, .022, m, loc=(x, y, z), seg=40, rseg=8) for z in (.03, .3, .58, .86)]
    for k in range(7): box("pile", (2.6, .2, .06), planks(0x5a3c22, 0xb08450, False, 0), loc=(3.3 + r.uniform(-.1, .1), 3.6 + r.uniform(-.1, .1) + .2 * (k % 3), .04 + .065 * (k // 3))).rotation_euler = (0, 0, .25 + r.uniform(-.05, .05))
    for x, y in ((-2.3, 3.3), (2.0, 5.6)): cyl("cone", .17, .5, flat(0xf0641a, .45), loc=(x, y, .27), r2=.025, seg=32); cyl("cst", .115, .1, flat(0xf4f0e6, .4), loc=(x, y, .3), r2=.087, seg=32); box("cbs", (.42, .42, .04), flat(0xf0641a, .45), loc=(x, y, .02), bevel=.01)
    light("AREA", (3, -3, 3.5), 200, (1, .76, .52), 2, target=(0, 2.5, .5), name="keyS"); return dict(half=g)

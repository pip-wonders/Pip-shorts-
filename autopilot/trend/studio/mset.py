"""meteor sets: snowy hill at night, open space with a real Earth, edge of the atmosphere, pencil macro, air crowd, window sill"""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import lux; from lux import *
from core import *
import xset as X; from xset import *
V = Vector
def nz(x, y, s, k=0): return noise.noise(V((x * s, y * s, k)))
# ------------------------------------------------------------------ hill
def hz(x, y): return (.9 * math.exp(-((x + .1) / 4.5) ** 2 - ((y - .6) / 3.2) ** 2)) - 2.6 * ss(2.5, 16, y) + .10 * nz(x, y, .5, 1) + .5 * ss(4, 14, abs(x)) * (nz(x, y, .16, 4) + .5) * (1 if y < 20 else 1) + 1.3 * ss(18, 60, y) * nz(x, y, .06, 7)
def hill(exposure=1.55, cabin=True):
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; night(1.0, aurora=0, stars=2.2); lux.HAZE.update(col=(.10, .16, .40), near=25., far=330., maxf=.62)
    s = light("SUN", (0, 0, 60), 3.0, (.66, .78, 1.0), 1.0, name="moonK"); s.rotation_euler = (math.radians(50), 0, math.radians(-38))
    grid_mesh("ground", 70, 110, 190, 300, lambda x, y: hz(x, y + 45), snow(), loc=(0, 45, 0)); r = random.Random(3)
    def mt(x, y): return -6 + 42 * max(0, 1 - abs(y - 150) / 60) * (.35 + abs(noise.noise(V((x * .018, y * .012, 3)))) * 1.5 + .25 * nz(x, y, .08, 2))
    grid_mesh("mtn", 420, 130, 210, 60, lambda x, y: mt(x, y + 150), snow(), loc=(0, 150, 0))
    for k in range(34):
        y = r.uniform(9, 48); x = r.choice((-1, 1)) * r.uniform(2.2 + y * .10, 4 + y * .40); pine((x, y, hz(x, y) - .15), r.uniform(3.0, 5.4), k % 5 + 1)
    for x, y, h in ((-3.6, 3.6, 3.6), (4.0, 4.8, 4.4)): pine((x, y, hz(x, y) - .1), h, 7)
    if cabin:
        for x, y, w, c in ((-2.9, 15.5, .35, 0x9a3b34), (3.4, 21, -.35, 0x3d6a5c), (-.9, 33, .1, 0xc08a3a)): house((x, y, hz(x, y) - .1), w, c=c, lights=False, seed=int(y)); light("POINT", (x + 1, y - 5, hz(x, y) + 1.5), 170, (1, .6, .3), .5, name="cabL")
    light("AREA", (-2.5, -3.5, 3.5), 60, (.7, .82, 1), 2.5, target=(0, 1, 1), name="fillF")
# ------------------------------------------------------------------ space
def earthmat(cloud=1.0, glowk=.55, cs=1.0, city=0.):
    s = NT("earthM"); im = s.n("ShaderNodeTexImage"); im.image = bpy.data.images.load("/home/claude/PROJECT/earth.png"); im.projection = "SPHERE"; im.interpolation = "Cubic"; s.l(s.tc.outputs["Object"], im.inputs["Vector"])
    nv = s.n("ShaderNodeVectorMath", operation="NORMALIZE"); s.l(s.tc.outputs["Object"], nv.inputs[0]); v = nv.outputs[0]; a = s.noise(v, 3.2 * cs, 9, .62, .9); b = s.noise(v, 14 * cs, 8, .65, .5); k = s.ramp(s.math("MULTIPLY_ADD", b, .34, s.math("MULTIPLY", a, .72)), [(.52, BLK), (.68, WHT)])
    col = s.mix(s.math("MULTIPLY", k, .92 * cloud), im.outputs["Color"], (.95, .97, 1, 1)); lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; rim = s.ramp(lw.outputs["Facing"], [(.45, BLK), (.8, (.25,) * 3 + (1,)), (1, WHT)] if not city else [(.80, BLK), (.95, (.35,) * 3 + (1,)), (1, WHT)]); col = s.mix(rim, col, hexc(0x6fb4ff))
    em = s.mix(rim, (.0, .0, .0, 1), hexc(0x4f9dff))
    if city:
        vo = s.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 190; s.l(v, vo.inputs["Vector"]); sc_ = s.n("ShaderNodeSeparateColor"); s.l(vo.outputs["Color"], sc_.inputs[0]); cl_ = s.noise(v, 26, 5, .7); pt = s.ramp(vo.outputs["Distance"], [(.0, WHT), (.34, BLK)]); dn = s.ramp(cl_, [(.46, BLK), (.62, WHT)]); li = s.math("MULTIPLY", s.math("MULTIPLY", pt, s.math("POWER", sc_.outputs[0], 1.6)), s.math("MULTIPLY", dn, s.math("SUBTRACT", 1.0, s.math("MULTIPLY", k, .8)))); em = s.mix(1.0, em, s.mix(li, (0, 0, 0, 1), tuple(c * city for c in hexc(0xffa94a)[:3]) + (1,)), "ADD")
    m = s.out(col, s.mix(k, (.35,) * 3 + (1,), (.9,) * 3 + (1,)), None, Emission_Color=em, Emission_Strength=glowk); m.cycles.emission_sampling = "NONE"; m["nohaze"] = 1; return m
def halo(R, parent, k=1.03, st=2.2):
    m = bpy.data.materials.new("haloM"); t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; f = 1 - math.sqrt(1 - 1 / k ** 2); e[0].position, e[0].color = f - .35, (0, 0, 0, 1); e[1].position, e[1].color = 1, (0, 0, 0, 1); e.new(f).color = (1, 1, 1, 1); e.new(f + (1 - f) * .45).color = (.28, .28, .28, 1)
    L(lw.outputs["Facing"], r.inputs[0]); em = N("ShaderNodeEmission"); em.inputs[0].default_value = hexc(0x4aa0ff); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = st; L(r.outputs[0], mu.inputs[0]); L(mu.outputs[0], em.inputs[1]); tr = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); o = N("ShaderNodeOutputMaterial"); g = N("ShaderNodeNewGeometry"); mx = N("ShaderNodeMixShader"); L(g.outputs["Backfacing"], mx.inputs[0]); L(ad.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; m["nohaze"] = 1
    o = sphere("glow", R * k, m, parent, seg=128, ring=64); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def earth(loc, R, rot=(0, 0, 0), cloud=1.0, kh=1.03, seg=160, cs=1.0, city=0.):
    g = empty("earthG", loc); q = empty("earthS", (0, 0, 0), g); q.rotation_euler = rot; o = sphere("earth", R, earthmat(cloud, .55, cs, city), q, seg=seg, ring=seg // 2); halo(R, g, kh); return g, q
def space(exposure=.9, sun=(50, 0, 50), e=4.2, neb=(.10, .07, .22)):
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; space_world(1.0, neb, 2.0); lux.HAZE.update(col=(0, 0, 0), near=4000., far=5000., maxf=0.)
    s = light("SUN", (0, 0, 0), e, (1, .95, .86), .5, name="sunK"); s.rotation_euler = tuple(math.radians(a) for a in sun); light("AREA", (3, -5, -2), 120, (.45, .6, 1), 4, target=(0, 0, 0), name="fill")
def rockm(c1=0x4a403c, c2=0xa8978a):
    s = NT("astro"); v = s.tc.outputs["Object"]; a = s.noise(v, .9, 9, .66); b = s.noise(v, 7, 6, .62); vo = s.n("ShaderNodeTexVoronoi", feature="SMOOTH_F1"); vo.inputs["Scale"].default_value = 1.5; s.l(v, vo.inputs["Vector"]); cr = s.ramp(vo.outputs["Distance"], [(.10, BLK), (.34, WHT)])
    col = s.mix(s.math("MULTIPLY", b, .5), s.ramp(a, [(.3, hexc(c1)), (.7, hexc(c2))]), s.ramp(b, [(.35, hexc(c1)), (.7, hexc(0xc9b8a4))])); h = s.math("ADD", s.math("MULTIPLY", cr, 1.0), s.math("ADD", s.math("MULTIPLY", b, .5), a)); return s.out(col, .95, s.bump(h, 1.0, .25))
def asteroid(loc, R, seed=4):
    g = empty("astG", loc); rr = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); C = [(V((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(), rr.uniform(.12, .38)) for _ in range(34)]
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + .34 * noise.noise(d * 1.1 + V((seed, 2, 3))) + .10 * noise.noise(d * 3 + V((1, seed, 3))) + .035 * noise.noise(d * 9)
        for c, w in C:
            a = (d - c).length / w
            if a < 1.25: k += w * (-.30 * (1 - a * a) if a < 1 else .0) + w * .075 * math.exp(-((a - 1) / .16) ** 2)
        v.co = d * R * k; v.co.x *= 1.25
    o = mesh_ob("ast", bm, rockm(), g); return g, o
def pebbles(n, x, y, z, seed=2, r=(.03, .12), c=None, vel=None, T=3.):
    """grains of the stream: real little crystals"""
    rr = random.Random(seed); M = [NT("peb%d" % k).out(hexc(c_), .35, None, Coat_Weight=.5) for k, c_ in enumerate((0xd9a24a, 0xb98a5a, 0xe6cf9a, 0x9a6a48))]
    for k in range(n):
        o = rock_mesh("grn", rr.uniform(*r), M[k % 4], k + seed, 2, .85, .5, loc=(rr.uniform(*x), rr.uniform(*y), rr.uniform(*z))); [setattr(p, "use_smooth", False) for p in o.data.polygons]; o.rotation_euler = [rr.uniform(0, 6) for _ in range(3)]
        if vel: a = o.location.copy(); q = V(vel) * rr.uniform(.8, 1.2); key(o, "location", 0, a); key(o, "location", T, a + q * T); key(o, "rotation_euler", 0, V(o.rotation_euler)); key(o, "rotation_euler", T, V([e + rr.uniform(-2, 2) for e in o.rotation_euler])); linear(o)
def linear(o):
    for fc in fcurves_of(o.id_data):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
LON = 1.2
def edge(exposure=.8, h=14., spin=None, T=3., R=300., lat=1.0, e=1.5, cloud=.85):
    """high above the Earth, looking along the curved blue horizon"""
    space(exposure + .25, (52, 0, 28), e, (.045, .065, .24)); bpy.data.lights["sunK"].color = (.55, .72, 1); g, q = earth((0, 40, -R - h), R, (lat, .0, LON), cloud, 1.022, 220, 6., 22.)
    if spin: key(q, "rotation_euler", 0, V((lat, .0, LON))); key(q, "rotation_euler", T, V((lat + spin * .5, .0, LON))); linear(q)
    return g, q
# ------------------------------------------------------------------ pencil
def pencil(exposure=.8):
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; w = bpy.data.worlds.new("desk"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .09, .2, 1); lux.HAZE.update(maxf=0., near=900., far=1000.)
    g = empty("pcl", (0, 0, 0)); wq = NT('pwood'); wa = wq.noise(wq.map((2.2, 2.2, .10)), 1.5, 7, .6, .5); wd = wq.out(wq.ramp(wa, [(.3, hexc(0xc88f58)), (.7, hexc(0xf6d5a4))]), .6, wq.bump(wa, .35, .04)); gr = NT("graph"); n = gr.noise(gr.tc.outputs["Object"], 6, 8, .7); gm = gr.out(gr.ramp(n, [(.3, hexc(0x17181c)), (.7, hexc(0x4a4d55))]), .32, gr.bump(n, .7, .08), Metallic=.55)
    def cone(name, r1, r2, z1, z2, m, seg=64, wob=0.):
        bm = bmesh.new(); N = 14; R_ = []
        for i in range(N + 1):
            u = i / N; z = z1 + (z2 - z1) * u; r = r1 + (r2 - r1) * u; R_.append([bm.verts.new((r * math.cos(a) * (1 + .012 * noise.noise(V((a * 3, z, 1)))), r * math.sin(a), z + (wob * math.cos(6 * a) * (1 if i == 0 else 0)))) for a in [2 * math.pi * j / seg for j in range(seg)]])
        for i in range(N):
            for j in range(seg): bm.faces.new((R_[i][j], R_[i][(j + 1) % seg], R_[i + 1][(j + 1) % seg], R_[i + 1][j]))
        bm.faces.new(R_[-1]); return mesh_ob(name, bm, m, g)
    cone("tip", 1.25, .55, -1.9, -.10, gm); cone("pwd", 4.3, 1.25, -10.2, -1.85, wd); cyl("top", .56, .1, gm, g, loc=(0, 0, -.08), seg=48); cyl("pbd", 5.0, 20, carpaint(0xf2b21e), g, loc=(0, 0, -21), seg=6)
    for k, (x, y, z, r, c) in enumerate(((-9, 26, 6, 8, 0xffa040), (10, 30, -2, 9, 0x4aa8ff), (-12, 34, -12, 9, 0xff6a4a), (7, 26, 12, 6, 0xffd27a), (1, 40, 3, 12, 0x3a6ad0))): glow("glow", r, hexc(c), .42, loc=(x, y, z))
    light("AREA", (-5, -6, 6), 900, (1, .88, .7), 3, target=(0, 0, -1), name="k"); light("AREA", (6, 2, 3), 700, (.45, .65, 1), 3, target=(0, 0, -1), name="r"); light("AREA", (0, -8, -3), 160, (1, .9, .8), 4, target=(0, 0, -2), name="f"); return g
def sandgrain(loc, s=.5):
    """the real thing: a chipped glassy crystal"""
    q = NT("quartz"); n = q.noise(q.tc.outputs["Object"], 3.2, 7, .65); m = q.out(q.ramp(n, [(.3, hexc(0xb5762a)), (.55, hexc(0xf0b653)), (.75, hexc(0xffe7ae))]), .16, q.bump(n, .35, .05), Coat_Weight=1., Subsurface_Weight=.35, Subsurface_Scale=.3, Emission_Color=hexc(0xffa030), Emission_Strength=.12); o = rock_mesh("qz", s, m, 9, 2, .92, .55, loc=loc); [setattr(p, "use_smooth", False) for p in o.data.polygons]; b = o.modifiers.new("b", "BEVEL"); b.width = .018; b.segments = 2; return o
# ------------------------------------------------------------------ air crowd
def airmat(seq, name="airM", base=0xbfe6ff):
    """seq [(t, hex, strength)]: the crowd heats up"""
    m = NT(name).out(hexc(seq[0][1]), .10, None, Coat_Weight=1.0, Emission_Color=hexc(seq[0][1]), Emission_Strength=seq[0][2]); m.cycles.emission_sampling = "NONE"; m["nohaze"] = 1; p = m.node_tree.nodes["Principled BSDF"]
    for t, c, st in seq:
        for k, v in (("Emission Color", hexc(c)), ("Emission Strength", st), ("Base Color", hexc(c))): p.inputs[k].default_value = v; p.inputs[k].keyframe_insert("default_value", frame=fr(t))
    return m
# ------------------------------------------------------------------ window sill
def winroom(exposure=1.0):
    """warm room, big window, snowy morning outside"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; w = bpy.data.worlds.new("morn"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .58, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9; lux.HAZE.update(col=(.62, .74, 1.0), near=14., far=90., maxf=.7)
    wl = siding(0x4f7f78); wh = siding(0xf2ece0)
    for k in range(20):
        x = -3.9 + k * .41
        if abs(x + .55) < 1.25: box("wall", (.4, .12, 1.3), wl, loc=(x, 2.5, .55), bevel=.015); box("wall", (.4, .12, 2), wl, loc=(x, 2.5, 4.3), bevel=.015)
        else: box("wall", (.4, .12, 5), wl, loc=(x, 2.5, 2.4), bevel=.015)
    X0 = -.55
    for s in (-1, 1): box("wf", (.16, .2, 2.4), wh, loc=(X0 + s * 1.3, 2.405, 2.3), bevel=.02)
    for z in (1.16, 3.44): box("wf", (2.9, .2, .16), wh, loc=(X0, 2.42, z), bevel=.02)
    box("wm", (.07, .08, 2.3), wh, loc=(X0, 2.445, 2.3)); box("wm", (2.6, .08, .07), wh, loc=(X0, 2.46, 2.3)); box("sill", (3.1, .62, .1), wh, loc=(X0, 2.18, 1.12), bevel=.03)
    for s in (-1, 1):
        for k in range(7): cyl("curt", .1, 2.9, cloth(0xc8452e if s else 0), loc=(X0 + s * (1.45 + k * .1), 2.28 + .05 * (k % 2), 2.3), seg=14)
    [box("flr", (.42, 9, .08), planks(0x6a4028, 0xb07a48, False, 1), loc=(-4 + k * .425, -1.5, -.04), bevel=.008) for k in range(20)]; box("skirt", (9, .16, .24), wh, loc=(0, 2.42, .12), bevel=.02)
    cyl("rod", .03, 4.2, metal(0xd8a63a, .25), loc=(X0, 2.2, 3.78), rot=(0, math.pi / 2, 0))
    grid_mesh("yard", 60, 70, 60, 70, lambda x, y: .3 * nz(x, y, .2) - .6, snow(), loc=(0, 38, 0)); r = random.Random(4); [pine((r.uniform(-9, 9), r.uniform(9, 26), -.6), r.uniform(3.5, 6), k % 5 + 1) for k in range(12)]
    s = light("SUN", (0, 0, 20), 3.2, (1, .84, .62), 1.0, name="sun"); s.rotation_euler = (math.radians(-58), 0, math.radians(18)); light("AREA", (2.5, -3, 3.6), 210, (1, .78, .55), 2.5, target=(0, 2, 1.6), name="warm")
    r = random.Random(2)
    for k in range(260): x, y = r.uniform(-1.2, 1.15), r.uniform(-.24, .2); o = ico("fluff", r.uniform(.004, .011), flat(0xa79d90, .95), 1, loc=(X0 + x, 2.18 + y, 1.175))
def sillmacro(exposure=.95):
    """nose down on the sill: one unit here is about the width of a hair"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; w = bpy.data.worlds.new("mac"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.20, .12, .07, 1); lux.HAZE.update(maxf=0., near=900., far=1000.)
    s = NT("sillw"); n = s.noise(s.map((1.2, .25, 1)), .9, 9, .62, .6); b = s.noise(s.tc.outputs["Object"], 6, 6); wd = s.out(s.ramp(n, [(.3, hexc(0xc9bda6)), (.7, hexc(0xfbf5e8))]), .5, s.bump(s.math("ADD", n, s.math("MULTIPLY", b, .3)), .5, .12)); grid_mesh("sillg", 60, 13, 120, 40, lambda x, y: .05 * nz(x, y, .35) + .02 * nz(x, y, 1.9), wd, loc=(0, 2.5, 0))
    r = random.Random(6); M = [flat(c, .9) for c in (0xa79d90, 0x8c8478, 0xc9bfae, 0x7a7068)]
    for k in range(120):
        x, y = r.uniform(-7, 7), r.uniform(1.6, 8.6); 
        o = ico("fluff", r.uniform(.05, .22), M[k % 4], 1, loc=(x, y, .06), smooth=False)
    for k in range(46):                                   # lint fibres
        x, y = r.uniform(-6, 6), r.uniform(1.8, 8); a = r.uniform(0, 6.28); L_ = r.uniform(.6, 2.2); tube("lint", [V((x + L_ * (u - .5) * math.cos(a) + .25 * math.sin(u * 5 + k), y + L_ * (u - .5) * math.sin(a), .07 + .32 * math.sin(u * math.pi) * r.uniform(.5, 1))) for u in (0, .25, .5, .75, 1)], .022, flat([0x6a8ac8, 0xd06a5a, 0xd8d0c2, 0x8a7f74][k % 4], .9), res=2)
    for k, (x, y, z, rr, c, st) in enumerate(((-15, 46, 16, 5, 0xffb45a, 1.3), (16, 50, 20, 4, 0xffcf8a, 1.0), (-22, 60, 32, 6, 0xff8a4a, .7), (20, 56, 4, 6, 0xc85a3a, .5), (2, 64, 36, 7, 0xffa860, .6))): glow("glow", rr * 2.1, hexc(c), st * .7, loc=(x, y, z))
    light("AREA", (-6, -7, 9), 2100, (.72, .84, 1), 5, target=(0, 3, 0), name="win"); light("AREA", (8, 12, 9), 1500, (1, .72, .42), 4, target=(0, 2, 1), name="rim")

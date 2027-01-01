"""Worlds: straw stall at night, snowy paddock at sunrise, racetrack with starting gate, barn at night, inside the mare (eye, brain dial)"""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import lux; from lux import *
from core import *
import xset as X; from xset import *
V = Vector
def T_(parent, s, size, c, loc, rot=(math.pi / 2, 0, 0)): return text("tx", s, size, flat(c, .9), parent, loc=loc, rot=rot, extrude=.003)
def day(cols, strength=1.0, cloud=0xffffff, camt=.75, light_=.55):
    """gradient sky with soft clouds; world lights at `light_` of what the camera sees"""
    w = bpy.data.worlds.new("day"); bpy.context.scene.world = w; t = w.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[0].color = cols[0][0], hexc(cols[0][1]); e[1].position, e[1].color = cols[-1][0], hexc(cols[-1][1])
    for p, c in cols[1:-1]: e.new(p).color = hexc(c)
    L(sp.outputs["Z"], r.inputs[0]); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, 1.5, 6.0); L(tc.outputs["Generated"], mp.inputs[0])
    cl = N("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.2; cl.inputs["Detail"].default_value = 8; cl.inputs["Roughness"].default_value = .58; L(mp.outputs[0], cl.inputs["Vector"])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .5; cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[1].color = (camt,) * 3 + (1,); L(cl.outputs["Fac"], cr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(cr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexc(cloud)
    lp = N("ShaderNodeLightPath"); m = N("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; L(lp.outputs["Is Camera Ray"], m.inputs[0]); m.inputs[1].default_value = strength * (1 - light_); m.inputs[2].default_value = strength * light_
    bg = N("ShaderNodeBackground"); L(m.outputs[0], bg.inputs[1]); L(mx.outputs[2], bg.inputs[0]); o = N("ShaderNodeOutputWorld"); L(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 128; return w
@cached
def dirt():
    s = NT("wDirt"); a = s.noise(s.world(), 1.3, 7, .6); b = s.noise(s.world(), 14, 5); return s.out(s.ramp(s.math("MULTIPLY_ADD", b, .4, s.math("MULTIPLY", a, .6)), [(.3, hexc(0x3a2718)), (.7, hexc(0x7d5a38))]), .9, s.bump(s.math("ADD", a, b), .8, .05))
@cached
def strawm(c1=0xa8792c, c2=0xf0cf7a):
    s = NT("wStraw"); r = s.noise(s.world(), 23, 2); return s.out(s.ramp(r, [(.3, hexc(c1)), (.7, hexc(c2))]), .55)
def straw(x0, x1, y0, y1, n, h, seed=1, L=(.14, .34), name="strw", parent=None):
    """loose stalks: thin 3-sided blades, all one mesh"""
    r = random.Random(seed); bm = bmesh.new()
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); z = h(x, y) + r.uniform(0, .03); a = r.uniform(0, 6.28); l = r.uniform(*L) / 2; d = V((math.cos(a) * l, math.sin(a) * l, r.uniform(-.35, .35) * l)); s = V((-math.sin(a), math.cos(a), 0)) * .008; u = V((0, 0, .011)); c = V((x, y, z + .015)); q = [bm.verts.new(c - d - s), bm.verts.new(c - d + s), bm.verts.new(c - d + u), bm.verts.new(c + d - s), bm.verts.new(c + d + s), bm.verts.new(c + d + u)]
        for f in ((0, 3, 5, 2), (1, 2, 5, 4)): bm.faces.new([q[i] for i in f])
    return mesh_ob(name, bm, strawm(), parent, smooth=False)
def sh_(x, y): return .07 + .10 * noise.noise(V((x * .9, y * .9, 3))) + .16 * ss(1.4, 2.8, abs(x)) + .18 * ss(1.8, 3.1, y)
def bale(loc, rz=0, s=1.0):
    g = empty("bale", loc); g.rotation_euler = (0, 0, rz); g.scale = (s,) * 3; m = NT("wBale") if "wBale" not in bpy.data.materials else None
    if m: f = m.noise(m.map((3, 40, 40)), 1.3, 6, .7); m.out(m.ramp(f, [(.3, hexc(0x8a6426)), (.7, hexc(0xe6c068))]), .85, m.bump(f, 1., .05)); m = m.m
    else: m = bpy.data.materials["wBale"]
    box("blb", (1.25, .62, .55), m, g, loc=(0, 0, .275), bevel=.05); [box("bls", (.03, .64, .57), flat(0x8a3a2a, .8), g, loc=(x, 0, .275), bevel=.01) for x in (-.33, .33)]
    straw(-.66, .66, -.34, .34, 120, lambda x, y: .55, 7, (.1, .22), parent=g); return g
def lantern(loc, power=90, parent=None):
    g = empty("lant", loc, parent); m = metal(0x2a2622, .4, .2); cyl("lnb", .11, .06, m, g, loc=(0, 0, -.16), seg=20); cyl("lnt", .12, .07, m, g, loc=(0, 0, .15), r2=.05, seg=20); b = cyl("gln", .085, .25, glowm(0xffb45a, 11), g, seg=16); b.visible_shadow = False
    for k in range(4): a = k * math.pi / 2 + .4; tube("lnw", [V((.1 * math.cos(a), .1 * math.sin(a), -.14)), V((.1 * math.cos(a), .1 * math.sin(a), .13))], .007, m, g, smooth_pts=False)
    torus("lnh", .09, .01, m, g, loc=(0, 0, .25), rot=(math.pi / 2, 0, 0), seg=18, rseg=6); l = light("POINT", (0, 0, -.02), power, (1, .62, .3), .12, name="lantL"); l.parent = g; return g
def clock(loc, h=11, m=56, r=.42, parent=None):
    g = empty("clk", loc, parent); cyl("clb", r * 1.12, .1, planks(0x3a2014, 0x8a5430, False, 2), g, rot=(math.pi / 2, 0, 0), seg=48); torus("clr", r * 1.06, .035, metal(0xe0a83a, .2), g, loc=(0, -.05, 0), rot=(math.pi / 2, 0, 0), seg=48, rseg=10); cyl("clf", r, .12, flat(0xfbf3df, .35), g, loc=(0, -.005, 0), rot=(math.pi / 2, 0, 0), seg=48); d = flat(0x1d1a22, .5)
    for k in range(12): a = k * math.pi / 6; box("clt", (.025 if k % 3 else .04, .012, .06 if k % 3 else .1), d, g, loc=(r * .84 * math.sin(a), -.07, r * .84 * math.cos(a)), rot=(0, a, 0))
    hh = empty("clh", (0, -.085, 0), g); box("clhb", (.045, .014, r * .5), d, hh, loc=(0, 0, r * .22)); hh.rotation_euler = (0, 2 * math.pi * (h % 12 + m / 60) / 12, 0); mm = empty("clm", (0, -.1, 0), g); box("clmb", (.03, .014, r * .78), flat(0xa80c14, .5), mm, loc=(0, 0, r * .34)); mm.rotation_euler = (0, 2 * math.pi * m / 60, 0); cyl("clc", .035, .05, d, g, loc=(0, -.1, 0), rot=(math.pi / 2, 0, 0), seg=14); return g, mm
def stall(exposure=1.5, lights=1.0, back=3.3, power=70):
    """Walter's stall: boards, iron bars, straw, hay, snowy window. camera looks +Y"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; X.night(.5, aurora=0); lux.HAZE.update(col=(.2, .12, .06), near=30., far=200., maxf=.3); r = random.Random(2)
    grid_mesh("floorg", 8, 12, 80, 120, lambda x, y: sh_(x, y - 1) - .03, dirt(), loc=(0, -1, 0)); straw(-3.2, 3.2, -3.6, back, 5200, sh_, 2)
    w = planks(0x3a2416, 0x8a5c38, False, 2)
    for k in range(17): box("wal", (.40, .09, 4.6), w, loc=(-3.3 + k * .41, back + r.uniform(-.015, .015), 2.3), bevel=.012)
    for z in (1.5, 3.55): box("bea", (7, .18, .2), planks(0x2a1a10, 0x6e4628, False, 0), loc=(0, back - .1, z), bevel=.03)
    ws = planks(0x3a2416, 0x94643c, False, 1)
    for sx in (-1, 1):
        for k in range(8): box("sid", (.09, 7.0, .2), ws, loc=(sx * 3.05, .2, .15 + k * .21), bevel=.012)
        box("sit", (.16, 7.0, .1), ws, loc=(sx * 3.05, .2, 1.85), bevel=.02); [cyl("bar", .022, 1.5, metal(0x2a2c30, .35), loc=(sx * 3.05, -2.6 + .27 * k, 2.6), seg=10) for k in range(21)]; box("sit", (.16, 7.0, .1), ws, loc=(sx * 3.05, .2, 3.35), bevel=.02)
        for y in (-1.2, 2.9): box("pos", (.24, .24, 4.6), planks(0x2a1a10, 0x6e4628, False, 2), loc=(sx * 3.0, y, 2.3), bevel=.03)
        for k in range(8): box("sid2", (.09, .4, 4.6), w, loc=(sx * 4.9, -2.4 + k * .8, 2.3))
    for y in (-.8, 1.2, 2.9): box("raf", (6.8, .2, .24), planks(0x2a1a10, 0x6e4628, False, 0), loc=(0, y, 4.25), bevel=.03)
    for k in range(14): box("roo", (.5, 8, .06), planks(0x2a1a10, 0x5e3c22, False, 1), loc=(-3.3 + k * .51, 0, 4.45), bevel=.01)
    # window with a cold snowy night behind it
    box("wng", (1.05, .03, 1.05), glowm(0x3f6ad0, 1.5), loc=(1.15, back - .055, 2.5)); [sphere("wnf", r.uniform(.012, .026), glowm(0xffffff, 2.2), loc=(1.15 + r.uniform(-.48, .48), back - .085, 2.5 + r.uniform(-.48, .48)), seg=8, ring=6) for _ in range(26)]
    for s in (-1, 1): box("wnr", (.1, .14, 1.25), ws, loc=(1.15 + s * .57, back - .1, 2.5), bevel=.015); box("wnr", (1.25, .14, .1), w, loc=(1.15, back - .1, 2.5 + s * .57), bevel=.015)
    box("wnm", (.05, .08, 1.05), w, loc=(1.15, back - .1, 2.5)); box("wnm", (1.05, .08, .05), w, loc=(1.15, back - .1, 2.5)); X.snowcap("wnsn", 1.1, .13, .12, None, (1.15, back - .13, 1.99), seed=3, nu=12, nv=5)
    bale((-2.25, 2.55, .12), .1); bale((-2.15, 2.6, .67), -.15, .95); bale((2.35, 2.5, .12), 1.3)
    g = empty("shoe", (-.55, back - .08, 2.95)); torus("hsh", .17, .035, metal(0x8a8c94, .3), g, rot=(math.pi / 2, math.pi * 1.5, 0), seg=30, rseg=8, arc=math.pi * 1.45).rotation_euler = (math.pi / 2, math.pi * .725 - math.pi * .5 + math.pi, 0)
    cyl("bkt", .24, .42, metal(0x9aa0a8, .28), loc=(2.0, 1.0, .3), r2=.3, seg=30); cyl("bkw", .26, .02, flat(0x20303a, .05), loc=(2.0, 1.0, .47), seg=30); lantern((-1.55, 2.3, 3.45), 70 * lights); tube("lrp", [V((-1.55, 2.3, 3.7)), V((-1.55, 2.3, 4.4))], .01, flat(0x1a1410), smooth_pts=False)
    light("AREA", (-2.2, -2.6, 3.9), 230 * lights, (1, .78, .52), 1.8, target=(0, 1.2, .9), name="keyS"); light("AREA", (2.6, -2.4, 2.6), 42, (.45, .62, 1), 2, target=(0, 1.2, 1), name="fillS"); light("AREA", (.3, back - 1.0, 4.0), 60 * lights, (1, .7, .4), 1.6, target=(0, back, 2.2), name="walS"); light("AREA", (1.15, back - .3, 2.6), 26, (.4, .6, 1), 1, target=(0, .5, .6), name="winS")

def pg(x, y): return .07 * noise.noise(V((x * .5, y * .5, 1))) + .03 * noise.noise(V((x * 2.1, y * 2.1, 7))) + .012 * noise.noise(V((x * 7, y * 7, 3)))
def confetti(x0, x1, y0, y1, n, h, seed=4, k=1.0):
    """paper bits lying about after the party"""
    r = random.Random(seed)
    for c in (0xe8407a, 0xffd24a, 0x36b37e, 0x3a8af0, 0xff8a3a):
        bm = bmesh.new()
        for _ in range(n // 5):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); a = r.uniform(0, 6.3); d = V((math.cos(a), math.sin(a), r.uniform(-.4, .4))) * .04 * k; e = V((-math.sin(a), math.cos(a), r.uniform(-.3, .3))) * .022 * k; c0 = V((x, y, h(x, y) + .04)); bm.faces.new([bm.verts.new(c0 - d - e), bm.verts.new(c0 + d - e), bm.verts.new(c0 + d + e), bm.verts.new(c0 - d + e)])
        mesh_ob("cnf", bm, flat(c, .6), smooth=False)
def rails(x0, x1, y, n=None, c=0xf3efe6, top=1.5, rot=None, parent=None):
    """white three-rail fence with little snow caps"""
    g = empty("fen", (0, 0, 0), parent); m = X.siding(c); L = x1 - x0; n = n or max(2, int(L / 2.2)); [box("fpo", (.16, .16, top + .2), m, g, loc=(x0 + L * k / n, y, (top + .2) / 2), bevel=.02) for k in range(n + 1)]
    for z in (.45, .95, top): box("fra", (L, .07, .17), m, g, loc=((x0 + x1) / 2, y - .1, z), bevel=.015)
    [X.snowcap("fsn", L / n - .16, .13, .07, g, (x0 + L * (k + .5) / n, y - .1, top + .08), seed=k, nu=18, nv=5) for k in range(n)]; [X.snowcap("fsn", .22, .22, .12, g, (x0 + L * k / n, y, top + .2), seed=k + 9, nu=8, nv=6) for k in range(n + 1)]; return g
def barn(loc, yaw=0, lit=False, s=1.5):
    h = X.house((0, 0, 0), 0, w=5.0, d=6.0, h=2.9, c=0xa3342c, trim=0xf1ebdc, seed=4, shut=None, lights=False, pitch=.9, door=False); h.name = "barnH"; h.location = loc; h.rotation_euler = (0, 0, yaw); h.scale = (s,) * 3; y = -3.05; tr = X.siding(0xf1ebdc)
    for o in h.children_recursive:
        if o.name.split(".")[0] in ("chim", "chl", "chin", "chs"): o.hide_render = True; o.name = "zz"; 
    for o in h.children_recursive:
        if o.name.split(".")[0] == "wglow": o.location.y -= .075
    if lit: box("wgap", (.2, .02, 2.1), winmat(), h, loc=(0, y - .07, 1.15))
    box("bdr", (1.9, .1, 2.1), X.siding(0x8a2a24), h, loc=(0, y, 1.15)); [box("bdt", (.14, .16, 2.2), tr, h, loc=(x, y - .02, 1.15), bevel=.01) for x in ((-1.0, -.16, .16, 1.0) if lit else (-1.0, 0, 1.0))]; box("bdt", (2.2, .16, .15), tr, h, loc=(0, y - .02, 2.28), bevel=.01)
    for sx in (-1, 1): box("bdx", (.1, .14, 2.2), tr, h, loc=(sx * .5, y - .03, 1.15), rot=(0, sx * .43, 0)); box("bdx", (.1, .14, 2.2), tr, h, loc=(sx * .5, y - .03, 1.15), rot=(0, -sx * .43, 0))
    for sx in (-1, 1): X.window(h, (sx * 1.75, y - .07, 1.6), .6, .7, 0, None, 3)
    if not lit:
        m = bpy.data.materials.get("xWin")
        if m: m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2
    return h
def paddock(exposure=1.0, trees=True, fence=True, barn_=(-5.2, 15, 0), yaw=.35):
    """New Year's morning: low gold sun, blue snow shadows, white rails, red barn"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; day([(0, 0xffd9a8), (.05, 0xffb877), (.15, 0xff9f8e), (.32, 0x8f9fe8), (1, 0x2f62c8)], 1.0, 0xffe0cc, .8, .5); lux.HAZE.update(col=(.78, .62, .60), near=25., far=230., maxf=.72)
    s = light("SUN", (0, 0, 50), 5.2, (1, .74, .48), 1.2, name="sunP"); s.rotation_euler = (math.radians(58), 0, math.radians(-38))
    grid_mesh("grnd", 26, 34, 130, 170, pg, X.snow(), loc=(0, 9, 0)); grid_mesh("far", 260, 200, 90, 70, lambda x, y: -.25 + 2.5 * ss(20, 90, abs(x)) * (noise.noise(V((x * .04, y * .04, 2))) + .6), X.snow(), loc=(0, 110, 0))
    confetti(-5, 5, -4.5, 5, 420, pg); r = random.Random(12)
    for k in range(70): x, y = r.uniform(-7, 7), r.uniform(-4, 9); q = r.uniform(.05, .16); sphere("lmp", q, X.snow(), loc=(x, y, pg(x, y)), scale=(1.3, 1, .55), seg=14, ring=8)
    if fence: rails(-11, 11, 7.2)
    if barn_: barn(barn_, yaw)
    if trees:
        r = random.Random(5); [X.pine((x, y, 0), h, k) for x, y, h, k in ((5.2, 14, 5.5, 1), (8.0, 17, 7, 2), (3.0, 22, 6.5, 3), (-12, 19, 7, 4))]; [X.pine((r.choice((-1, 1)) * r.uniform(5, 45), r.uniform(28, 75), 0), r.uniform(5, 9), 10 + k % 6) for k in range(30)]
    X.mountains(120); light("AREA", (-3.5, -4.5, 4.5), 200, (1, .84, .66), 3, target=(0, 1.5, 1.2), name="keyP")
@cached
def turf():
    s = NT("wTurf"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.world(), sp.inputs[0]); k = s.math("GREATER_THAN", s.math("FRACT", s.math("MULTIPLY", sp.outputs["Y"], .22)), .5); a = s.noise(s.world(), 1.1, 6); b = s.noise(s.world(), 30, 4, .7)
    c = s.mix(k, hexc(0x5aa03a), hexc(0x86c84c)); c = s.mix(1.0, c, s.ramp(s.math("MULTIPLY_ADD", b, .6, s.math("MULTIPLY", a, .4)), [(.3, (.55, .55, .5, 1)), (.7, (1.25, 1.25, 1.1, 1))]), "MULTIPLY"); return s.out(c, .8, s.bump(b, 1., .06))
@cached
def gatepaint(c=0x1f5a3a): return X.carpaint(c, .04)
LANE = 1.9
def gate(n=4, y=2.2, x0=None, sign="TWO-YEAR-OLDS ONLY", open_=None):
    """starting gate, seen from the front. returns lane centres and the door hinges"""
    x0 = -LANE * n / 2 if x0 is None else x0; g = empty("gateR", (0, y, 0)); m = gatepaint(); wh = flat(0xf3efe6, .4); pad = flat(0xe9b62a, .55); D = []; W_ = LANE * n
    for k in range(n + 1):
        x = x0 + k * LANE; box("gpo", (.16, .2, 4.3), m, g, loc=(x, 0, 2.15), bevel=.03); box("gpo", (.14, .18, 4.3), m, g, loc=(x, 3.0, 2.15), bevel=.03); box("gsi", (.12, 3.0, 1.1), pad, g, loc=(x, 1.5, 1.15), bevel=.05); [box("gsr", (.08, 3.0, .08), m, g, loc=(x, 1.5, z), bevel=.02) for z in (1.95, 3.1)]
    for yy in (0, 3.0): box("gbe", (W_ + .3, .3, .34), m, g, loc=(x0 + W_ / 2, yy, 4.3), bevel=.04)
    for k in range(n):
        c = x0 + (k + .5) * LANE; cyl("gnu", .34, .08, [flat(0xd8262a, .35), flat(0xf4f1ea, .35), flat(0x2a5ad0, .35), flat(0xf0c020, .35), flat(0x2f9a58, .35)][k % 5], g, loc=(c, -.2, 4.32), rot=(math.pi / 2, 0, 0), seg=36); T_(g, str(k + 1), .44, [0xffffff, 0x1d1a22, 0xffffff, 0x1d1a22, 0xffffff][k % 5], (c, -.25, 4.31))
        for s in (-1, 1):
            h = empty("gdh", (c + s * (LANE / 2 - .1), -.05, 0), g); box("gdo", (.74, .09, 1.15), pad, h, loc=(-s * .41, 0, 1.3), bevel=.05); [box("gdb", (.78, .06, .07), m, h, loc=(-s * .41, -.04, z), bevel=.015) for z in (.66, 1.94)]; D.append((h, s))
    if sign:
        box("gsb", (W_ * .78, .12, .78), wh, g, loc=(x0 + W_ / 2, -.05, 5.0), bevel=.04); box("gsf", (W_ * .78 + .14, .08, .92), gatepaint(0xb0222a), g, loc=(x0 + W_ / 2, .0, 5.0), bevel=.04); T_(g, sign, .52, 0x1d1a22, (x0 + W_ / 2, -.125, 4.99))
        light("AREA", (x0 + W_ / 2, y - 3.5, 6.5), 60, (1, .95, .85), 2, target=(x0 + W_ / 2, y, 5), name="sgL")
    if open_ is not None:
        for h, s in D: key(h, "rotation_euler", 0, V((0, 0, 0))); key(h, "rotation_euler", open_, V((0, 0, 0))); key(h, "rotation_euler", open_ + .1, V((0, 0, s * 1.75)))
    return [x0 + (k + .5) * LANE for k in range(n)], D
def track(exposure=.75, stand=True):
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; day([(0, 0xdceeff), (.08, 0xb5d8fb), (.3, 0x6fb0f2), (1, 0x2f74d8)], 1.0, 0xffffff, .95, .6); lux.HAZE.update(col=(.62, .76, .92), near=35., far=300., maxf=.7)
    s = light("SUN", (0, 0, 50), 4.6, (1, .93, .80), 1.0, name="sunT"); s.rotation_euler = (math.radians(46), 0, math.radians(-36)); grid_mesh("grnd", 30, 70, 90, 210, lambda x, y: .03 * noise.noise(V((x, y, 1))), turf(), loc=(0, 8, 0)); grid_mesh("far", 300, 260, 40, 40, lambda x, y: -.06, turf(), loc=(0, 110, 0)); w = flat(0xf7f5ee, .35)
    r = random.Random(3); bm = bmesh.new()
    for _ in range(5200):
        x, y = r.uniform(-5, 5), r.uniform(-7, 4); h = r.uniform(.05, .13); a = r.uniform(0, 3.1); d = V((math.cos(a), math.sin(a), 0)) * .011; l = V((r.uniform(-.03, .03), r.uniform(-.03, .03), h)); c = V((x, y, 0)); bm.faces.new([bm.verts.new(c - d), bm.verts.new(c + d), bm.verts.new(c + l)])
    mesh_ob("gls", bm, turf(), smooth=False)
    for sx in (-1, 1):
        tube("rai", [V((sx * 6.2, -8, 1.15)), V((sx * 6.2, 50, 1.15))], .07, w, smooth_pts=False); [tube("rap", [V((sx * 6.2, y, 1.15)), V((sx * 6.45, y, 0))], .045, w, smooth_pts=False) for y in range(-6, 50, 3)]
    if stand:
        g = empty("stand", (13, 24, 0)); c = flat(0xe8e2d6, .6)
        for k in range(8): box("stp", (20, 2.0, .9), c, g, loc=(0, k * 1.9, .5 + k * .9))
        rr = random.Random(1); bm = bmesh.new()
        for _ in range(1500): k = rr.randrange(8); q = V((rr.uniform(-9.7, 9.7), k * 1.9 + rr.uniform(-.6, .4), 1.15 + k * .9 + rr.uniform(0, .45))); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.24, matrix=Matrix.Translation(q))
        mc = NT("wCrowd"); gg = mc.noise(mc.tc.outputs["Object"], 1.7, 1); v = mc.n("ShaderNodeTexWhiteNoise"); mp = mc.n("ShaderNodeVectorMath", operation="SNAP"); mc.l(mc.tc.outputs["Object"], mp.inputs[0]); mp.inputs[1].default_value = (.45, .45, .45); mc.l(mp.outputs[0], v.inputs[0]); mc.out(mc.mix(.55, v.outputs["Color"], hexc(0xb09a88)), .7); mesh_ob("crd", bm, mc.m, g, smooth=False)
        box("stR", (21, 9, .4), flat(0xb0222a, .4), g, loc=(0, 10, 11.5), rot=(-.12, 0, 0)); [cyl("stc", .2, 11, w, g, loc=(x, 7, 5.6), seg=10) for x in (-9, -3, 3, 9)]
    rr = random.Random(8); lf = leaf(0x2c5a22, 0x77a53e)
    for k in range(26):
        x = rr.uniform(-60, 60); y = rr.uniform(52, 75); q = empty("tre", (x, y, 0)); cyl("trt", .4, 4, planks(0x2a1a12, 0x5d4230, False, 2), q, loc=(0, 0, 2), seg=8); [ico("trc", rr.uniform(1.6, 2.8), lf, 2, q, loc=(rr.uniform(-1.8, 1.8), rr.uniform(-1, 1), 4.5 + rr.uniform(-.8, 2.4))) for _ in range(6)]
    light("AREA", (-3, -6, 4.5), 260, (1, .95, .85), 3, target=(0, 2, 1.6), name="keyT")

# ------------------------------------------------------------------ inside the mare
@cached
def fur(c1=0x4a2814, c2=0x9a5a30):
    s = NT("wFur"); v = s.map((3, 26, 3)); g = s.noise(v, 1.4, 7, .65, .5); b = s.noise(s.tc.outputs["Object"], 1.2, 3); return s.out(s.ramp(s.math("MULTIPLY_ADD", g, .7, s.math("MULTIPLY", b, .3)), [(.32, hexc(c1)), (.68, hexc(c2))]), .5, s.bump(g, 1., .06), Sheen_Weight=.4)
def bigeye(exposure=.5):
    """the mare's eye as a cliff: brown iris, sideways pupil, lids like hills, blue lamp cup above"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; X.night(.35, aurora=0); lux.HAZE.update(col=(.05, .1, .25), near=60., far=300., maxf=.2)
    g = empty("eyeR", (0, 6, 3.4)); R = 3.3; s = NT("wEye"); sp = s.n("ShaderNodeSeparateXYZ"); s.l(s.tc.outputs["Object"], sp.inputs[0]); x, z = sp.outputs["X"], sp.outputs["Z"]
    rr = s.math("SQRT", s.math("ADD", s.math("POWER", s.math("ABSOLUTE", x), 2.0), s.math("POWER", s.math("ABSOLUTE", z), 2.0))); ang = s.math("ARCTAN2", z, x); cb = s.n("ShaderNodeCombineXYZ"); s.l(s.math("MULTIPLY", ang, 5.), cb.inputs[0]); s.l(s.math("MULTIPLY", rr, .7), cb.inputs[1]); fb = s.noise(cb.outputs[0], 3.2, 6, .6)
    iris = s.ramp(s.math("MULTIPLY_ADD", fb, .55, s.math("MULTIPLY", rr, .17)), [(.32, hexc(0x2a0f04)), (.52, hexc(0xa8561a)), (.74, hexc(0xf0b04a))]); pr = s.math("SQRT", s.math("ADD", s.math("POWER", s.math("ABSOLUTE", s.math("MULTIPLY", x, .62)), 2.), s.math("POWER", s.math("ABSOLUTE", s.math("MULTIPLY", z, 1.35)), 2.)))
    c = s.mix(s.ramp(pr, [(.66, WHT), (.72, BLK)]), iris, (.002, .003, .008, 1)); c = s.mix(s.math("MULTIPLY_ADD", rr, 3., -6.3), c, hexc(0x2a1a16)); sphere("eyb", R, s.out(c, .28, None, Coat_Weight=1., Coat_Roughness=.03), g, seg=96, ring=64)
    # lids: torus-like furry rims with an almond opening
    for s_, zz in ((1, 1), (-1, -1)):
        bm = bmesh.new(); nu, nv = 90, 26; V_ = []
        for i in range(nu + 1):
            a = -1.35 + 2.7 * i / nu; row = []
            for j in range(nv + 1):
                q = j / nv; op = (1.95 if s_ > 0 else 1.75) * max(0, math.cos(a * 1.12)) ** .8; x_ = 4.3 * math.sin(a) * (1 + .1 * q); z_ = s_ * (op + 5.2 * q * q + .5 * q); dep = math.sqrt(max(.01, (R + .18) ** 2 - min(x_ * x_ + op * op, 3.2 ** 2))); y_ = -dep * (1 - .25 * q) - .75 * math.sin(min(1, q * 3.2) * math.pi) * .9 + .35 * q + .10 * noise.noise(V((x_ * .8, z_ * .8, s_)))
                row.append(bm.verts.new((x_, y_, z_)))
            V_.append(row)
        for i in range(nu):
            for j in range(nv): f = (V_[i][j], V_[i + 1][j], V_[i + 1][j + 1], V_[i][j + 1]); bm.faces.new(f if s_ < 0 else f[::-1])
        o = mesh_ob("lidU" if s_ > 0 else "lidL", bm, fur(), g); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = .25
        r = random.Random(3)
        for i in range(34 if s_ > 0 else 22):
            a = -1.0 + 2.0 * (i + r.uniform(-.2, .2)) / (33 if s_ > 0 else 21); op = (1.95 if s_ > 0 else 1.75) * max(0, math.cos(a * 1.12)) ** .8; x_ = 4.3 * math.sin(a); y_ = -math.sqrt(max(.01, (R + .18) ** 2 - min(x_ * x_ + op * op, 3.2 ** 2))) - .55; L = (1.0 if s_ > 0 else .45) * r.uniform(.8, 1.15); tube("lash", [V((x_, y_, s_ * (op + .12))), V((x_ * 1.06, y_ - .6 * L, s_ * (op + .05))), V((x_ * 1.14, y_ - 1.0 * L, s_ * (op + .65 * L)))], .03, flat(0x120a08, .35), g, res=1)
    return g
def brainroom(exposure=.5):
    """a cave of glossy folds with a brass season dial"""
    sc = bpy.context.scene; sc.view_settings.exposure = exposure; X.night(.3, aurora=0); lux.HAZE.update(col=(.3, .08, .14), near=14., far=60., maxf=.5); s = NT("wBrain"); n = s.noise(s.world(), 2.6, 4); s.out(s.ramp(n, [(.3, hexc(0xb04a62)), (.7, hexc(0xf09aa4))]), .28, s.bump(n, .3, .05), Subsurface_Weight=.25, Subsurface_Radius=(.3, .1, .08), Subsurface_Scale=.4, Coat_Weight=.6, Coat_Roughness=.12)
    def fold(p): q = noise.noise(p * .62 + V((noise.noise(p * .5), noise.noise(p * .5 + V((9, 0, 0))), 0)) * 1.3); return 1 - min(1, abs(q) * 4.2)
    bm = bmesh.new(); nu, nv = 200, 130; rows = []
    for j in range(nv + 1):
        y = -6.5 + 15.0 * j / nv; rad = 4.3 * (1 - max(0, (y - 2.5) / 6.2) ** 3) ** .5 if y < 8.65 else .05; row = []
        for i in range(nu):
            a = 2 * math.pi * i / nu; d = V((math.cos(a), 0, math.sin(a))); p = V((d.x * rad, y, d.z * rad * 1.15 + 2.6)); k = fold(p); row.append(bm.verts.new(p - V((d.x, .25 * (y > 4), d.z)) * (.95 * (1 - k) ** .5 - .3)))
        rows.append(row)
    for j in range(nv):
        for i in range(nu): bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][(i + 1) % nu], rows[j][(i + 1) % nu]))
    mesh_ob("brn", bm, s.m); light("AREA", (-2.4, -3.2, 5.2), 260, (1, .8, .7), 1.6, target=(0, 3, 2.2), name="keyB"); light("AREA", (2.8, -2, 1.5), 70, (.6, .6, 1), 1.6, target=(0, 3, 2), name="fillB"); light("POINT", (0, 5.2, 4.9), 120, (1, .5, .5), .5, name="rimB")
def dial(loc, t0, t1):
    """WINTER | SPRING dial; the needle swings from t0 to t1"""
    g = empty("dialR", loc); br = metal(0xe0a83a, .2); R = 1.55; cyl("dlb", R * 1.1, .25, br, g, rot=(math.pi / 2, 0, 0), seg=64); torus("dlr", R * 1.07, .09, br, g, loc=(0, -.14, 0), rot=(math.pi / 2, 0, 0), seg=64, rseg=12)
    for s, c in ((-1, 0x3a6ad0), (1, 0x4fb04a)):
        bm = bmesh.new(); c0 = bm.verts.new((0, 0, 0)); v = [bm.verts.new((s * R * math.sin(math.pi * k / 32), 0, R * math.cos(math.pi * k / 32))) for k in range(33)]
        for k in range(32): bm.faces.new((c0, v[k], v[k + 1]) if s < 0 else (c0, v[k + 1], v[k]))
        mesh_ob("dlh", bm, flat(c, .25), g, (0, -.14, 0), smooth=False)
    T_(g, "WINTER", .27, 0xffffff, (-.77, -.17, -.42)); T_(g, "SPRING", .27, 0xffffff, (.77, -.17, -.42))
    for k in range(3): a = k * math.pi / 3; box("dlf", (.055, .02, .66), flat(0xffffff, .5), g, loc=(-.78, -.16, .38), rot=(0, a, 0))
    for k in range(6): a = k * math.pi / 3; sphere("dlp", .15, flat(0xffb3d0, .5), g, loc=(.78 + .2 * math.cos(a), -.16, .38 + .2 * math.sin(a)), scale=(1, .2, 1), seg=14, ring=8)
    sphere("dlp", .12, flat(0xffd24a, .5), g, loc=(.78, -.19, .38), scale=(1, .3, 1), seg=14, ring=8); h = empty("dln", (0, -.26, 0), g); box("dlnb", (.11, .05, 1.3), flat(0xd8262a, .25), h, loc=(0, 0, .55), bevel=.02); cyl("dlc", .17, .12, br, h, rot=(math.pi / 2, 0, 0), seg=28)
    for t, a in ((0, -1.05), (t0, -1.05), (t0 + .12, -1.25), (t1, 1.35), (t1 + .13, .95), (t1 + .25, 1.08)): key(h, "rotation_euler", t, V((0, a, 0)))
    return g

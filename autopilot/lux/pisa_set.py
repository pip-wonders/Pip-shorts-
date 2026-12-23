"""Piazza dei Miracoli (tower, cathedral, baptistery, lawn), props, the meeting room, the office and the blueprint diorama."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from core import *

_C = {}
def C(name, col, flat=0.45, rough=0.6):
    if name not in _C: _C[name] = toon(name, hexc(col), flat, rough)
    return _C[name]


def noise_mat(name, c1, c2, scale=4.0, rough=0.8, bump=0.0, coords="Object", detail=4.0):
    if name in _C: return _C[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[coords], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hexc(c1); r.color_ramp.elements[1].color = hexc(c2)
    r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if bump:
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    _C[name] = m
    return m


def wood(name="mahog", c1=0x4a1e12, c2=0x7a3a20):
    if name in _C: return _C[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, 30, 30)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 6
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hexc(c1); r.color_ramp.elements[1].color = hexc(c2)
    nt.links.new(nz.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.32
    _C[name] = m
    return m



def marbleT():
    if "marbleT" in _C: return _C["marbleT"]
    m = bpy.data.materials.new("marbleT"); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.6; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = hexc(0xd9d1c2); r.color_ramp.elements[1].color = hexc(0xf7f3ea)
    nt.links.new(wv.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.42
    _C["marbleT"] = m
    return m


def stripes(name, c1, c2, scale=4.0, axis="X"):
    if name in _C: return _C[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = scale
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    fr_ = nt.nodes.new("ShaderNodeMath"); fr_.operation = "FRACT"; nt.links.new(mul.outputs[0], fr_.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5; nt.links.new(fr_.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = hexc(c1); mx.inputs[7].default_value = hexc(c2)
    nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.6
    _C[name] = m
    return m


# ---------------------------------------------------------------- bmesh helpers
def _cyl_into(bm, r, depth, center, seg=10, r2=None):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth,
                          matrix=Matrix.Translation(Vector(center)))


def _tube_into(bm, pts, r, sides=6):
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a).normalized()
        ring = [bm.verts.new(p + r * (math.cos(k / sides * math.tau) * a + math.sin(k / sides * math.tau) * b)) for k in range(sides)]
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(sides):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))


def colonnade_mesh(name, R, h, ncol, colr, arch_r=0.07, cornice=0.24, floor=True, half=False):
    """ring of columns + round arches + cornice band (one mesh)"""
    bm = bmesh.new()
    colh = h * 0.70
    for k in range(ncol):
        a = k / ncol * math.tau
        x, y = R * math.cos(a), R * math.sin(a)
        _cyl_into(bm, colr, colh, (x, y, 0.15 + colh / 2), seg=10)
        _cyl_into(bm, colr * 1.45, 0.12, (x, y, 0.15 + colh + 0.06), seg=10)          # capital
    span = math.tau / ncol
    for k in range(ncol):
        a0 = k / ncol * math.tau; a1 = a0 + span
        p0 = Vector((R * math.cos(a0), R * math.sin(a0), 0)); p1 = Vector((R * math.cos(a1), R * math.sin(a1), 0))
        c = (p0 + p1) / 2; half_w = (p1 - p0).length / 2; tdir = (p1 - p0).normalized()
        zc = 0.15 + colh + 0.12
        pts = [c + Vector((0, 0, zc)) + half_w * (-math.cos(th) * tdir) + Vector((0, 0, half_w * math.sin(th))) for th in [i / 10 * math.pi for i in range(11)]]
        _tube_into(bm, pts, arch_r, 6)
    _cyl_into(bm, R + 0.22, cornice, (0, 0, h - cornice / 2), seg=48)
    if floor: _cyl_into(bm, R + 0.12, 0.15, (0, 0, 0.075), seg=48)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    return me


def build_tower(name, loc, scale=1.0, parent=None):
    """returns dict(root=pivot at ground centre, storeys=[(objs...)], top=empty at the top)"""
    root = empty(name, loc, parent); root.scale = (scale,) * 3
    marb = marbleT(); rec = C("towerRecess", 0x8f877a, 0.35, 0.7); dark = C("archDark", 0x3e3a36, 0.3, 0.9)
    storeys = []
    # base storey: blind arcade
    g0 = []
    g0.append(cyl(name + "base", 3.9, 6.0, marb, root, loc=(0, 0, 3.0), seg=64))
    me = colonnade_mesh(name + "baseArc", 3.98, 6.0, 15, 0.22, arch_r=0.12, cornice=0.32, floor=False)
    o = bpy.data.objects.new(name + "baseArcO", me); me.materials.append(marb); link(o, root); g0.append(o)
    door = box(name + "door", (1.3, 0.3, 2.6), dark, root, loc=(0, -3.86, 1.3)); g0.append(door)
    storeys.append(g0)
    me = colonnade_mesh(name + "lv", 3.92, 3.2, 30, 0.12)
    z = 6.0
    for k in range(6):
        g = []
        g.append(cyl(name + "core%d" % k, 3.35, 3.2, rec, root, loc=(0, 0, z + 1.6), seg=48))
        o = bpy.data.objects.new(name + "lv%d" % k, me); link(o, root); o.location = (0, 0, z); o.rotation_euler = (0, 0, k * 0.05)
        if not me.materials: me.materials.append(marb)
        g.append(o)
        for a in (0.4, 2.2, 4.0, 5.6):
            d = box(name + "dr", (0.7, 0.2, 1.5), dark, root, loc=(3.3 * math.cos(a), 3.3 * math.sin(a), z + 1.0), rot=(0, 0, a + math.pi / 2)); g.append(d)
        storeys.append(g); z += 3.2
    # belfry
    g = []
    g.append(cyl(name + "belfCore", 2.45, 3.6, rec, root, loc=(0, 0, z + 1.8), seg=40))
    meb = colonnade_mesh(name + "belf", 2.8, 3.6, 16, 0.11)
    o = bpy.data.objects.new(name + "belfO", meb); meb.materials.append(marb); link(o, root); o.location = (0, 0, z); g.append(o)
    g.append(cyl(name + "belfTop", 2.9, 0.3, marb, root, loc=(0, 0, z + 3.75), seg=40))
    bell = cyl(name + "bell", 0.45, 0.6, C("bronze", 0x8a6a2a, 0.4, 0.4), root, loc=(0, 0, z + 1.8), r2=0.25, seg=16); g.append(bell)
    storeys.append(g)
    top = empty(name + "top", (0, 0, z + 3.9), root)
    return dict(root=root, storeys=storeys, top=top, height=z + 3.9)


def tree(name, loc, s=1.0, parent=None, seed=1):
    rnd = random.Random(seed)
    g = empty(name, loc, parent); g.scale = (s,) * 3
    cyl("trunk", 0.25, 3.0, C("bark", 0x5a4030, 0.4, 0.9), g, loc=(0, 0, 1.5), r2=0.18, seg=10)
    lm = C("leaf%d" % (seed % 3), [0x4f8a32, 0x5f9a3a, 0x427a2c][seed % 3], 0.4, 0.8)
    for k in range(4):
        sphere("crown", rnd.uniform(1.2, 1.7), lm, g, loc=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 3.6 + rnd.uniform(-0.3, 0.6)), seg=16, ring=10)
    return g


def cathedral(loc, parent=None):
    g = empty("duomo", loc, parent)
    marb = marbleT(); roof = C("roofLead", 0x6d6f73, 0.4, 0.7)
    box("nave", (16, 60, 18), marb, g, loc=(0, 30, 9))
    box("naveRoof", (17, 61, 1.0), roof, g, loc=(0, 30, 18.4))
    box("transept", (52, 14, 15), marb, g, loc=(0, 34, 7.5))
    cyl("drum", 6, 5, marb, g, loc=(0, 34, 20.5), seg=40)
    sphere("dome", 6.2, C("domeRed", 0xb0603a, 0.45, 0.6), g, loc=(0, 34, 23), scale=(1, 1, 1.25), seg=40, ring=20)
    # facade arcades
    for row, z in enumerate((9.5, 12.5, 15.5, 18.5)):
        n = 14 - row * 3
        for k in range(n):
            x = (k - (n - 1) / 2) * (13.0 - row * 2.6) / max(1, n - 1)
            cyl("fcol", 0.16, 2.4, marb, g, loc=(x, -0.3, z), seg=8)
        box("fband", (14.5 - row * 2.6, 1.0, 0.3), marb, g, loc=(0, -0.2, z + 1.35))
        box("fshadow", (14 - row * 2.6, 0.2, 2.4), C("facShadow", 0x8a8276, 0.35, 0.8), g, loc=(0, 0.25, z))
    for k in range(5):
        box("fdoor", (1.8, 0.3, 4.5), C("bronzeDoor", 0x5a4024, 0.4, 0.5), g, loc=((k - 2) * 3.0, -0.15, 2.4))
    return g


def baptistery(loc, parent=None):
    g = empty("baptistery", loc, parent)
    marb = marbleT()
    cyl("bapBase", 10, 10, marb, g, loc=(0, 0, 5), seg=64)
    me = colonnade_mesh("bapArc", 10.1, 5, 40, 0.16)
    o = bpy.data.objects.new("bapArcO", me); me.materials.append(marb); link(o, g); o.location = (0, 0, 10)
    cyl("bapDrum", 9.0, 4, marb, g, loc=(0, 0, 17), seg=64)
    cyl("bapCone", 9.2, 9, C("bapRoof", 0xa9a39a, 0.4, 0.6), g, loc=(0, 0, 23.5), r2=2.0, seg=64)
    sphere("bapTop", 2.2, C("domeRed", 0xb0603a, 0.45, 0.6), g, loc=(0, 0, 28.3), scale=(1, 1, 1.0), seg=24, ring=12)
    return g


def city(parent=None, seed=4):
    rnd = random.Random(seed)
    g = empty("city", (0, 0, 0), parent)
    walls = [0xe7cfa1, 0xd9a56b, 0xefdcc0, 0xc98a5a, 0xe9c58a]
    for k in range(46):
        a = -2.2 + k * 0.1
        R = rnd.uniform(95, 120)
        x, y = R * math.cos(a + math.pi / 2), R * math.sin(a + math.pi / 2)
        w, d, h = rnd.uniform(8, 16), rnd.uniform(8, 14), rnd.uniform(8, 18)
        b = box("bld", (w, d, h), C("wall%d" % (k % 5), walls[k % 5], 0.45, 0.8), g, loc=(x, y, h / 2), rot=(0, 0, a))
        box("roof", (w + 0.8, d + 0.8, 0.8), C("terracotta", 0xb5532f, 0.45, 0.7), g, loc=(x, y, h + 0.4), rot=(0, 0, a))
    # city wall behind the duomo
    wm = C("cityWall", 0xc9a77a, 0.4, 0.9)
    box("cwall", (200, 2.5, 9), wm, g, loc=(0, 85, 4.5))
    for k in range(40):
        box("merlon", (1.6, 2.6, 1.6), wm, g, loc=(-98 + k * 5, 85, 9.8))
    return g


def cafe(loc, rotz=0.0, parent=None):
    """wobbly cafe table: leg 0 is the long one"""
    g = empty("cafe", loc, parent); g.rotation_euler = (0, 0, rotz)
    tabl = empty("cafeTable", (0, 0, 0), g)
    top = cyl("ctop", 0.55, 0.05, C("tableTop", 0xf2efe8, 0.5, 0.4), tabl, loc=(0, 0, 0.78), seg=40)
    add_outline(top, 0.012)
    legs = []
    for k, (sx, sy) in enumerate([(0.3, 0.3), (-0.3, 0.3), (-0.3, -0.3), (0.3, -0.3)]):
        lg = cyl("cleg%d" % k, 0.028, 0.78 + (0.06 if k == 0 else 0.0), C("iron", 0x2a2a30, 0.5, 0.4), tabl, loc=(sx, sy, 0.39 + (0.0 if k == 0 else 0.03)), seg=10)
        legs.append(lg)
    cup = empty("cup", (0.1, -0.12, 0.805), tabl)
    cyl("cupB", 0.06, 0.08, C("cupWhite", 0xffffff, 0.6, 0.3), cup, loc=(0, 0, 0.04), r2=0.075, seg=20)
    cof = cyl("coffee", 0.068, 0.005, C("coffee", 0x5a3418, 0.5, 0.2), cup, loc=(0, 0, 0.075), seg=20)
    cyl("saucer", 0.11, 0.012, C("cupWhite", 0xffffff, 0.6, 0.3), cup, loc=(0, 0, 0.0), seg=24)
    um = empty("umbrella", (0, 0, 0), g)
    cyl("upole", 0.03, 2.6, C("iron", 0x2a2a30, 0.5, 0.4), um, loc=(0, 0, 1.3), seg=8)
    cyl("ucan", 1.5, 0.5, stripes("umbStripe", 0xd8332a, 0xf6f1e6, 2.0, "X"), um, loc=(0, 0, 2.55), r2=0.05, seg=16)
    chairs = []
    for s in (-1, 1):
        ch = empty("cchair", (s * 0.9, 0.1, 0), g); ch.rotation_euler = (0, 0, s * math.pi / 2)
        box("cseat", (0.42, 0.42, 0.04), C("wicker", 0xc9a46a, 0.5, 0.8), ch, loc=(0, 0, 0.46))
        box("cback", (0.42, 0.04, 0.45), C("wicker", 0xc9a46a, 0.5, 0.8), ch, loc=(0, 0.2, 0.7))
        for (lx, ly) in [(0.18, 0.18), (-0.18, 0.18), (0.18, -0.18), (-0.18, -0.18)]:
            cyl("chl", 0.02, 0.46, C("iron", 0x2a2a30, 0.5, 0.4), ch, loc=(lx, ly, 0.23), seg=6)
        chairs.append(ch)
    return dict(root=g, table=tabl, legs=legs, cup=cup, coffee=cof)


def lead_stack(loc, rotz, parent=None):
    """concrete ring segment + 6 layers of lead ingot pallets; returns list of layers (each a list of objs)"""
    g = empty("leadStack", loc, parent); g.rotation_euler = (0, 0, rotz)
    conc = C("concrete", 0xa9a59c, 0.4, 0.9)
    box("ringSeg", (2.2, 7.0, 0.5), conc, g, loc=(0, 0, 0.25), bevel=0.05)
    lead = pbr("leadM", hexc(0x5e636b), 0.45, 0.7)
    layers = []
    for L in range(6):
        lay = []
        for i in range(3):
            for j in range(6):
                b = box("ingot", (0.55, 0.95, 0.32), lead, g, loc=(-0.65 + i * 0.65, -2.9 + j * 1.15, 0.66 + L * 0.34), bevel=0.03)
                lay.append(b)
        layers.append(lay)
    return g, layers


def drill_rig(loc, rotz, parent=None):
    """inclined drill: frame + auger that spins and advances along its axis"""
    g = empty("drillRig", loc, parent); g.rotation_euler = (0, 0, rotz)
    steel = C("rigYellow", 0xf2b51e, 0.5, 0.5); dk = C("rigDark", 0x2a2a30, 0.5, 0.5)
    box("rigBase", (2.4, 1.6, 0.5), steel, g, loc=(0, 0, 0.25), bevel=0.05)
    box("rigCab", (1.0, 1.2, 1.1), dk, g, loc=(-0.6, 0, 1.05), bevel=0.05)
    mast = empty("mast", (0.6, 0, 0.5), g); mast.rotation_euler = (0, math.radians(-58), 0)   # mast leans toward +X (under the tower)
    box("mastBeam", (0.25, 0.35, 4.2), steel, mast, loc=(0, 0, 2.1))
    aug = empty("auger", (0.3, 0, 2.0), mast)
    cyl("augShaft", 0.06, 4.0, C("augSteel", 0x9aa0a8, 0.4, 0.3), aug, seg=10)
    pts = [Vector((0.16 * math.cos(u * 0.9), 0.16 * math.sin(u * 0.9), -2.0 + u * 0.1)) for u in range(40)]
    tube("flight", pts, 0.035, C("augSteel", 0x9aa0a8, 0.4, 0.3), aug)
    return g, mast, aug


def nitro_tanks(loc, parent=None):
    g = empty("nitro", loc, parent)
    tank = C("tankBlue", 0x3a7ad8, 0.45, 0.35); frost = C("frost", 0xeef6ff, 0.6, 0.6)
    for k in range(3):
        cyl("tank", 0.55, 3.2, tank, g, loc=(k * 1.3, 0, 1.6), seg=24)
        sphere("tankTop", 0.55, tank, g, loc=(k * 1.3, 0, 3.2), scale=(1, 1, 0.5), seg=24, ring=10)
        cyl("frostBand", 0.57, 0.9, frost, g, loc=(k * 1.3, 0, 0.6), seg=24)
        text("n2", "N2", 0.42, C("tankInk", 0xffffff, 0.8), g, loc=(k * 1.3, -0.56, 2.1), extrude=0.0)
    tube("pipe", [Vector((2.6, 0, 1.0)), Vector((3.6, 0, 1.0)), Vector((4.4, 0, 0.1))], 0.08, C("pipeSilver", 0xc8ccd2, 0.5, 0.3), g)
    return g


def tiltmeter(loc, rotz, parent=None):
    g = empty("tiltmeter", loc, parent); g.rotation_euler = (0, 0, rotz)
    box("tmBody", (1.2, 0.6, 0.8), C("tmGray", 0xd8d8d0, 0.5, 0.5), g, loc=(0, 0, 0.4), bevel=0.04)
    paper = box("tmPaper", (0.9, 0.02, 0.45), C("tmPaper", 0xfbf8ee, 0.6, 0.7), g, loc=(0, -0.31, 0.45))
    grid_ = stripes("tmGrid", 0xfbf8ee, 0xd4e2f2, 12.0, "X")
    paper.data.materials[0] = grid_
    pen = empty("tmPen", (0.3, -0.34, 0.45), g)
    cyl("tmPenB", 0.015, 0.3, C("tmPenM", 0x222222, 0.5), pen, loc=(0, 0, 0.15), seg=6)
    return g, pen


def blueprint(X0):
    """dark-blue blueprint stage at x=X0 (from the casino project)"""
    g = empty("blueprint", (X0, 0, 0))
    def gridmat(name, base, line, s, axes):
        m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
        br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5; br.inputs["Mortar Size"].default_value = 0.015
        br.inputs["Color1"].default_value = hexc(base); br.inputs["Color2"].default_value = hexc(base); br.inputs["Mortar"].default_value = hexc(line)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); cb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs[axes[0]], cb.inputs[0]); nt.links.new(sep.outputs[axes[1]], cb.inputs[1])
        nt.links.new(cb.outputs[0], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], e.inputs[0]); e.inputs[1].default_value = s
        nt.links.new(e.outputs[0], o.inputs[0])
        return m
    box("bpFloor", (60, 60, 0.1), gridmat("bpGrid", 0x123a7a, 0x4f7fc8, 0.9, "XY"), g, loc=(0, 0, -0.05))
    box("bpWall", (60, 0.1, 40), gridmat("bpWall", 0x0f2f66, 0x3f6fb8, 0.8, "XZ"), g, loc=(0, 14, 20))
    light("AREA", (X0 + 3, -9, 10), 1400, (0.9, 0.93, 1.0), 8, target=(X0, 0, 2), name="bpKey")
    light("AREA", (X0 - 8, 4, 6), 400, (0.6, 0.75, 1.0), 5, target=(X0, 0, 2), name="bpFill")
    return g

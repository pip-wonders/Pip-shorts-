"""Sweden drove a whole church across town (Kiruna, 2025)."""
import bpy, bmesh, math, random
from mathutils import Vector
from core import *
from pip import Pip, pose
from cast import costume, extra, laugh, hide_tree, M
from pisa_set import C, noise_mat, stripes, wood, blueprint, drill_rig

ROOM = Vector((0.0, -600.0, 0.0))     # mining company office
OFF = Vector((0, -900, 0))            # parking lot for unused actors
UG = Vector((600.0, 0.0, 0.0))        # underground tunnel
BP = Vector((-300.0, 0.0, 0.0))       # blueprint cross-section
MAP = Vector((-420.0, 0.0, 0.0))      # blueprint map
NEW = Vector((330.0, 0.0, 0.0))       # new town square
NARROW = 110.0                         # x of the narrow road section
BRX = 170.0                            # x of the viaduct
BLUE = 0x3d63f0
CW, CD = 15.0, 12.0                    # church wall footprint (x, y)
DECKZ = 1.5                            # trailer deck top


def prism(name, w, d, h, m_slope, m_end, parent=None, loc=(0, 0, 0), along="Y"):
    """gable roof: triangle w wide, h tall, extruded d along Y (or X). slopes get m_slope, gable ends m_end"""
    bm = bmesh.new()
    if along == "Y":
        P = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (0, -d / 2, h), (-w / 2, d / 2, 0), (w / 2, d / 2, 0), (0, d / 2, h)]
    else:
        P = [(-d / 2, -w / 2, 0), (-d / 2, w / 2, 0), (-d / 2, 0, h), (d / 2, -w / 2, 0), (d / 2, w / 2, 0), (d / 2, 0, h)]
    v = [bm.verts.new(p) for p in P]
    ends = [bm.faces.new((v[0], v[1], v[2])), bm.faces.new((v[5], v[4], v[3]))]
    slopes = [bm.faces.new((v[1], v[4], v[5], v[2])), bm.faces.new((v[3], v[0], v[2], v[5])), bm.faces.new((v[0], v[3], v[4], v[1]))]
    for f in ends: f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(m_slope); me.materials.append(m_end)
    ob = bpy.data.objects.new(name, me); link(ob, parent); ob.location = loc
    return ob


def hardhat(p, col=0xf2c21a, lamp=False):
    hide_tree(p.tuft)
    g = empty("hardhat", (0, 0.0, 0.0), p.head); g.rotation_euler = (-0.1, 0, 0)
    d = sphere("hhDome", 0.4, M("hh%x" % col, col, 0.45, 0.4), g, loc=(0, 0, 0.3), scale=(1, 1.05, 0.75), seg=32, ring=16, outline=0.014)
    cyl("hhBrim", 0.47, 0.035, M("hh%x" % col, col, 0.45, 0.4), g, loc=(0, -0.04, 0.3), seg=32)
    cyl("hhRidge", 0.05, 0.62, M("hh%x" % col, col, 0.45, 0.4), g, loc=(0, 0, 0.62), rot=(math.pi / 2, 0, 0), seg=10).scale = (1, 1, 1)
    if lamp:
        cyl("hhLampB", 0.09, 0.08, M("lampBody", 0x2a2a30), g, loc=(0, -0.42, 0.42), rot=(math.pi / 2, 0, 0), seg=16)
        sphere("hhLamp", 0.075, emis("headlampE", hexc(0xfff2c0), 8.0), g, loc=(0, -0.47, 0.42), seg=12, ring=8)
    return g


def vest(p, col=0xff7a1a):
    g = empty("vest", (0, 0, 0), p.spine)
    capsule("vestBody", 0.302, 0.22, M("vest%x" % col, col, 0.55, 0.6), g, loc=(0, 0, 0.3), seg=32)
    for z in (0.22, 0.42):
        torus("vestStripe", 0.304, 0.022, M("vestRefl", 0xe8eef2, 0.7, 0.3), g, loc=(0, 0, z), seg=40, rseg=6)
    return g


def sunglasses(p):
    g = []
    for ep, es, eb, s in p.eyes:
        o = sphere("shades", 0.16, M("shadesBlack", 0x101014, 0.3, 0.2), ep, loc=(0, -0.04, 0), scale=(1.15, 0.35, 0.8), seg=20, ring=10)
        g.append(o)
    return g


def collar(p):
    box("clerical", (0.14, 0.02, 0.08), M("collarW", 0xffffff, 0.7), p.spine, loc=(0, -0.29, 0.58))


def house(name, loc, rotz, col, w=6.0, d=5.0, h=4.0, roofc=0x3a3434, parent=None):
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, rotz)
    body = box("hBody", (w, d, h), C("hCol%x" % col, col, 0.5, 0.7), g, loc=(0, 0, h / 2), bevel=0.04)
    add_outline(body, 0.03)
    rM = C("roof%x" % roofc, roofc, 0.4, 0.7)
    prism("hRoof", w + 0.7, d + 0.6, 2.4, rM, C("hCol%x" % col, col, 0.5, 0.7), g, loc=(0, 0, h), along="X")
    trim = C("trimWhite", 0xf6f2ea, 0.6, 0.6); winM = C("winDark", 0x2a3a4a, 0.4, 0.3)
    for sx in (-w / 3.2, w / 3.2):
        box("hWinF", (1.0, 0.12, 1.2), trim, g, loc=(sx, -d / 2 - 0.02, h * 0.62))
        box("hWin", (0.8, 0.14, 1.0), winM, g, loc=(sx, -d / 2 - 0.03, h * 0.62))
    box("hDoor", (1.0, 0.14, 2.0), C("doorBrown", 0x5a3a22, 0.45, 0.6), g, loc=(0, -d / 2 - 0.02, 1.0))
    box("hBase", (w + 0.1, d + 0.1, 0.35), C("stoneGrey", 0x8a8a86, 0.4, 0.9), g, loc=(0, 0, 0.17))
    return g


def birch(name, loc, s=1.0, seed=1, parent=None):
    r = random.Random(seed)
    g = empty(name, loc, parent); g.scale = (s, s, s)
    cyl("trunk", 0.16, 5.0, C("birchW", 0xeeeae2, 0.55, 0.8), g, loc=(0, 0, 2.5), r2=0.1, seg=10)
    for k in range(4):
        box("bark", (0.34, 0.34, 0.08), C("barkBlack", 0x2a2a2a, 0.5, 0.8), g, loc=(0, 0, 0.8 + k * 1.1 + r.uniform(-0.2, 0.2)))
    leafM = noise_mat("birchLeaf", 0x6f9a3a, 0x9cbc4a, 3.0, 0.8)
    for k in range(4):
        sphere("leaf", r.uniform(1.0, 1.4), leafM, g, loc=(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 4.6 + r.uniform(0, 1.6)), scale=(1, 1, 1.25), seg=14, ring=8)
    return g


def church(parent=None):
    g = empty("church", (0, 0, DECKZ), parent)
    redM = stripes("churchPlank", 0x9a2a22, 0xb2362a, 3.0, "X")
    redS = stripes("churchPlankY", 0x9a2a22, 0xb2362a, 3.0, "Y")
    roofM = noise_mat("churchRoof", 0x3a1c18, 0x56281f, 6.0, 0.8, 0.2)
    trim = C("trimWhite", 0xf6f2ea, 0.6, 0.6); winM = C("churchWin", 0x22303c, 0.4, 0.25)
    box("plinth", (CW + 1.2, CD + 1.2, 0.5), noise_mat("plinthStone", 0x77746e, 0x8e8b84, 2.0, 0.9), g, loc=(0, 0, 0.25))
    w1 = box("walls", (CW, CD, 3.6), redM, g, loc=(0, 0, 2.3)); add_outline(w1, 0.04)
    box("wallsSide", (CW + 0.02, CD - 0.4, 3.58), redS, g, loc=(0, 0, 2.3))
    r1 = prism("roofMain", CW + 2.2, CD + 1.4, 10.5, roofM, redM, g, loc=(0, 0, 4.1), along="Y"); add_outline(r1, 0.05)
    r2 = prism("roofCross", CD + 1.6, CW - 2.0, 8.5, roofM, redS, g, loc=(0, 0, 4.1), along="X"); add_outline(r2, 0.05)
    for s in (-1, 1):
        box("eave", (CW + 2.3, 0.18, 0.3), trim, g, loc=(0, s * (CD / 2 + 0.72), 4.15))
    # gable-end window rose + tall windows
    for sy in (-1, 1):
        y = sy * (CD / 2 + 0.71)
        sphere("rose", 0.9, winM, g, loc=(0, y, 7.0), scale=(1, 0.1, 1), seg=24, ring=12)
        torus("roseRing", 0.95, 0.08, trim, g, loc=(0, y, 7.0), rot=(math.pi / 2, 0, 0), seg=32, rseg=6)
        for x in (-5.2, -3.0, 3.0, 5.2):
            box("winF", (1.0, 0.14, 2.1), trim, g, loc=(x, sy * (CD / 2 + 0.03), 2.5))
            box("win", (0.76, 0.16, 1.86), winM, g, loc=(x, sy * (CD / 2 + 0.04), 2.5))
            sphere("winTop", 0.38, winM, g, loc=(x, sy * (CD / 2 + 0.05), 3.43), scale=(1, 0.2, 0.8), seg=16, ring=8)
    for sx in (-1, 1):
        for y in (-3.5, 3.5):
            box("winF", (0.14, 1.0, 2.1), trim, g, loc=(sx * (CW / 2 + 0.03), y, 2.5))
            box("win", (0.16, 0.76, 1.86), winM, g, loc=(sx * (CW / 2 + 0.04), y, 2.5))
    # door + porch (front = -y, faces the camera side of the road)
    box("doorF", (2.6, 0.2, 3.0), trim, g, loc=(0, -CD / 2 - 0.05, 2.0))
    box("door", (2.2, 0.22, 2.7), wood("churchDoor", 0x4a2616, 0x6a3620), g, loc=(0, -CD / 2 - 0.07, 1.85))
    prism("porchRoof", 3.6, 1.6, 1.4, roofM, redM, g, loc=(0, -CD / 2 - 0.7, 3.5), along="Y")
    # ridge turret
    tw = empty("turret", (0, 0, 4.1 + 10.5 - 1.2), g)
    box("tBody", (1.8, 1.8, 2.4), redM, tw, loc=(0, 0, 1.2));
    for s in (-1, 1):
        box("tLouver", (1.0, 0.1, 1.2), trim, tw, loc=(0, s * 0.91, 1.4))
    sp = cyl("tSpire", 1.45, 4.2, roofM, tw, loc=(0, 0, 4.5), r2=0.02, seg=4, rot=(0, 0, math.pi / 4)); add_outline(sp, 0.03)
    sphere("tBall", 0.22, C("gold", 0xd8a93a, 0.45, 0.3), tw, loc=(0, 0, 6.7), seg=16, ring=8)
    return g


def trailer():
    rig = empty("churchRig")
    deckM = C("spmtGrey", 0x5a5e66, 0.45, 0.6); yel = C("spmtYellow", 0xf2a91e, 0.5, 0.5); tire = C("tire", 0x1c1c20, 0.35, 0.8)
    box("deck", (18.0, 15.0, 0.45), deckM, rig, loc=(0, 0, DECKZ - 0.22), bevel=0.05)
    for s in (-1, 1):
        sk = box("skirt", (18.2, 0.2, 0.5), yel, rig, loc=(0, s * 7.55, DECKZ - 0.3)); add_outline(sk, 0.02)
        for k in range(9):
            box("chev", (0.6, 0.22, 0.42), C("chevBlack", 0x1c1c20, 0.4, 0.6), rig, loc=(-8 + k * 2.0, s * 7.56, DECKZ - 0.3), rot=(0, 0.6, 0))
    rows = []
    for k in range(8):
        x = -7.7 + k * 2.2
        bm = bmesh.new()
        for j in range(28):
            y = -7.0 + j * (14.0 / 27)
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.38, radius2=0.38, depth=0.24)
            for v in res["verts"]:
                co = v.co.copy(); v.co = Vector((co.x, co.z + y, co.y))
        me = bpy.data.meshes.new("wheels%d" % k); bm.to_mesh(me); bm.free(); me.materials.append(tire)
        ob = bpy.data.objects.new("wheels%d" % k, me); link(ob, rig); ob.location = (x, 0, 0.38)
        rows.append(ob)
        box("bogie", (0.7, 14.6, 0.32), yel, rig, loc=(x, 0, 0.88))
        for j in range(0, 28, 3):
            cyl("hub", 0.12, 0.26, C("hubSilver", 0xb8bcc2, 0.45, 0.35), ob, loc=(0, -7.0 + j * (14.0 / 27), 0), rot=(math.pi / 2, 0, 0), seg=10)
    pp = box("powerPack", (2.0, 3.4, 1.6), C("ppOrange", 0xe8641e, 0.5, 0.5), rig, loc=(10.0, 0, 1.3), bevel=0.08); add_outline(pp, 0.02)
    sphere("ppLight", 0.14, emis("ppGreen", hexc(0x4cff7a), 6.0), rig, loc=(10.2, -1.72, 1.9), seg=10, ring=6)
    box("crib", (16.0, 13.0, 0.3), wood("cribWood", 0x6a4a2a, 0x8a6238), rig, loc=(0, 0, DECKZ + 0.05))
    return rig, rows


def truck(name, col=0x2f6aa8):
    g = empty(name)
    cab = box("cab", (2.6, 3.0, 2.6), C("cab%x" % col, col, 0.5, 0.5), g, loc=(5.6, 0, 1.9), bevel=0.12); add_outline(cab, 0.02)
    box("cabWin", (0.1, 2.6, 1.0), C("winDark", 0x2a3a4a, 0.4, 0.3), g, loc=(6.92, 0, 2.5))
    box("bed", (10.0, 3.2, 0.4), C("bedGrey", 0x55585e, 0.45, 0.6), g, loc=(-0.6, 0, 1.1))
    wheels = []
    for x in (-4.0, -2.6, 1.0, 5.6):
        for s in (-1, 1):
            w = cyl("tw", 0.55, 0.4, C("tire", 0x1c1c20, 0.35, 0.8), g, loc=(x, s * 1.45, 0.55), rot=(math.pi / 2, 0, 0), seg=16); wheels.append(w)
    return g, wheels


def crack(name, length, width, m, seed=1, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """zigzag crack along +X from the origin (scale X 0..1 grows it)"""
    r = random.Random(seed)
    bm = bmesh.new(); n = 14; prev = None
    pts = [Vector((length * i / n, r.uniform(-1, 1) * width * (2.5 if 0 < i < n else 0), 0)) for i in range(n + 1)]
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        wa = width * (1 - i / n * 0.7); wb = width * (1 - (i + 1) / n * 0.7)
        q = [bm.verts.new(a + Vector((0, -wa, 0))), bm.verts.new(b + Vector((0, -wb, 0))), bm.verts.new(b + Vector((0, wb, 0))), bm.verts.new(a + Vector((0, wa, 0)))]
        bm.faces.new(q)
        if i in (4, 9):   # side branches
            c = b + Vector((length * 0.12, r.choice((-1, 1)) * length * 0.1, 0))
            bm.faces.new([bm.verts.new(b + Vector((0, -wb * 0.6, 0))), bm.verts.new(c), bm.verts.new(b + Vector((0, wb * 0.6, 0)))])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); link(ob, parent); ob.location = loc; ob.rotation_euler = rot
    return ob


def build_env():
    sc = bpy.context.scene
    random.seed(91); rnd = random.Random(23)
    w = sky_world(elev_deg=16, rot_deg=200, strength=1.0, stars=0.0)
    sun = light("SUN", (0, 0, 50), 4.2, (1.0, 0.9, 0.76), 1.5, name="sun"); sun.rotation_euler = (math.radians(68), 0, math.radians(-30))
    # ------------------------------------------------------------ land, road, mountains
    tundra = noise_mat("tundra", 0x6d7a44, 0x8a8a52, 0.06, 0.9, 0.2)
    box("ground", (1600, 1600, 0.2), tundra, loc=(0, 0, -0.1))
    asph = noise_mat("asphalt", 0x3a3a3e, 0x46464a, 2.0, 0.85)
    road = box("road", (700, 9.0, 0.06), asph, loc=(120, 0, 0.03))
    for k in range(140):
        box("dash", (2.0, 0.22, 0.02), C("lineWhite", 0xf2f2ee, 0.6, 0.6), loc=(-220 + k * 5.0, 0, 0.065))
    for s in (-1, 1):
        box("curb", (700, 0.5, 0.18), C("curbGrey", 0xa8a8a2, 0.45, 0.8), loc=(120, s * 4.75, 0.09))
    rockM = rock("mineRock", [hexc(0x3a3836), hexc(0x55504a), hexc(0x2a2828), hexc(0x6a645c)], strata=0.12, scale=0.03, bump=0.3)
    mtn = empty("mineMountain", (-60, 300, 0))
    for k, (r1, r2, h) in enumerate([(190, 150, 22), (150, 115, 22), (115, 80, 22), (80, 40, 20)]):
        cyl("terrace", r1, h, rockM, mtn, loc=(0, 0, k * 22 + h / 2), r2=r2, seg=48)
    box("headframe", (14, 10, 40), C("hfGrey", 0x6a6a70, 0.45, 0.6), mtn, loc=(10, -30, 106))
    box("headframeTop", (18, 12, 6), C("hfRed", 0x8a2a22, 0.45, 0.6), mtn, loc=(10, -30, 129))
    snowM = C("snow", 0xf4f6fa, 0.6, 0.6); farM = C("farMtn", 0x6a7686, 0.45, 0.8)
    for k, (x, y, r, h) in enumerate([(-500, 700, 260, 160), (-100, 800, 300, 190), (350, 760, 280, 170), (700, 650, 240, 140), (-800, 500, 220, 120)]):
        cyl("farMtn", r, h, farM, None, loc=(x, y, h / 2), r2=r * 0.12, seg=24)
        cyl("farCap", r * 0.36, h * 0.3, snowM, None, loc=(x, y, h * 0.86), r2=r * 0.1, seg=24)
    # old town houses (both sides of the road, x -150..60)
    cols = [0xc0392b, 0xe0b23a, 0x3f7f5a, 0x3a6aa8, 0xd8d0c0, 0xb8562a, 0x7a3a5a, 0xe8d8a8]
    houses = []
    k = 0
    for x in range(-150, 70, 13):
        for s in (-1, 1):
            if x > -40 and s < 0: continue           # keep the camera side open east of the old centre
            y = s * rnd.uniform(15.5, 19.0)
            hh = house("house%d" % k, (x + rnd.uniform(-2, 2), y, 0), (0 if s > 0 else math.pi) + rnd.uniform(-0.05, 0.05), cols[k % len(cols)],
                       w=rnd.uniform(6.0, 8.0), d=rnd.uniform(5.0, 6.5), h=rnd.uniform(3.8, 5.2))
            houses.append(hh); k += 1
            if rnd.random() < 0.45:
                birch("birch%d" % k, (x + 6.5, y + s * rnd.uniform(3.5, 6.0), 0), rnd.uniform(0.8, 1.15), k)
    # hospital (old town, north side)
    hosp = empty("hospital", (-80, 34, 0)); hM = C("hospWhite", 0xeeeeea, 0.55, 0.7)
    hb = box("hospBody", (26, 12, 12), hM, hosp, loc=(0, 0, 6)); add_outline(hb, 0.04)
    for r_ in range(3):
        for c_ in range(7):
            box("hWin", (2.0, 0.2, 1.6), C("winBlue", 0x3a5a7a, 0.4, 0.3), hosp, loc=(-10.5 + c_ * 3.5, -6.02, 2.6 + r_ * 3.4))
    sign = empty("hospSign", (0, -6.3, 13.4), hosp)
    box("hsB", (3.2, 0.2, 3.2), C("hsBlue", 0x2a5ab8, 0.5, 0.5), sign)
    text("hsT", "H", 2.4, C("hsWhite", 0xffffff, 0.7), sign, loc=(0, -0.13, -0.85), extrude=0.02)
    # KIRUNA town sign at the west entrance
    tsg = empty("townSign", (-166, -7, 0)); tsg.rotation_euler = (0, 0, -0.24)
    for s in (-1, 1): cyl("post", 0.1, 3.0, C("iron", 0x2a2a30, 0.5, 0.4), tsg, loc=(s * 2.0, 0, 1.5), seg=8)
    box("tsB", (5.2, 0.15, 1.6), C("signBlue", 0x2a5ab8, 0.5, 0.5), tsg, loc=(0, 0, 3.0), bevel=0.05)
    text("tsT", "KIRUNA", 0.95, C("signWhite", 0xffffff, 0.7), tsg, loc=(0, -0.1, 2.65), extrude=0.0)
    # narrow stretch with lamp posts + fences (east of town)
    lamps = []
    for x in (NARROW - 12, NARROW, NARROW + 12):
        for s in (-1, 1):
            lp = empty("lamp", (x, s * 5.3, 0))
            cyl("lpPole", 0.12, 6.0, C("iron", 0x2a2a30, 0.5, 0.4), lp, loc=(0, 0, 3.0), seg=8)
            box("lpArm", (0.2, 1.4, 0.15), C("iron", 0x2a2a30, 0.5, 0.4), lp, loc=(0, -s * 0.6, 5.9))
            sphere("lpHead", 0.25, C("lampHead", 0xe8e4d0, 0.5, 0.5), lp, loc=(0, -s * 1.2, 5.8), scale=(1.4, 1, 0.6), seg=12, ring=6)
            lamps.append((lp, s))
    widen = []
    for s in (-1, 1):
        wd = box("widen", (110, 7.0, 0.07), asph, loc=(NARROW + 45, s * 8.0, 0.035)); widen.append((wd, s))
    # viaduct (bridge over the road) + crane
    via = empty("viaduct", (BRX, 0, 0)); conc = noise_mat("concrete", 0x9a9890, 0xb0aea6, 1.5, 0.9)
    vdeck = box("vDeck", (6.0, 60, 1.2), conc, via, loc=(0, 0, 7.4)); add_outline(vdeck, 0.03)
    box("vRail", (0.3, 60, 0.8), conc, vdeck, loc=(-2.8, 0, 1.0)); box("vRail", (0.3, 60, 0.8), conc, vdeck, loc=(2.8, 0, 1.0))
    piers = [box("vPier", (2.0, 2.0, 6.8), conc, via, loc=(0, s * 6.0, 3.4)) for s in (-1, 1)]
    crane = empty("crane", (BRX - 14, 26, 0)); cyM = C("craneYellow", 0xf2b51e, 0.5, 0.5)
    box("crBase", (6, 6, 2), C("iron", 0x2a2a30, 0.5, 0.4), crane, loc=(0, 0, 1))
    box("crMast", (1.4, 1.4, 30), cyM, crane, loc=(0, 0, 16))
    jib = empty("crJib", (0, 0, 30.5), crane); jib.rotation_euler = (0, 0, math.atan2(-26, 14))
    box("crJibB", (34, 1.2, 1.2), cyM, jib, loc=(12, 0, 0)); box("crCounter", (5, 2, 2), C("iron", 0x2a2a30, 0.5, 0.4), jib, loc=(-6, 0, -0.5))
    hookc = cyl("crCable", 0.05, 20.0, C("iron", 0x2a2a30, 0.5, 0.4), None, loc=(BRX, 0, 19.0), seg=6)
    dust = [sphere("dust%d" % k, 1.0, C("dustM", 0xc8c2b4, 0.6, 1.0), None, loc=(0, 0, -50), seg=12, ring=8) for k in range(10)]
    # new town square
    plaza = box("plaza", (70, 70, 0.08), noise_mat("paving", 0xb8b4ac, 0xcac6be, 3.0, 0.8), loc=NEW + Vector((0, 20, 0.04)))
    for k, (x, y, sx, sy, h, c) in enumerate([(-28, 46, 18, 12, 14, 0x8a5a3a), (-6, 48, 16, 12, 18, 0xd8d4cc), (16, 46, 18, 12, 12, 0x6a7a8a),
                                             (34, 26, 12, 20, 16, 0xb8562a), (34, 4, 12, 14, 10, 0x4a4a52)]):
        nb = box("newBld", (sx, sy, h), C("newB%x" % c, c, 0.5, 0.6), None, loc=NEW + Vector((x, y, h / 2)), bevel=0.1); add_outline(nb, 0.03)
        for r_ in range(int(h // 4)):
            box("nbWin", (sx * 0.8, 0.2, 1.3), C("glassBlue", 0x5a7a9a, 0.35, 0.15), None, loc=NEW + Vector((x, y - sy / 2 - 0.05, 2.2 + r_ * 3.6)))
    belfry = empty("belfry", NEW + Vector((-24, 22, 0)))
    box("bfBody", (3.4, 3.4, 9.0), stripes("churchPlank", 0x9a2a22, 0xb2362a, 3.0, "X"), belfry, loc=(0, 0, 4.5))
    cyl("bfSpire", 3.0, 5.0, noise_mat("churchRoof", 0x3a1c18, 0x56281f, 6.0, 0.8, 0.2), belfry, loc=(0, 0, 11.5), r2=0.02, seg=4, rot=(0, 0, math.pi / 4))
    for k in range(6):
        birch("nbirch%d" % k, NEW + Vector((-36 + k * 13, -14, 0)), 1.0, 70 + k)
    # ------------------------------------------------------------ the church on its trailer
    rig, wheel_rows = trailer()
    ch = church(rig)
    # ------------------------------------------------------------ crack objects
    crackM = C("crackBlack", 0x141416, 0.3, 0.9)
    crRoad = crack("crackRoad", 8.0, 0.16, crackM, 3, None, loc=(-23.0, -3.2, 0.08), rot=(0, 0, 0.5))
    crHouse = crack("crackHouse", 4.2, 0.07, crackM, 5, None, rot=(math.pi / 2, -0.8, 0))
    crHosp = crack("crackHosp", 10.0, 0.2, crackM, 9, None, loc=(-85.5, 34 - 6.08, 4.2), rot=(math.pi / 2, -0.75, 0))
    # ------------------------------------------------------------ trucks with houses
    trucks = []
    for k, col in enumerate((0x2f6aa8, 0x3f7f5a)):
        tg, tw = truck("truck%d" % k, col)
        hh = house("movedHouse%d" % k, (-0.6, 0, 1.3), 0.0, [0xe0b23a, 0x3a6aa8][k], w=7.0, d=3.0, h=3.6, parent=tg)
        trucks.append((tg, tw))
    # ------------------------------------------------------------ office
    R0 = ROOM
    floorM = wood("oak", 0x8a5a32, 0xa8743e); wallM = C("roomWall", 0xdfe4e8, 0.45, 0.8)
    box("rFloor", (14, 11, 0.1), floorM, loc=R0 + Vector((0, 0, 0.05)))
    box("rCeil", (14, 11, 0.2), C("ceilM", 0xf4efe4, 0.5, 0.8), loc=R0 + Vector((0, 0, 4.6)))
    for (sx, sy, lx, ly) in [(14, 0.3, 0, -5.5), (14, 0.3, 0, 5.5), (0.3, 11, -7.0, 0), (0.3, 11, 7.0, 0)]:
        box("rWall", (sx, sy, 4.6), wallM, loc=R0 + Vector((lx, ly, 2.3)))
    light("AREA", R0 + Vector((0, -1, 4.3)), 1100, (1.0, 0.94, 0.86), 6, target=R0, name="roomTop")
    light("AREA", R0 + Vector((3, -4, 2.6)), 400, (1.0, 0.95, 0.9), 4, target=R0 + Vector((0, 0, 1)), name="roomFill")
    D0 = R0 + Vector((0, 1.6, 0))
    box("desk", (3.2, 1.4, 0.08), wood("walnut", 0x4a2a18, 0x6a3a22), loc=D0 + Vector((0, 0, 0.82)), bevel=0.02)
    box("deskBody", (3.1, 1.3, 0.78), wood("walnut", 0x4a2a18, 0x6a3a22), loc=D0 + Vector((0, 0.05, 0.4)))
    mp = empty("wallMap", R0 + Vector((0, 5.3, 2.6)))
    box("mapB", (5.0, 0.08, 2.6), C("mapPaper", 0xf2ead6, 0.6, 0.8), mp)
    box("mapFrame", (5.2, 0.06, 2.8), wood("walnut", 0x4a2a18, 0x6a3a22), mp, loc=(0, 0.03, 0))
    sphere("mapMine", 0.55, C("mapMineGrey", 0x55555a, 0.5, 0.7), mp, loc=(-1.7, -0.05, 0.5), scale=(1.4, 0.1, 0.9), seg=16, ring=8)
    for k in range(7):
        box("mapHouse", (0.2, 0.1, 0.2), C("mapRed", 0xc0392b, 0.5), mp, loc=(-1.2 + (k % 4) * 0.3, -0.06, -0.3 - (k // 4) * 0.3))
    text("mapOld", "OLD", 0.18, C("mapInk", 0x2a2a2a, 0.8), mp, loc=(-0.75, -0.07, -1.05), extrude=0.0)
    text("mapNew", "NEW", 0.18, C("mapInk", 0x2a2a2a, 0.8), mp, loc=(1.6, -0.07, -1.05), extrude=0.0)
    newDots = [box("mapNewHouse", (0.2, 0.1, 0.2), C("mapBlue", 0x2a5ab8, 0.5), mp, loc=(1.3 + (k % 3) * 0.3, -0.07, -0.3 - (k // 3) * 0.3)) for k in range(6)]
    arrow = empty("mapArrow", (-0.4, -0.09, -0.45), mp)
    box("arB", (1.0, 0.05, 0.14), C("arrowRed", 0xd8262a, 0.6), arrow, loc=(0.5, 0, 0))
    cyl("arH", 0.22, 0.3, C("arrowRed", 0xd8262a, 0.6), arrow, loc=(1.12, 0, 0), r2=0.0, rot=(0, math.pi / 2, 0), seg=3)
    mug = empty("mug")
    cyl("mugB", 0.11, 0.24, C("mugWhite", 0xf6f6f2, 0.6), mug, loc=(0, 0, 0.12), seg=20)
    torus("mugH", 0.07, 0.02, C("mugWhite", 0xf6f6f2, 0.6), mug, loc=(0.12, 0, 0.13), rot=(math.pi / 2, 0, 0), seg=16, rseg=6)
    cyl("coffee", 0.1, 0.01, C("coffeeBrown", 0x4a2a18, 0.5), mug, loc=(0, 0, 0.23), seg=20)
    # ------------------------------------------------------------ underground tunnel
    U = UG; rockT = rock("tunnelRock", [hexc(0x3a3430), hexc(0x55483e), hexc(0x2a2522), hexc(0x6a5a4c)], strata=1.5, scale=0.4, bump=0.8)
    box("tFloor", (80, 7, 0.3), noise_mat("tFloorM", 0x3a3430, 0x4a4038, 2.0, 0.9), loc=U + Vector((0, 0, -0.15)))
    for s in (-1, 1): box("tWall", (80, 0.6, 6.0), rockT, loc=U + Vector((0, s * 3.4, 3.0)))
    box("tCeil", (80, 7.4, 0.6), rockT, loc=U + Vector((0, 0, 6.2)))
    box("tEnd", (0.6, 7, 6.4), rockT, loc=U + Vector((32, 0, 3.0)))
    steel = C("archSteel", 0x6a5a4a, 0.4, 0.6)
    for k in range(10):
        x = -30 + k * 6.5
        for s in (-1, 1): box("arch", (0.3, 0.3, 5.8), steel, loc=U + Vector((x, s * 3.0, 2.9)))
        box("archTop", (0.3, 6.3, 0.3), steel, loc=U + Vector((x, 0, 5.75)))
        sphere("bulb", 0.16, emis("bulbE", hexc(0xffd890), 14.0), None, loc=U + Vector((x + 3.2, 0, 5.5)), seg=10, ring=6)
        light("POINT", U + Vector((x + 3.2, 0, 5.1)), 420, (1.0, 0.82, 0.55), 0.3, name="tunLamp")
    for s in (-1, 1): box("rail", (80, 0.12, 0.12), C("railSteel", 0x8a8a90, 0.4, 0.4), loc=U + Vector((0, s * 0.7, 0.06)))
    for k in range(40): box("sleeper", (0.3, 2.0, 0.08), wood("sleeperW", 0x4a3422, 0x5a4028), loc=U + Vector((-38 + k * 2.0, 0, 0.02)))
    cart = empty("cart", U + Vector((0, 0, 0)))
    box("cartB", (2.4, 1.7, 1.2), C("cartGrey", 0x5a5e66, 0.45, 0.5), cart, loc=(0, 0, 0.95), bevel=0.06)
    for k in range(9): ico("ore", 0.35, C("oreDark", 0x2a2a30, 0.35, 0.4), 1, cart, loc=(-0.8 + (k % 3) * 0.8, -0.5 + (k // 3) * 0.5, 1.6))
    for x in (-0.8, 0.8):
        for s in (-1, 1): cyl("cw", 0.28, 0.15, C("iron", 0x2a2a30, 0.5, 0.4), cart, loc=(x, s * 0.7, 0.3), rot=(math.pi / 2, 0, 0), seg=12)
    drig, dmast, daug = drill_rig(U + Vector((25, -1.0, 0)), 0.0)
    light("AREA", U + Vector((24, -2.5, 4.8)), 500, (1.0, 0.85, 0.6), 3, target=U + Vector((28, 0, 1.5)), name="faceLight")
    oreface = box("oreFace", (0.4, 6.2, 5.6), rock("oreRock", [hexc(0x1c1c22), hexc(0x34343e), hexc(0x4a4a58), hexc(0x2a2a30)], strata=3.0, scale=1.0, bump=0.8), loc=U + Vector((31.5, 0, 2.9)))
    # ------------------------------------------------------------ blueprint cross-section + map
    blueprint(BP.x); blueprint(MAP.x)
    xs = empty("xsection", BP)
    soil = noise_mat("xsSoil", 0x6a4a32, 0x7a5a3c, 1.5, 0.9)
    box("xsBlock", (16, 3, 7.4), soil, xs, loc=(0, 0, 3.7))
    box("xsGrass", (16.02, 3.02, 0.4), C("xsGrass", 0x6f9a3a, 0.5, 0.8), xs, loc=(0, 0, 7.6))
    ore = sphere("xsOre", 1.0, C("xsOre", 0x2a2c34, 0.4, 0.35), xs, loc=(-1.0, -1.52, 2.6), scale=(5.2, 0.02, 2.0), seg=32, ring=16); ore.rotation_euler = (0, 0.5, 0)
    levels = []
    for k in range(6):
        z = 6.2 - k * 1.0
        lv = box("xsLevel%d" % k, (9.0 - k * 0.4, 0.04, 0.22), emis("xsTunnelE", hexc(0xffc84a), 2.5), xs, loc=(-2.5 + k * 0.4, -1.55, z)); levels.append(lv)
    shaft = box("xsShaft", (0.28, 0.04, 6.4), emis("xsTunnelE", hexc(0xffc84a), 2.5), xs, loc=(5.6, -1.55, 4.4))
    tiny = []
    for k in range(6):
        hh = house("tinyHouse%d" % k, (-6.5 + k * 2.4, 0.2, 7.8), 0.0, cols[k], w=1.4, d=1.2, h=0.9, parent=xs); tiny.append(hh)
    xcr = [crack("xsCrack%d" % k, 2.6, 0.05, crackM, 20 + k, xs, loc=(-5.0 + k * 3.4, -1.53, 7.8), rot=(math.pi / 2, 1.3 - 0.25 * k, 0)) for k in range(3)]
    # map: two towns + arrow + route
    mpg = empty("mapStage", MAP)
    mapM = C("mapLand", 0x1a4a8a, 0.5, 0.8)
    box("mapBoard", (30, 20, 0.12), mapM, mpg, loc=(0, 0, 0.06))
    sphere("mapMineBlob", 3.0, C("mapMineG", 0x2a2c34, 0.5, 0.7), mpg, loc=(-9, 5, 0.1), scale=(1.4, 1, 0.15), seg=24, ring=10)
    oldT = []
    for k in range(9): oldT.append(box("mOld", (0.9, 0.9, 0.9), C("mapRed", 0xc0392b, 0.5), mpg, loc=(-9.5 + (k % 3) * 1.3, -2 - (k // 3) * 1.3, 0.55)))
    newT = []
    for k in range(9): newT.append(box("mNew", (0.9, 0.9, 1.2), C("mapWhite", 0xf2f2ee, 0.5), mpg, loc=(7.5 + (k % 3) * 1.3, -2 - (k // 3) * 1.3, 0.7)))
    marrow = empty("mArrow", MAP + Vector((-6.0, -3.3, 1.2)))
    box("maB", (1.0, 0.5, 0.25), C("arrowRed", 0xd8262a, 0.6), marrow, loc=(0.5, 0, 0))
    route = tube("route", [MAP + Vector(p) for p in [(-8.5, -4.5, 0.25), (-5, -7, 0.25), (-1, -5, 0.25), (2, -8, 0.25), (5, -6, 0.25), (8.5, -4.5, 0.25)]], 0.22,
                 emis("routeE", hexc(0xffd23f), 2.5))
    route.data.bevel_factor_end = 0.0
    token = empty("token")
    box("tkB", (0.9, 0.7, 0.7), C("tkRed", 0x9a2a22, 0.5), token, loc=(0, 0, 0.35))
    prism("tkR", 1.0, 0.8, 0.8, C("tkRoof", 0x3a1c18, 0.5), C("tkRed", 0x9a2a22, 0.5), token, loc=(0, 0, 0.7), along="Y")
    # TV camera on tripod
    tv = empty("tvCam")
    for a in range(3):
        cyl("leg", 0.04, 1.7, C("iron", 0x2a2a30, 0.5, 0.4), tv, loc=(0.3 * math.cos(a * 2.09), 0.3 * math.sin(a * 2.09), 0.8), rot=(0.18 * math.sin(a * 2.09), -0.18 * math.cos(a * 2.09), 0), seg=6)
    box("tvBody", (0.9, 0.4, 0.5), C("tvBlack", 0x1c1c20, 0.4, 0.5), tv, loc=(0, 0, 1.85), bevel=0.04)
    cyl("tvLens", 0.15, 0.4, C("tvBlack", 0x1c1c20, 0.4, 0.5), tv, loc=(0, -0.38, 1.85), rot=(math.pi / 2, 0, 0), seg=16)
    sphere("tvRec", 0.05, emis("recRed", hexc(0xff2a2a), 8.0), tv, loc=(0.35, -0.21, 2.05), seg=8, ring=6)
    # remote control
    remote = empty("remote")
    box("rcB", (0.26, 0.1, 0.36), C("rcYellow", 0xf2b51e, 0.5), remote, loc=(0, 0, 0))
    cyl("rcAnt", 0.015, 0.4, C("iron", 0x2a2a30, 0.5, 0.4), remote, loc=(0.08, 0, 0.36), seg=6)
    for s in (-1, 1): cyl("rcStick", 0.03, 0.08, C("iron", 0x2a2a30, 0.5, 0.4), remote, loc=(s * 0.06, -0.07, 0.06), rot=(math.pi / 2, 0, 0), seg=8)
    # dimension arrow (40 m)
    dim = empty("dimArrow")
    dM = emis("dimE", hexc(0xffd23f), 3.0)
    box("dimLine", (CW + 2.2, 0.12, 0.12), dM, dim)
    for s in (-1, 1):
        cyl("dimHead", 0.45, 0.8, dM, dim, loc=(s * (CW / 2 + 1.1 - 0.4), 0, 0), r2=0.0, rot=(0, s * math.pi / 2, 0), seg=12)
        box("dimTick", (0.12, 0.12, 1.4), dM, dim, loc=(s * (CW / 2 + 1.1), 0, 0))
    # moving box
    mbox = empty("movingBox")
    box("mbB", (0.6, 0.45, 0.45), C("cardboard", 0xb88a52, 0.55, 0.9), mbox, loc=(0, 0, 0))
    box("mbTape", (0.62, 0.1, 0.46), C("tape", 0xd8b878, 0.6, 0.5), mbox, loc=(0, 0, 0.005))
    # ------------------------------------------------------------ cast
    pip = Pip(name="pip", shirt=BLUE, loc=OFF, rotz=0.0, seed=1); vest(pip); hh_pip = hardhat(pip, 0xf2f2ee)
    vicar = extra("vicar", OFF, 0.0, 0x1c1c22, 401, hair=0xb8b0a0); collar(vicar)
    boss = extra("boss", OFF, 0.0, 0x2b2f3a, 402, hair=0x3a2a1a, mustache=0x3a2a1a); hardhat(boss, 0xffffff)
    miners = []
    for k in range(3):
        mn = extra("miner%d" % k, OFF, 0.0, [0xff7a1a, 0xf2c21a, 0xff7a1a][k], 410 + k); hardhat(mn, 0xf2f2ee, lamp=True); miners.append(mn)
    gawker = extra("gawker", OFF, 0.0, 0x8a5a3a, 420, hat="bowler", hatc=0x3a2a20)
    cameraman = extra("cameraman", OFF, 0.0, 0x3a3a44, 421, cap=0x2a2a30)
    crowd = [extra("crowd%d" % k, OFF, 0.0, [0xc0392b, 0x3a6aa8, 0x3f7f5a, 0xe0b23a, 0x7a3a5a, 0xd8d0c0, 0x2a5ab8, 0xb8562a, 0x5a8a3a, 0x8a5a9a][k], 430 + k,
                   hat=("bowler" if k in (2, 7) else None), hatc=0x3a2a20, cap=(0x2a5ab8 if k in (4,) else None)) for k in range(10)]
    workers = [extra("worker%d" % k, OFF, 0.0, 0xff7a1a, 450 + k) for k in range(2)]
    for wk in workers: hardhat(wk, 0xf2c21a); vest(wk)
    cast_all = [pip, vicar, boss, *miners, gawker, cameraman, *crowd, *workers]
    for p in cast_all:
        p.visible(0.0, True); p.place(0.0, tuple(p.root.location), 0.0)
    cam = Cam(24)
    def tagp(name, label, size, loc, t_on, t_off, fill=0xffd23f, ink=0x16121c):
        o = tag(name, label, size, loc, cam.ob, fill=fill, ink=ink)
        key(o, "scale", 0.0, Vector((0.001,) * 3)); key(o, "scale", t_on - 0.01, Vector((0.001,) * 3))
        key(o, "scale", t_on + 0.12, Vector((1.15,) * 3)); key(o, "scale", t_on + 0.22, Vector((1, 1, 1)))
        key(o, "scale", t_off - 0.01, Vector((1, 1, 1))); key(o, "scale", t_off, Vector((0.001,) * 3), constant=True)
        return o
    def show(objs, t_on, t_off=None):
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            for d in [o] + list(o.children_recursive):
                key(d, "hide_render", 0.0, True, constant=True); key(d, "hide_render", t_on, False, constant=True)
                if t_off is not None: key(d, "hide_render", t_off, True, constant=True)
    for p in cast_all: p.blinks(0.0, END)
    return dict(sc=sc, cam=cam, tagp=tagp, show=show, rnd=rnd, sun=sun, rig=rig, wheel_rows=wheel_rows, church=ch, houses=houses, hosp=hosp,
                lamps=lamps, widen=widen, via=via, vdeck=vdeck, piers=piers, hookc=hookc, dust=dust, crane=crane, trucks=trucks,
                crRoad=crRoad, crHouse=crHouse, crHosp=crHosp, D0=D0, wallMap=mp, mapArrow=arrow, newDots=newDots, mug=mug,
                cart=cart, daug=daug, xs=xs, levels=levels, shaft=shaft, tiny=tiny, xcr=xcr, ore=ore,
                newT=newT, oldT=oldT, marrow=marrow, route=route, token=token, tv=tv, remote=remote, dim=dim, mbox=mbox, belfry=belfry,
                pip=pip, vicar=vicar, boss=boss, miners=miners, gawker=gawker, cameraman=cameraman, crowd=crowd, workers=workers,
                cast_all=cast_all, hh_pip=hh_pip, tsg=tsg)


def propagate_hide():
    def hfc(o):
        ad = o.animation_data
        if not ad or not ad.action: return None
        for fc in fcurves_of(o):
            if fc.data_path == "hide_render": return fc
        return None
    for o in list(bpy.data.objects):
        fc = hfc(o)
        if fc is None or not o.children: continue
        kps = [(kp.co.x, kp.co.y) for kp in fc.keyframe_points]
        for d in o.children_recursive:
            if d.get("perm_hidden") or d.hide_render or hfc(d) is not None: continue
            for x, y in kps:
                d.hide_render = bool(y); d.keyframe_insert("hide_render", frame=x)
    for o in bpy.data.objects:
        f = hfc(o)
        if f:
            for kp in f.keyframe_points: kp.interpolation = "CONSTANT"


def build_all():
    E = build_env()
    import kiruna_cuts
    kiruna_cuts.shots(E)
    propagate_hide()
    finalize()
    return E

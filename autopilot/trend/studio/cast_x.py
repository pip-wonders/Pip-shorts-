"""2D ink cast: elf Pip, exhausted Santa, Gary the reindeer"""
import bpy, math, random
from mathutils import Vector
import ink, cast as CA
from core import *
from xset import *
OL = ink.core_outline; I = ink.ink
from pip import Pip, pose, P as POSES
def act0(p, *a, **k):
    from pip import BASE, BODY, ARMS, HEAD, FACE
    p._clear_after(0); p.cur = {**BASE, **pose(*a, **k)}; p._apply_keys(0, p.cur, BODY + ARMS + HEAD + FACE); p._set_mouth(0, p.cur["mouth"])
def hide(p, *names):
    for o in p.root.children_recursive:
        if o.name.split(".")[0] in names: CA.hide_tree(o)
def scarf(p, c1, c2, z=.62, r=.2):
    for k in range(14): a = 2 * math.pi * k / 14; OL(sphere("scf", .085, I(c1 if k % 2 else c2), p.spine, loc=(r * math.cos(a), r * math.sin(a) * .95 - .01, z), scale=(1, 1, .8), seg=14, ring=8), .012)
    for k in range(4): OL(box("sct", (.13, .05, .1), I(c1 if k % 2 else c2), p.spine, loc=(.15 + .012 * k, -.27 - .012 * k * (k < 3), z - .09 - .098 * k), bevel=.02), .01)
def hat(p, c, trim, fold=1, pom=0xffffff, bell=False):
    """soft pointed hat, folded over; brim roll round the head"""
    g = empty("hatg", (0, .03, .12), p.head); g.rotation_euler = (-.2, .06, 0); pts = [(0, 0, .12, .47), (0, .01, .3, .40), (.03, .03, .47, .30), (.13 * fold, .05, .60, .21), (.29 * fold, .05, .65, .14), (.43 * fold, .02, .58, .09), (.50 * fold, 0, .46, .055)]
    bm = bmesh.new(); rows = []; N = 24
    for i, (x, y, z, r) in enumerate(pts):
        a = V(pts[max(0, i - 1)][:3]); b = V(pts[min(len(pts) - 1, i + 1)][:3]); d = (b - a).normalized(); q = V((0, 0, 1)).rotation_difference(d); rows.append([bm.verts.new(V((x, y, z)) + q @ V((r * math.cos(t), r * math.sin(t), 0))) for t in [2 * math.pi * j / N for j in range(N)]])
    for i in range(len(rows) - 1):
        for j in range(N): bm.faces.new((rows[i][j], rows[i][(j + 1) % N], rows[i + 1][(j + 1) % N], rows[i + 1][j]))
    bm.faces.new(rows[-1]); o = mesh_ob("hatc", bm, I(c), g); sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 1; OL(o, .022)
    for k in range(22): a = 2 * math.pi * k / 22; OL(sphere("brim", .098, I(trim), g, loc=(.475 * math.cos(a), .475 * math.sin(a), .13), scale=(1, 1, .95), seg=14, ring=10), .013)
    OL(sphere("pom", .10 if not bell else .075, I(pom), g, loc=(.51 * fold, -.01, .40), seg=20, ring=12), .016)
def mk_pip(loc, rz=0, blink=False):
    p = Pip(name="pip", shirt=0x2f62e8, loc=loc, rotz=rz, seed=1); ink.hoodie(p); CA.hide_tree(p.tuft); hide(p, 'fringe'); [OL(sphere('lock', .1, I(0x7a4e2d), p.head, loc=(q * .13 + .06, -.445 + .05 * abs(q), .262 - .015 * abs(q)), scale=(1.0, .45, .85), seg=16, ring=10), .012) for q in (-1, 0, 1)]; hat(p, 0x2f9a58, 0xf0c24a, 1, 0xf6cf52, True); scarf(p, 0xd8362e, 0xf7f1e4)
    for s in (-1, 1):
        e = OL(cyl("ear", .105, .34, I(0xf4f0e6), p.head, loc=(s * .60, .02, .03), rot=(0, s * 1.15, 0), r2=.008, seg=18), .016); e.scale = (1, .42, 1); e2 = cyl("earin", .06, .22, I(0xf4a3a8), p.head, loc=(s * .585, -.03, .02), rot=(0, s * 1.15, 0), r2=.004, seg=14); e2.scale = (1, .4, 1)
    if blink: p.blinks(.3, 8)
    return p
def mk_santa(loc, rz=0, tired=1, scale=1.12, mug=False):
    p = CA.extra("santa", loc, rz, 0xd0242c, 77, scale=scale, hair=0xf4f1ea); s = p.spine; w = 0xf8f5ee; CA.hide_tree(p.tuft); hide(p, "zip", "pocket", "fringe", "haircap", "collar", "hood", "cheek")
    for o in s.children:
        if o.name.split(".")[0] == "torso": o.scale = (1.42, 1.36, 1.0)
    b = lambda x, z, o_=0: V((x, -math.sqrt(max(1e-4, (.405 + o_) ** 2 - (x * .98) ** 2 - max(0, z - .43) ** 2 * 1.9 - max(0, .13 - z) ** 2 * 1.9)), z))
    for k in range(24): a = 2 * math.pi * k / 24; OL(sphere("hemf", .078, I(w), s, loc=(.385 * math.cos(a), .37 * math.sin(a), .0), seg=12, ring=8), .012)
    tube("frontf", [b(0, z, .02) for z in (.03, .12, .2, .3, .4, .5)], .062, I(w), s); torus("belt", .405, .045, I(0x1d1a22), s, loc=(0, 0, .2), seg=40, rseg=10).scale = (1.02, .98, 1.15); OL(box("buck", (.2, .05, .17), I(0xf2c040), s, loc=(0, -.445, .2), bevel=.02), .012); box("buckin", (.11, .06, .085), I(0x1d1a22), s, loc=(0, -.452, .2))
    for i in (0, 1):
        sh, el, hand = p.arms[i]; sh.location.x *= 1.38; OL(cyl("slv", .09, .28, I(0xd0242c), sh, loc=(0, 0, -.12), r2=.12, seg=20), .016); OL(sphere("slc", .118, I(0xd0242c), sh, loc=(0, 0, .015), seg=20, ring=12), .012); OL(cyl("slf", .075, .2, I(0xd0242c), el, loc=(0, 0, -.09), r2=.088, seg=18), .014); OL(torus("cuf", .068, .036, I(w), el, loc=(0, 0, -.2), seg=20, rseg=8), .01); OL(sphere("mit", .092, I(0x2f7a56), el, loc=(0, 0, -.31), scale=(1, .9, 1.1), seg=20, ring=12), .014); CA.hide_tree(hand)
        hip, kn = p.legs[i]; OL(cyl("trs", .1, .3, I(0xb81c26), hip, loc=(0, 0, -.15), seg=18, r2=.12), .014); OL(cyl("boot", .085, .22, I(0x221d28), kn, loc=(0, 0, -.22), seg=18, r2=.095), .014); OL(sphere("bootf", .1, I(0x221d28), kn, loc=(0, -.06, -.35), scale=(.95, 1.5, .75), seg=20, ring=12), .014)
    hat(p, 0xd0242c, w, -1, w)
    # beard: overlapping locks, messy
    r = random.Random(4); h = p.head
    for row, (zz, rad, n, sz) in enumerate(((-.30, .46, 11, .135), (-.42, .37, 8, .14), (-.54, .21, 5, .13))):
        for k in range(n): a = (k / (n - 1) - .5) * (2.5 - .35 * row); OL(sphere("bl", sz, I(w if (k + row) % 2 else 0xe3e4ee), h, loc=(rad * math.sin(a), -rad * math.cos(a) * (.98 - .0 * row) - .03 * row, zz + .11 * (1 - math.cos(a)) + r.uniform(-.015, .015) + (.12 if abs(a) > 1.0 and row == 0 else 0)), scale=(.85, .62, 1.25), seg=16, ring=10), .013)
    for sx in (-1, 1): m = OL(capsule("mst", .068, .19, I(w), h, loc=(sx * .12, -.535, -.225), rot=(0, sx * 1.02, 0), seg=16), .013); OL(sphere("sbr", .06, I(w), p.brows[0 if sx < 0 else 1][0], loc=(0, -.02, .0), scale=(1.6, .6, .62), seg=16, ring=10), .012); CA.hide_tree(next(o for o in p.brows[0 if sx < 0 else 1][0].children if o.name.startswith("brow")))
    OL(sphere("nose", .085, I(0xf09a94), h, loc=(0, -.555, -.055), scale=(1.1, .9, .95), seg=20, ring=12), .014)
    for q in p.mouths.values(): q.location = (0, -.125, -.175)
    if tired:
        for sx in (-1, 1): tube("bag", [V(p._surf(sx * .17 + x, -.058 - .04 * (1 - (x / .085) ** 2), .03)) for x in (-.085, -.045, 0, .045, .085)], .016, I(0x8f7aa0, 1.0, name="bag"), h); sphere('bagf', 1, I(0xcdbdd2, 1.0, name='bg'), h, loc=p._surf(sx * .17, -.045, -.012), scale=(.088, .03, .055), seg=20, ring=10)
    return p
def mug(p, i=1):
    g = empty("mug", (0, -.12, -.34), p.arms[i][1]); g.scale = (1.35,) * 3; g.rotation_euler = (1.75, 0, 0); OL(cyl("mgb", .1, .2, I(0xf7f1e4), g, loc=(0, -.06, 0), seg=28), .013); torus("mgh", .06, .018, I(0xf7f1e4), g, loc=(.12, -.06, 0), rot=(math.pi / 2, 0, 0), seg=18, rseg=8); cyl("mgs", .103, .05, I(0xd8362e), g, loc=(0, -.06, .0), seg=28); cyl("mgc", .085, .01, I(0x5a321e), g, loc=(0, -.06, .1), seg=24); return g
def mk_gary(loc, rz=0, scale=1.0, harness=True):
    """original reindeer: Pip-style round head on a barrel body with stick legs, permanently unimpressed"""
    br, dk, lt = 0xa8703f, 0x6d4426, 0xe9cfa4
    p = Pip(name="gary", shirt=br, hair=dk, skin=br, loc=loc, rotz=rz, seed=9, scale=scale); CA.hide_tree(p.tuft); hide(p, "zip", "pocket", "collar", "hood", "torso", "haircap", "fringe", "thigh", "kj", "shin", "foot", "upper", "ej", "fore", "hand", "cheek"); R = p.root; h = p.head
    B = empty("bodyG", (0, .62, 1.06), R); OL(capsule("bod", .36, .75, I(br), B, rot=(math.pi / 2 - .06, 0, 0), seg=32), .026); OL(sphere("bel", .33, I(lt), B, loc=(0, -.02, -.075), scale=(.86, 1.75, .95), seg=28, ring=16), .0)
    OL(sphere("tail", .11, I(lt), B, loc=(0, .76, .2), scale=(.8, .9, 1.3), seg=16, ring=10), .016); OL(cyl("nek", .2, .78, I(br), R, loc=(0, .12, 1.42), rot=(.42, 0, 0), r2=.17, seg=24), .02); p.glegs = []
    for x in (-.2, .2):
        for y in (.22, 1.02):
            g = empty("lg", (x, y, .86), R); cyl("lga", .05, .5, I(dk), g, loc=(0, 0, -.25), seg=14); k = empty("lk", (0, 0, -.48), g); cyl("lgb", .042, .34, I(dk), k, loc=(0, 0, -.15), seg=14); OL(cyl("hoof", .07, .12, I(0x2a1c18), k, loc=(0, -.01, -.32), r2=.05, seg=16), .01); p.glegs.append((g, k, x, y))
    # face
    m = OL(sphere("muz", .30, I(lt), h, loc=(0, -.33, -.2), scale=(1.06, .82, .72), seg=32, ring=18), .02); OL(sphere("nos", .095, I(0x2e1c1a), h, loc=(0, -.60, -.105), scale=(1.25, .75, .85), seg=20, ring=12), .012); sphere("nsh", .024, I(0xffffff, 1.0), h, loc=(-.04, -.672, -.07), seg=10, ring=6)
    for q in p.mouths.values(): q.location = (0, -.105, -.09)
    for ep, es, eb, s in p.eyes: OL(sphere("wh", .1, I(0xffffff, .9), ep, loc=(0, .035, 0), scale=(1, .5, 1.1), seg=20, ring=12), .012); lid = empty("lidp", (0, 0, 0), ep); OL(sphere("lid", .112, I(br), lid, loc=(0, .01, .085), scale=(1.05, .62, .72), seg=20, ring=12), .01)
    p.lids = [o for ep, *_ in p.eyes for o in ep.children if o.name.startswith("lidp")]
    for s in (-1, 1):
        e = OL(sphere("gear", .14, I(br), h, loc=(s * .56, .04, .16), scale=(1.55, .4, .7), seg=20, ring=12), .016); e.rotation_euler = (0, s * .35, 0); e = sphere("gein", .09, I(0xf0b8a8), h, loc=(s * .58, -.02, .155), scale=(1.5, .3, .6), seg=16, ring=10); e.rotation_euler = (0, s * .35, 0); at = I(0xd9b98c)
        A = [V((s * .2, .05, .44)), V((s * .33, .05, .66)), V((s * .55, .02, .84)), V((s * .60, 0, 1.08)), V((s * .5, -.02, 1.24))]; br_ = [([V((s * .36, .05, .69)), V((s * .26, -.02, .88)), V((s * .22, -.04, 1.0))], .032), ([V((s * .56, .02, .86)), V((s * .76, -.02, .96)), V((s * .80, -.03, 1.1))], .034), ([V((s * .6, 0, 1.02)), V((s * .72, 0, 1.2))], .028)]
        for pts, rr in [(A, .046)] + br_: tube("antO", pts, rr + .013, I(0x17131c, .9), h, res=3).location = (0, .03, 0); tube("ant", pts, rr, at, h, res=3)
    for k in range(3): o = OL(sphere("tuf", .1, I(dk), h, loc=((k - 1) * .1, -.2, .47), scale=(.6, .7, 1.2), seg=12, ring=8), .01); o.rotation_euler = (.6, (k - 1) * .4, 0)
    if harness:
        for a, y0 in ((.0, .3), (.0, .95)): t = torus("hrn", .375, .03, I(0xc8202a), B, loc=(0, y0 - .62, 0), rot=(math.pi / 2, 0, 0), seg=32, rseg=8)
        torus("hrc", .235, .05, I(0xc8202a), R, loc=(0, .22, 1.3), rot=(.45, 0, 0), seg=28, rseg=10)
        for k in range(5): a = -math.pi / 2 + (k - 2) * .5; OL(sphere("jb", .05, I(0xf6cf52), R, loc=(.25 * math.cos(a), .2 + .26 * math.sin(a), 1.24), seg=14, ring=8), .009)
    return p
def lids(p, t, v, d=.1):
    """0 = wide open, 1 = deadpan"""
    for l in p.lids: key(l, "location", t, l.location.copy()) if t else None; key(l, "location", t + d, V((0, 0, .085 * (1 - v))))
def gallop(p, t0, t1, rate=3.2, amp=.7):
    n = fr(t1) - fr(t0)
    for k in range(0, n + 1, 2):
        t = t0 + k / FPS
        for g, kn, x, y in p.glegs: ph = 2 * math.pi * rate * t + (1.9 if y > .6 else 0) + (.5 if x > 0 else 0); key(g, "rotation_euler", t, V((-amp * math.sin(ph) + (-.2 if y < .6 else .2), 0, 0))); key(kn, "rotation_euler", t, V((amp * max(0, math.sin(ph + 1.8)) * 1.2, 0, 0)))
def talk(p, t0, t1, base, rate=.13):
    k, t = 0, t0
    while t < t1: p._set_mouth(t, ["open", "o", "open", "flat"][k % 4]); t += rate; k += 1
    p._set_mouth(t1, base)

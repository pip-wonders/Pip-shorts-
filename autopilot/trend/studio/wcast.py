"""2D ink cast: the stable hand (no name), Walter the one-day-old foal, the giant 'one-year-olds', the mares"""
import bpy, math, random
from mathutils import Vector
import ink, cast as CA
from core import *
from xset import *
from cast_x import act0, hide, scarf, talk, gallop
def lids(p, t, v, d=.1):
    """0 = wide open (lid tucked inside the skull), 1 = deadpan"""
    for l in p.lids:
        if t: key(l, "location", t, l.location.copy())
        key(l, "location", t + d, V((0, .16 * (1 - v) ** 2, .11 * (1 - v)))); 
        if not t: key(l, "location", 0, V((0, .16 * (1 - v) ** 2, .11 * (1 - v))))
I = ink.ink
def OL(o, t=.02): return ink.core_outline(o, t) if t > 0 else o
from pip import Pip, pose
def dark(c, k=.68): return (int((c >> 16 & 255) * k) << 16) | (int((c >> 8 & 255) * k) << 8) | int((c & 255) * k)
def partyhat(parent, loc=(0, .05, .47), s=1.0, c1=0xe8407a, c2=0xffd24a, rot=(-.12, .1, 0)):
    g = empty("phat", loc, parent); g.rotation_euler = rot; g.scale = (s,) * 3
    OL(cyl("phc", .2, .5, I(c1), g, loc=(0, 0, .25), r2=.012, seg=28), .018)
    for k, z in enumerate((.1, .24, .37)): r = .2 * (1 - z / .5) + .012 * z / .5; torus("phs", r + .002, .019, I(c2), g, loc=(0, 0, z), seg=28, rseg=8)
    for k in range(7): a = k * .9; OL(sphere("php", .055, I(0xffffff if k % 2 else c2), g, loc=(.04 * math.cos(a), .04 * math.sin(a), .51 + .02 * (k % 3)), seg=12, ring=8), .01)
    return g
def mk_guy(loc, rz=0, hat=False, blink=True):
    p = Pip(name="pip", shirt=0x2f62e8, loc=loc, rotz=rz, seed=1); ink.hoodie(p); CA.costume(p, cap=0x9a7446, hood=True); hide(p, 'fringe')
    for o in p.head.children:
        if o.name.split(".")[0] == "cap":
            o.location.z += .05
            for q in o.children: OL(q, .02)
    [OL(sphere('lock', .1, I(0x7a4e2d), p.head, loc=(q * .13 + .06, -.445 + .05 * abs(q), .235 - .015 * abs(q)), scale=(1.0, .45, .85), seg=16, ring=10), .012) for q in (-1, 0, 1)]
    scarf(p, 0xd8362e, 0xf7f1e4)
    if hat: partyhat(p.head, (0, .02, .52), .9, 0x36b37e, 0xffffff)
    if blink: p.blinks(.3, 8)
    return p
def mk_horse(loc, rz=0, kind="foal", coat=0xd69a58, mane=0x7a4526, scale=None, hat=True, blaze=True, stache=False, mask=False, lash=False, hatc=(0xe8407a, 0xffd24a), sock=0xf6efe2, muz=None, seed=3):
    """faces local -Y. foal: big head, silly long legs. adult: tall neck, small head, deep body"""
    big = kind != "foal"; sc = scale or (1.45 if big else .66); ck = dark(coat, .72); lt = muz or dark(coat, .86)
    p = Pip(name="horse", shirt=coat, hair=mane, skin=coat, loc=loc, rotz=rz, seed=seed, scale=sc); CA.hide_tree(p.tuft); hide(p, "zip", "pocket", "collar", "hood", "torso", "haircap", "fringe", "thigh", "kj", "shin", "foot", "upper", "ej", "fore", "hand", "cheek"); R = p.root; h = p.head
    H = 1.32 if big else 1.0; br = .40 if big else .285; bl = .95 if big else .5; y0 = .7 if big else .55
    if big: p.spine.location.z = .62; p.neck.scale = (.80,) * 3
    for o in h.children:
        if o.name.split(".")[0] == "skull": o.scale = (.90, .96, 1.0)
    hz = (.74 + .62 + .66 + .36) if big else 1.87
    B = empty("bodyH", (0, y0, H), R); p.body = B
    OL(capsule("bod", br, bl, I(coat), B, rot=(math.pi / 2 - .04, 0, 0), seg=32), .026)
    OL(sphere("rump", br * 1.04, I(coat), B, loc=(0, bl * .5, .03), seg=28, ring=16), .0)
    a, b = V((0, y0 - bl * .5 - br * .25, H + br * .1)), V((0, .1, hz - .22)); d = b - a; q = V((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    n = OL(cyl("nek", br * .72, d.length, I(coat), R, loc=(a + b) / 2, r2=.2 if big else .17, seg=26), .022); n.rotation_euler = q
    N = 9 if big else 7
    for k in range(N): u = k / (N - 1); c = a.lerp(b, u * 1.02) + V((0, .2 + .05 * (1 - u), .03)); o = OL(sphere("mane", .125 if big else .09, I(mane), R, loc=c + V((.03 * (-1) ** k, 0, 0)), scale=(.62, 1.0, 1.15), seg=14, ring=10), .012); o.rotation_euler = (.5, 0, 0)
    tl = empty("tailP", (0, bl * .5 + br * .95, br * .45), B); p.tail = tl
    L_ = 1.0 if big else .42
    for k in range(5): u = k / 4; OL(sphere("tail", (.12 if big else .085) * (1 - .25 * u), I(mane), tl, loc=(.02 * (-1) ** k, .10 + .16 * math.sin(u * 2.2), -.02 - L_ * u), scale=(.8, .8, 1.35), seg=14, ring=10), .014)
    p.glegs = []; lx = .2 if big else .15; r1 = .085 if big else .055; top = H - .12; L1 = top * .5; L2 = top * .5 - .06
    for x in (-lx, lx):
        for y in (y0 - bl * .5 - .02, y0 + bl * .5 + .04):
            g = empty("lg", (x, y, top), R); OL(cyl("lga", r1 * .82, L1, I(coat), g, loc=(0, 0, -L1 / 2), r2=r1 * 1.25, seg=16), .013); k = empty("lk", (0, 0, -L1), g); OL(sphere("kne", r1 * 1.12, I(ck), k, seg=16, ring=10), .012); OL(cyl("lgb", r1 * .74, L2, I(sock), k, loc=(0, 0, -L2 / 2), r2=r1 * .8, seg=16), .012); OL(cyl("hoof", r1 * 1.35, .13, I(0x2a1c18), k, loc=(0, -.01, -L2), r2=r1 * .95, seg=18), .012); p.glegs.append((g, k, x, y))
    # face
    OL(sphere("muz", .30, I(lt), h, loc=(0, -.42, -.2), scale=(.98, 1.12, .80), seg=32, ring=18), .02)
    for s in (-1, 1): sphere("nsl", .034, I(0x2e1c1a), h, loc=(s * .115, -.735, -.10), scale=(.8, .5, 1.2), seg=14, ring=8)
    for m in p.mouths.values(): m.location = (0, -.285, -.085); m.scale = (1.0, 1, .9)
    if blaze:
        bm = bmesh.new(); rows = []
        for j in range(15):
            z = .01 + .40 * j / 14; w = .035 + .055 * math.sin(math.pi * min(1, (j + 2) / 15)) ; row = []
            for i in range(9): x = w * (2 * i / 8 - 1); row.append(bm.verts.new((x, -.48 * 1.022 * math.sqrt(max(.01, 1 - (x / .45) ** 2 - (z / .5) ** 2)) - .004, z * 1.01)))
            rows.append(row)
        for j in range(14):
            for i in range(8): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        mesh_ob("blz", bm, I(0xfbf6ec, .92), h)
    for ep, es, eb, s in p.eyes: ep.scale = (1.28,) * 3 if not big else (1.1,) * 3; OL(sphere("wh", .115, I(0xffffff, .9), ep, loc=(0, .035, 0), scale=(1, .5, 1.12), seg=22, ring=14), .013); lid = empty("lidp", (0, 0, 0), ep); OL(sphere("lid", .128, I(coat), lid, loc=(0, .012, .1), scale=(1.06, .66, .72), seg=20, ring=12), .011)
    p.lids = [o for ep, *_ in p.eyes for o in ep.children if o.name.startswith("lidp")]
    for l in p.lids: l.location = (0, .16, .11)
    if lash:
        for ep, es, eb, s in p.eyes:
            for j in range(3): t = tube("lsh", [V((s * (.03 + .045 * j), -.05, .1)), V((s * (.05 + .07 * j), -.10, .17 - .02 * j))], .012, I(0x17131c, .9), ep, smooth_pts=False)
    p.ears = []
    for s in (-1, 1):
        g = empty("earP", (s * .25, .03, .42), h); g.rotation_euler = (.12, s * .32, 0); e = OL(sphere("ear", .11, I(coat), g, loc=(0, 0, .15), scale=(.85, .5, 1.9), seg=18, ring=12), .016); sphere("ein", .075, I(0xf0b8a8), g, loc=(0, -.03, .14), scale=(.75, .45, 1.9), seg=16, ring=10); p.ears.append(g)
    for k in range(4): o = OL(sphere("tuf", .1, I(mane), h, loc=((k - 1.5) * .075, -.30 - .03 * (k % 2), .415), scale=(.62, .55, 1.5), seg=14, ring=10), .012); o.rotation_euler = (-.55, (k - 1.5) * .22, 0)
    if hat: p.hat = partyhat(h, (0, .06, .46), 1.0 if not big else .9, *hatc)
    if stache:
        for sx in (-1, 1): OL(capsule("mst", .06, .2, I(0x2a1a14), h, loc=(sx * .12, -.76, -.205), rot=(0, sx * 1.15, 0), seg=16), .012)
    if mask: p.mask = mk_mask(h)
    return p
def mk_mask(h):
    """fabric racing-style hood with one blue cup over the right eye"""
    g = empty("maskP", (0, 0, 0), h); m = I(0x23324f); glw = I(0x59c8ff, 1.0)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=.535); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.06 or (v.co.y < -.3 and -.12 < v.co.z < .30 and v.co.x > .02)], context="VERTS"); o = mesh_ob("mskc", bm, m, g); o.scale = (.93, .99, 1.0); OL(o, .016)
    OL(cyl("mcup", .19, .16, I(0x1a2740), g, loc=(-.17, -.52, .05), rot=(math.pi / 2, 0, 0), r2=.16, seg=30), .016); c = cyl("mled", .135, .02, glw, g, loc=(-.17, -.608, .05), rot=(math.pi / 2, 0, 0), seg=30); torus("mrim", .14, .016, I(0xe9f6ff, 1.), g, loc=(-.17, -.61, .05), rot=(math.pi / 2, 0, 0), seg=30, rseg=8)
    return g
def tailwag(p, t0, t1, rate=3., amp=.5):
    for k in range(int((t1 - t0) * 10) + 1): t = t0 + k * .1; key(p.tail, "rotation_euler", t, V((.25, 0, amp * math.sin(2 * math.pi * rate * t))))
def earflick(p, *ts):
    for t in ts:
        e = p.ears[int(t * 10) % 2]; b = V(tuple(e.rotation_euler)); key(e, "rotation_euler", t, b); key(e, "rotation_euler", t + .07, b + bpy_E((.3, .35, 0))); key(e, "rotation_euler", t + .16, b)
def bpy_E(t): return V(t)
def legs(p, t, splay=0, bend=0, fwd=0):
    """foal legs: splay out sideways, bend knees"""
    for g, k, x, y in p.glegs: s = 1 if x > 0 else -1; f = 1 if y < .6 else -1; key(g, "rotation_euler", t, V((-fwd * f - bend * f * .5, -s * splay, 0))); key(k, "rotation_euler", t, V((bend * f * 1.1, 0, 0)))
def blower(p, t0, t1, L=.62):
    """party blower in front of the mouth, unrolls between t0 and t1"""
    g = empty("blw", (0, -.5, -.17), p.head); OL(cyl("blm", .035, .12, I(0xffd24a), g, loc=(0, -.05, 0), rot=(math.pi / 2, 0, 0), seg=14), .01); e = empty("ble", (0, -.1, 0), g); OL(cyl("blt", .05, 1, I(0x36b37e), e, loc=(0, -.5, 0), rot=(math.pi / 2, 0, 0), r2=.045, seg=16), .0); r = OL(torus("blr", .07, .045, I(0xe8407a), g, rot=(0, math.pi / 2, 0), seg=18, rseg=8), .01)
    for t, l in ((0, .03), (t0, .03), (t0 + .1, L), (t1, L * .93), (t1 + .12, .03)): key(e, "scale", t, V((1, l, 1))); key(r, "location", t, V((0, -.14 - l, 0)))
    return g

"""2D ink cast: the guy in the pom hat, Dave the grain of sand, Dave's family, air balls, props"""
import bpy, bmesh, math, random
from mathutils import Vector
import ink, cast as CA
from core import *
from xset import *
from cast_x import act0, hide, scarf, talk
from wcast import mk_horse, partyhat
from pip import Pip, pose
V = Vector; I = ink.ink
def OL(o, t=.02): return ink.core_outline(o, t) if t > 0 else o
DK = 0x1d1a22
def mk_guy(loc, rz=0, blink=True, scale=1.0, hatc=0xf08a2a, hat2=0xfff3dc):
    p = Pip(name="pip", shirt=0x2f62e8, loc=loc, rotz=rz, seed=1, scale=scale); ink.hoodie(p); CA.hide_tree(p.tuft); hide(p, 'fringe'); h = p.head
    g = empty("bean", (0, .03, .02), h); g.rotation_euler = (-.20, .05, 0); p.bean = g
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=.56); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .17], context="VERTS"); o = mesh_ob("beanc", bm, I(hatc), g); o.scale = (1, 1, 1.12); OL(o, .022)
    for k in range(26): a = 2 * math.pi * k / 26; OL(capsule("brib", .058, .07, I(hat2 if k % 2 else hatc), g, loc=(.535 * math.cos(a), .535 * math.sin(a), .20), seg=12), .012)
    OL(sphere("pom", .15, I(hat2), g, loc=(0, 0, .70), seg=24, ring=14), .018)
    [OL(sphere('lock', .1, I(0x7a4e2d), h, loc=(q * .13 + .06, -.455 + .05 * abs(q), .205 - .015 * abs(q)), scale=(1.0, .45, .85), seg=16, ring=10), .012) for q in (-1, 0, 1)]
    scarf(p, 0xd8362e, 0xf7f1e4)
    if blink: p.blinks(.3, 8)
    return p
def mk_grain(loc, rz=0, scale=1.0, name="dave", c=0xf0b653, seed=3, pillow=True, limbs=True, blink=True, tall=1.0):
    """a grain of sand with a face: chiselled body, stick arms + legs grow out of it. root = body centre"""
    p = Pip(name=name, shirt=c, skin=c, loc=loc, rotz=rz, seed=seed, scale=scale); CA.hide_tree(p.tuft); h = p.head
    hide(p, "zip", "pocket", "collar", "hood", "torso", "haircap", "fringe", "skull"); p.scaler.location = (0, 0, -1.87)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5); off = V((seed * 7.1, seed * 3.3, seed * 1.7))
    for v in bm.verts:
        d = v.co.normalized(); fr_ = ss(.05, .6, -d.y); k = 1 - .05 * fr_ + (1 - fr_) * (.30 * noise.noise(d * 1.6 + off) + .16 * abs(noise.noise(d * 3.4 + off))) + .03 * (1 - fr_)
        q = d * .5 * k; q.z *= tall if q.z > 0 else 1; v.co = q
    for a in ((.9, -.1, .75), (-.8, -.2, .95), (-.95, -.1, -.5), (.75, -.15, -.8)):        # cut flat crystal faces
        n = V(a).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * .475, plane_no=n, clear_outer=True); e = [x for x in bm.edges if x.is_boundary]; bmesh.ops.holes_fill(bm, edges=e)
    b = mesh_ob("body", bm, I(c, .78), h, smooth=False); OL(b, .03); p.body = b
    r = random.Random(seed); dk = I(tuple_dark(c, .74), 1.0)
    for x, z in ((-.33, .22), (.36, .13), (-.38, -.16), (.25, .33), (.05, -.38), (-.12, .40), (.34, -.25)): sphere("spk", 1, dk, h, loc=p._surf(x, z, .012), scale=(.032, .012, .024), seg=10, ring=6)
    for i, s in enumerate((-1, 1)):
        sh, el, hand = p.arms[i]; sh.parent = h; sh.location = (s * .46, 0, -.12); hip, kn = p.legs[i]; hip.parent = h; hip.location = (s * .17, 0, -.42); hip.scale = (.9, .9, .62)
        if not limbs: CA.hide_tree(sh); CA.hide_tree(hip)
    if pillow:
        g = empty("pillow", (0, .05, -.40), h); g.rotation_euler = (.12, 0, 0); p.pillow = g
        pt = [V((.44 * math.cos(a), .44 * math.sin(a), 0)) for a in [math.radians(-62 + 304 * k / 20) for k in range(21)]]; OL(tube("plw", pt, .125, I(0x2fb5a8), g, smooth_pts=False), .016); [OL(sphere("ple", .128, I(0x2fb5a8), g, loc=pt[j], seg=20, ring=12), .016) for j in (0, -1)]; tube("pls", [p_ + V((0, 0, .0)) + V((p_.x, p_.y, 0)).normalized() * .122 for p_ in pt], .011, I(0x1d7f76), g, smooth_pts=False)
    for q in p.mouths.values(): q.location = (0, -.012, 0)
    if blink: p.blinks(.2, 8, (1.4, 2.6))
    return p
def tuple_dark(c, k): return (int((c >> 16 & 255) * k) << 16) | (int((c >> 8 & 255) * k) << 8) | int((c & 255) * k)
def rots(p, seq): [key(p.root, "rotation_euler", t, V(r)) for t, r in seq]
def locs(p, seq): [key(p.root if hasattr(p, "root") else p, "location", t, V(r)) for t, r in seq]
def glasses(p): [OL(torus("gls", .125, .018, I(0x7a2f8a), p.head, loc=p._surf(s * .17, .05, .03), rot=(math.pi / 2, 0, 0), seg=24, rseg=8), 0) for s in (-1, 1)]; tube("glb", [V(p._surf(-.05, .07, .05)), V(p._surf(.05, .07, .05))], .014, I(0x7a2f8a), p.head)
def family(y=0.):
    """gran, uncle, baby, cousin: same rock, different grains"""
    F = []
    a = mk_grain((0, y, 0), .1, .95, "fam", 0xd9c7a6, 8, False); glasses(a); OL(sphere("bun", .2, I(0xe9e9f2), a.head, loc=(0, .05, .56), seg=20, ring=12), .016); [OL(sphere("bunb", .13, I(0xe9e9f2), a.head, loc=(.2 * s, -.06, .46), seg=16, ring=10), .012) for s in (-1, 1)]; F.append(a)
    b = mk_grain((0, y, 0), -.1, 1.15, "fam", 0xc98a5a, 5, False); [OL(capsule("mst", .05, .17, I(0x4a2c1c), b.head, loc=V(b._surf(s * .1, -.09, .03)), rot=(0, s * 1.2, 0), seg=14), .012) for s in (-1, 1)]; g = empty("bw", (0, .02, .0), b.head); g.rotation_euler = (-.1, .14, 0); OL(cyl("brm", .42, .05, I(0x2c2a3a), g, loc=(0, 0, .46), seg=36), .014); OL(sphere("dom", .29, I(0x2c2a3a), g, loc=(0, 0, .5), scale=(1, 1, .9), seg=28, ring=14), .016); F.append(b)
    c = mk_grain((0, y, 0), 0, .62, "fam", 0xf6d78c, 12, False); OL(cyl("pcf", .13, .03, I(0xff7aa8), c.head, loc=(0, -.535, -.18), rot=(math.pi / 2, 0, 0), seg=24), .012); OL(sphere("pcb", .05, I(0xffffff), c.head, loc=(0, -.57, -.18), seg=14, ring=8), .01); tube("crl", [V((0, 0, .46)), V((.06, 0, .6)), V((-.02, 0, .66)), V((-.05, 0, .58))], .022, I(DK), c.head); F.append(c)
    d = mk_grain((0, y, 0), .1, .85, "fam", 0xe8965c, 21, False); [OL(sphere("hdp", .12, I(0x36b37e), d.head, loc=(s * .5, -.02, .02), scale=(.6, 1, 1.15), seg=18, ring=10), .014) for s in (-1, 1)]; torus("hdb", .52, .035, I(0x36b37e), d.head, loc=(0, 0, .0), rot=(math.pi / 2, 0, 0), seg=40, rseg=8); F.append(d)
    return F
def airguy(loc, r=.42, rz=0, c=0x9fdcff):
    """one ball of air with a worried little face"""
    g = empty("iprop", loc); g.rotation_euler = (0, 0, rz); OL(sphere("agb", r, I(c, .8), g, seg=32, ring=18), .02); sphere("ags", r * .17, I(0xffffff, 1.), g, loc=(-r * .42, -r * .78, r * .48), scale=(1.2, .5, .8), seg=14, ring=8)
    f = empty("agf", (0, 0, 0), g); E_ = []
    for s in (-1, 1): e = sphere("age", r * .13, I(DK), f, loc=(s * r * .32, -r * .93, r * .1), scale=(.8, .45, 1.15), seg=14, ring=8); E_.append(e)
    m = sphere("agm", r * .17, I(0x3a1018), f, loc=(0, -r * .95, -r * .28), scale=(1, .4, 1.1), seg=16, ring=10); g["m"] = 1; return g, f, m, E_
def card(parent, loc, w, h, txt, size, c=0xfdf8ea, tc=DK, rot=(0, 0, 0), dz=-.33):
    g = empty("iprop", loc, parent); g.rotation_euler = rot; OL(box("cdb", (w, .04, h), I(c), g, bevel=.03), .018)
    for k, s in enumerate(txt.split("\n")): text("tx", s, size, I(tc), g, loc=(0, -.03, size * (dz + (len(txt.split("\n")) - 1) * .55 - 1.1 * k)), extrude=.004)
    return g
def pony_bubble(loc, s=1.0, t0=0):
    """thought bubble with a real pony in it"""
    g = empty("iprop", loc); g.scale = (.001,) * 3
    for x, z, r in ((0, 0, .8), (-.72, -.1, .52), (.72, -.12, .55), (-.4, .42, .5), (.4, .42, .52), (-.4, -.42, .45), (.42, -.42, .45)): o = OL(sphere("bb", r, I(0xffffff, .97), g, loc=(x, .5, z), scale=(1, .25, 1), seg=32, ring=18), .03)
    for x, z, r in ((0, 0, .8), (-.72, -.1, .5), (.72, -.12, .53), (-.4, .42, .48), (.4, .42, .5), (-.4, -.42, .43), (.42, -.42, .43)): sphere("bbi", r, I(0xffffff, 1.0), g, loc=(x, .36, z), scale=(1, .25, 1), seg=32, ring=18)
    for k, (x, z, r) in enumerate(((.55, -1.05, .17), (.75, -1.4, .11))): OL(sphere("bbs", r, I(0xffffff, .97), g, loc=(x, .4, z), scale=(1, .4, 1), seg=24, ring=14), .025)
    key(g, "scale", t0, V((.001,) * 3)); key(g, "scale", t0 + .14, V((s * 1.15,) * 3)); key(g, "scale", t0 + .26, V((s,) * 3)); return g
def sketch(parent, loc, v=1, rot=(0, 0, 0), s=1.0):
    """Dave's idea of a pony"""
    g = empty("iprop", loc, parent); g.rotation_euler = rot; g.scale = (s,) * 3; OL(box("cdb", (1.0, .03, .86), I(0xfffaf0), g, bevel=.01), .018); d = I(0x2b3a8a); rd = I(0xe0452e); L = lambda pts, c=d, r=.017: tube("sk", [V((x, -.03, z)) for x, z in pts], r, c, g, res=2); ring = lambda x, z, rx, rz, c=d, r=.017: L([(x + rx * math.cos(a), z + rz * math.sin(a)) for a in [k * math.pi / 8 for k in range(17)]], c, r)
    if v == 1:                                        # a table with a fish head, five legs and a hat
        L([(-.3, .0), (.18, .0), (.18, -.13), (-.3, -.13), (-.3, .0)]); [L([(x, -.13), (x + .01, -.33)]) for x in (-.28, -.17, -.06, .05, .16)]; ring(.3, .1, .13, .09); L([(-.3, -.04), (-.42, .06), (-.42, -.1), (-.3, -.06)]); ring(.33, .12, .02, .02); L([(.18, .2), (.42, .2)], rd); L([(.23, .2), (.23, .31), (.37, .31), (.37, .2)], rd)
    else:                                             # worse: wheels, wings, one huge eye, a moustache
        ring(-.03, -.03, .27, .14); ring(-.25, -.25, .08, .08, rd); ring(-.02, -.25, .08, .08, rd); L([(-.05, .1), (-.2, .33), (.0, .24), (.05, .1)]); ring(.33, .12, .12, .12); ring(.33, .12, .045, .045); L([(.24, -.06), (.31, -.02), (.38, -.06), (.44, -.02)], rd); L([(-.3, -.02), (-.4, .12), (-.44, .02), (-.38, -.08)]); L([(.28, .24), (.24, .34)]); L([(.38, .24), (.42, .34)])
    text("tx", "PONY?", .135, I(rd and 0xe0452e), g, loc=(-.27, -.03, .27 if v == 1 else -.42 + .03), extrude=.004) if v == 1 else text("tx", "PONY??", .12, I(0xe0452e), g, loc=(.24, -.03, -.38), extrude=.004)
    return g
def watch(parent, loc, r=.42):
    g = empty("iprop", loc, parent); OL(cyl("wb", r, .12, I(0xe8edf5), g, rot=(math.pi / 2, 0, 0), seg=48), .02); cyl("wf", r * .84, .13, I(0xfbf6e8, .95), g, loc=(0, -.005, 0), rot=(math.pi / 2, 0, 0), seg=48); OL(cyl("wk", .07, .14, I(0xe8edf5), g, loc=(0, 0, r + .07), seg=18), .012); d = I(DK)
    for k in range(12): a = k * math.pi / 6; box("wt", (.018, .012, .07 if k % 3 == 0 else .04), d, g, loc=(r * .72 * math.sin(a), -.075, r * .72 * math.cos(a)), rot=(0, a, 0))
    h = empty("hand2", (0, -.085, 0), g); box("wh", (.03, .012, r * .66), I(0xd8362e), h, loc=(0, 0, r * .28)); cyl("wc", .035, .03, d, g, loc=(0, -.09, 0), rot=(math.pi / 2, 0, 0), seg=16); return g, h
def sweat(p, n, t1, seed=2, c=0xffe08a, r0=.05):
    """drops / sparks boiling off the body"""
    r = random.Random(seed)
    for k in range(n):
        a = r.uniform(0, 6.28); t = r.uniform(0, t1 - .3); g = empty("iprop", (0, 0, 0), p.head); OL(sphere("bub", r0 * r.uniform(.6, 1.5), I(c, .85), g, seg=14, ring=10), .01); u = V((math.cos(a), 0, math.sin(a))); key(g, "scale", 0, V((.001,) * 3)); key(g, "scale", t, V((.001,) * 3)); key(g, "scale", t + .12, V((1, 1, 1))); key(g, "scale", t + .5, V((.001,) * 3)); key(g, "location", t, u * .47 + V((0, -.12, 0))); key(g, "location", t + .5, u * (.95 + .3 * r.random()) + V((0, -.12, .25)))

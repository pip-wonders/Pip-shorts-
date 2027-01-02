"""2D ink cast: this guy (electricity), Phyllis the bird, the eagle"""
import bpy, bmesh, math, random
from mathutils import Vector
import ink, cast as CA
from core import *
from xset import *
from cast_x import act0, hide, scarf, talk
from wcast import lids, OL, I, dark, mk_guy as _guy
from pip import Pip, pose
def bolt(parent, s, loc, rot=(0, 0, 0), c=0xffd21e, th=.07):
    P = [(.10, .5), (-.24, -.04), (-.03, -.04), (-.12, -.5), (.26, .10), (.04, .10), (.30, .5)]; bm = bmesh.new(); f = [bm.verts.new((x * s, -th / 2, z * s)) for x, z in P]; b = [bm.verts.new((x * s, th / 2, z * s)) for x, z in P]; n = len(P)
    bm.faces.new(f); bm.faces.new(b[::-1]); [bm.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4])
    o = mesh_ob("bolt", bm, I(c, .85), parent, loc, smooth=False); o.rotation_euler = rot; return OL(o, .022)
def mk_zap(loc, rz=0, blink=True, scarf_=True):
    p = _guy(loc, rz, False, blink); h = p.head
    for o in h.children:
        if o.name.split(".")[0] == "cap":
            for q in o.children: q.data.materials[0] = I(0xffc21e)
    bolt(h, .62, (0, .06, .78), (-.1, .08, 0)); bolt(p.spine, .24, (.12, -.315, .33), (0, 0, .25), th=.03); return p
def mk_bird(loc, rz=0, s=6.0, name="phyl", eagle=False, hat=True, blink=True):
    c, lt, bk, lg = (0x6f8fc8, 0xf6ead2, 0xffa62b, 0xf08a2a) if not eagle else (0xfbf8f0, 0xffffff, 0xffc02b, 0xf6b02a); wc = 0x4a67a6 if not eagle else 0x5a3a24
    p = Pip(name=name, shirt=c, hair=c, skin=c, loc=loc, rotz=rz, seed=5, scale=s); CA.hide_tree(p.tuft); hide(p, "zip", "pocket", "collar", "hood", "torso", "haircap", "fringe", "thigh", "kj", "shin", "foot", "upper", "ej", "fore", "hand"); h = p.head; RT = p.root
    if eagle: hide(p, "cheek")
    p.neck.location.z = -.21 if not eagle else .42
    for q in p.mouths.values(): q.scale = (.001,) * 3
    B = h
    if not eagle: sphere("bel", .44, I(lt), h, loc=(0, -.075, -.19), scale=(1, 1, .98), seg=40, ring=24)
    else:
        B = empty("bodyE", (0, .06, .86), RT); OL(sphere("bod", .5, I(0x6a4428), B, scale=(1.05, .9, 1.25), seg=40, ring=24), .026); r = random.Random(2)
        for k in range(11): a = (k / 10 - .5) * 3.4; OL(sphere("ruf", .12, I(c), h, loc=(.36 * math.sin(a), -.30 * math.cos(a), -.42 - .03 * (k % 2)), scale=(.8, .6, 1.3), seg=14, ring=10), .012)
    for bq, q in p.brows:
        for o in bq.children: o.location.z += .06; o.location.y -= .03
    # beak
    u = OL(cyl("bku", .115, .30, I(bk), h, loc=(0, -.60, -.055), rot=(math.pi / 2 + .12, 0, 0), r2=.012, seg=20), .014); u.scale = (1.05, .72, 1); p.jaw = empty("jaw", (0, -.47, -.10), h); l = OL(cyl("bkl", .085, .2, I(0xe8862a), p.jaw, loc=(0, -.1, 0), rot=(math.pi / 2, 0, 0), r2=.01, seg=18), .012); l.scale = (1.05, .5, 1)
    if eagle: OL(sphere("bkh", .05, I(bk), h, loc=(0, -.735, -.115), scale=(.8, .8, 1.7), seg=14, ring=10), .012); u.scale = (1.15, .95, 1)
    else: sphere("mth", .07, I(0x8a2a3a, 1.0), h, loc=(0, -.465, -.085), scale=(1, .5, .6), seg=14, ring=8)
    # eyes
    for ep, es, eb, q in p.eyes: OL(sphere("wh", .1, I(0xffffff, .9), ep, loc=(0, .035, 0), scale=(1.05, .5, 1.1), seg=20, ring=12), .012); lid = empty("lidp", (0, 0, 0), ep); OL(sphere("lid", .114, I(c if not eagle else 0xe8e2d2), lid, loc=(0, .01, .085), scale=(1.08, .62, .72), seg=20, ring=12), .01)
    p.lids = [o for ep, *_ in p.eyes for o in ep.children if o.name.startswith("lidp")]
    if not eagle:
        for ep, es, eb, q in p.eyes: torus("gls_", .135, .016, I(0xf2c040), ep, loc=(0, -.045, 0), rot=(math.pi / 2, 0, q * .2), seg=32, rseg=8); torus("gls_", .135, .027, I(0x17131c, .9), ep, loc=(0, -.03, 0), rot=(math.pi / 2, 0, q * .2), seg=32, rseg=8)
        tube("gls_", [V((-.045, -.555, .07)), V((0, -.57, .085)), V((.045, -.555, .07))], .018, I(0xf2c040), h)
        for k in range(3): o = OL(sphere("tal", .13, I(wc), h, loc=((k - 1) * .09, .58, -.05), scale=(.55, 1.9, .4), seg=14, ring=10), .016); o.rotation_euler = (.35, 0, -(k - 1) * .25)
        if hat:
            g = empty("bnie", (0, .05, .36), h); g.rotation_euler = (-.1, .13, 0); OL(sphere("bn", .34, I(0xd8506a), g, scale=(1.0, 1.0, .78), seg=32, ring=18), .018)
            for k in range(20): a = 2 * math.pi * k / 20; OL(sphere("bnr", .068, I(0xf7f1e4 if k % 2 else 0xe8738a), g, loc=(.315 * math.cos(a), .315 * math.sin(a), .03), scale=(1, 1, 1.35), seg=12, ring=8), .012)
            r = random.Random(1); [OL(sphere("bnp", .062, I(0xf7f1e4), g, loc=(.07 * math.cos(k * 1.26), .07 * math.sin(k * 1.26), .31 + .035 * (k % 2)), seg=12, ring=8), .012) for k in range(6)]
    # wings
    p.wings = []; W_ = 1.0 if not eagle else 1.42
    for q in (-1, 1):
        o = empty("wgO", (q * (.465 if not eagle else .47), .02, .1 if not eagle else .34), B); n = empty("wgI", (0, 0, 0), o); n.scale = (1, W_, W_)
        for k in range(5 if not eagle else 7): N = 5 if not eagle else 7; y = -.17 + .40 * k / (N - 1); f = OL(sphere("wgf", .1, I(wc if k % 2 else dark(wc, .86)), n, loc=(0, y * .9, -.50 - .10 * math.sin(math.pi * (k + .8) / N)), scale=(.3, .62, 2.3), seg=16, ring=10), .015); f.rotation_euler = (-(y) * .9, 0, 0)
        OL(sphere("wga", .25, I(wc), n, loc=(0, .01, -.2), scale=(.3, .95, 1.12), seg=24, ring=14), .018); OL(sphere("wgc", .17, I(c if not eagle else 0x7a5232), n, loc=(q * .035, -.02, -.1), scale=(.32, .95, .95), seg=20, ring=12), .014); p.wings.append((o, n, q)); wing(p, 0 if q < 0 else 1, 0, 0, d=0)
    # legs + toes round the wire
    wr = .88 / s
    for q in (-1, 1):
        x = q * .24
        if eagle: OL(sphere("thg", .17, I(0x5a3a24), RT, loc=(x, .0, .38), scale=(1, 1, 1.3), seg=18, ring=12), .016)
        tube("lgO", [V((x * .8, .02, .62)), V((x, .02, .05))], .050, I(0x17131c, .9), RT, smooth_pts=False).location = (0, .035, 0); tube("lgI", [V((x * .8, .02, .62)), V((x, .02, .05))], .040, I(lg), RT, smooth_pts=False)
        for k in (-1, 0, 1, 2):
            L_ = [( .0, 0)] ; A = [0.1 * j * (1.55 if k < 2 else -1.3) for j in range(9)]; rr = (wr + .03) if not eagle else None; dx = .115 * k if k < 2 else 0
            pts = [V((x + dx * min(1, j / 3), -rr * math.sin(a), -wr + rr * math.cos(a))) for j, a in enumerate(A)] if not eagle else [V((x + dx * min(1, j / 3), -.03 * j * (1 if k < 2 else -.7), .02 - .004 * max(0, j - 5) ** 2)) for j in range(9)]
            tube("toO", pts, .050, I(0x17131c, .9), RT, res=3, smooth_pts=False).location = (0, .035, -.012); tube("toI", pts, .041, I(lg), RT, res=3, smooth_pts=False); sphere("toe", .036, I(0x3a2a22), RT, loc=pts[-1], seg=10, ring=8)
    if blink: p.blinks(.5, 8)
    return p
def wing(p, i, t, open_, up=0., d=.2, k=1.):
    """0 folded on the side, 1 straight out (feathers hanging down)"""
    o, n, q = p.wings[i]; e = (0, -q * (.10 + open_ * (1.47 + up)), 0); tw = (0, 0, q * open_ * 1.35)
    key(o, "rotation_euler", t + d, V(e)); key(n, "rotation_euler", t + d, V(tw)); key(o, "scale", t + d, V((1, 1, 1 + (k - 1) * open_)))
def hold_w(p, i, t): o, n, q = p.wings[i]; key(o, "rotation_euler", t, o.rotation_euler.copy()); key(n, "rotation_euler", t, n.rotation_euler.copy()); key(o, "scale", t, o.scale.copy())
def jaw(p, t, a): key(p.jaw, "rotation_euler", t, V((a, 0, 0)))

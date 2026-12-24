"""Santa speed story: every shot in local time (0 = cut). returns cam0, tgt0, cam1, tgt1, lens, focus, opts"""
import bpy, math, random
from mathutils import Vector, Quaternion
import core, lux, ink, cast as CA
import xset as X; from xset import *; from cast_x import *
from core import *
V = Vector

def chim(h):
    a = h.rotation_euler.z; c, s = math.cos(a), math.sin(a); x, y = h["cx"], h["cy"]; return V((h.location.x + x * c - y * s, h.location.y + x * s + y * c, h.location.z + h["ct"]))
def pop(p, c, t0, dz0=-1.5, dz1=-.5, d=.14):
    key(p.root, "location", max(0, t0 - .001), c + V((0, 0, dz0))); key(p.root, "location", t0 + d, c + V((0, 0, dz1 + .16))); key(p.root, "location", t0 + d + .1, c + V((0, 0, dz1)))
def iprop(name="iprop", loc=(0, 0, 0)): return empty(name, loc)
def text_on(parent, s, size, c, loc, rot=(math.pi / 2, 0, 0)): return text("tx", s, size, flat(c, .9), parent, loc=loc, rot=rot, extrude=.002)
def board(loc=(0, 0, 0), rz=0):
    """blackboard on an easel with the sums in chalk"""
    g = empty("board", loc); g.rotation_euler = (0, 0, rz); w = planks(0x4a2e1c, 0x9a6a40, False, 2); s = NT("slate"); n = s.noise(s.tc.outputs["Object"], 3, 6, .7); f = s.noise(s.map((2, 2, 22)), 1.2, 3); s.out(s.ramp(s.math("MULTIPLY_ADD", n, .6, s.math("MULTIPLY", f, .4)), [(.3, hexc(0x16241f)), (.75, hexc(0x4a5f56))]), .85)
    e = empty("bt", (0, 0, 1.75), g); e.rotation_euler = (-.1, 0, 0); box("slb", (1.7, .05, 1.9), s.m, e)
    for x in (-.9, .9): box("bfr", (.12, .1, 2.12), w, e, loc=(x, 0, 0), bevel=.015)
    for z in (-1.0, 1.0): box("bfr", (1.9, .1, .12), w, e, loc=(0, 0, z), bevel=.015)
    box("btr", (1.7, .18, .04), w, e, loc=(0, -.12, -.95)); snowcap("bsn", 1.9, .2, .12, e, (0, 0, 1.05), seed=2, nu=16, nv=6)
    for x in (-.75, .75): tube("leg", [V((x, .02, 2.7)), V((x * 1.25, -.1, 0))], .04, w, g, smooth_pts=False)
    tube("leg", [V((0, .1, 2.6)), V((0, 1.0, 0))], .04, w, g, smooth_pts=False); ch = 0xeef0e8
    for t, sz, z, c in (("92,000,000", .235, .70, ch), ("homes", .15, .48, ch), ("31 hours", .21, .20, ch), ("= 822", .34, -.30, 0xffd95a), ("every second!", .17, -.62, 0xffd95a)): o = text_on(e, t, sz, c, (0, -.032, z)); o.rotation_euler = (math.pi / 2, random.uniform(-.03, .03), 0)
    tube("chl", [V((-.7, -.03, .05)), V((-.1, -.03, .035)), V((.7, -.03, .055))], .008, flat(ch, .9), e); tube("chl", [V((-.5, -.03, -.47)), V((.0, -.03, -.485)), V((.52, -.03, -.465))], .01, flat(0xffd95a, .9), e)
    for k in range(4): cyl("chalk", .014, .09, flat(ch, .9), e, loc=(-.5 + .22 * k, -.15, -.92), rot=(0, math.pi / 2, k), seg=8)
    return g
def watch(parent, loc, r=.42):
    """big brass stopwatch, ink style"""
    g = empty("watch", loc, parent); OL(cyl("wb", r, .12, I(0xe0a83a), g, rot=(math.pi / 2, 0, 0), seg=48), .02); cyl("wf", r * .84, .13, I(0xfbf6e8, .95), g, loc=(0, -.005, 0), rot=(math.pi / 2, 0, 0), seg=48); OL(cyl("wk", .07, .14, I(0xe0a83a), g, loc=(0, 0, r + .07), seg=18), .012); torus("wr", .11, .022, I(0xe0a83a), g, loc=(0, 0, r + .2), rot=(math.pi / 2, 0, 0), seg=24, rseg=8); d = I(0x1d1a22)
    for k in range(12): a = k * math.pi / 6; box("wt", (.018, .012, .07 if k % 3 == 0 else .04), d, g, loc=(r * .72 * math.sin(a), -.075, r * .72 * math.cos(a)), rot=(0, a, 0))
    h = empty("hand2", (0, -.085, 0), g); box("wh", (.024, .012, r * .66), I(0xd8362e), h, loc=(0, 0, r * .28)); cyl("wc", .035, .03, d, g, loc=(0, -.09, 0), rot=(math.pi / 2, 0, 0), seg=16); return g, h
def carrot(loc=(0, 0, 0), s=1.0, name="iprop"):
    g = empty(name, loc); g.scale = (s,) * 3; OL(cyl("ca", .016, .62, I(0xff8a22), g, rot=(math.pi / 2, 0, 0), r2=.115, seg=24), .014); g2 = OL(sphere("cat", .115, I(0xff8a22), g, loc=(0, -.0, 0), scale=(1, .5, 1), seg=20, ring=12), .012); g2.location = (0, -.31, 0)
    for k, y in enumerate((-.2, -.05, .1)): torus("cl", .1 - .035 * k, .007, I(0xd8650f), g, loc=(0, y, 0), rot=(math.pi / 2, 0, 0), seg=20, rseg=6)
    for k in range(5): a = k * 1.256; o = OL(sphere("cg", .05, I(0x3fa04a), g, loc=(.05 * math.cos(a), -.45, .05 * math.sin(a)), scale=(.6, 2.8, .6), seg=12, ring=8), .009); o.rotation_euler = (.25 * math.sin(a), 0, .25 * math.cos(a))
    return g
def follow(ob, pts): [key(ob, "location", t, V(p)) for t, p in pts]

# ---------------------------------------------------------------- 1. eight hundred houses a second
def s01():
    H = street(); L_ = H[0::2]; 
    for i, h in enumerate(L_[:4]): p = mk_santa((0, 0, 0), .55, 0); act0(p, "cheer" if i % 2 == 0 else "wave", mouth="open", headZ=.25); pop(p, chim(h), .12 + .17 * i, -2.0, -.62)
    return (3.4, -4.2, 9.0), (-2.9, 10.5, 4.6), (3.0, -2.6, 8.5), (-2.9, 10.5, 4.6), 27, (-4.6, 9, 6), {"f": 9, "step": 9}
def chimshot(i, rz, po, cam, tgt, dz=-.62, d=.1, t0=.02):
    H = street(); h = H[i]; c = chim(h); p = mk_santa((0, 0, 0), rz, 1); act0(p, *po[0], **po[1]); pop(p, c, t0, -1.9, dz, d); return tuple(c + V(cam) * 1.24), tuple(c + V(tgt)), tuple(c + V(cam) * 1.12), tuple(c + V(tgt)), 26, tuple(c + V((0, 0, 1))), {"step": 5, "f": 5.6}
def s02(): return chimshot(2, .5, (("cheer",), dict(mouth="open", headZ=.1)), (1.9, -3.5, .9), (0, .3, .75))
def s03(): return chimshot(3, -.35, (("point",), dict(mouth="O", eyeS=1.2, headZ=-.1)), (-1.5, -3.1, 1.5), (0, .3, .8))
def s04(): return chimshot(4, .25, (("shock",), dict(mouth="O", eyeS=1.45, headX=-.05)), (.9, -2.5, 1.0), (0, .2, .95))
# ---------------------------------------------------------------- 2. Pip does the maths
def s05():
    street(); board((.62, 2.5, 0), -.2); p = mk_pip((-.62, 1.6, 0), 2.35); act0(p, "point", rShF=1.75, mouth="smirk", headX=-.05)
    for k in range(6): p.act(.08 + .18 * k, pose("point", rShF=2.0 if k % 2 else 1.55, rShR=.1 + .12 * (k % 3), mouth="smirk", headX=-.05), .14, antic=0)
    p.place(1.2, rotz=2.35); p.place(1.5, rotz=.25); p.act(1.2, pose("curious", mouth="flat", headZ=-.1, eyeS=1.1), .22); return (-.1, -4.7, 2.3), (.05, 1.9, 1.78), (-.05, -3.9, 2.25), (.0, 1.9, 1.82), 26, (0, 1.8, 2), {}
def s06():
    street(); board((.95, 2.6, 0), -.3); p = mk_pip((-.05, 1.4, 0), 0); act0(p, "curious", mouth="flat"); p.act(.05, pose("shock", eyeS=1.55, mouth="O", lShR=2.5, rShR=2.5, lEl=1.5, rEl=1.5, headX=-.05), .14)
    for k in range(5): p.act(.4 + .13 * k, pose("shock", eyeS=1.55, mouth="O", lShR=2.5, rShR=2.5, lEl=1.5, rEl=1.5, headY=.16 * (-1) ** k), .1, antic=0, over=0)
    return (.1, -1.55, 2.0), (-.02, 1.3, 2.08), (.05, -.95, 2.05), (-.02, 1.3, 2.12), 27, (0, 1.2, 2), {}
# ---------------------------------------------------------------- 3. the list
def s07():
    street(); st = mk_santa((-.55, 3.9, 0), .15, 0); act0(st, "present", rShF=1.75, rEl=.25, lShF=1.75, lEl=.25, rShR=.12, lShR=.12, mouth="smile"); pm = NT("listp"); n = pm.noise(pm.tc.outputs["Object"], 5, 5); pm.out(pm.ramp(n, [(.3, hexc(0xe4d3ac)), (.65, hexc(0xfbf2da))]), .75, pm.bump(n, .3, .01))
    w = .62; path = [V((-.55, 3.05, 1.72)), V((-.55, 3.0, 1.2)), V((-.55, 2.92, .5)), V((-.52, 2.6, .12)), V((-.4, 1.9, .10)), V((-.15, 1.0, .16)), V((.05, .1, .09)), V((.0, -.9, .13)), V((-.15, -2.2, .1)), V((-.2, -3.6, .1))]; P_ = []
    for i in range(len(path) - 1):
        a, b, c, d = [path[max(0, min(len(path) - 1, i + k))] for k in (-1, 0, 1, 2)]
        for j in range(10): t = j / 10; P_.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    bm = bmesh.new(); r_ = [[bm.verts.new(p + V((s * w, 0, .0))) for s in (-1, 1)] for p in P_]
    for i in range(len(r_) - 1): bm.faces.new((r_[i][0], r_[i][1], r_[i + 1][1], r_[i + 1][0]))
    o = mesh_ob("list", bm, pm.m); t_ = o.modifiers.new("t", "SOLIDIFY"); t_.thickness = .008; ink_ = flat(0x3a2c3c, .9); rr = random.Random(2)
    for i in range(4, len(P_) - 1, 2):
        p, q = P_[i], P_[i + 1]; d = (q - p).normalized(); nn = d.cross(V((1, 0, 0))).normalized(); nn = nn if (nn.z > .2 or nn.y < 0) else -nn; e = p + nn * .014; box("lsq", (.07, .012, .07), flat(0xc8323a if rr.random() < .5 else 0x2e7d5a, .8), loc=e + V((-w + .13, 0, 0)), rot=(math.atan2(-d.z, -d.y) * -1 + math.pi / 2, 0, 0)); x = -w + .26
        while x < w - .22: L_ = rr.uniform(.08, .26); L_ = min(L_, w - .1 - x); tube("lin", [e + V((x, 0, 0)), e + V((x + L_, 0, 0))], .011, ink_, res=1, smooth_pts=False); x += L_ + .06
    p = mk_pip((.85, 1.7, 0), -.35); act0(p, "awe", headX=.25, headZ=-.3, mouth="o"); p.act(.7, pose("shock", headX=.28, headZ=-.5, eyeS=1.35, mouth="O", lShR=.9, rShR=.9), .2); p.act(1.6, pose("worried", headX=.1, headZ=.3, eyeS=1.2), .2)
    return (-.15, -3.0, .75), (0, 2, .9), (.0, -3.75, 2.75), (.05, 2.6, 1.35), 24, (0, 2, 1), {"f": 8}
# ---------------------------------------------------------------- 4. relax
def s08():
    street(); X.sleigh((1.35, 4.6, 0), -.45); p = mk_santa((-.1, 1.6, 0), .05, 1); mug(p, 1); act0(p, "idle", rShF=.72, rEl=1.05, rShR=.05, lShR=.35, lEl=1.7, mouth="smile", eyeS=.75); p.act(.35, pose("idle", rShF=.72, rEl=1.05, rShR=.2, lShR=1.1, lShF=.6, lEl=.5, mouth="open", eyeS=.7, headY=.12, browUp=.03), .2); return (-.1, -2.0, 2.35), (0, 1.5, 2.12), (-.05, -1.5, 2.3), (0, 1.5, 2.14), 27, (0, 1.4, 2.1), {}
def globe(loc, r=.62):
    g = empty("globe", loc); w = planks(0x3a2014, 0x8a5430, False, 2); br = metal(0xd8a63a, .22); cyl("gst", .36, .08, w, g, loc=(0, 0, .04), seg=36); cyl("gst", .07, .5, w, g, loc=(0, 0, .3), r2=.05); q = empty("gax", (0, 0, .62 + r), g); q.rotation_euler = (0, .41, 0); torus("gmer", r * 1.12, .026, br, q, rot=(math.pi / 2, 0, 0), seg=64, rseg=8); cyl("gpin", .02, r * 2.3, br, q)
    s = NT("earth"); v = s.tc.outputs["Object"]; a = s.noise(v, 1.7 / r * .62, 9, .56, .25); k = s.ramp(a, [(.515, BLK), (.53, WHT)]); f = s.noise(v, 9, 6); land = s.ramp(f, [(.35, hexc(0x5d8a3a)), (.6, hexc(0xc9b06a))]); sea = s.ramp(f, [(.3, hexc(0x1d5a98)), (.7, hexc(0x3f8ac8))]); s.out(s.mix(k, sea, land), s.mix(k, (.16,) * 3 + (1,), (.55,) * 3 + (1,)), s.bump(s.math("ADD", k, s.math("MULTIPLY", f, .3)), .6, .02), Coat_Weight=.5)
    b = sphere("gb", r, s.m, q, seg=64, ring=32)
    for t in range(12): tube("gl", [V((r * 1.004 * math.sin(p_) * math.cos(t * math.pi / 6), r * 1.004 * math.sin(p_) * math.sin(t * math.pi / 6), r * 1.004 * math.cos(p_))) for p_ in [math.pi * i / 24 for i in range(25)]], .0035, flat(0xf4ead4), b, res=0, smooth_pts=False)
    return g, b
def s09():
    street(); g, b = globe((.0, .6, 0), .5); key(b, "rotation_euler", 0, V((0, 0, 0))); key(b, "rotation_euler", .3, V((0, 0, .4))); key(b, "rotation_euler", 2.3, V((0, 0, 7.5)))
    st = mk_santa((-.78, 1.9, 0), .45, 1); act0(st, "point", rShF=1.2, rShR=-.1, rEl=.3, mouth="smile", headZ=.3, eyeS=.85); 
    for k in range(5): st.act(.1 + .34 * k, pose("point", rShF=1.3 if k % 2 else .95, rShR=-.15 if k % 2 else .15, rEl=.35, mouth="open" if k % 2 else "smile", headZ=.3, eyeS=.85), .2, antic=0)
    p = mk_pip((.88, 1.85, 0), -.45); act0(p, "curious", headX=.2, headZ=-.3); p.act(.9, pose("suspicious", headZ=-.35, headX=.2), .22); return (.5, -4.5, 2.2), (.03, 1.4, 1.75), (-.3, -4.0, 2.15), (.03, 1.4, 1.78), 25, (0, 1.1, 1.8), {"step": 4}
# ---------------------------------------------------------------- 5. checks again
def s10():
    street(); board((-.95, 2.7, 0), .35); p = mk_pip((.1, 1.3, 0), .1); act0(p, "lookhands", headX=.3, mouth="flat", eyeS=.85); q = OL(box("nb", (.42, .05, .54), I(0xf7f1e4), p.spine, loc=(.02, -.62, .36), bevel=.02), .014); q.rotation_euler = (-.75, 0, 0); [box("nl", (.3, .012, .02), I(0x5a6a9a), q, loc=(0, -.03, .16 - .09 * k)) for k in range(4)]; OL(cyl("pen", .018, .34, I(0xf2b51e), p.arms[1][2], loc=(0, -.09, .0), rot=(1.1, 0, .3), seg=8), .008); CA.scribble(p, .02, .5, .1); p.act(.42, pose("shock", eyeS=1.4, mouth="o", lShF=.9, rShF=.9, lShR=.1, rShR=.1, lEl=1.3, rEl=1.3), .1); return (.35, -1.5, 2.25), (.1, 1.2, 1.9), (.3, -1.2, 2.2), (.1, 1.2, 1.92), 27, (0, 1.1, 1.9), {}
def s11():
    street(); X.sleigh((-1.7, 6.5, 0), .5); p = mk_pip((-.25, 1.5, 0), .1); g, h = watch(p.arms[1][2], (0, -.12, -.5), .5); g.rotation_euler = (0, 0, 0); act0(p, "hold_up", rShF=1.6, rEl=.25, rShR=.05, mouth="flat", headZ=-.2)
    g.parent = p.root; g.location = (.62, -.62, 1.62); key(h, "rotation_euler", 0, V((0, 0, 0))); key(h, "rotation_euler", 2.9, V((0, 19, 0))); act0(p, "hold_up", rShF=1.42, rEl=.12, rShR=.42, lShF=.5, lEl=1.2, mouth="flat", headZ=-.15)
    p.act(.5, pose("hold_up", rShF=1.42, rEl=.12, rShR=.42, lShR=1.4, lEl=.9, mouth="open", headZ=.15, eyeS=1.2, browAng=-.2), .2); talk(p, .55, 1.5, "o"); p.act(1.75, pose("hold_up", rShF=1.42, rEl=.12, rShR=.42, lShR=2.4, lEl=1.6, mouth="O", headX=-.1, eyeS=1.5), .18); return (.2, -2.7, 1.95), (.12, 1.4, 1.75), (.14, -2.05, 1.95), (.16, 1.3, 1.82), 26, (.2, .9, 1.8), {}
# ---------------------------------------------------------------- 6. park chimney presents cookie gone
def s12():
    H = street(); h = H[2]; c = chim(h); g = X.sleigh((0, 0, 0), .9); base = V((h.location.x + 1.2, h.location.y - .1, h.location.z + h["ct"] - .15)); gy = mk_gary((0, 0, 0), .9, 1.0); act0(gy, "shock", mouth="O"); d = V((math.sin(.9), -math.cos(.9), 0)); st = mk_santa((0, 0, 0), .9, 0); act0(st, "sit", lift=-.2, mouth="open", lShF=1.2, rShF=1.2); lids(gy, 0, 0, .0)
    for t, z, r_ in ((0, 2.1, -.25), (.16, -.06, .12), (.26, .1, 0), (.36, 0, 0), (1, 0, 0)):
        for o, off in ((g, V((0, 0, 0))), (gy.root, d * 3.0), (st.root, V((-d.x * .55, -d.y * .55, .52)))): key(o, "location", t, base + off + V((0, 0, z)))
    return tuple(base + V((3.6, -8.6, 1.5))), tuple(base + V((.95, -.8, 1.15))), tuple(base + V((3.5, -8.1, 1.5))), tuple(base + V((.95, -.8, 1.05))), 26, tuple(base + V((0, 0, 1))), {"step": 2, "f": 8}
def noflame():
    for o in bpy.data.objects:
        if o.name.startswith("flame") or o.name.startswith("log"): o.hide_render = True
def s13():
    x = room(); noflame(); presents(4, 1.6, .6); p = mk_santa((x, 2.2, 1.4), 0, 0, .86); CA.hide_tree(p.head); [setattr(q, 'scale', (.001,) * 3) for q in p.mouths.values()]; hide(p, 'frontf', 'buck', 'buckin', 'belt', 'mit', 'cuf', 'slf', 'slv'); act0(p, "float", lHip=.6, rHip=-.2)
    for t, z in ((0, 1.7), (.1, .60), (.2, .74), (1, .70)): key(p.root, "location", t, V((x, 2.16, z)))
    for k in range(6): p.act(.05 + .09 * k, pose("float", lHip=.8 if k % 2 else -.5, rHip=-.5 if k % 2 else .8, lKnee=.7, rKnee=.7), .08, antic=0, over=0)
    return (x + .5, -1.9, 1.35), (x + .08, 2, 1.12), (x + .45, -1.5, 1.3), (x + .08, 2, 1.08), 26, (x, 1.7, 1), {"step": 3}
def s14():
    room(); gs = presents(12, 1.15, .35, 4); p = mk_santa((-.62, .9, 0), .45, 0); act0(p, "cheer", mouth="open"); r = random.Random(1)
    for k, g in enumerate(gs):
        L_ = g.location.copy(); t1 = .08 + .032 * k; key(g, "location", 0, V((-.5, .4, 1.9)) + V((.1 * k, 0, .1 * k)) * .3); key(g, "location", max(.01, t1 - .06), V((-.4, .4, 2.0))); key(g, "location", t1 + .05, (V((-.4, .4, 2.0)) + L_) / 2 + V((0, 0, .8))); key(g, "location", t1 + .14, L_)
    for k in range(4): p.act(.02 + .14 * k, pose("cheer", rShF=1.6 if k % 2 else 2.6, lShF=2.6 if k % 2 else 1.6, rShR=.3, lShR=.3, mouth="open", spineX=.15 if k % 2 else -.1), .1, antic=0)
    return (.25, -4.4, 2.1), (.1, 1, 1.55), (.2, -4.0, 2.1), (.1, 1, 1.5), 24, (0, .7, 1.4), {"step": 2}
def cookie(parent, loc):
    g = empty("cookie", loc, parent); OL(cyl("ck", .23, .06, I(0xc98a4a), g, rot=(math.pi / 2, 0, 0), seg=36), .014); r = random.Random(5); [sphere("cc", .032, I(0x3e2316), g, loc=(r.uniform(-.14, .14), -.035, r.uniform(-.14, .14)), scale=(1, .5, 1), seg=10, ring=6) for _ in range(9)]; return g
def s15():
    x = room(); presents(9, 1.5, .8, 4); p = mk_santa((-.2, .9, 0), .05, 1); act0(p, "hold_up", rShF=1.15, rEl=1.75, rShR=.0, mouth="O", eyeS=1.2); g = cookie(p.head, (.1, -.72, -.17)); key(g, "location", 0, V((.35, -.95, -.5))); key(g, "location", .14, V((.04, -.70, -.17))); key(g, "scale", .0, V((1, 1, 1))); key(g, "scale", .15, V((1, 1, 1))); key(g, "scale", .32, V((.72, 1, .78))); key(g, "scale", .5, V((.4, 1, .45)))
    for k in range(5): p.act(.14 + .09 * k, pose("hold_up", rShF=1.15, rEl=1.75, rShR=0, mouth="open" if k % 2 else "flat", eyeS=.6, headX=.08 * (-1) ** k), .08, antic=0, over=0)
    return (.05, -2.0, 2.25), (-.17, .9, 1.98), (.0, -1.65, 2.2), (-.15, .9, 2.05), 27, (-.2, .6, 2.1), {}
def s16():
    x = room(); presents(12, 1.15, .35, 4); cyl("stool", .34, .06, planks(0x5a3420, 0xa06c40, False, 0), loc=(-.9, .5, .62)); [cyl("stl", .03, .6, planks(0x5a3420, 0xa06c40, False, 2), loc=(-.9 + .2 * math.cos(a), .5 + .2 * math.sin(a), .3), seg=10) for a in (0, 2.1, 4.2)]; cyl("plate", .23, .025, flat(0xf4f1ea, .15), loc=(-.95, .45, .665), r2=.26, seg=40); r = random.Random(3); [ico("crumb", r.uniform(.012, .028), flat(0xb8743a, .8), 1, loc=(-.95 + r.uniform(-.13, .13), .45 + r.uniform(-.12, .12), .69)) for _ in range(14)]
    g = empty("iprop", (0, 0, 0)); OL(cyl("hc", .26, .5, I(0xd0242c), g, loc=(0, 0, .25), r2=.02, seg=24), .016); [OL(sphere("hb", .07, I(0xf8f5ee), g, loc=(.27 * math.cos(a), .27 * math.sin(a), 0), seg=12, ring=8), .011) for a in [k * math.pi / 8 for k in range(16)]]; OL(sphere("hp", .07, I(0xf8f5ee), g, loc=(0, 0, .52), seg=14, ring=10), .011)
    for k in range(8): t = k * .1; key(g, "location", t, V((-.45 + .14 * math.sin(k * 1.3), .5, 2.35 - .17 * k))); key(g, "rotation_euler", t, V((.3 * math.sin(k * 1.3), .5 * math.sin(k * 1.3 + 1), .5 * k)))
    return (.25, -3.5, 1.95), (.1, 1, 1.45), (.25, -3.3, 1.95), (.1, 1, 1.4), 24, (-.3, .6, 1.4), {"step": 4}
def s17():
    H = street(); p = mk_pip((0, 1.0, 0), 0); act0(p, "idle", mouth="flat", eyeS=1.1); p.act(.85, pose("shock", eyeS=1.4, mouth="O", lShR=.8, rShR=.8), .16); p.look(1.15, .03, .0, .12); p.look(1.4, -.03, 0, .12)
    for ep, es, eb, s in p.eyes:
        for t, z in ((0, 1), (.12, 1), (.2, .08), (.42, .08), (.5, 1), (1.7, 1)): key(eb, "scale", t, V((1, 1, z)))
    r = random.Random(4); 
    for k in range(26): sx = r.choice((-1, 1)); y = r.uniform(2.0, 13); g = gift((sx * r.uniform(.95, 2.5), y, gz(0, y)), (.55, .5, .45) if k % 2 else (.42, .42, .6), [0x2e7d5a, 0xc8323a, 0x2f62b8, 0xe0a030, 0x7a4ab0][k % 5], [0xf0c24a, 0xf4ead4][k % 2], r.uniform(-.8, .8)); key(g, "scale", 0, V((.001,) * 3)); key(g, "scale", .28, V((.001,) * 3)); key(g, "scale", .33, V((1, 1, 1)))
    return (.05, -3.0, 2.25), (0, 1.5, 1.85), (.05, -2.45, 2.2), (0, 1.5, 1.9), 26, (0, 1, 2), {"step": 4}
# ---------------------------------------------------------------- 7. the sleigh
def s18():
    street(); X.sleigh((0, 3.6, 0), .3); gy = mk_gary((.95, .55, 0), .32); act0(gy, "idle", mouth="flat", headZ=-.15); lids(gy, 0, .8, 0)
    for s in (-1, 1): tube("rein", [V((.95 + .28 * s, 1.0, 1.35)), V((.6 + .35 * s, 1.9, 1.05)), V((.45 + .5 * s, 2.5, 1.2))], .02, cloth(0x7a1a22), res=2)
    st = mk_santa((-.18, 4.15, .52), .3, 0); act0(st, "sit", lift=-.2, mouth="smile", lShF=1.0, rShF=1.0, headX=0); st.act(.5, pose("sit", lift=-.2, mouth="open", rShR=2.5, lShF=1.0, rShF=0, rEl=.4), .25); return (-1.1, -4.6, .8), (.35, 2.5, 1.6), (-.2, -4.6, 1.6), (.3, 2.5, 1.6), 24, (.4, 2, 1.5), {"f": 7, "step": 8}
def fly(speed=34, sant="cheer", rz=.5, y0=1.6, exposure=1.35, g_lids=.0, gm="O", santa=True, sl=True):
    """sleigh formation: Gary leads toward camera, sleigh behind and higher"""
    sky(speed, exposure); R = empty("rig"); d = V((math.sin(rz), -math.cos(rz), 0)); g = X.sleigh((0, 0, 0), rz) if sl else None; gy = mk_gary((0, 0, 0), rz); act0(gy, "shock" if gm == "O" else "idle", mouth=gm, headX=-.12); lids(gy, 0, g_lids, 0); gallop(gy, 0, 3.2); st = None; it = [(gy.root, d * 1.7 + V((0, 0, -.65)))]
    if sl: it.append((g, -d * 1.5 + V((0, 0, .1))))
    if santa: st = mk_santa((0, 0, 0), rz, 0); act0(st, *([sant] if isinstance(sant, str) else sant[0]), **({} if isinstance(sant, str) else sant[1])); it.append((st.root, -d * 2.05 + V((0, 0, .62))))
    for o, off in it: [key(o, "location", k * .12, off + V((.05 * math.sin(k * 1.1), 0, .10 * math.sin(k * .9 + off.y)))) for k in range(28)]
    if sl:
        for s in (-1, 1): q = V((d.y, -d.x, 0)) * s; tube("rein", [d * 1.2 + q * .3 + V((0, 0, .72)), d * .3 + q * .4 + V((0, 0, .62)), -d * .6 + q * .3 + V((0, 0, 1.25))], .02, cloth(0x7a1a22), res=2)
    return gy, st, d
SIT = lambda **k: (("sit",), dict(lift=-.2, **k))
def s19():
    gy, st, d = fly(42, SIT(mouth="open", lShR=2.5, rShR=2.5, lShF=0, rShF=0), rz=.62); return (.2, -8.4, .4), (.0, 0, .95), (.5, -7.2, 1.5), (.0, 0, .95), 25, (0, -1, 1), {"step": 2, "mb": 1, "f": 9}
US = [(-124.7, 48.4), (-123, 49), (-95.2, 49), (-94.6, 48.7), (-89.6, 48), (-84.8, 46.6), (-83.5, 45.9), (-82.5, 43.3), (-83, 41.8), (-79, 42.8), (-76.5, 44), (-74.8, 45), (-71.4, 45), (-69.2, 47.4), (-67.8, 47), (-67, 44.8), (-70.6, 43), (-70, 41.7), (-73.9, 40.6), (-75.4, 38), (-76, 36.8), (-75.6, 35.2), (-78, 33.9), (-81, 31.8), (-80.1, 26.8), (-80.6, 25.2), (-81.8, 26.2), (-82.8, 28), (-84, 30.1), (-89.6, 30.2), (-91.5, 29.3), (-94.7, 29.4), (-97.2, 27.7), (-97.3, 25.9), (-99.3, 26.9), (-101.4, 29.8), (-103.2, 29), (-104.7, 30), (-106.5, 31.8), (-111, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-118.5, 34), (-120.6, 34.6), (-122.4, 37.3), (-124.3, 40.3), (-124, 44)]
def s20():
    street(); T = 1.02; w = planks(0x3a2014, 0x8a5a36, False, 0); [box("tt", (2.3, .34, .07), w, loc=(0, .15 + .35 * k, T - .04), bevel=.012) for k in range(5)]; [box("tl", (.14, .14, 1), w, loc=(x, y, .5), bevel=.01) for x in (-1.0, 1.0) for y in (.15, 1.5)]
    M = lambda lo, la: V(((lo + 96) * .0305, .82 + (la - 38) * .041, 0)); s = NT("mapsea"); n = s.noise(s.tc.outputs["Object"], 4, 6); s.out(s.ramp(n, [(.3, hexc(0x5f8fa8)), (.7, hexc(0x9cc4cc))]), .8, s.bump(n, .4, .01)); q = box("mapb", (2.0, 1.34, .012), s.m, loc=(0, .85, T + .006)); q.rotation_euler = (0, 0, 0)
    l = NT("mapland"); n = l.noise(l.tc.outputs["Object"], 3, 7, .65); l.out(l.ramp(n, [(.32, hexc(0x9a8a4a)), (.5, hexc(0xe0cf92)), (.72, hexc(0xf6eccb))]), .85, l.bump(n, .8, .03)); bm = bmesh.new(); f = bm.faces.new([bm.verts.new(M(*p) + V((0, 0, T + .02))) for p in US]); bmesh.ops.triangulate(bm, faces=[f]); o = mesh_ob("mapl", bm, l.m, smooth=False); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = .035; t.offset = 1
    tube("mapo", [M(*p) + V((0, 0, T + .05)) for p in US + US[:1]], .007, flat(0x4a3320), res=1, smooth_pts=False); NY, LA = M(-74, 40.7), M(-118.2, 34)
    for c, nm, dx in ((NY, "NEW YORK", -.02), (LA, "LOS ANGELES", .1)):
        cyl("pinr", .008, .3, metal(0xc8c8cc, .2), loc=c + V((0, 0, T + .2)), seg=8); sphere("pinh", .042, flat(0xd8262a, .15), loc=c + V((0, 0, T + .36)), seg=20, ring=12); fl = box("flag", (.8 if dx > 0 else .66, .012, .19), flat(0xf7f1e4, .8), loc=c + V((dx * 1.0, -.012, T + .31))); text_on(fl, nm, .112, 0x2a1c2c, (0, -.012, 0))
    for k in range(17): u = k / 16; p = NY.lerp(LA, u); cyl("dot", .014, .006, flat(0xd8262a), loc=p + V((0, .16 * math.sin(math.pi * u), T + .058)), seg=12)
    g = X.sleigh((0, 0, 0), 0, False); g.scale = (.13,) * 3; dr = (LA - NY).normalized(); g.rotation_euler = (0, 0, math.atan2(dr.x, -dr.y))
    for t, u in ((0, 0), (.95, .0), (1.02, -.02), (1.38, 1.0), (3.2, 1.0)): key(g, "location", t, NY.lerp(LA, u) + V((0, .16 * math.sin(math.pi * max(0, u)), T + .055)))
    p = mk_pip((-.02, 2.2, 0), 0); act0(p, "curious", headX=.28, headZ=.35, mouth="smile"); p.act(1.0, pose("shock", headX=.25, headZ=-.45, mouth="O", eyeS=1.3, lShR=.7, rShR=.7), .22); p.act(1.9, pose("shrug", headX=.1, headZ=0, mouth="flat", eyeS=1.3), .22); return (.3, -2.7, 4.0), (0, 1.12, 1.38), (.1, -2.45, 3.85), (0, 1.12, 1.4), 24, (0, .9, 1.2), {"step": 3, "f": 6}
def s21():
    street(); X.sleigh((-1.0, 5.0, 0), .3); g = mk_gary((.05, 1.2, 0), .0); act0(g, "idle", mouth="flat"); lids(g, 0, 1.0, 0); c = empty("iprop", (-.86, .35, 0)); c.rotation_euler = (0, 0, .25); OL(box("cs", (.72, .26, .5), I(0x8a4a26), c, loc=(0, 0, .27), bevel=.04), .018); torus("ch", .09, .02, I(0x3a2014), c, loc=(0, 0, .55), rot=(math.pi / 2, 0, 0), seg=20, rseg=8); [box("cb", (.06, .275, .51), I(0xf0c24a), c, loc=(x, 0, .27)) for x in (-.2, .2)]
    g.act(.45, pose("idle", mouth="flat", headY=.1, headZ=-.42), .25); g.look(.5, -.03, 0); g.act(1.05, pose("idle", mouth="frown", headZ=.0), .22); g.look(1.1, .0, 0); return (.0, -3.0, 1.95), (-.05, 1, 1.62), (.0, -2.45, 1.95), (.0, 1, 1.75), 27, (0, .9, 1.9), {}
# ---------------------------------------------------------------- 8. squished air
def s22():
    gy, st, d = fly(30, SIT(mouth="O", lShF=1.2, rShF=1.2), rz=1.0); r = random.Random(3); m = NT("airb").out(hexc(0xbfe6ff), .06, None, Emission_Color=hexc(0x4ab4ff), Emission_Strength=.55, Coat_Weight=1.0); m.cycles.emission_sampling = "NONE"
    front = d * 2.75 + V((0, 0, .75)); q = V((d.y, -d.x, 0))
    for k in range(120):
        a, rr = r.uniform(0, 6.28), 1.15 * math.sqrt(r.random()); o = sphere("airS", r.uniform(.05, .085), m, seg=14, ring=10); lay = r.random(); end = front + q * rr * math.cos(a) + V((0, 0, rr * math.sin(a))) + d * (.05 + .5 * lay - .42 * rr * rr); st_ = end + d * (2.2 + 4 * r.random()); t1 = .1 + 1.7 * (1 - lay) * r.uniform(.4, 1)
        key(o, "location", 0, st_.lerp(end, 0)); key(o, "location", t1, end); key(o, "location", 2.6, end - d * .06)
    return (1.6, -10.2, 1.7), (.5, -.5, .75), (1.9, -9.0, 1.5), (.6, -.5, .8), 25, (0, -1, 1), {"step": 2, "mb": 1, "f": 10, "ovl": {"p": lambda: d * 2.95 + V((0, 0, .85)), "q": lambda: d * 1.4 + V((0, 0, .85)), "r": lambda: d * 2.95 + V((0, 0, 1.95))}}
def s23():
    gy, st, d = fly(40, SIT(mouth="O", eyeS=1.5, lShR=2.2, rShR=2.2, lShF=0, rShF=0), rz=.5, exposure=1.2); light("POINT", d * 3.1 + V((0, 0, .6)), 700, (1, .42, .12), .6, name="plas"); return (.2, -7.4, 1.05), (.0, 0, 1.05), (.2, -6.5, 1.2), (.0, 0, 1.05), 24, (0, -1, 1), {"step": 2, "mb": 1, "f": 9, "ovl": {"p": lambda: d * 2.85 + V((0, 0, .75)), "q": lambda: d * .8 + V((0, 0, .85)), "r": lambda: d * 2.85 + V((0, 0, 1.75))}}
# ---------------------------------------------------------------- 9. shooting stars
def s24():
    H = street(); h = H[2]; c = chim(h); p = mk_pip(c + V((1.5, -.95, -.42)), .95); act0(p, "sit", headX=-.35, mouth="o", eyeS=1.1); p.act(.35, pose("sit", headX=-.35, mouth="open", rShF=2.4, rEl=.1), .2); return tuple(c + V((3.3, -4.9, .1))), tuple(c + V((.7, 1.5, 1.7))), tuple(c + V((3.1, -4.5, .1))), tuple(c + V((.7, 1.5, 1.75))), 25, tuple(c + V((1.5, -.85, .8))), {"step": 9, "f": 8}
def s25():
    gy, st, d = fly(44, SIT(mouth="smile", eyeS=.8, lShF=1.0, rShF=1.0), rz=.62, g_lids=.3, gm="open"); R = [gy.root, st.root] + [o for o in bpy.data.objects if o.name.split(".")[0] in ("sleigh", "rein")]
    H = empty("hold"); 
    for o in R: o.parent = H
    for t, k in ((0, -14), (.75, -3.2), (1.5, -.4), (2.3, .5), (2.95, 5.5)): key(H, "location", t, d * k + V((-.35, 0, .55 + .012 * k * k * (k < 0))))
    m = stone(0x2a2224, 0x7a5a48, 2.5); g = empty("rock", (0, 0, 0)); o = rock_mesh("rockm", .5, m, 5, 4, .85, .5, parent=g); key(o, "rotation_euler", 0, V((0, 0, 0))); key(o, "rotation_euler", 3, V((3, 2, 1))); [key(g, "location", t, V((1.35, -1.8, -.25)) + d * k) for t, k in ((0, .2), (3, -.3))]; light("POINT", (1.5, -2.4, .0), 160, (1, .5, .2), .4, name="rkL")
    f = OL(sphere("iprop", .15, I(0xffffff, .9), g, loc=(-.02, -.46, .1), scale=(1, .5, 1.1), seg=20, ring=12), .014); f2 = OL(sphere("iprop", .15, I(0xffffff, .9), g, loc=(-.32, -.38, .1), scale=(1, .5, 1.1), seg=20, ring=12), .014)
    for q, x, y in ((f, -.02, -.54), (f2, -.33, -.46)): e = sphere("iprop", .06, I(0x17131c), g, loc=(x, y, .1), scale=(1, .5, 1.1), seg=14, ring=8); [key(e, "location", t, V((x + dx, y, .1))) for t, dx in ((0, .0), (.9, -.05), (1.6, -.05), (2.2, .02), (2.6, .06))]
    st.act(1.35, pose("sit", lift=-.2, mouth="open", eyeS=.8, lShR=2.4, lShF=0, rShF=1.0, headZ=.35), .2); st.act(1.7, pose("sit", lift=-.2, mouth="open", eyeS=.8, lShR=2.0, lShF=0, rShF=1.0, headZ=.35), .16); st.act(1.95, pose("sit", lift=-.2, mouth="smile", eyeS=.8, lShR=2.5, lShF=0, rShF=1.0, headZ=.35), .16)
    return (.7, -8.8, 1.3), (.15, 0, .85), (.5, -8.2, 1.3), (.15, 0, .85), 25, (0, -1, 1), {"step": 2, "mb": 1, "occ_far": 1, "f": 9, "ovl": {"p": lambda: gy.root.matrix_world.translation + d * 1.15 + V((0, 0, 1.4)), "q": lambda: gy.root.matrix_world.translation - d * .8 + V((0, 0, 1.4)), "r": lambda: gy.root.matrix_world.translation + d * 1.15 + V((0, 0, 2.3)), "a": lambda: g.matrix_world.translation + d * .55, "b": lambda: g.matrix_world.translation - d * 1.2, "c": lambda: g.matrix_world.translation + d * .55 + V((0, 0, .65))}}
# ---------------------------------------------------------------- 10. the carrot
def s26():
    street(); w = planks(0x4a2e1c, 0x9a6a40, False, 2); G = empty("sling", (0, 1.15, 0)); tube("sl1", [V((0, 0, 0)), V((0, 0, .75))], .075, w, G); [tube("sl2", [V((0, 0, .72)), V((s * .2, 0, .95)), V((s * .34, 0, 1.32))], .06, w, G) for s in (-1, 1)]; [torus("slr", .07, .02, metal(0xd8a63a, .25), G, loc=(s * .335, 0, 1.24), seg=16, rseg=8) for s in (-1, 1)]
    c = carrot((0, .35, 1.2), 1.15); c.rotation_euler = (-.1, 0, math.pi)
    for t, y in ((0, 1.35), (.55, 1.75), (.86, 1.8), (.93, .6), (1.0, -3.6), (1.2, -12)): key(c, "location", t, V((0, y, 1.24 + (0 if y > 1 else .03 * (1 - y)))))
    for s in (-1, 1):
        t_ = tube("bandS", [V((s * .335, 1.15, 1.24)), V((s * .12, 1.5, 1.22))], .022, cloth(0x7a1a22)); t_.hide_render = False; key(t_, "hide_render", 0, False); key(t_, "hide_render", .9, True, constant=True)
    p = mk_pip((-.78, 1.95, 0), .5); act0(p, "grab", headZ=.3, mouth="flat", browAng=.2); p.act(.9, pose("cheer", mouth="open", headZ=.1), .14); g = mk_gary((.9, 2.35, 0), -.35, 1.0); act0(g, "happy", mouth="open", headX=.12, headZ=-.2, eyeS=1.2); lids(g, 0, 0, 0); g.act(.92, pose("shock", mouth="O", eyeS=1.2), .12)
    return (.35, -3.6, 1.8), (.08, 1.8, 1.66), (.3, -3.3, 1.8), (.08, 1.8, 1.68), 24, (0, 1.4, 1.5), {"step": 4, "f": 6}
def s27():
    sky(50, 1.2); c = carrot((0, 0, .6), 2.6); c.rotation_euler = (.0, 0, .3 + math.pi); g = c
    for k in range(14): key(g, "location", k * .08, V((.04 * math.sin(k * 2.1), 0, .85 + .05 * math.sin(k * 2.7)))); key(g, "rotation_euler", k * .08, V((.06 * math.sin(k * 2.3), .1 * math.sin(k * 1.7), math.pi + 1.05)))
    light("POINT", (.6, -1.8, .7), 500, (1, .42, .12), .5, name="plas"); return (.4, -5.6, 1.0), (.0, 0, .75), (.3, -4.9, 1.1), (.0, 0, .85), 26, (0, 0, .9), {"step": 2, "mb": 1, "f": 9, "ovl": {"p": lambda: c.matrix_world @ V((0, .42, 0)), "q": lambda: c.matrix_world @ V((0, -.5, 0)), "r": lambda: c.matrix_world @ V((0, .42, .34))}}
def s28():
    street(); g = mk_gary((-.1, 1.5, 0), .05); act0(g, "shock", mouth="open"); lids(g, 0, .0, 0); g.act(.25, pose("worried", headX=.35, mouth="frown", eyeS=1.15), .2); c = empty("iprop", (0, 0, 0)); OL(cyl("cs_", .02, .34, I(0x2c2428), c, rot=(math.pi / 2, 0, 0), r2=.075, seg=18), .012); [OL(sphere("cg_", .03, I(0x4a4044), c, loc=(.03 * math.cos(k * 2), -.24, .03 * math.sin(k * 2)), scale=(.5, 2.2, .5), seg=10, ring=6), .006) for k in range(3)]; c.rotation_euler = (0, 0, 1.2)
    for t, z in ((0, 2.4), (.2, .16), (.28, .34), (.38, .13), (1, .13)): key(c, "location", t, V((.12, .2, z)))
    return (.25, -2.9, 1.75), (.0, 1.1, 1.3), (.2, -2.5, 1.7), (.0, 1.1, 1.3), 26, (0, 1, 1.5), {}
# ---------------------------------------------------------------- 11. how do you survive
def pair(exposure=1.55, sleigh_=True):
    street(exposure=exposure); X.sleigh((-.1, 5.4, 0), .25) if sleigh_ else None
def s29():
    pair(); st = mk_santa((-.62, 1.55, 0), .2, 1); m = mug(st, 1); act0(st, "idle", rShF=.72, rEl=1.05, mouth="flat", eyeS=.7, headX=.1); p = mk_pip((.75, 1.45, 0), -.4); act0(p, "worried", headZ=-.1); p.act(.3, pose("curious", headZ=-.55, headX=-.12, mouth="o", eyeS=1.15), .22); st.act(.8, pose("idle", rShF=.72, rEl=1.05, mouth="flat", eyeS=.75, headZ=.45, headX=.12), .25); return (.1, -3.9, 2.05), (.05, 1.5, 1.8), (.08, -3.5, 2.05), (.05, 1.5, 1.85), 25, (0, 1.4, 2), {}
def s30():
    pair(); st = mk_santa((-1.05, 2.3, 0), .3, 1); act0(st, "bored", eyeS=.65, mouth="flat", headZ=.5); p = mk_pip((.2, 1.1, 0), -.25); act0(p, "curious", headZ=-.2, mouth="open"); talk(p, .1, .6, "o"); p.act(.65, pose("present", rShR=1.1, lShR=1.1, lShF=.7, mouth="open", headZ=-.1, eyeS=1.2), .2); talk(p, .7, 1.9, "o"); p.act(1.75, pose("shrug", headZ=-.35, headY=.12, eyeS=1.3, mouth="o"), .2); return (-.05, -2.2, 2.1), (.0, 1.1, 1.98), (.0, -1.55, 2.1), (.06, 1.1, 2.05), 26, (.2, .9, 2), {}
def s31():
    pair(); p = mk_santa((0, 1.5, 0), -.08, 1); mug(p, 1); act0(p, "idle", rShF=.72, rEl=1.05, mouth="smile", headZ=-.1); p.act(.12, pose("idle", rShF=.72, rEl=1.05, lShF=1.1, lShR=.9, lEl=.9, mouth="smirk", headY=.16, headZ=.0, browUp=.05), .18)
    ep, es, eb, s = p.eyes[1]
    for t, z in ((0, 1), (.38, 1), (.46, .1), (.8, .1), (.88, 1), (1.2, 1)): key(eb, "scale", t, V((1, 1, z)))
    return (.05, -1.6, 2.3), (0, 1.4, 2.15), (.04, -1.3, 2.3), (0, 1.4, 2.18), 27, (0, 1.2, 2.2), {}
def s32():
    pair(); p = mk_santa((0, 1.5, 0), 0, 1); mug(p, 1); act0(p, "idle", rShF=.72, rEl=1.05, mouth="smirk", headY=.1); p.act(.1, pose("idle", rShF=.72, rEl=1.05, lShF=.72, lEl=1.1, lShR=-.1, mouth="flat", eyeS=1.4, headX=.05), .16)
    for k in range(13): p.act(.32 + .075 * k, pose("idle", rShF=.72 + .05 * (-1) ** k, rEl=1.05 + .09 * (-1) ** k, lShF=.72, lEl=1.1, lShR=-.1, mouth="flat", eyeS=1.42, headX=.05, headY=.035 * (-1) ** k), .07, antic=0, over=0)
    for t, v in ((.4, 1), (.46, .55), (.54, 1), (.7, .5), (.78, 1), (1.0, .55), (1.06, 1)): key(p.eyes[0][2], "scale", t, V((1, 1, v)))
    return (0, -1.3, 2.3), (0, 1.4, 2.16), (0, -.75, 2.28), (0, 1.4, 2.2), 28, (0, 1.2, 2.2), {}
def s33():
    pair(); st = mk_santa((-.62, 1.6, 0), .15, 1); mug(st, 1); act0(st, "idle", rShF=.72, rEl=1.05, mouth="flat", eyeS=1.0, headZ=.1); p = mk_pip((.72, 1.45, 0), -.35); act0(p, "curious", headZ=-.3, mouth="o"); p.act(.28, pose("suspicious", spineX=.05, spineY=-.22, headY=-.2, headZ=-.6, headX=0, eyeS=.7, mouth="flat", rShF=.9, rEl=2.2), .3); talk(p, .3, .95, "flat"); st.look(1.05, .04, 0); return (.12, -3.7, 2.1), (.1, 1.5, 1.95), (.1, -2.75, 2.15), (.1, 1.5, 2.05), 26, (0, 1.4, 2.1), {}
def s34():
    pair(); p = mk_santa((0, 1.5, 0), 0, 1); mug(p, 1); act0(p, "idle", rShF=.72, rEl=1.05, mouth="flat", eyeS=.72); p._set_mouth(.05, "o"); p._set_mouth(.2, "open"); p._set_mouth(.32, "flat"); p._set_mouth(.42, "open"); p._set_mouth(.58, "flat"); p.act(1.0, pose("idle", rShF=1.0, rEl=1.5, rShR=-.1, mouth="flat", eyeS=.72, headX=-.04), .3); return (0, -1.15, 2.28), (0, 1.4, 2.16), (0, -.95, 2.28), (0, 1.4, 2.17), 28, (0, 1.2, 2.2), {}

CUTS = [0, 2.0, 2.6, 3.26, 4.02, 6.08, 7.22, 9.96, 11.0, 13.16, 13.96, 16.62, 17.2, 17.66, 18.18, 18.72, 19.2, 20.88, 22.62, 24.36, 27.52, 29.22, 31.66, 33.38, 34.78, 37.68, 39.1, 40.06, 40.98, 42.26, 44.9, 45.76, 47.26, 48.98]
INK_ROOTS = ("pip", "santa", "gary", "iprop")      # root empties whose children are 2D ink characters / props
NAMES = ["s%02d" % (i + 1) for i in range(34)]

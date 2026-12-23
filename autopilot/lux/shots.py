"""Every shot is its own small scene: set + actors + camera move, in local time (0 = cut)."""
import bpy, math, random
from mathutils import Vector, Quaternion
import core, lux, luxset as L, ink
from lux import *; from core import *
from luxset import core_outline as OL
import pip as P_, cast as CA
from pip import Pip, pose
V = Vector
def face(dx, dy): return math.atan2(dx, -dy)
I = ink.ink

# ---------------------------------------------------------------- cast (2D ink)
def beret(p, c=0xb3263a):
    CA.hide_tree(p.tuft); g = empty("beret", (0, 0, 0), p.head); g.rotation_euler = (-.15, .25, 0)
    OL(sphere("bb", .42, I(c), g, loc=(.04, .02, .4), scale=(1.14, 1.14, .34), seg=40, ring=16), .02); cyl("bs", .03, .09, I(c), g, loc=(.04, .02, .56), seg=10)
def mk_pip(loc, rz=0, beard=0, hat=None):
    p = Pip(name="pip", shirt=0x2f62e8, loc=loc, rotz=rz, seed=1); ink.hoodie(p)
    if hat: hard(p, hat)
    else: beret(p)
    if beard:
        for k in range(9): a = (k - 4) / 4.2; o = OL(sphere("bd", .11 + .03 * beard, I(0x7a4e2d), p.head, loc=V((.36 * math.sin(a), -.40 * math.cos(a) * .95, -.27 - .16 * beard * math.cos(a))), scale=(.85, .7, 1.2 + .7 * beard), seg=16, ring=10), .012)
    p.blinks(.2, 8); return p
def hard(p, c):
    CA.hide_tree(p.tuft); [CA.hide_tree(o) for o in p.head.children if o.name.split(".")[0] == "fringe"]; g = empty("hh", (0, 0, 0), p.head); g.rotation_euler = (-.1, 0, 0); OL(sphere("hd", .5, I(c), g, loc=(0, .01, .2), scale=(1.04, 1.06, .82), seg=40, ring=20), .022); OL(cyl("hb", .58, .045, I(c), g, loc=(0, -.05, .27), seg=40), .018); capsule("hr", .05, .5, I(c, .85, name="r"), g, loc=(0, -.03, .60), rot=(math.pi / 2, 0, 0))
def mk_boss(loc, rz=0):
    p = CA.extra("boss", loc, rz, 0x6b7384, 501, scale=1.16, hair=0xd9b25a); s = p.spine; w = I(0xf6f3ea); CA.hide_tree(p.tuft)
    sf = lambda x, z, o=.0: V((x, -math.sqrt(max(1e-4, (.29 + o) ** 2 - x * x - max(0, z - .43) ** 2)), z))
    bm = bmesh.new(); q = [bm.verts.new(sf(x, z, .012)) for x, z in ((-.12, .60), (.12, .60), (.045, .44), (0, .30), (-.045, .44))]; bm.faces.new(q); mesh_ob("shirtV", bm, w, s)
    for sx in (-1, 1): tube("lapel", [sf(sx * .15, .62, .02), sf(sx * .10, .47, .024), sf(sx * .012, .27, .024)], .027, I(0x4c5364), s); box("pk", (.1, .012, .012), I(0x3a404e), s, loc=sf(sx * .15, .17, .012), rot=(0, 0, sx * .5))
    tube("tie", [sf(0, .58, .024), sf(0, .45, .03), sf(0, .33, .028)], .02, I(0xc8322a), s)
    for z in (.2, .1): sphere("bt", .017, I(0x23262e), s, loc=sf(0, z, .012), seg=10, ring=6)
    pc = cyl("pencil", .02, .34, I(0xf2b51e), p.head, loc=(.47, -.06, .12), rot=(1.25, 0, .2), seg=10); OL(pc, .01)
    for z, x in ((.30, .0), (.27, -.2)): OL(sphere("lock", .17, I(0xd9b25a), p.head, loc=(x, -.36, z + .05), scale=(1.4, .7, .45), seg=20, ring=12), .012)
    p.blinks(.5, 8); return p
def mk_builder(loc, rz=0, talk=False):
    p = CA.extra("builder", loc, rz, 0xd8d2c0, 502, scale=1.05, hair=0x4a2f1e); p.scaler.scale = (1.0, 1.0, 1.0); s = p.spine; hard(p, 0xf5bd1a); OL(capsule("belly", .335, .2, I(0xf47a1c), s, loc=(0, 0, .26), seg=36), .024)
    for z in (.18, .40): torus("rf", .345, .02, I(0xf8f4c8), s, loc=(0, 0, z), seg=48, rseg=6)
    for x in (-1, 1): tube("rfv", [V((x * .13, -.31, .15)), V((x * .14, -.33, .3)), V((x * .13, -.28, .52))], .016, I(0xf8f4c8), s)
    for sx in (-1, 1): OL(capsule("mst", .055, .13, I(0x4a2f1e), p.head, loc=p._surf(sx * .09, -.115, .03), rot=(0, sx * 1.95, 0), seg=16), .01)
    p.blinks(.9, 8); return p
def worker(loc, rz=0, c=0x3f7f5a, k=0):
    p = CA.extra("wk%d" % k, loc, rz, c, 510 + k); hard(p, 0xf2f2ee); p.blinks(.3, 8); return p

def talk(p, t0, t1, base, rate=.13):
    k, t = 0, t0
    while t < t1: p._set_mouth(t, ["open", "o", "open", "flat"][k % 4]); t += rate; k += 1
    p._set_mouth(t1, base)
def act0(p, *a, **k): p.act(0, pose(*a, **k), .04, antic=0, over=0)
def grin(p): pass
def ihold(p, i, ob, loc): ob.parent = p.arms[i][2]; ob.location = loc; return ob
def iorange(r=.17): return OL(sphere("orangeH", r, I(0xff8c1a), None, seg=48, ring=24), .02)

# ---------------------------------------------------------------- realistic props
def small_shells(z, specs, x0=-.55, y=.2, s=.022, sameR=True):
    g = empty("models", (x0, y, z)); g.scale = (s,) * 3
    for x, h, R, yw in specs: L.shell(g, x / s, 0, h, yaw=yw, R=R, glass=False)
    return g
def coins(z, n, x, y, seed=0):
    r = random.Random(seed); m = metal(0xe0a02a, .22)
    for k in range(n): cyl("coin", .055, .0125, m, loc=(x + r.uniform(-.004, .004), y + r.uniform(-.004, .004), z + .007 + k * .0135), seg=28)
def peel_orange(C, r=.21, tris=()):
    o = sphere("orangeR", r, orange_mat(), None, loc=C, seg=64, ring=32); sphere("st", .013, flat_(0x3f5a22), o, loc=(0, 0, r), seg=12, ring=8); out = []
    pith = NT("pith").out(hexc(0xfbe9cc), .8); fl = NT("flesh"); n = fl.noise(fl.map((30, 30, 6)), 1, 4); fl.out(fl.ramp(n, [(.3, hexc(0xe8700c)), (.7, hexc(0xffb347))]), .15, fl.bump(n, .4, .01), Subsurface_Weight=.3, Subsurface_Radius=(.1, .05, .02))
    import geo as OS
    for A, B, D in tris:
        cen = (V(A).normalized() + V(B).normalized() + V(D).normalized()).normalized(); g = empty("peel", C); g.rotation_mode = "QUATERNION"; t = OS.sph_tri("pl", r * 1.012, A, B, D, orange_mat(), n=16, parent=g); t.data.materials.append(pith); s = t.modifiers.new("t", "SOLIDIFY"); s.thickness = r * .075; s.offset = -1; s.material_offset = 1; s.material_offset_rim = 1
        OS.sph_tri("fl", r * 1.004, A, B, D, fl.m, n=16, loc=C); out.append((g, cen))
    return o, out
flat_ = L.flat
def wire_sphere(c, R, parent=None, st=6.0):
    m = L.glowm(0xffc65a, st)
    for k in range(9): torus("me", R, R * .0035, m, parent, loc=c, rot=(math.pi / 2, 0, k * math.pi / 9), seg=128, rseg=6)
    for k in range(-4, 5): a = k * math.pi / 10; torus("la", R * math.cos(a), R * .0035, m, parent, loc=V(c) + V((0, 0, R * math.sin(a))), seg=128, rseg=6)
def mold(x, y, k, same=False, seg=True, z=0.0):
    g = empty("mold", (x, y, z)); w = planks(0x5a3a22, 0xb98a58, False, 0); r = random.Random(k); R = 1.0 if same else (.35, .95, .15, 1.5, .6)[k % 5]; f = lambda u: .16 + R * math.sin(math.pi * (u + 1) / 2) ** (1 if same else (.6, 1, 1.6, .8, 1.2)[k % 5])
    for sy in (-1, 1):
        for i in range(9): u = -1 + i / 4; box("mp", (.29, .07, f(u)), w, g, loc=(u * 1.05, sy * .5, f(u) / 2), bevel=.012)
        tube("mr", [V((u * 1.05, sy * .5, f(u))) for u in [-1 + i / 10 for i in range(21)]], .045, metal(0x5a6068, .35, .15), g)
    if seg:
        for dy in (-.24, 0, .24): tube("cs", [V((u * 1.0, dy, f(u) + (.02 if dy else -.08))) for u in [-1 + i / 10 for i in range(21)]], .13, concrete(), g)
    return g

# ---------------------------------------------------------------- shots: name -> (t0, builder)   builder returns (cam0, tgt0, cam1, tgt1, lens, focus, opts)
def s01():
    L.wharf(); p = mk_pip((-.72, 1.9, 1.25), .55); act0(p, "awe", rShF=.2, headX=-.12, headZ=.35, mouth="o"); p.act(.45, pose("point", rShF=1.75, rShR=.75, headZ=.3, mouth="open", browUp=.06), .2); return (.3, -6.4, 3.2), (.1, 5, 3.9), (.3, -5.2, 3.1), (.1, 5, 3.8), 28, (-.7, 1.9, 2.6), {}
def s02():
    L.wharf(); p = mk_pip((-.12, 1.2, 1.25), .1); act0(p, "idle", mouth="smile"); p.act(.25, pose("shrug", mouth="flat", headZ=.1), .22); p.act(1.2, pose("shrug", mouth="O", headY=.18, eyeS=1.25), .18); return (.35, -3.2, 2.85), (-.0, 1.5, 2.95), (.3, -2.7, 2.85), (-.0, 1.5, 3.0), 30, (-.1, 1.2, 3), {}
def s03():
    L.office(); b = mk_boss((-.35, 1.35, 0), .1); act0(b, "lookhands", headX=.35, mouth="flat"); CA.scribble(b, .1, 1.5, .14); return (.5, -4.7, 2.5), (.0, 1, 1.75), (.25, -4.1, 2.4), (.0, 1, 1.75), 27, (-.35, 1.2, 1.9), {"poster": 1}
def s04():
    L.office(); b = mk_boss((-.2, 1.5, 0), .1); act0(b, "lookhands", headX=.3, mouth="smile"); b.act(.2, pose("cheer", mouth="open", headX=-.1), .22); p = mk_pip((1.2, 1.45, 0), -.5); act0(p, "awe", headX=0, headZ=-.4, mouth="o"); return (.35, -3.0, 2.2), (.38, 1.2, 1.85), (.35, -2.6, 2.2), (.38, 1.2, 1.9), 24, (0, 1.3, 2), {}
def s05():
    L.office(); g = empty("boss"); h = empty("hnd", (0, 0, 0), g); h.rotation_euler = (.25, .75, .5); OL(cyl("pcl", .03, .5, I(0xf2b51e), h, loc=(0, 0, .33), seg=6), .008); OL(cyl("pct", .002, .08, I(0xf1d3a6), h, loc=(0, 0, .04), r2=.03, seg=12), .006); OL(sphere("fist", .105, I(0xf4f0e6), h, loc=(.02, .0, .30), scale=(1, 1, .9), seg=32, ring=16), .016); OL(cyl("slv", .1, .5, I(0x6b7384), h, loc=(.27, -.02, .47), rot=(0, 1.0, 0), seg=24), .016)
    for k in range(13): u = k / 12; key(g, "location", 1.6 * u, V((-.22 + .52 * u, .02 + .26 * math.sin(math.pi * u) + .012 * (-1) ** k, .955)))
    return (.12, -1.25, 1.44), (.1, .3, 1.05), (-.05, -1.02, 1.38), (.08, .3, 1.04), 26, (0, .3, .95), {'dense': 1}
def s06():
    L.office(); b = mk_builder((.75, -.95, 0), -.55); act0(b, "idle", mouth="flat", browAng=.15); b.act(.3, pose("hips", mouth="flat", browAng=.3, headZ=-.3), .2); b.act(1.15, pose("point", rShF=.4, rShR=.2, lShF=1.7, lShR=-.1, headZ=-.35, mouth="open", browAng=.25), .2); q = mk_boss((-.75, 1.35, 0), .35); act0(q, "idle", mouth="smile"); p = mk_pip((.1, 1.6, 0), .1); act0(p, "idle", mouth="smile", headZ=.3); return (-.1, -5.0, 2.15), (.12, .5, 1.7), (0, -4.6, 2.1), (.12, .5, 1.7), 27, (.4, 0, 2), {}
def s07():
    L.office(); b = mk_builder((.12, 1.32, 0), 0); act0(b, "suspicious", rEl=.4, rShF=.2, headX=.22, mouth="flat"); talk(b, .55, 1.4, "flat"); b.act(.5, pose("suspicious", headY=.2, headX=.1, eyeS=.6, rShF=1.0, rEl=2.3, mouth="o"), .2); talk(b, .75, 1.45, "flat"); return (.12, -2.1, 1.95), (.12, 1.2, 1.88), (.12, -1.75, 1.95), (.12, 1.2, 1.9), 28, (.1, 1.2, 2), {}
def s08():
    L.office(); p = mk_pip((-.05, 1.2, .28), 0); act0(p, "idle", spineX=.1); p.act(.1, pose("lookhands", headX=.24, headY=.15, spineX=.2, lShF=.9, rShF=.9, lEl=.7, rEl=.7, eyeS=1.2, mouth="o"), .22); p.act(.65, pose("lookhands", headX=.24, headY=-.22, spineX=.2, lShF=.9, rShF=.9, lEl=.7, rEl=.7, eyeS=.8, mouth="flat"), .2); return (.6, -2.1, 1.75), (0, .85, 1.62), (.45, -1.85, 1.75), (0, .85, 1.62), 26, (0, 1, 1.8), {}
def s09():
    L.office(); p = mk_pip((-.1, 1.25, .1), 0); act0(p, "idle", mouth="flat", lookX=.03); p._set_mouth(.0, "o"); p.act(.45, pose("shrug", mouth="open", headY=.2, eyeS=1.15), .16); q = mk_builder((1.2, 1.7, 0), -.35); act0(q, "bored", headZ=-.35, eyeS=.7); return (.2, -2.1, 2.05), (.22, 1.2, 1.86), (.2, -1.8, 2.05), (.22, 1.2, 1.88), 27, (-.1, 1.2, 2), {}
def s10():
    L.office(); z = .952
    for k, (x, h, R) in enumerate(((-.58, 9, 11), (-.2, 13, 13), (.22, 16, 40), (.62, 10, 19))): small_shells(z, [(0, h, R, .5)], x, .15 + .04 * (k % 2), .024)
    p = mk_pip((.0, 1.45, 0), 0); act0(p, "curious", headX=.25, lookX=-.03); p.act(.9, pose("worried", headX=.2, headZ=.35), .25); p.act(1.7, pose("shock", headX=.1, lShR=1.4, rShR=1.4), .2); return (-.5, -2.5, 1.7), (-.02, .6, 1.5), (.45, -2.4, 1.7), (.06, .6, 1.5), 24, (0, .2, 1.2), {'dense': 1}
def s11():
    L.site(0)
    for k in range(5): mold(-2.7 + 2.0 * (k % 3) + (1.0 if k > 2 else 0), 2.6 + 2.3 * (k // 3), k)
    b = mk_builder((-.75, .5, 0), .2); act0(b, "worried"); b.act(.35, pose("shock", lShR=2.0, rShR=2.0, mouth="O", headX=-.15), .15); return (.5, -4.9, 2.6), (.15, 3, 1.35), (.3, -4.4, 2.55), (.15, 3, 1.4), 25, (-.4, .8, 1.8), {}
def s12():
    L.site(0); b = mk_builder((-.85, 1.0, 0), .5); act0(b, "push", spineX=.1, lHip=0, rHip=0, rKnee=0); 
    for k in range(6): b.act(.1 + .36 * k, pose("point", rShF=2.4 if k % 2 else 1.7, headZ=.3, mouth="open"), .16, antic=0)
    for k, (x, y, r) in enumerate(((.95, 2.2, -.4), (1.6, 5.0, -.6), (.1, 6.0, .2))):
        w = worker((x, y, 0), r, [0x3f7f5a, 0xc0392b, 0x7a3a8a][k], k); act0(w, "grab")
        for j in range(8): w.act(.06 * k + .28 * j, pose("grab", rShF=2.3 if j % 2 else .9, lShF=2.0 if j % 2 else .7, spineX=.25 if j % 2 == 0 else -.05), .13, antic=0)
    return (.4, -5.6, 1.7), (0, 9, 4.0), (.3, -4.9, 1.7), (0, 9, 3.8), 25, (0, 2, 1.5), {}
def s13():
    L.site(0); p = mk_pip((-.25, .4, 0), .1, hat=0xf5bd1a); act0(p, "awe", headX=-.42, mouth="o"); p.act(.7, pose("shrug", headX=-.1, mouth="frown", headY=.15), .22); return (.5, -3.4, 1.25), (0, 2, 2.35), (.4, -2.95, 1.2), (0, 2, 2.4), 25, (-.2, .4, 1.9), {}
def yr(m, beard, po):
    L.office(m); p = mk_pip((.56, 1.45, .05), -.15, beard=beard); act0(p, *po[0][0], **po[0][1]); b = mk_boss((-.58, 1.6, -.1), .15); act0(b, *po[1][0], **po[1][1]); CA.scribble(b, .05, .95, .11) if po[2] else None; return (.0, -2.75, 2.0), (.0, 1, 1.62), (.0, -2.6, 2.0), (.0, 1, 1.62), 23, (0, 1.2, 1.8), {}
def s14(): return yr(5, 0, ((("curious",), dict(headZ=-.3)), (("lookhands",), {}), 1))
def s15(): return yr(16, .35, ((("bored",), dict(eyeS=.7, headX=.15)), (("worried",), dict(headX=.25)), 0))
def s16(): return yr(34, 1.0, ((("bored",), dict(eyeS=.45, headX=.25, headY=.35, mouth="o")), (("worried",), dict(headX=.5, spineX=.35, eyeS=.6)), 0))
def s17():
    L.wharf(); p = mk_pip((-.15, 1.0, 1.25), .1); ihold(p, 0, iorange(.2), (0, -.03, -.24)); act0(p, "idle", mouth="smile"); p.act(.12, pose("hold_up", lShF=.35, lEl=.45, lShR=2.0, rShF=0, rShR=.4, rEl=1.9, headY=.14, mouth="open", browUp=.07), .2); p._set_mouth(.9, "smirk"); return (.15, -2.9, 2.8), (-.42, 1.2, 2.85), (.1, -2.5, 2.8), (-.42, 1.2, 2.9), 26, (-.1, 1, 3), {}
T3 = (((-.42, -1, -.2), (.36, -1, -.25), (0, -.75, .62)), ((.75, -.62, -.15), (1.0, .05, -.25), (.8, -.2, .6)), ((-1.0, -.1, -.2), (-.72, -.72, -.1), (-.78, -.28, .62)))
def s18():
    L.office(); C = V((0, .1, 1.17)); o, pl = peel_orange(C, .22, T3); g, c = pl[0]; q0 = Quaternion((1, 0, 0, 0)); g.location = C
    for t, d, a in ((0, 0, 0), (.2, 0, 0), (.75, .16, -.2), (1.6, .2, -.32)): key(g, "location", t, C + c * d + V((0, 0, d * .5))); key(g, "rotation_quaternion", t, Quaternion((1, 0, 0), a))
    return (.35, -1.25, 1.5), (0, 0, 1.2), (.2, -1.1, 1.46), (0, 0, 1.22), 34, (0, -.1, 1.2), {"dense": 1}
def s19():
    L.office(); C = V((0, .16, 1.17)); o, pl = peel_orange(C, .22, T3); F = V((0, -1, .12)).normalized()
    for k, (g, c) in enumerate(pl):
        q = c.rotation_difference(F); st = V(((k - 1) * .001, 0, 0)); g.location = C
        key(g, "location", 0, C + c * .12); key(g, "rotation_quaternion", 0, Quaternion((1, 0, 0, 0))); key(g, "location", .12 + .08 * k, C + c * .14); key(g, "rotation_quaternion", .12 + .08 * k, Quaternion((1, 0, 0, 0)))
        key(g, "location", .6 + .1 * k, C + F * (.10 + .045 * (2 - k)) + V((0, 0, .0))); key(g, "rotation_quaternion", .6 + .1 * k, q); key(g, "location", 1.0 + .06 * k, C + F * (.03 + .018 * (2 - k)))
    return (.62, -1.05, 1.42), (0, 0, 1.19), (.42, -1.1, 1.4), (0, 0, 1.19), 34, (0, -.1, 1.2), {"dense": 1}
def s20():
    L.office(8); b = mk_boss((-.22, 1.45, 0), .05); act0(b, "shock", lShR=.6, rShR=.6, mouth="o"); ihold(b, 1, iorange(.17), (0, -.03, -.2)); b.act(.15, pose("hold_up", rShF=.35, rEl=.35, rShR=1.9, lShR=.5, lEl=1.7, lShF=.3, mouth="open", eyeS=1.2, browUp=.08, headZ=-.12), .2); b.act(1.1, pose("hold_up", rShF=.35, rEl=.3, rShR=2.25, lShR=2.2, lEl=.4, mouth="open", eyeS=1.15), .2); return (.1, -2.7, 2.05), (.04, 1.2, 2.05), (.08, -2.3, 2.05), (.04, 1.2, 2.1), 25, (0, 1.3, 2.2), {}
def s21():
    L.wharf(); e = [o for o in bpy.data.objects if o.name.startswith("shell") and o.type == "EMPTY"]; bpy.context.view_layer.update(); t = max(e, key=lambda o: max((c.dimensions.z for c in o.children), default=0)); h = 20.5; A = V((0, -.42 * h, h)); B = V((0, .62 * h, .4 * h)); F = V((-.44 * h, .12 * h, 0)); a, b = B - A, F - A; n = a.cross(b); cc = A + (n.cross(a) * b.length_squared + b.cross(n) * a.length_squared) / (2 * n.length_squared); d = math.sqrt(625 - (cc - A).length_squared); n.normalize(); c = min((cc + n * d, cc - n * d), key=lambda q: q.z); wire_sphere(t.matrix_world @ c, 25.12, None, 7)
    p = mk_pip((-.12, .9, 1.25), math.pi - .5); act0(p, "awe", headX=-.25, headZ=.9, mouth="O"); p.act(1.0, pose("cheer", headX=-.2, headZ=.9, mouth="open"), .2); return (.3, -6.0, 3.3), (1.0, 9, 5.0), (.5, -4.4, 3.3), (1.7, 9, 5.0), 27, (0, 30, 6), {}
def s22():
    L.office(); z = .952; wire_sphere(V((0, .32, z + .5)), .42, None, 5); s = .0158; R = .42; specs = ((-.52, 9), (-.05, 14.5), (.52, 11))
    import geo as OS
    T = ((-.42, -1, -.35), (.42, -1, -.35), (0, -.8, .62)); O = V((0, .32, z + .5)); m = NT("slt").out(hexc(0xf6f0e2), .2, Coat_Weight=.6)
    for k, an in enumerate((0, 1.0, -1.0)):                  # the same slice, cut from three places on one ball
        g = empty("sl", O); t = OS.sph_tri("slc", R * 1.012, *T, m, n=16, parent=g, thick=.014)
        for tt, u in ((0, 0), (.12 + .1 * k, 0), (.8 + .1 * k, 1), (2, 1.05)): key(g, "location", tt, O + V(((.0, .34, -.34)[k] * u, (-.16, -.06, -.06)[k] * u, (-.02, .16, .04)[k] * u))); key(g, "rotation_euler", tt, V((0, 0, an * (1 - min(u, 1)))))
    p = mk_pip((-.66, 1.75, .1), .4); act0(p, "awe", headX=0, headZ=.4, mouth="O"); p.act(.8, pose("point", rShF=1.2, rShR=.2, headZ=.4, mouth="open"), .2); return (.2, -2.3, 1.95), (-.05, .8, 1.6), (.02, -2.05, 1.9), (-.05, .8, 1.6), 25, (0, .3, 1.45), {"dense": 1}
def s23():
    L.site(.8)
    for k in range(6): mold(-1.2 + .55 * k, 1.2 + 2.0 * k, k, same=True)
    b = mk_builder((-1.75, 6.2, 0), .4); act0(b, "hips", headZ=.2, mouth="smile"); b.act(.6, pose("cheer", mouth="open"), .2); p = mk_pip((1.0, 1.3, 0), -.3, hat=0xf5bd1a); act0(p, "idle", mouth="open"); p.act(.9, pose("cheer", mouth="open"), .2); return (-.6, -4.4, 2.6), (0, 4, 1.7), (.2, -4.0, 2.5), (.1, 4, 1.7), 25, (0, 2, 1.6), {}
def s24():
    L.site(.8); g = L.segment(L=4.2); g.rotation_euler = (0, 0, .35); c = L.metal(0x15161a, .4); 
    for t, z in ((0, 4.0), (1.7, 6.0)): key(g, "location", t, V((.7, 7, z)))
    for x in (-1.5, 1.5): tube("slg", [V((x, 0, .35)), V((0, 0, 2.4))], .03, c, g, smooth_pts=False)
    tube("cab", [V((0, 0, 2.4)), V((0, 0, 40))], .045, c, g, smooth_pts=False); cyl("hk", .16, .4, L.metal(0xe0a01c, .4, .2), g, loc=(0, 0, 2.5))
    p = mk_pip((-.6, 1.4, 0), .4, hat=0xf5bd1a); act0(p, "awe", headX=-.4, mouth="o")
    for k in range(5): p.act(.1 + .3 * k, pose("wave", rShR=2.7 if k % 2 else 2.0, lShR=2.0 if k % 2 else 2.7, lEl=.4, headX=-.35, mouth="open"), .16, antic=0)
    return (.4, -4.2, 1.35), (.1, 6, 4.0), (.4, -3.9, 1.35), (.1, 6, 4.4), 24, (-.8, 1.2, 2), {"dense": 1}
def s25():
    L.wharf(); g = bpy.data.objects["operaLux"]; g.location = (0, 0, 0); g.rotation_euler = (0, 0, 0)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name.startswith("flood"): o.hide_render = True
    s = bpy.data.objects["sunKey"]; s.rotation_euler = (math.radians(58), 0, math.radians(120)); s.data.energy = 4.5; bpy.context.view_layer.update()
    e = max((o for o in bpy.data.objects if o.name.startswith("shell") and o.type == "EMPTY" and o.location.x < 0), key=lambda o: max(c.dimensions.z for c in o.children)); half = [c for c in e.children if c.name.startswith("shellHalf")][1]; P = lambda i, j: e.matrix_world @ half.data.vertices[i * 41 + j].co
    q = P(20, 8); n = (P(22, 8) - P(18, 8)).cross(P(20, 10) - P(20, 6)).normalized(); n = n if n.z > 0 else -n
    p = mk_pip(P(9, 0) + V((0, 0, -.35)), 1.57); p.root.scale = (1.7,) * 3; act0(p, "sit", mouth="smile"); p.act(.5, pose("sit", lShR=2.4, rShR=2.4, lShF=0, rShF=0, lEl=.3, rEl=.3, mouth="open", headX=-.1), .2)
    H = p.root.location + V((0, 0, 1.6)); return tuple(H + V((13.5, -5.5, 1.0))), tuple(H + V((1.2, .3, -1.4))), tuple(H + V((11.0, -4.4, .8))), tuple(H + V((1.0, .2, -1.1))), 26, tuple(H), {}
def s26():
    L.office(); coins(.948, 9, .1, .02); p = mk_pip((-.05, 1.25, .05), 0); act0(p, "idle", mouth="smile"); p.act(.3, pose("happy", headX=.15, lShF=.5, rShF=.5, lEl=1.4, rEl=1.4), .2); p.act(1.3, pose("hips", mouth="smirk"), .2); return (.35, -1.9, 1.75), (.0, .7, 1.55), (.25, -1.65, 1.7), (.0, .7, 1.5), 28, (.05, .3, 1.3), {}
def s27():
    L.office(6); r = random.Random(2)
    for k in range(64): x, y = r.uniform(-1.45, 1.45), r.uniform(-.38, .75); coins(.948, int(r.uniform(12, 46) * (1.35 if y > .3 else .8)), x, y, k)
    p = mk_pip((0, 1.25, .12), 0); act0(p, "shock", mouth="O"); p.act(.5, pose("shock", eyeS=1.5, headX=-.2, lShR=2.6, rShR=2.6), .15); return (.0, -2.2, 2.0), (.0, .8, 1.72), (.0, -2.6, 2.1), (.0, .8, 1.75), 26, (0, 1, 1.8), {}
def suitcase(p):
    g = empty("case"); OL(box("cs", (.16, .5, .36), I(0x8a4a26), g, loc=(0, 0, -.27), bevel=.03), .016); torus("ch", .07, .016, I(0x3a2014), g, loc=(0, 0, -.07), rot=(0, math.pi / 2, 0), seg=20, rseg=8); [box("cb", (.17, .03, .37), I(0x5a2f18), g, loc=(0, y, -.27)) for y in (-.14, .14)]; ihold(p, 1, g, (0, 0, -.03))
def s28():
    L.site(.7); b = mk_boss((-.4, 2.2, 0), .4); act0(b, "idle", mouth="frown", browAng=-.3, headX=.2); suitcase(b); b.walk(.05, 1.6, [V((-.55, 2.4, 0)), V((.35, .3, 0))], cadence=2.3, swing=.45, speed_ease=.05); p = mk_pip((-1.15, 3.6, 0), .3, hat=0xf5bd1a); act0(p, "worried", headZ=.2); p.act(.5, pose("shrug", mouth="O"), .2); return (.3, -4.1, 1.8), (0, 4, 2.4), (.3, -3.7, 1.8), (0, 4, 2.4), 25, (0, 1.4, 1.8), {}
def s29():
    L.wharf(); p = mk_pip((-.6, 2.9, 1.25), math.pi - .25); act0(p, "idle", headX=.1, mouth="frown"); p.act(.5, pose("wave", rShR=2.4, rEl=.5, headX=-.1), .25); p.act(.95, pose("wave", rShR=2.0, rEl=.3), .2); p.act(1.3, pose("wave", rShR=2.5, rEl=.5), .2); return (.25, -5.2, 3.0), (.1, 5, 3.6), (.25, -5.8, 3.15), (.1, 5, 3.8), 29, (-.6, 2.9, 2.6), {}
def s30():
    L.wharf(); b = mk_builder((.62, 1.7, 1.25), -.45); act0(b, "hips", headZ=-.35, mouth="flat", browAng=.2); talk(b, .1, 1.05, "smile"); p = mk_pip((-.66, 1.7, 1.25), .4); act0(p, "idle", headZ=.35, mouth="smile"); p.act(.75, pose("hips", mouth="smirk", headY=.12), .2); return (.03, -3.7, 2.8), (0, 1.6, 2.95), (.03, -3.35, 2.8), (0, 1.6, 2.98), 27, (0, 1.6, 2.8), {}
def s31():
    L.wharf(); p = mk_pip((-.3, 1.5, 1.25), .15); ihold(p, 1, iorange(.2), (0, -.03, -.24)); act0(p, "idle", mouth="smirk"); p.act(.15, pose("hold_up", rShF=.35, rEl=.4, rShR=2.1, lShR=.5, lEl=1.9, lShF=-.2, headY=.14, headZ=.1, mouth="open", browUp=.08, eyeS=1.1), .2); p._set_mouth(1.0, "smile"); return (.4, -3.6, 2.9), (.12, 2, 3.05), (.4, -3.0, 2.9), (.14, 2, 3.1), 28, (-.2, 1.5, 3), {}

CUTS = [0, 1.55, 3.55, 4.98, 6.42, 8.02, 9.92, 11.5, 12.62, 13.74, 16.18, 18.12, 20.54, 22.62, 23.74, 24.48, 25.3, 26.28, 27.8, 29.38, 31.4, 33.96, 35.76, 38.12, 39.72, 41.74, 43.92, 45.3, 46.96, 48.95, 50.32]
NAMES = ["s%02d" % (i + 1) for i in range(31)]

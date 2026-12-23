"""Costumes and extras for the Pip cast (19th-century casino story)."""
import bpy, math, random
from mathutils import Vector
from core import *
from pip import Pip, pose

_M = {}
def M(name, col, flat=0.45, rough=0.6):
    if name not in _M: _M[name] = toon(name, hexc(col), flat, rough)
    return _M[name]


def hide_tree(ob):
    ob.hide_render = True; ob.hide_viewport = True; ob["perm_hidden"] = 1
    for c in ob.children: hide_tree(c)


def costume(p, hat=None, hatc=0x1b1a20, band=0x7a1f2b, bow=None, mustache=None, monocle=False, visor=False, hood=False,
            bun=None, feather=None, necklace=False, beard=None, apron=None, cap=None):
    h = p.head
    if not hood:
        for c in p.spine.children:
            if c.name.startswith("hood"): hide_tree(c)
        for c in p.spine.children:
            if c.name.startswith("pocket") or c.name.startswith("zip"): hide_tree(c)
    if hat or cap or bun or visor:
        hide_tree(p.tuft)
    if hat == "top":
        g = empty("hatTop", (0, 0.04, 0.0), h); g.rotation_euler = (-0.16, 0, 0.05)
        cyl("brim", 0.43, 0.035, M("hatC%x" % hatc, hatc, 0.4, 0.4), g, loc=(0, 0, 0.44), seg=40)
        c = cyl("crown", 0.29, 0.52, M("hatC%x" % hatc, hatc, 0.4, 0.4), g, loc=(0, 0, 0.71), r2=0.31, seg=40); add_outline(c, 0.018)
        cyl("band", 0.296, 0.09, M("band%x" % band, band, 0.5), g, loc=(0, 0, 0.51), seg=40)
    elif hat == "bowler":
        g = empty("hatBowler", (0, 0.03, 0.0), h); g.rotation_euler = (-0.14, 0, 0)
        cyl("brim", 0.42, 0.03, M("hatC%x" % hatc, hatc, 0.4, 0.4), g, loc=(0, 0, 0.43), seg=40)
        d = sphere("dome", 0.33, M("hatC%x" % hatc, hatc, 0.4, 0.4), g, loc=(0, 0, 0.47), scale=(1, 1, 0.85), seg=32, ring=16, outline=0.016)
        cyl("band", 0.33, 0.06, M("band%x" % band, band, 0.5), g, loc=(0, 0, 0.48), seg=40)
    elif hat == "lady":
        g = empty("hatLady", (0, 0.02, 0.0), h); g.rotation_euler = (-0.2, 0.12, 0)
        cyl("brim", 0.62, 0.03, M("hatC%x" % hatc, hatc, 0.45, 0.6), g, loc=(0, 0, 0.42), seg=48)
        cyl("crown", 0.3, 0.22, M("hatC%x" % hatc, hatc, 0.45, 0.6), g, loc=(0, 0, 0.53), r2=0.27, seg=40)
        if feather:
            fe = sphere("feather", 0.1, M("feat%x" % feather, feather, 0.5, 0.9), g, loc=(0.22, 0.05, 0.72), scale=(0.6, 0.6, 2.6), seg=16, ring=10)
            fe.rotation_euler = (0.3, 0.5, 0)
        sphere("flower", 0.09, M("flw", 0xe8577a, 0.5), g, loc=(-0.26, -0.12, 0.6), seg=14, ring=8)
    if cap:   # flat cap (mill worker)
        g = empty("cap", (0, 0.02, 0), h); g.rotation_euler = (-0.25, 0, 0)
        sphere("capTop", 0.46, M("cap%x" % cap, cap, 0.4, 0.8), g, loc=(0, 0.02, 0.34), scale=(1, 1.05, 0.42), seg=32, ring=12, outline=0.014)
        box("capBill", (0.55, 0.3, 0.04), M("cap%x" % cap, cap, 0.4, 0.8), g, loc=(0, -0.48, 0.38), rot=(0.25, 0, 0), bevel=0.02)
    if visor:   # green clerk eyeshade
        g = empty("visor", (0, 0, 0), h); g.rotation_euler = (-0.1, 0, 0)
        torus("vband", 0.5, 0.025, M("visorBand", 0x2b2b2b), g, loc=(0, 0, 0.22), seg=40, rseg=6)
        v = cyl("vshade", 0.62, 0.02, M("visorG", 0x2fae6b, 0.55, 0.3), g, loc=(0, -0.36, 0.26), r2=0.45, seg=40)
        v.scale = (0.75, 0.55, 1); v.rotation_euler = (0.32, 0, 0)
    if bun:
        sphere("bun", 0.2, M("hair%x" % bun, bun, 0.35, 0.7), h, loc=(0, 0.25, 0.42), seg=20, ring=12, outline=0.012)
        for c in h.children:
            if c.name.startswith("haircap") or c.name.startswith("fringe"):
                for m in c.data.materials: pass
    if bow:
        g = empty("bow", (0, -0.29, 0.6), p.spine)
        for s in (-1, 1):
            cyl("bowL", 0.06, 0.12, M("bow%x" % bow, bow, 0.5), g, loc=(s * 0.065, 0, 0), r2=0.015, rot=(0, s * math.pi / 2, 0), seg=12)
        sphere("knot", 0.03, M("bow%x" % bow, bow, 0.5), g, seg=10, ring=6)
    if mustache:
        for s in (-1, 1):
            m = capsule("mst", 0.035, 0.1, M("mst%x" % mustache, mustache, 0.35, 0.7), h, loc=p._surf(s * 0.075, -0.14, 0.02), rot=(0, s * 1.25, 0), seg=12)
    if beard:
        sphere("beard", 0.3, M("brd%x" % beard, beard, 0.35, 0.8), h, loc=(0, -0.2, -0.33), scale=(1.05, 0.7, 0.8), seg=24, ring=12, outline=0.012)
    if monocle:
        ep = p.eyes[1][0]
        torus("monocle", 0.1, 0.012, M("gold", 0xd8a93a, 0.4, 0.3), ep, loc=(0, -0.025, 0), rot=(math.pi / 2, 0, 0), seg=24, rseg=6)
    if necklace:
        torus("pearls", 0.17, 0.025, M("pearl", 0xf6f1e7, 0.6, 0.2), p.spine, loc=(0, -0.03, 0.6), rot=(0.25, 0, 0), seg=32, rseg=8)
    if apron:
        box("apron", (0.46, 0.04, 0.5), M("apr%x" % apron, apron, 0.5, 0.9), p.spine, loc=(0, -0.29, 0.18), bevel=0.02)
    return p


def extra(name, loc, rotz, shirt, seed, hat=None, scale=1.0, **kw):
    p = Pip(name=name, shirt=shirt, loc=loc, rotz=rotz, scale=scale, seed=seed,
            hair=kw.pop("hair", random.Random(seed).choice([0x5a3a22, 0x2a2018, 0x8a6a3a, 0x3b2a20])))
    costume(p, hat=hat, **kw)
    return p


def laugh(p, t0, t1, rate=0.22, big=False):
    k = 0; t = t0
    while t < t1:
        p.act(t, pose("happy", mouth="open", headX=-0.32 if k % 2 == 0 else -0.12, spineX=-0.12 if k % 2 == 0 else -0.02,
                      lShF=0.6 if big else 0.25, rShF=0.6 if big else 0.25, lEl=1.6, rEl=1.6, eyeS=0.6, browUp=0.03,
                      squash=0.95 if k % 2 == 0 else 1.0), rate * 0.9, antic=0.0, over=0.0, settle=0.02)
        t += rate; k += 1


def scribble(p, t0, t1, rate=0.12):
    k = 0; t = t0
    while t < t1:
        p.act(t, pose("lookhands", rShF=1.15 + 0.08 * (k % 2), rEl=1.45 + 0.12 * ((k + 1) % 2), rShR=-0.35 + 0.06 * (k % 3),
                      lShF=0.9, lEl=1.6, headX=0.42, mouth="flat"), rate * 0.9, antic=0.0, over=0.0, settle=0.01)
        t += rate; k += 1

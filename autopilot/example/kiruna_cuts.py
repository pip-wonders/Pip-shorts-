"""Shots for the Kiruna church video (timed to the Mark voiceover)."""
import bpy, math, random
from mathutils import Vector
from core import *
from pip import pose
from cast import laugh
from kiruna_shots import ROOM, UG, BP, MAP, NEW, NARROW, BRX, CW, CD, DECKZ, sunglasses


def face(dx, dy): return math.atan2(dx, -dy)


def shots(E):
    cam = E["cam"]; pip = E["pip"]; tagp = E["tagp"]; show = E["show"]; rnd = random.Random(8); cast_all = E["cast_all"]
    rig = E["rig"]; rows = E["wheel_rows"]; ch = E["church"]; crowd = E["crowd"]
    bpy.context.view_layer.update()

    def stage(t, places):
        for p in cast_all:
            if p in places:
                loc, rz = places[p]; p.place(t, tuple(loc), rz, constant=True)
            else:
                p.place(t, (rnd.uniform(-30, 30), -900 + rnd.uniform(-5, 5), 0), 0.0, constant=True)

    def roll(t0, t1, x0, x1, y=0.0):
        key(rig, "location", t0, Vector((x0, y, 0)), constant=True); key(rig, "location", t1, Vector((x1, y, 0)))
        for r in rows:
            key(r, "rotation_euler", t0, Vector((0, x0 / 0.38, 0)), constant=True); key(r, "rotation_euler", t1, Vector((0, x1 / 0.38, 0)))

    def stroll(p, t0, t1, a, b, cadence=1.3, swing=0.35):
        p.walk(t0 + 0.01, t1, [Vector(a), Vector(b)], cadence=cadence, swing=swing, speed_ease=0.0)

    def pscale(p, t, s):
        key(p.root, "scale", t, Vector((s, s, s)), constant=True)

    trailer_parts = [o for o in rig.children if o.name.split(".")[0] not in ("church",)]
    # church sits on the trailer except in S27 (on its new foundation)
    key(ch, "location", 0.0, Vector((0, 0, DECKZ)), constant=True)
    pscale(pip, 0.0, 1.0)
    sun = E["sun"]; A0 = Vector((math.radians(68), 0, math.radians(-30))); A1 = Vector((math.radians(68), 0, math.radians(30)))
    for t_, a_ in ((0.0, A0), (35.54, A1), (37.84, A0), (51.42, A1)): key(sun, "rotation_euler", t_, a_, constant=True)
    show(E["xcr"], 18.75)

    def hide_between(objs, t0, t1):
        for o in objs:
            for d in [o] + list(o.children_recursive):
                key(d, "hide_render", 0.0, False, constant=True); key(d, "hide_render", t0, True, constant=True); key(d, "hide_render", t1, False, constant=True)

    # ================================================================ S1 0.00-2.20  a church rolling down the street
    roll(0.0, 9.94, 18.0, 24.0)
    side_m = [crowd[i] for i in range(6)]; side_p = [crowd[i] for i in range(6, 10)]
    places = {pip: (Vector((29.0, -9.2, 0)), face(1, 0)), E["vicar"]: (Vector((20.5, -9.6, 0)), face(1, 0))}
    for i, c in enumerate(side_m): places[c] = (Vector((13.0 + i * 3.1, -10.4 - (i % 2) * 1.5, 0)), face(1, 0))
    for i, c in enumerate(side_p): places[c] = (Vector((14.0 + i * 4.0, 9.8 + (i % 2) * 1.2, 0)), face(1, 0))
    stage(0.0, places)
    for p, (loc, rz) in places.items():
        stroll(p, 0.0, 8.40, loc, loc + Vector((5.0, 0, 0)))
    pip.act(0.02, pose("awe", rShF=1.6, rShR=0.5, rEl=0.2, headZ=0.5, mouth="O"), 0.1, antic=0.0)
    cam.shot(0.0, 2.2, [(0.0, (38.5, -18.5, 1.2), (23.0, -1.0, 9.0), 17, (29.5, -9.2, 1.5)), (1.0, (37.6, -17.6, 1.35), (23.5, -1.0, 9.5), 17)], fstop=11)
    # ================================================================ S2 2.20-4.88  ...on wheels
    cam.shot(2.2, 4.88, [(0.0, (18.0, -10.6, 0.45), (21.5, -7.2, 0.55), 22, (20.5, -7.6, 0.5)),
                         (0.45, (18.6, -10.8, 0.5), (22.0, -7.2, 0.7), 22),
                         (1.0, (19.6, -12.0, 0.7), (21.8, -5.0, 8.0), 20, (21.0, -7.0, 3.0))], fstop=5.6)
    # ================================================================ S3 4.88-6.54  over six hundred tons of wood
    cam.shot(4.88, 6.54, [(0.0, (21.0, -29.0, 4.6), (21.0, 0.0, 10.5), 19, (21, 0, 8)), (1.0, (21.4, -27.8, 4.8), (21.6, 0.0, 10.8), 19)], fstop=16)
    tagp("tagTons", "600+ TONS", 1.6, (21.6, -9.0, 19.5), 5.04, 6.54)
    # ================================================================ S4 6.54-8.40  224 wheels
    cam.shot(6.54, 8.40, [(0.0, (33.5, -8.9, 0.32), (16.0, -6.9, 0.45), 20, (27.0, -7.4, 0.4)), (1.0, (33.2, -8.95, 0.36), (16.0, -6.9, 0.5), 21)], fstop=8)
    tagp("tagWheels", "224 WHEELS", 0.42, (25.5, -8.3, 2.5), 6.78, 8.40)
    # ================================================================ S5 8.40-9.94  ...and no, nobody stole it
    gk = E["gawker"]; vc = E["vicar"]
    places = {gk: (Vector((25.0, -15.5, 0)), face(6.0, 3.5)), vc: (Vector((25.8, -10.2, 0)), face(0.3, -1)), pip: (Vector((23.0, -12.0, 0)), face(0.55, -1))}
    for i, c in enumerate(side_m): places[c] = (Vector((6.0 + i * 2.5, -10.5 - (i % 2) * 1.2, 0)), face(1, 0))
    stage(8.40, places)
    gk.act(8.42, pose("shock", rShF=2.0, rShR=0.4, rEl=0.1, mouth="O", headZ=-0.4), 0.1, antic=0.0)
    gk.act(9.1, pose("point", rShF=2.1, rShR=0.3, headZ=-0.5, mouth="O", eyeS=1.3), 0.15)
    vc.act(8.42, pose("idle", mouth="smile"), 0.1, antic=0.0); vc.act(8.7, pose("wave", mouth="smile"), 0.2)
    pip.act(8.42, pose("idle", mouth="flat"), 0.1, antic=0.0); pip.act(8.6, pose("hips", mouth="smirk", headY=0.15), 0.2)
    for i, c in enumerate(side_m): stroll(c, 8.40, 9.94, places[c][0], places[c][0] + Vector((1.0, 0, 0)))
    cam.shot(8.40, 9.94, [(0.0, (28.6, -21.5, 1.8), (23.6, -8.0, 3.0), 22, (24.2, -12, 1.8)), (1.0, (28.3, -20.8, 1.85), (23.6, -8.0, 3.1), 23)], fstop=8)
    # ================================================================ S6 9.94-12.70  the Arctic town of Kiruna
    stage(9.94, {})
    key(rig, "location", 9.94, Vector((-60, -400, 0)), constant=True)     # parked out of sight while we look around town
    cam.shot(9.94, 12.70, [(0.0, (-168.0, -15.0, 2.6), (-128.0, 95.0, 24.0), 16, (-166, -7, 3)), (1.0, (-168.5, -15.5, 8.0), (-127.0, 95.0, 26.0), 16)], fstop=16)
    # ================================================================ S7 12.70-15.10  ...on top of the biggest underground iron mine
    lv = E["levels"]
    show([E["shaft"], lv[0], lv[1]], 0.0)
    for k in range(2, 6): show([lv[k]], 17.92 + (k - 2) * 0.24)
    cam.shot(12.70, 15.10, [(0.0, (BP.x, -17.0, 8.4), (BP.x - 0.4, 0.0, 7.0), 16, (BP.x, -1.5, 6)), (1.0, (BP.x + 0.2, -17.6, 5.2), (BP.x - 0.8, 0.0, 3.6), 16, (BP.x, -1.5, 3))], fstop=16)
    tagp("tagIron", "IRON", 1.0, (BP.x - 1.2, -2.6, 2.7), 13.70, 15.10)
    # ================================================================ S8 15.10-17.86  a hundred years of digging deeper
    U = UG; mn = E["miners"]
    places = {mn[0]: (U + Vector((23.0, -2.5, 0)), face(1, 0.4)), mn[1]: (U + Vector((15.5, 1.3, 0)), face(1, 0)), mn[2]: (U + Vector((27.8, 1.6, 0)), face(1, -0.2)),
              pip: (U + Vector((21.8, -1.9, 0)), face(-0.8, -1))}
    stage(15.10, places)
    stroll(mn[1], 15.10, 17.86, places[mn[1]][0], places[mn[1]][0] + Vector((3.0, 0, 0)), cadence=1.6)
    cart = E["cart"]; key(cart, "location", 15.10, U + Vector((14.0, 0, 0)), constant=True); key(cart, "location", 17.86, U + Vector((17.2, 0, 0)))
    au = E["daug"]; key(au, "rotation_euler", 0.0, Vector((0, 0, 0))); key(au, "rotation_euler", 17.86, Vector((0, 0, 140.0)))
    for m_ in (mn[0], mn[2]):
        kk = 0; tt = 15.12
        while tt < 17.86:
            m_.act(tt, pose("grab", rShF=1.3 + 0.15 * (kk % 2), lShF=1.2, spineX=0.2, mouth="flat"), 0.14, antic=0.0, over=0.0); tt += 0.16; kk += 1
    pip.act(15.12, pose("awe", headZ=-0.4, mouth="o"), 0.1, antic=0.0); pip.act(16.6, pose("point", rShF=1.8, rShR=-0.5, headZ=-0.6, mouth="open"), 0.2)
    cam.shot(15.10, 17.86, [(0.0, U + Vector((11.0, -2.5, 2.5)), U + Vector((30.0, 0.4, 2.2)), 19, U + Vector((21.8, -1.9, 1.8))),
                            (1.0, U + Vector((13.0, -2.4, 2.4)), U + Vector((30.0, 0.4, 2.1)), 19, U + Vector((21.8, -1.9, 1.8)))], fstop=8)
    tagp("tagYears", "100 YEARS", 0.45, U + Vector((24.0, 0.0, 4.4)), 15.30, 17.86)
    # ================================================================ S9 17.86-19.08  ...right under everyone's feet (tiny Pip on the model)
    stage(17.86, {pip: (BP + Vector((0.55, -0.55, 7.8)), face(0, -1))})
    pscale(pip, 17.86, 0.32); pscale(pip, 19.08, 1.0)
    pip.act(17.88, pose("curious", headX=0.35, mouth="o"), 0.1, antic=0.0); pip.act(18.5, pose("worried", headX=0.4, eyeS=1.2), 0.2)
    cam.shot(17.86, 19.08, [(0.0, BP + Vector((0.7, -4.4, 8.6)), BP + Vector((0.5, 0.0, 7.3)), 22, BP + Vector((0.55, -0.55, 8.2))),
                            (1.0, BP + Vector((0.7, -8.6, 7.0)), BP + Vector((0.3, 0.0, 5.6)), 22, BP + Vector((0.55, -1.5, 6.5)))], fstop=11)
    # ================================================================ S10 19.08-21.40  the ground starts to crack (Roads.)
    crr = E["crRoad"]
    key(crr, "scale", 0.0, Vector((0.001, 1, 1)), constant=True); key(crr, "scale", 19.5, Vector((0.001, 1, 1)), constant=True); key(crr, "scale", 20.4, Vector((1, 1, 1)))
    stage(19.08, {pip: (Vector((-19.0, -1.2, 0)), face(-0.2, -1))})
    pip.act(19.1, pose("idle", mouth="smile"), 0.1, antic=0.0)
    pip.act(20.1, pose("shock", headX=0.35, eyeS=1.4), 0.08, antic=0.0, over=0.2)
    key(pip.root, "location", 20.1, Vector((-19.0, -1.2, 0))); key(pip.root, "location", 20.3, Vector((-19.0, -1.2, 0.55))); key(pip.root, "location", 20.5, Vector((-19.0, -1.2, 0)))
    pip.act(20.9, pose("worried", headX=0.35, mouth="frown"), 0.2)
    cam.shot(19.08, 21.40, [(0.0, (-17.6, -10.0, 1.2), (-19.8, -1.5, 0.9), 21, (-19, -1.2, 1.2)), (1.0, (-17.8, -9.2, 1.4), (-19.8, -1.5, 0.7), 21)], fstop=8)
    # ================================================================ S11 21.40-21.92  Houses.
    hs = sorted([h for h in E["houses"] if h.location.y > 0], key=lambda h: abs(h.location.x + 24))[0]
    body = [c for c in hs.children if c.name.startswith("hBody")][0]
    hy = hs.location.y - body.dimensions.y / 2 - 0.04
    crh = E["crHouse"]; crh.location = (hs.location.x - 2.4, hy, 0.7)
    key(crh, "scale", 0.0, Vector((0.001, 1, 1)), constant=True); key(crh, "scale", 21.42, Vector((0.001, 1, 1)), constant=True); key(crh, "scale", 21.8, Vector((1, 1, 1)))
    stage(21.40, {})
    cam.shot(21.40, 21.92, [(0.0, (hs.location.x - 0.3, hy - 9.0, 2.4), (hs.location.x - 0.3, hy, 2.4), 24), (1.0, (hs.location.x - 0.3, hy - 8.2, 2.4), (hs.location.x - 0.3, hy, 2.5), 25)], fstop=11)
    # ================================================================ S12 21.92-22.90  Even the hospital.
    crp = E["crHosp"]
    key(crp, "scale", 0.0, Vector((0.001, 1, 1)), constant=True); key(crp, "scale", 22.0, Vector((0.001, 1, 1)), constant=True); key(crp, "scale", 22.6, Vector((1, 1, 1)))
    cam.shot(21.92, 22.90, [(0.0, (-87.0, 3.0, 12.5), (-82.0, 34.0, 10.0), 20, (-80, 28, 9)), (1.0, (-87.0, 4.2, 12.6), (-82.0, 34.0, 10.2), 21)], fstop=16)
    # ================================================================ S13 22.90-24.56  the mining company makes a call
    R = ROOM; D0 = E["D0"]; bs = E["boss"]
    stage(22.90, {bs: (D0 + Vector((0.0, 0.95, 0)), 0.0)})
    bs.act(22.92, pose("idle", browAng=0.3, mouth="flat"), 0.1, antic=0.0)
    bs.act(23.5, pose("push", spineX=0.3, lShF=1.2, rShF=1.2, mouth="flat", browAng=0.35), 0.18)
    bs.act(24.0, pose("point", rShF=2.0, rShR=-0.4, mouth="open", browAng=0.3), 0.15)
    cam.shot(22.90, 24.56, [(0.0, R + Vector((1.0, -3.6, 1.9)), D0 + Vector((0.0, 1.2, 1.6)), 24, D0 + Vector((0, 0.95, 1.8))), (1.0, R + Vector((0.8, -3.0, 1.9)), D0 + Vector((0.0, 1.2, 1.65)), 26)], fstop=5.6)
    # ================================================================ S14 24.56-25.74  The town has to move.
    mp = E["wallMap"]; ar = E["mapArrow"]
    key(ar, "scale", 0.0, Vector((0.01, 1, 1)), constant=True); key(ar, "scale", 24.62, Vector((0.01, 1, 1)), constant=True); key(ar, "scale", 25.2, Vector((1.55, 1, 1)))
    for i, d in enumerate(E["newDots"]):
        key(d, "scale", 0.0, Vector((0.001,) * 3), constant=True); key(d, "scale", 25.2 + i * 0.06, Vector((0.001,) * 3), constant=True); key(d, "scale", 25.35 + i * 0.06, Vector((1, 1, 1)))
    stage(24.56, {bs: (R + Vector((3.1, 4.3, 0)), face(-1, 0.3))})
    bs.act(24.58, pose("point", rShF=1.9, rShR=0.1, headZ=0.3, mouth="open"), 0.1, antic=0.0)
    cam.shot(24.56, 25.74, [(0.0, R + Vector((0.6, -0.4, 2.5)), R + Vector((0.6, 5.3, 2.4)), 15), (1.0, R + Vector((0.6, 0.0, 2.5)), R + Vector((0.6, 5.3, 2.4)), 15)], fstop=8)
    # ================================================================ S15 25.74-27.16  Wait... the whole town?
    mug = E["mug"]; mug.parent = pip.arms[1][2]; mug.location = (0, -0.06, -0.1); mug.rotation_euler = (0, 0, 0)
    show([mug], 25.74, 27.16)
    stage(25.74, {pip: (R + Vector((-2.5, -0.6, 0)), 0.0)})
    pscale(pip, 25.74, 1.0)
    pip.act(25.76, pose("hold_up", rShF=1.3, rEl=1.3, mouth="flat"), 0.1, antic=0.0)
    pip.act(26.2, pose("shock", rShF=1.2, rEl=1.4, rShR=0.3, lShR=2.3, eyeS=1.45, mouth="O"), 0.1, antic=0.0, over=0.25)
    cam.shot(25.74, 27.16, [(0.0, R + Vector((-2.5, -3.9, 1.95)), R + Vector((-2.5, -0.6, 1.72)), 30, R + Vector((-2.5, -0.9, 1.8))), (1.0, R + Vector((-2.5, -3.3, 1.95)), R + Vector((-2.5, -0.6, 1.75)), 32)], fstop=4.0)
    tagp("tagQ", "?!", 0.24, R + Vector((-2.08, -1.0, 2.5)), 26.3, 27.16)
    # ================================================================ S16 27.16-29.60  a brand new centre, 3 km east
    stage(27.16, {})
    ma = E["marrow"]
    key(ma, "scale", 0.0, Vector((0.01, 1, 1)), constant=True); key(ma, "scale", 27.7, Vector((0.01, 1, 1)), constant=True); key(ma, "scale", 28.7, Vector((12.5, 1, 1)))
    show([ma], 27.16, 29.60)
    for i, b in enumerate(E["newT"]):
        key(b, "scale", 0.0, Vector((1, 1, 0.001)), constant=True); key(b, "scale", 27.9 + i * 0.08, Vector((1, 1, 0.001)), constant=True)
        key(b, "scale", 28.15 + i * 0.08, Vector((1, 1, 1.2))); key(b, "scale", 28.3 + i * 0.08, Vector((1, 1, 1)))
    cam.shot(27.16, 29.60, [(0.0, MAP + Vector((0.0, -25.0, 21.0)), MAP + Vector((0.0, -2.0, 0.0)), 14), (1.0, MAP + Vector((0.5, -23.5, 19.5)), MAP + Vector((0.4, -2.2, 0.0)), 14)], fstop=16)
    tagp("tag3km", "3 KM", 1.5, MAP + Vector((0.3, -3.3, 3.2)), 28.60, 29.60)
    # ================================================================ S17 29.60-32.56  23 old buildings moved like furniture
    (t1, w1), (t2, w2) = E["trucks"]
    for (tg, tw), x0, x1 in (((t1, w1), -13.0, 6.5), ((t2, w2), -31.0, -11.5)):
        key(tg, "location", 0.0, Vector((x0, -900, 0)), constant=True)
        key(tg, "location", 29.60, Vector((x0, -2.2, 0)), constant=True); key(tg, "location", 32.56, Vector((x1, -2.2, 0)))
        key(tg, "location", 32.58, Vector((x1, -900, 0)), constant=True)
        for w_ in tw:
            key(w_, "rotation_euler", 29.60, Vector((math.pi / 2, x0 / 0.55, 0)), constant=True); key(w_, "rotation_euler", 32.56, Vector((math.pi / 2, x1 / 0.55, 0)))
    mb = E["mbox"]; mb.parent = pip.arms[1][2]; mb.location = (0.1, -0.15, -0.05); mb.rotation_euler = (0, 0, 0)
    show([mb], 29.60, 32.56)
    stage(29.60, {pip: (Vector((-5.0, -7.2, 0)), face(1, 0))})
    pip.act(29.62, pose("catch", rShF=1.2, lShF=1.2, rEl=1.1, lEl=1.1, mouth="smile"), 0.1, antic=0.0)
    stroll(pip, 29.60, 32.56, (-5.0, -7.2, 0), (1.5, -7.2, 0), cadence=2.0, swing=0.0)
    cam.shot(29.60, 32.56, [(0.0, (-2.0, -26.0, 2.6), (-2.0, 0.0, 3.4), 16, (-1, -3, 2)), (1.0, (0.0, -25.0, 2.6), (0.0, 0.0, 3.5), 16)], fstop=11)
    tagp("tag23", "23 BUILDINGS", 1.2, (-1.0, -5.0, 9.0), 29.70, 32.56)
    # ================================================================ S18 32.56-34.28  ...the boss level
    X = 62.0
    roll(32.56, 34.28, X, X + 1.0)
    stage(32.56, {pip: (Vector((X + 3.6, -10.0, 0)), face(0.4, -1))})
    pip.act(32.58, pose("worried", headX=-0.15, headZ=0.3, mouth="frown"), 0.1, antic=0.0)
    pip.act(33.6, pose("worried", headX=-0.25, headZ=0.5, mouth="O", eyeS=1.3), 0.2)
    cam.shot(32.56, 34.28, [(0.0, (X + 6.5, -16.5, 0.6), (X + 0.5, 0.0, 12.0), 16, (X + 3.6, -10, 1.6)), (1.0, (X + 6.2, -16.0, 0.6), (X + 0.5, 0.0, 12.6), 16)], fstop=11)
    tagp("tagBoss", "BOSS LEVEL", 1.3, (X + 1.2, -10.5, 14.5), 33.58, 34.28, fill=0xd8262a, ink=0xffffff)
    # ================================================================ S19 34.28-35.54  forty meters wide
    roll(34.28, 35.54, X + 1.0, X + 1.5)
    stage(34.28, {})
    dim = E["dim"]; key(dim, "location", 34.28, Vector((X + 1.25, -9.3, 4.6)), constant=True)
    key(dim, "scale", 0.0, Vector((0.001, 1, 1)), constant=True); key(dim, "scale", 34.3, Vector((0.001, 1, 1)), constant=True); key(dim, "scale", 34.7, Vector((1, 1, 1)))
    show([dim], 34.28, 35.54)
    cam.shot(34.28, 35.54, [(0.0, (X + 1.2, -43.0, 7.5), (X + 1.2, 0.0, 8.0), 19), (1.0, (X + 1.3, -41.0, 7.5), (X + 1.3, 0.0, 8.2), 19)], fstop=16)
    tagp("tag40", "40 M", 1.8, (X + 1.25, -9.6, 7.0), 34.40, 35.54)
    # ================================================================ S20 35.54-36.60  way too big for the road
    XA = NARROW - 21.0
    roll(35.54, 36.60, XA - 1.0, XA)
    stage(35.54, {pip: (Vector((XA + 13.5, -1.2, 0)), face(-1, 0.05))})
    pip.act(35.56, pose("shock", lShR=2.0, rShR=2.0, mouth="O"), 0.1, antic=0.0)
    pip.act(36.0, pose("push", lShF=1.7, rShF=1.7, spineX=-0.1, mouth="open", browAng=0.3), 0.15)
    cam.shot(35.54, 36.60, [(0.0, (XA - 24.0, -24.0, 22.0), (XA + 12.0, 0.0, 0.0), 17, (XA + 8, 0, 3)), (1.0, (XA - 23.0, -23.0, 21.0), (XA + 12.0, 0.0, 0.0), 17)], fstop=16)
    # ================================================================ S21 36.60-37.84  so they widened the road
    roll(36.60, 37.84, XA, XA)
    for wd, s in E["widen"]:
        key(wd, "scale", 0.0, Vector((1, 0.001, 1)), constant=True); key(wd, "scale", 36.7, Vector((1, 0.001, 1)), constant=True); key(wd, "scale", 37.4, Vector((1, 1, 1)))
    for lp, s in E["lamps"]:
        y0 = lp.location.y
        key(lp, "location", 36.7, Vector((lp.location.x, y0, 0)), constant=True); key(lp, "location", 37.4, Vector((lp.location.x, s * 12.2, 0)))
    wk = E["workers"]
    stage(36.60, {wk[0]: (Vector((NARROW - 4.0, -10.5, 0)), face(0.3, -1)), wk[1]: (Vector((NARROW + 6.0, 10.8, 0)), face(-0.3, -1))})
    for w_ in wk:
        w_.act(36.62, pose("cheer", mouth="open"), 0.1, antic=0.0)
    cam.shot(36.60, 37.84, [(0.0, (XA - 10.0, -17.0, 16.0), (NARROW + 6.0, 0.0, 0.0), 17), (1.0, (XA - 9.0, -16.5, 15.5), (NARROW + 6.0, 0.0, 0.0), 17)], fstop=16)
    # ================================================================ S22 37.84-40.04  ...and tore down a bridge
    roll(37.84, 40.04, BRX - 26.0, BRX - 24.0)
    vd = E["vdeck"]; pr = E["piers"]; hc = E["hookc"]
    key(vd, "location", 0.0, Vector((0, 0, 7.4)), constant=True); key(vd, "location", 38.1, Vector((0, 0, 7.4)), constant=True); key(vd, "location", 39.5, Vector((0, 5.0, 19.0)))
    key(vd, "location", 40.06, Vector((0, 0, -50.0)), constant=True)
    key(hc, "location", 0.0, Vector((BRX, 0, 19.25)), constant=True); key(hc, "scale", 0.0, Vector((1, 1, 22.5 / 20.0)), constant=True)
    key(hc, "location", 38.1, Vector((BRX, 0, 19.25)), constant=True); key(hc, "scale", 38.1, Vector((1, 1, 22.5 / 20.0)), constant=True)
    key(hc, "location", 39.5, Vector((BRX, 5.0, 25.1)), constant=False); key(hc, "scale", 39.5, Vector((1, 1, 10.8 / 20.0)), constant=False)
    show([hc], 37.84, 40.04)
    for k, p_ in enumerate(pr):
        z0 = p_.location.z
        key(p_, "location", 0.0, Vector((p_.location.x, p_.location.y, z0)), constant=True)
        key(p_, "location", 38.5, Vector((p_.location.x, p_.location.y, z0)), constant=True); key(p_, "location", 39.4, Vector((p_.location.x, p_.location.y, z0 - 7.2)))
    for i, d in enumerate(E["dust"]):
        side = -1 if i < 5 else 1; a = (i % 5) / 5 * math.tau
        base = Vector((BRX + 1.5 * math.cos(a), side * 6.0 + 1.5 * math.sin(a), 0.6))
        key(d, "location", 0.0, Vector((0, 0, -50)), constant=True); key(d, "location", 38.55, base, constant=True); key(d, "location", 39.8, base + Vector((2.0 * math.cos(a), 2.0 * math.sin(a), 1.6)))
        key(d, "scale", 38.55, Vector((0.3,) * 3)); key(d, "scale", 39.8, Vector((1.6,) * 3))
        key(d, "location", 40.06, Vector((0, 0, -50)), constant=True)
    stage(37.84, {})
    cam.shot(37.84, 40.04, [(0.0, (BRX + 24.0, -9.5, 4.0), (BRX - 6.0, 0.0, 9.5), 17, (BRX, 0, 7)), (1.0, (BRX + 22.5, -9.0, 4.2), (BRX - 6.0, 0.0, 10.5), 17)], fstop=16)
    # ================================================================ S23 40.04-43.24  half a km an hour: slower than walking
    XB = 205.0
    roll(40.04, 43.24, XB, XB + 1.9)
    stage(40.04, {pip: (Vector((XB - 4.0, -9.4, 0)), face(1, 0))})
    pip.walk(40.05, 42.30, [Vector((XB - 4.0, -9.4, 0)), Vector((XB + 6.5, -9.4, 0))], cadence=2.2, swing=0.5)
    pip.act(40.1, pose("idle", mouth="smile"), 0.1, antic=0.0)
    pip.place(42.31, None, face(0.6, -1))
    pip.act(42.32, pose("hips", mouth="smirk", headY=0.18, browAng=0.2), 0.2)
    cam.shot(40.04, 43.24, [(0.0, (XB + 2.0, -22.5, 3.0), (XB + 1.0, 0.0, 7.8), 17, (XB, -9.4, 2)), (1.0, (XB + 6.0, -22.5, 3.0), (XB + 4.0, 0.0, 7.8), 17, (XB + 6.5, -9.4, 2))], fstop=11)
    tagp("tagSpeed", "0.5 KM/H", 1.1, (XB + 2.0, -9.0, 15.5), 41.08, 43.24)
    # ================================================================ S24 43.24-44.74  two days, five kilometres
    rt = E["route"]
    key(rt.data, "bevel_factor_end", 0.0, 0.0, constant=True); key(rt.data, "bevel_factor_end", 43.3, 0.0, constant=True); key(rt.data, "bevel_factor_end", 44.6, 1.0)
    show([rt], 43.24, 44.74)
    tk = E["token"]; pts = [(-8.5, -4.5), (-5, -7), (-1, -5), (2, -8), (5, -6), (8.5, -4.5)]
    show([tk], 43.24, 44.74)
    for i, (x, y) in enumerate(pts):
        key(tk, "location", 43.3 + 1.3 * i / 5, MAP + Vector((x, y, 0.3)), constant=(i == 0))
    stage(43.24, {})
    cam.shot(43.24, 44.74, [(0.0, MAP + Vector((0.0, -25.0, 17.0)), MAP + Vector((0.0, -5.5, 0.0)), 14), (1.0, MAP + Vector((0.3, -24.0, 16.4)), MAP + Vector((0.3, -5.5, 0.0)), 14)], fstop=16)
    tagp("tagDays", "2 DAYS", 1.1, MAP + Vector((-4.5, -9.5, 2.8)), 43.30, 44.74)
    tagp("tag5km", "5 KM", 1.1, MAP + Vector((4.5, -9.5, 2.8)), 43.92, 44.74)
    # ================================================================ S25 44.74-47.72  thousands strolling beside it, live on TV
    XC = 268.0
    roll(44.74, 47.72, XC, XC + 1.8)
    tv = E["tv"]; cm = E["cameraman"]
    key(tv, "location", 0.0, Vector((0, -900, 0)), constant=True); key(tv, "location", 44.74, Vector((XC + 9.0, -16.2, 0)), constant=True)
    key(tv, "rotation_euler", 44.74, Vector((0, 0, face(-0.55, 1))), constant=True)
    key(tv, "location", 47.74, Vector((0, -900, 0)), constant=True)
    places = {cm: (Vector((XC + 9.6, -17.0, 0)), face(-0.55, 1)), pip: (Vector((XC + 2.0, -10.0, 0)), face(1, 0)), E["vicar"]: (Vector((XC - 2.0, -9.6, 0)), face(1, 0))}
    for i, c in enumerate(crowd):
        if i < 6: places[c] = (Vector((XC - 8.0 + i * 2.6, -11.0 - (i % 3) * 1.1, 0)), face(1, 0))
        else: places[c] = (Vector((XC - 6.0 + (i - 6) * 3.2, 9.8 + (i % 2) * 1.2, 0)), face(1, 0))
    stage(44.74, places)
    for p, (loc, rz) in places.items():
        if p is cm: continue
        stroll(p, 44.74, 47.72, loc, loc + Vector((1.8, 0, 0)))
    cm.act(44.76, pose("grab", rShF=1.5, lShF=1.4, mouth="flat", headX=-0.05), 0.1, antic=0.0)
    pip.act(44.76, pose("wave", mouth="open"), 0.1, antic=0.0)
    cam.shot(44.74, 47.72, [(0.0, (XC + 15.0, -25.5, 3.2), (XC + 2.0, -5.0, 5.5), 17, (XC + 6, -14, 2)), (1.0, (XC + 14.0, -24.5, 3.3), (XC + 2.5, -5.0, 5.8), 17)], fstop=11)
    tagp("tagLive", "LIVE", 0.55, (XC + 9.0, -16.4, 2.9), 46.86, 47.72, fill=0xd8262a, ink=0xffffff)
    # ================================================================ S26 47.72-49.24  and it made it, in one piece
    PX = NEW.x - 2.0; PY = 20.0
    roll(47.72, 49.24, PX - 1.2, PX, y=PY)
    places = {pip: (Vector((PX + 3.0, 6.5, 0)), face(-0.2, -1)), E["vicar"]: (Vector((PX - 1.0, 6.0, 0)), 0.0)}
    for i, c in enumerate(crowd): places[c] = (Vector((PX - 9.0 + i * 2.1, 3.6 - (i % 2) * 1.4, 0)), face(0, 1) if i % 3 else face(0.2, -1))
    stage(47.72, places)
    for i, c in enumerate(list(crowd) + [pip, E["vicar"]]):
        c.act(47.74 + 0.03 * (i % 5), pose("cheer", mouth="open"), 0.15, antic=0.0)
    cam.shot(47.72, 49.24, [(0.0, (PX + 6.0, -14.0, 2.6), (PX - 1.0, 20.0, 8.5), 16, (PX + 3, 6.5, 2)), (1.0, (PX + 5.4, -12.8, 2.7), (PX - 1.0, 20.0, 8.8), 16)], fstop=11)
    # ================================================================ S27 49.24-51.42  you can't rebuild a hundred-year-old church
    roll(49.24, 51.42, PX, PX, y=PY)
    hide_between(trailer_parts, 49.24, 51.42)
    key(ch, "location", 49.24, Vector((0, 0, 0.02)), constant=True); key(ch, "location", 51.42, Vector((0, 0, DECKZ)), constant=True)
    wy = PY - CD / 2
    stage(49.24, {pip: (Vector((PX + 1.6, wy - 0.95, 0)), math.pi)})
    pip.act(49.26, pose("idle", mouth="smile", headX=-0.1), 0.1, antic=0.0)
    pip.act(49.7, pose("push", rShF=1.6, rShR=0.0, rEl=0.25, lShF=0.2, lEl=0.4, spineX=0.05, headX=-0.15, mouth="smile"), 0.35)
    cam.shot(49.24, 51.42, [(0.0, (PX + 5.2, wy - 6.5, 2.0), (PX + 0.6, wy, 2.4), 24, (PX + 1.6, wy - 0.9, 2)), (1.0, (PX + 4.6, wy - 6.0, 2.0), (PX + 0.6, wy, 2.6), 25)], fstop=5.6)
    tagp("tag1912", "BUILT 1912", 0.26, (PX + 0.8, wy - 1.7, 3.3), 50.38, 51.42)
    # ================================================================ S28 51.42-END  ...a very slow drive (loops back to the opening)
    roll(51.42, END + 0.1, 16.0, 18.0)
    sg = sunglasses(pip); show(sg, 51.42)
    rc = E["remote"]; rc.parent = pip.arms[1][2]; rc.location = (0, -0.1, -0.05); rc.rotation_euler = (0, 0, 0); show([rc], 51.42)
    seat = Vector((16.0 + 10.2, -1.3, 1.72))
    stage(51.42, {pip: (seat, face(0.8, -1))})
    key(pip.root, "location", 51.42, seat, constant=True); key(pip.root, "location", END + 0.1, seat + Vector((2.0, 0, 0)))
    pip.act(51.44, pose("sit", rShF=1.1, rEl=1.2, lShF=0.4, mouth="smirk", headY=0.12), 0.1, antic=0.0)
    pip.act(52.6, pose("sit", rShF=1.2, rEl=1.1, lShF=0.4, mouth="smile", headY=0.2, headX=-0.1), 0.25)
    cam.shot(51.42, END + 0.1, [(0.0, (16.0 + 19.0, -12.5, 1.7), (16.0 + 8.0, 0.0, 5.2), 19, seat + Vector((0, 0, 0.8))),
                                (1.0, (18.0 + 18.0, -12.0, 1.8), (18.0 + 8.0, 0.0, 5.4), 19, seat + Vector((2.0, 0, 0.8)))], fstop=8)

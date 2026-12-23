"""Pip v2: toon character on an empty-hierarchy rig, animated with Bezier keyframes.
Acting helpers add anticipation, overshoot+settle, overlapping follow-through (arms +1f, head +2f),
deterministic noise for idle life, blinks, eye direction and a planted-foot walk cycle."""
import bpy, bmesh, math, random
from mathutils import Vector
from core import *

BASE = dict(spineX=0.0, spineY=0.0, spineZ=0.0, headX=0.0, headY=0.0, headZ=0.0,
            lShF=0.0, lShR=0.12, lEl=0.15, rShF=0.0, rShR=0.12, rEl=0.15,
            lHip=0.0, lKnee=0.0, rHip=0.0, rKnee=0.0, lift=0.0, squash=1.0, sx=1.0,
            eyeS=1.0, browUp=0.0, browAng=0.0, lookX=0.0, lookZ=0.0, mouth="smile")
P = {
    "idle": {},
    "curious": dict(headZ=0.14, headY=0.1, browUp=0.035, mouth="o", lookX=0.02),
    "shock": dict(lShR=2.3, rShR=2.3, lEl=0.7, rEl=0.7, browUp=0.09, eyeS=1.35, mouth="O", spineX=-0.12, headX=-0.1),
    "point": dict(rShF=2.2, rShR=0.3, rEl=0.15, headX=-0.15, mouth="open", browUp=0.04),
    "present": dict(rShF=0.9, rShR=0.9, rEl=0.5, lShR=0.3, mouth="open", browUp=0.05, headZ=0.15),
    "wave": dict(rShR=2.5, rEl=0.6, rShF=0.25, mouth="open", browUp=0.04, headY=0.1),
    "hips": dict(lShR=0.55, rShR=0.55, lEl=1.9, rEl=1.9, lShF=-0.2, rShF=-0.2, mouth="smirk"),
    "shrug": dict(lShR=0.8, rShR=0.8, lEl=1.9, rEl=1.9, lShF=0.3, rShF=0.3, headY=-0.15, browAng=-0.25, mouth="frown", spineX=-0.03),
    "worried": dict(browAng=-0.35, browUp=0.03, mouth="frown", lShF=0.5, rShF=0.5, lEl=1.6, rEl=1.6, lShR=-0.1, rShR=-0.1),
    "cheer": dict(lShR=2.6, rShR=2.6, lEl=0.3, rEl=0.3, mouth="open", browUp=0.06, eyeS=1.1, spineX=-0.08),
    "grab": dict(rShF=1.4, rShR=0.05, rEl=0.35, lShF=1.2, lShR=-0.05, lEl=0.5, mouth="flat", browAng=0.2, spineX=0.1),
    "yank": dict(rShF=2.5, rShR=0.0, rEl=0.2, lShF=2.3, lEl=0.3, mouth="O", spineX=-0.25, browUp=0.05, eyeS=1.15),
    "twist": dict(rShF=1.35, rShR=-0.05, rEl=0.55, mouth="smile", browUp=0.05, headX=0.08, lookZ=-0.02),
    "suspicious": dict(browAng=0.4, eyeS=0.72, mouth="flat", headY=-0.18, headX=0.12, spineX=0.22, rShF=0.9, rEl=2.3, rShR=0.05, lookX=0.025),
    "float": dict(lShR=1.1, rShR=1.0, lEl=0.6, rEl=0.7, lHip=0.4, rHip=-0.25, lKnee=0.7, rKnee=0.5, mouth="O", eyeS=1.2, browUp=0.06),
    "squish": dict(squash=0.52, sx=1.35, lShR=1.45, rShR=1.45, lEl=0.25, rEl=0.25, mouth="O", eyeS=1.25, browUp=0.05),
    "awe": dict(headX=-0.3, mouth="o", eyeS=1.15, browUp=0.05, lShR=0.3, rShR=0.3, lookZ=0.03),
    "push": dict(lShF=1.55, rShF=1.55, lShR=-0.1, rShR=-0.1, lEl=0.25, rEl=0.25, spineX=0.35, mouth="flat", browAng=0.25, lHip=0.5, rHip=-0.4, rKnee=0.3),
    "happy": dict(mouth="open", browUp=0.04, eyeS=1.05),
    "flip": dict(rShF=1.1, rEl=1.5, rShR=0.0, headX=-0.25, mouth="o", lookZ=0.03),
    "catch": dict(rShF=1.2, rEl=1.2, lShF=1.2, lEl=1.2, lShR=-0.2, rShR=-0.2, mouth="smirk", headX=0.15),
    "lookhands": dict(lShF=1.0, rShF=1.0, lEl=1.5, rEl=1.5, lShR=-0.25, rShR=-0.25, headX=0.35, mouth="o", lookZ=-0.04),
    "hold_up": dict(rShF=1.7, rEl=1.2, rShR=-0.15, headX=-0.05, mouth="o", eyeS=1.1, lookX=0.0, lookZ=0.0),
    "sit": dict(lHip=1.55, rHip=1.55, lKnee=1.4, rKnee=1.4, lift=-0.36, lShF=0.4, rShF=0.4, lEl=0.9, rEl=0.9),
    "bored": dict(browAng=-0.1, eyeS=0.85, mouth="flat", headY=0.2, headZ=-0.1, lShR=0.05, rShR=0.05),
    "skate": dict(lShR=1.2, rShR=1.2, lEl=0.25, rEl=0.25, spineX=0.18, lKnee=0.35, rKnee=0.35, mouth="open"),
}
MOUTHS = ["smile", "frown", "flat", "smirk", "O", "o", "open"]
BODY = ["spineX", "spineY", "spineZ", "lHip", "lKnee", "rHip", "rKnee", "lift", "squash", "sx"]
ARMS = ["lShF", "lShR", "lEl", "rShF", "rShR", "rEl"]
HEAD = ["headX", "headY", "headZ"]
FACE = ["eyeS", "browUp", "browAng", "lookX", "lookZ"]

def pose(*names, **kw):
    o = {}
    for n in names: o.update(P[n] if isinstance(n, str) else n)
    o.update(kw)
    return o

class Pip:
    def __init__(self, name="pip", shirt=0x3d63f0, hair=0x7a4e2d, skin=0xf4f0e6, loc=(0, 0, 0), rotz=0.0, scale=1.0, seed=1):
        self.rnd = random.Random(seed)
        ink = pbr("ink", (0.012, 0.01, 0.014, 1), 0.45)
        skinM = toon("pipSkin%x" % skin, hexc(skin), 0.62, 0.55)
        shirtM = toon("pipShirt%x" % shirt, hexc(shirt), 0.45, 0.85)
        hairM = toon("pipHair%x" % hair, hexc(hair), 0.35, 0.7)
        cheekM = toon("pipCheek", hexc(0xf4a3a8), 0.6)
        mouthM = toon("pipMouth", hexc(0x3a1018), 0.6)
        tongueM = toon("pipTongue", hexc(0xe86a7a), 0.6)
        self.root = empty(name, loc); self.root.rotation_euler = (0, 0, rotz); self.root.scale = (scale,) * 3
        self.scaler = empty(name + "_sc", parent=self.root)
        self.hips = empty("hips", (0, 0, 0.74), self.scaler)
        self.legs = []
        for s in (-1, 1):
            hip = empty("hip", (s * 0.12, 0, 0), self.hips)
            cyl("thigh", 0.043, 0.37, ink, hip, loc=(0, 0, -0.185), seg=12)
            knee = empty("knee", (0, 0, -0.37), hip)
            sphere("kj", 0.043, ink, knee, seg=12, ring=8)
            cyl("shin", 0.041, 0.34, ink, knee, loc=(0, 0, -0.17), seg=12)
            capsule("foot", 0.058, 0.11, ink, knee, loc=(0, -0.05, -0.36), rot=(math.pi / 2, 0, 0), seg=16)
            self.legs.append((hip, knee))
        self.spine = empty("spine", parent=self.hips)
        capsule("torso", 0.29, 0.3, shirtM, self.spine, loc=(0, 0, 0.28), outline=0.026, seg=32)
        box("zip", (0.018, 0.02, 0.2), ink, self.spine, loc=(0, -0.285, 0.44))
        torus("collar", 0.15, 0.042, shirtM, self.spine, loc=(0, 0, 0.61), seg=32, rseg=10)
        sphere("hood", 0.2, shirtM, self.spine, loc=(0, 0.2, 0.6), scale=(1.3, 0.6, 0.7), seg=20, ring=10)
        for s in (-1, 1):
            # hoodie pocket
            box("pocket", (0.2, 0.02, 0.008), ink, self.spine, loc=(s * 0.1, -0.272, 0.16), rot=(0.15, 0, s * 0.35))
        self.arms = []
        for s in (-1, 1):
            sh = empty("sh", (s * 0.27, 0, 0.5), self.spine)
            cyl("upper", 0.039, 0.3, ink, sh, loc=(0, 0, -0.15), seg=12)
            el = empty("el", (0, 0, -0.3), sh)
            sphere("ej", 0.039, ink, el, seg=12, ring=8)
            cyl("fore", 0.039, 0.29, ink, el, loc=(0, 0, -0.145), seg=12)
            hand = sphere("hand", 0.074, skinM, el, loc=(0, 0, -0.31), seg=20, ring=12, outline=0.016)
            self.arms.append((sh, el, hand))
        self.neck = empty("neck", (0, 0, 0.66), self.spine)
        self.head = empty("head", (0, 0, 0.47), self.neck)
        sphere("skull", 0.5, skinM, self.head, seg=48, ring=32, outline=0.03)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=0.522)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.522 * math.cos(1.08)], context="VERTS")
        cap = mesh_ob("haircap", bm, hairM, self.head); cap.rotation_euler = (-0.3, 0, 0)
        sol = cap.modifiers.new("th", "SOLIDIFY"); sol.thickness = 0.02
        add_outline(cap, 0.018)
        fr_ = sphere("fringe", 0.2, hairM, self.head, loc=(0.12, -0.34, 0.33), scale=(1.5, 0.8, 0.45), seg=20, ring=12, outline=0.012)
        fr_.rotation_euler = (0, 0.3, 0)
        self.tuft = empty("tuftp", (0.02, 0.08, 0.5), self.head)
        cyl("tuft", 0.065, 0.26, hairM, self.tuft, loc=(0, 0, 0.11), r2=0.0, seg=16)
        self.R0 = 0.503
        self.eyes = []; self.brows = []
        for s in (-1, 1):
            ep = empty("eyeP", self._surf(s * 0.17, 0.05, 0.0), self.head)
            es = empty("eyeS", parent=ep)
            eb = empty("eyeB", parent=es)
            sphere("eye", 1, ink, eb, scale=(0.064, 0.03, 0.088), seg=20, ring=12)
            sphere("shine", 1, emis("shineM", (1, 1, 1, 1), 2.0), eb, loc=(0.016, -0.03, 0.03), scale=(0.019, 0.01, 0.019), seg=10, ring=6)
            self.eyes.append((ep, es, eb, s))
            b = empty("browP", self._surf(s * 0.17, 0.2, 0.012), self.head)
            capsule("brow", 0.02, 0.11, ink, b, rot=(0, math.pi / 2, 0), seg=12)
            self.brows.append((b, s))
        for s in (-1, 1):
            c = sphere("cheek", 1, cheekM, self.head, loc=self._surf(s * 0.29, -0.07, 0.0), scale=(0.07, 0.02, 0.045), seg=16, ring=8)
            c.rotation_euler = (0, 0, s * 0.62)
        R0 = self.R0
        def sp(x, y, out=0.0): return Vector((x, -math.sqrt(max(0.001, R0 * R0 - x * x - y * y)), y)) * (1 + out / R0)
        def arc(name, fn, x0, x1):
            pts = [sp(lerp(x0, x1, i / 16), fn(lerp(x0, x1, i / 16))) for i in range(17)]
            return tube(name, pts, 0.019, ink, self.head, smooth_pts=False)
        def dshape(name, w, h, y0, m, out=0.006):
            ring = [(lerp(-w, w, i / 10), y0) for i in range(11)]
            ring += [(w * math.cos(a), y0 - h * math.sin(a)) for a in [math.pi * i / 16 for i in range(1, 16)]]
            bm = bmesh.new(); vv = [bm.verts.new(sp(x, y, out)) for x, y in ring]
            c = bm.verts.new(sp(0, y0 - h * 0.45, out))
            for i in range(len(vv)): bm.faces.new((c, vv[i], vv[(i + 1) % len(vv)]))
            return mesh_ob(name, bm, m, self.head)
        def oval(name, rx, ry, cy, m, out=0.006):
            bm = bmesh.new(); vv = [bm.verts.new(sp(rx * math.cos(a), cy + ry * math.sin(a), out)) for a in [2 * math.pi * i / 24 for i in range(24)]]
            c = bm.verts.new(sp(0, cy, out))
            for i in range(24): bm.faces.new((c, vv[i], vv[(i + 1) % 24]))
            return mesh_ob(name, bm, m, self.head)
        self.mouths = {
            "smile": arc("m_smile", lambda x: -0.15 + 2.6 * x * x, -0.13, 0.13),
            "frown": arc("m_frown", lambda x: -0.2 - 2.4 * x * x, -0.1, 0.1),
            "flat": arc("m_flat", lambda x: -0.17, -0.08, 0.08),
            "smirk": arc("m_smirk", lambda x: -0.16 + 1.5 * (x + 0.05) ** 2 + 0.2 * x, -0.1, 0.12),
            "O": oval("m_O", 0.07, 0.09, -0.18, mouthM),
            "o": oval("m_o", 0.045, 0.055, -0.17, mouthM),
            "open": dshape("m_open", 0.13, 0.12, -0.12, mouthM),
        }
        tg = dshape("tongue", 0.07, 0.045, -0.195, tongueM, out=0.009); tg.parent = self.mouths["open"]
        self.cur = dict(BASE)
        self.mouth_now = None
        self._set_mouth(0.0, "smile")
        self._apply_keys(0.0, self.cur, which=BODY + ARMS + HEAD + FACE)
        self.blink_times = []

    def _surf(self, x, z, out):
        R = 0.503 + out
        return (x, -math.sqrt(max(0.001, R * R - x * x - z * z)), z)

    # ---------------- channel -> object properties
    def _apply_keys(self, t, p, which, dt=0.0):
        tt = t + dt
        w = set(which)
        if w & {"squash", "sx"}:
            sx = p["sx"] if p["sx"] != 1.0 else 1 / math.sqrt(max(0.2, p["squash"]))
            key(self.scaler, "scale", tt, Vector((sx, 1 / math.sqrt(max(0.2, p["squash"])) if p["sx"] == 1.0 else 1.0, p["squash"])))
        if "lift" in w: key(self.hips, "location", tt, Vector((0, 0, 0.74 + p["lift"])))
        if w & {"spineX", "spineY", "spineZ"}: key(self.spine, "rotation_euler", tt, Vector((p["spineX"], p["spineZ"], p["spineY"])))
        for i, (sh, el, hand) in enumerate(self.arms):
            s = -1 if i == 0 else 1; k = "l" if i == 0 else "r"
            if w & {k + "ShF", k + "ShR", k + "El"}:
                key(sh, "rotation_euler", tt, Vector((-p[k + "ShF"], -s * p[k + "ShR"], 0)))
                key(el, "rotation_euler", tt, Vector((-p[k + "El"], 0, 0)))
        for i, (hip, knee) in enumerate(self.legs):
            k = "l" if i == 0 else "r"
            if w & {k + "Hip", k + "Knee"}:
                key(hip, "rotation_euler", tt, Vector((-p[k + "Hip"], 0, 0)))
                key(knee, "rotation_euler", tt, Vector((p[k + "Knee"], 0, 0)))
        if w & {"headX", "headY", "headZ"}:
            key(self.neck, "rotation_euler", tt, Vector((p["headX"] * 0.4, p["headY"] * 0.4, p["headZ"] * 0.4)))
            key(self.head, "rotation_euler", tt, Vector((p["headX"] * 0.6, p["headY"] * 0.6, p["headZ"] * 0.6)))
        if w & {"eyeS", "lookX", "lookZ"}:
            for ep, es, eb, s in self.eyes:
                key(ep, "location", tt, Vector(self._surf(s * 0.17 + p["lookX"], 0.05 + p["lookZ"], 0.0)))
                key(es, "scale", tt, Vector((p["eyeS"], 1, p["eyeS"])))
        if w & {"browUp", "browAng", "eyeS"}:
            for b, s in self.brows:
                bz = 0.2 + p["browUp"] + (p["eyeS"] - 1) * 0.05
                key(b, "location", tt, Vector(self._surf(s * 0.17, bz, 0.012)))
                key(b, "rotation_euler", tt, Vector((0, -s * p["browAng"], 0)))

    def _set_mouth(self, t, m):
        if m == self.mouth_now: return
        for k, ob in self.mouths.items():
            key(ob, "hide_render", t, k != m)
            for c in ob.children: key(c, "hide_render", t, k != m)
        self.mouth_now = m

    # ---------------- acting
    def _rig_objs(self):
        obs = [self.scaler, self.hips, self.spine, self.neck, self.head]
        for sh, el, hand in self.arms: obs += [sh, el]
        for hip, knee in self.legs: obs += [hip, knee]
        for ep, es, eb, s in self.eyes: obs += [ep, es]
        for b, s in self.brows: obs.append(b)
        return obs

    def _clear_after(self, t):
        f = fr(t)
        for ob in self._rig_objs():
            for fc in fcurves_of(ob):
                if fc.data_path in ("scale", "location", "rotation_euler"):
                    idx = [i for i, kp in enumerate(fc.keyframe_points) if kp.co.x > f + 0.5]
                    for i in reversed(idx): fc.keyframe_points.remove(fc.keyframe_points[i])

    def act(self, t, target, dur=0.35, antic=0.12, over=0.1, settle=0.2):
        """move from current pose to target with anticipation, overshoot+settle and overlapping action."""
        self._clear_after(t)
        a = dict(self.cur); b = {**BASE, **target} if "__keep" not in target else {**self.cur, **target}
        def mix(k): return lambda u: a[k] + (b[k] - a[k]) * u
        groups = [(BODY, 0.0), (ARMS, 1.0 / FPS), (HEAD, 2.0 / FPS)]
        for chans, dt in groups:
            pa = {**b}; pb = {**b}; pc = {**b}; ph = {**a}
            for k in chans:
                d = b[k] - a[k]
                pa[k] = a[k] - antic * d
                pb[k] = b[k] + over * d
            self._apply_keys(t, ph, chans, dt)
            if antic: self._apply_keys(t + dur * 0.35, pa, chans, dt)
            self._apply_keys(t + dur, pb if over else b, chans, dt)
            if over: self._apply_keys(t + dur + settle, b, chans, dt)
        # face: quicker, no anticipation
        self._apply_keys(t, a, FACE)
        fb = {**b}
        for k in ("eyeS", "browUp"): fb[k] = b[k] + 0.15 * (b[k] - a[k])
        self._apply_keys(t + dur * 0.6, fb, FACE)
        self._apply_keys(t + dur * 0.6 + 0.15, b, FACE)
        self._set_mouth(t + dur * 0.3, b["mouth"])
        self.cur = b

    def hold(self, t):
        """re-key current pose at t (so the next act starts from here)"""
        self._apply_keys(t, self.cur, BODY + ARMS + HEAD + FACE)

    def look(self, t, x, z, dur=0.15):
        self._apply_keys(t, self.cur, ["lookX", "lookZ"])
        self.cur = {**self.cur, "lookX": x, "lookZ": z}
        self._apply_keys(t + dur, self.cur, ["lookX", "lookZ"])

    def place(self, t, loc=None, rotz=None, constant=False):
        if loc is not None: key(self.root, "location", t, Vector(loc), constant=constant)
        if rotz is not None: key(self.root, "rotation_euler", t, Vector((0, 0, rotz)), constant=constant)

    def visible(self, t, vis):
        key(self.scaler, "hide_render", t, not vis)
        for ob in self._all():
            if ob.get("perm_hidden"): continue
            key(ob, "hide_render", t, not vis)

    def _all(self):
        out = []
        def rec(o):
            for c in o.children:
                out.append(c); rec(c)
        rec(self.root)
        return out

    def blinks(self, t0, t1, every=(2.2, 4.0)):
        t = t0 + self.rnd.uniform(0.3, 1.5)
        while t < t1:
            for ep, es, eb, s in self.eyes:
                key(eb, "scale", t - 0.04, Vector((1, 1, 1)))
                key(eb, "scale", t + 0.03, Vector((1.05, 1, 0.1)))
                key(eb, "scale", t + 0.12, Vector((1, 1, 1)))
            t += self.rnd.uniform(*every)

    def life(self, amt=1.0):
        """deterministic noise on top of keys: breathing sway, head micro-motion, hair tuft jiggle"""
        for idx, st, sc in ((0, 0.018, 45), (1, 0.014, 55), (2, 0.02, 60)):
            add_noise(self.spine, "rotation_euler", idx, st * amt, sc, self.rnd.uniform(0, 50))
        for idx, st, sc in ((0, 0.03, 35), (1, 0.025, 40), (2, 0.035, 50)):
            add_noise(self.head, "rotation_euler", idx, st * amt, sc, self.rnd.uniform(0, 50))
        for idx in range(3):
            add_noise(self.arms[0][0], "rotation_euler", idx, 0.02 * amt, 50, self.rnd.uniform(0, 50))
            add_noise(self.arms[1][0], "rotation_euler", idx, 0.02 * amt, 50, self.rnd.uniform(0, 50))
        # tuft jiggle
        key(self.tuft, "rotation_euler", 0.0, Vector((0, 0, 0))); key(self.tuft, "rotation_euler", END, Vector((0, 0, 0)))
        add_noise(self.tuft, "rotation_euler", 0, 0.18, 6, 1.0); add_noise(self.tuft, "rotation_euler", 1, 0.12, 8, 3.0)
        # breathing
        key(self.spine, "scale", 0.0, Vector((1, 1, 1))); key(self.spine, "scale", END, Vector((1, 1, 1)))
        add_noise(self.spine, "scale", 2, 0.02 * amt, 22, 2.0)

    # ---------------- walking (planted feet, baked per frame)
    def walk(self, t0, t1, path, speed_ease=0.25, cadence=2.0, swing=0.55, face=True, run=False):
        """path: list of 3D points; walks along it between t0 and t1 with ease in/out."""
        pts = [Vector(p) for p in path]
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        total = sum(seg)
        def at(d):
            for i, L in enumerate(seg):
                if d <= L or i == len(seg) - 1:
                    u = clamp(d / L) if L > 0 else 0
                    return pts[i].lerp(pts[i + 1], u), (pts[i + 1] - pts[i]).normalized()
                d -= L
        n = fr(t1) - fr(t0)
        # distance as eased function of time
        def dist(u):
            e = speed_ease
            if u < e: return total * (u * u / (2 * e)) / (1 - e)
            if u > 1 - e: v = 1 - u; return total * (1 - (v * v / (2 * e)) / (1 - e))
            return total * (u - e / 2) / (1 - e)
        base = dict(self.cur)
        cad = cadence * (1.5 if run else 1.0)
        for k in range(n + 1):
            t = t0 + k / FPS; u = k / n
            p, d = at(dist(u))
            amp = ss(0, 0.12, u) * ss(1.0, 0.85, u)  # fade gait in/out
            ph = 2 * math.pi * cad * 0.5 * (t - t0)
            key(self.root, "location", t, p)
            if face:
                yaw = math.atan2(d.x, -d.y)
                key(self.root, "rotation_euler", t, Vector((0, 0, yaw)))
            sw = swing * (1.3 if run else 1.0)
            pw = dict(base)
            pw["lHip"] = sw * math.sin(ph) * amp; pw["rHip"] = -sw * math.sin(ph) * amp
            pw["lKnee"] = (0.9 if run else 0.6) * max(0, math.sin(ph + 1.9)) * amp + 0.05
            pw["rKnee"] = (0.9 if run else 0.6) * max(0, math.sin(ph + 1.9 + math.pi)) * amp + 0.05
            pw["lShF"] = -0.45 * math.sin(ph) * amp * (1.5 if run else 1); pw["rShF"] = 0.45 * math.sin(ph) * amp * (1.5 if run else 1)
            pw["lEl"] = 0.3 + (0.9 if run else 0.2) * amp; pw["rEl"] = 0.3 + (0.9 if run else 0.2) * amp
            pw["lShR"] = 0.1; pw["rShR"] = 0.1
            pw["lift"] = 0.035 * abs(math.cos(ph)) * amp - 0.02 * amp
            pw["spineY"] = 0.06 * math.sin(ph) * amp
            pw["spineX"] = base["spineX"] + (0.12 if run else 0.04) * amp
            pw["headX"] = base["headX"] - 0.03 * math.cos(2 * ph) * amp
            self._apply_keys(t, pw, BODY + ARMS + HEAD)
        self.cur = dict(base)
        self._apply_keys(t1 + 0.15, self.cur, BODY + ARMS + HEAD)

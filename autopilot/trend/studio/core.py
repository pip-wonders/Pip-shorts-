"""Pip Studio v2 core: keyframed animation (Bezier), toon character rig with acting helpers,
procedural materials, terrain, geometry-node scattering, camera rig, render setup."""
import bpy, bmesh, math, random, json
from mathutils import Vector, Euler, noise, Matrix
from bpy_extras import anim_utils

FPS = 30
FONT = "/home/claude/s3d/Poppins-Bold.ttf"
TM = json.load(open("/home/claude/PROJECT/timing.json"))
S = TM["S"]; END = TM["end"]

def W(word, n=1):
    c = 0
    for w in TM["words"]:
        if w["w"].lower().strip(".,?!").startswith(word.lower()):
            c += 1
            if c == n: return w["t"]
    raise KeyError(word)

def fr(t): return int(round(t * FPS))

# ------------------------------------------------------------------ colour / math
def hexc(h, a=1.0):
    r, g, b = ((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ss(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)
def V(*a): return Vector(a)

# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _M.clear()
    return bpy.context.scene

def setup_render(sc, w=576, h=1024, spp=6, blur=True):
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"; c.samples = spp
    c.use_adaptive_sampling = True; c.adaptive_threshold = 0.06
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "BALANCED"; c.denoising_prefilter = "FAST"
    except Exception: pass
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4
    c.transparent_max_bounces = 10; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0
    c.sample_clamp_indirect = 6.0
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.fps = FPS
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = blur
    sc.render.motion_blur_shutter = 0.45
    sc.render.motion_blur_position = "START"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94

# ------------------------------------------------------------------ keyframes
def _prior_value(obj, path, frame):
    idb = obj.id_data
    full = obj.path_from_id(path) if obj != idb else path
    vals = {}
    for fc in fcurves_of(idb):
        if fc.data_path == full and len(fc.keyframe_points):
            vals[fc.array_index] = fc.evaluate(frame)
    return vals, full, idb

def key(obj, path, t, value=None, index=-1, constant=False):
    """set + keyframe a property at time t (seconds).
    constant=True means a CUT: the previous animated value is held right up to this frame, then jumps."""
    f = fr(t)
    if constant:
        vals, full, idb = _prior_value(obj, path, f - 1)
        if vals:
            cur = getattr(obj, path) if "." not in path else None
            for fc in fcurves_of(idb):
                if fc.data_path == full and fc.array_index in vals:
                    kp = fc.keyframe_points.insert(f - 1, vals[fc.array_index])
                    kp.interpolation = "CONSTANT"
    if value is not None:
        if "." in path or "[" in path:
            exec(f"obj.{path} = value", {"obj": obj, "value": value})
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, index=index, frame=f)
    idb = obj.id_data
    full = obj.path_from_id(path) if obj != idb else path
    for fc in fcurves_of(idb):
        if fc.data_path == full:
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.01: kp.interpolation = "BEZIER"

def _owner_id(obj):
    return obj.id_data

def fcurves_of(idb):
    ad = getattr(idb, "animation_data", None)
    if ad is None or ad.action is None: return []
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []

def mark_constant(obj, path, frame):
    idb = obj.id_data
    full = obj.path_from_id(path) if obj != idb else path
    for fc in fcurves_of(idb):
        if fc.data_path == full:
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.01: kp.interpolation = "CONSTANT"

def all_anim_ids():
    out = []
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.worlds, bpy.data.cameras, bpy.data.lights, bpy.data.node_groups, bpy.data.curves):
        for idb in coll:
            if getattr(idb, "animation_data", None) and idb.animation_data.action: out.append(idb)
            nt = getattr(idb, "node_tree", None)
            if nt is not None and nt.animation_data and nt.animation_data.action: out.append(nt)
    return out

def add_noise(obj, path, index, strength, scale=40.0, phase=None):
    """deterministic secondary motion on top of keys"""
    idb = obj.id_data
    full = obj.path_from_id(path) if obj != idb else path
    for fc in fcurves_of(idb):
        if fc.data_path == full and fc.array_index == index:
            m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale
            m.phase = phase if phase is not None else random.uniform(0, 100)
            m.blend_type = "ADD"
            return m

# ------------------------------------------------------------------ materials
_M = {}
def _new(name):
    m = bpy.data.materials.new(name); return m, m.node_tree

def emis(name, color, strength=3.0, light=False):
    m, nt = _new(name); nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.name = "E"
    e.inputs[0].default_value = color; e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    if not light: m.cycles.emission_sampling = "NONE"
    return m

def toon(name, color, flat=0.5, rough=0.6):
    """graphic character shading: lit diffuse mixed with flat colour, reads like a cel character in a 3D world"""
    key_ = ("toon", name)
    if key_ in _M: return _M[key_]
    m, nt = _new(name); nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    d = nt.nodes.new("ShaderNodeBsdfPrincipled"); d.inputs["Base Color"].default_value = color; d.inputs["Roughness"].default_value = rough
    try: d.inputs["Specular IOR Level"].default_value = 0.25
    except Exception: pass
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = color; e.inputs[1].default_value = 0.95
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = flat
    nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    _M[key_] = m
    return m

def pbr(name, color, rough=0.5, metal=0.0, bump=0.0, bump_scale=30.0, rough_var=0.15, spec=0.5, coat=0.0, cache=True):
    key_ = ("pbr", name)
    if cache and key_ in _M: return _M[key_]
    m, nt = _new(name)
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color; p.inputs["Metallic"].default_value = metal
    try: p.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    if coat:
        try: p.inputs["Coat Weight"].default_value = coat
        except Exception: pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = bump_scale; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = rough - rough_var; mr.inputs[4].default_value = rough + rough_var
    nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    if bump:
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.02
        nt.links.new(nz.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    if cache: _M[key_] = m
    return m

def haze_mix(nt, color_socket_out, haze_col, near, far, maxf=0.85):
    """mix a colour output towards haze colour by camera distance (aerial perspective)"""
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = near; mr.inputs[2].default_value = far
    mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = maxf
    nt.links.new(cam.outputs["View Distance"], mr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.name = "haze"
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(color_socket_out, mx.inputs[6])
    mx.inputs[7].default_value = haze_col
    return mx.outputs[2], mx

def rock(name, cols, strata=6.0, scale=1.2, bump=0.6, rough=0.85, haze=None, coords="Object", cache=True):
    """procedural layered stone: noise-warped horizontal strata + cracks bump. cols: list of 3-4 colours dark..light"""
    key_ = ("rock", name)
    if cache and key_ in _M: return _M[key_]
    m, nt = _new(name)
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    warp = nt.nodes.new("ShaderNodeTexNoise"); warp.inputs["Scale"].default_value = scale; warp.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs[coords], warp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs[coords], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.6
    nt.links.new(warp.outputs["Fac"], add.inputs[0]); nt.links.new(sep.outputs["Z"], add.inputs[2])
    band = nt.nodes.new("ShaderNodeMath"); band.operation = "MULTIPLY"; band.inputs[1].default_value = strata
    nt.links.new(add.outputs[0], band.inputs[0])
    fr_ = nt.nodes.new("ShaderNodeMath"); fr_.operation = "FRACT"; nt.links.new(band.outputs[0], fr_.inputs[0])
    # second noise to break the bands
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale * 6; n2.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs[coords], n2.inputs["Vector"])
    mixf = nt.nodes.new("ShaderNodeMix"); mixf.data_type = "FLOAT"; mixf.inputs[0].default_value = 0.35
    nt.links.new(fr_.outputs[0], mixf.inputs[2]); nt.links.new(n2.outputs["Fac"], mixf.inputs[3])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = cols[0]; els[1].position = 1.0; els[1].color = cols[-1]
    for i, c in enumerate(cols[1:-1]):
        e = els.new((i + 1) / (len(cols) - 1)); e.color = c
    nt.links.new(mixf.outputs[0], ramp.inputs[0])
    col_out = ramp.outputs[0]
    if haze: col_out, _ = haze_mix(nt, col_out, *haze)
    nt.links.new(col_out, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    try: p.inputs["Specular IOR Level"].default_value = 0.3
    except Exception: pass
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = scale * 9
    nt.links.new(tc.outputs[coords], vor.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMath"); cr.operation = "MULTIPLY_ADD"; cr.inputs[1].default_value = 1.0
    nt.links.new(vor.outputs["Distance"], cr.inputs[0]); nt.links.new(n2.outputs["Fac"], cr.inputs[2])
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.05
    nt.links.new(cr.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    if cache: _M[key_] = m
    return m

def set_emit(m, strength=None, color=None, t=None):
    e = m.node_tree.nodes.get("E") or next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    if strength is not None:
        e.inputs[1].default_value = strength
        if t is not None: e.inputs[1].keyframe_insert("default_value", frame=fr(t))
    if color is not None:
        e.inputs[0].default_value = color
        if t is not None: e.inputs[0].keyframe_insert("default_value", frame=fr(t))

def glow(name, r, color, strength, loc=(0, 0, 0), parent=None):
    """soft additive glow sphere (transparent edges)"""
    m, nt = _new(name + "G"); nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    nt.links.new(inv.outputs[0], pw.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission"); e.name = "E"; e.inputs[0].default_value = color; e.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = sphere(name, r, m, parent, loc, seg=32, ring=16)
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
    return ob

def outline_mat():
    if "OUTLINE" in bpy.data.materials: return bpy.data.materials["OUTLINE"]
    m, nt = _new("OUTLINE"); m.name = "OUTLINE"; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); geo = nt.nodes.new("ShaderNodeNewGeometry"); lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], inv.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.008, 0.006, 0.01, 1); em.inputs[1].default_value = 1
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m

# ------------------------------------------------------------------ geometry helpers
def link(ob, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent is not None: ob.parent = parent
    return ob

def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.empty_display_size = 0.1; e.rotation_mode = "XYZ"
    return link(e, parent, coll)

def mesh_ob(name, bm, m, parent=None, loc=(0, 0, 0), smooth=True, coll=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_mode = "XYZ"
    if m is not None: me.materials.append(m)
    return link(ob, parent, coll)

def sphere(name, r, m, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=32, ring=16, outline=0.0, coll=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    ob = mesh_ob(name, bm, m, parent, loc, coll=coll); ob.scale = scale
    if outline: add_outline(ob, outline)
    return ob

def ico(name, r, m, sub=2, parent=None, loc=(0, 0, 0), coll=None, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    return mesh_ob(name, bm, m, parent, loc, smooth=smooth, coll=coll)

def cyl(name, r, depth, m, parent=None, loc=(0, 0, 0), seg=24, r2=None, rot=(0, 0, 0), smooth=True, coll=None, split=50):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    ob = mesh_ob(name, bm, m, parent, loc, smooth=smooth, coll=coll); ob.rotation_euler = rot
    if smooth:
        md = ob.modifiers.new("ew", "EDGE_SPLIT"); md.split_angle = math.radians(split)
    return ob

def capsule(name, r, length, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), outline=0.0, seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + (seg // 2) % 2, radius=r)
    for v in bm.verts:
        v.co.z += length / 2 if v.co.z > 1e-6 else (-length / 2 if v.co.z < -1e-6 else 0)
    ob = mesh_ob(name, bm, m, parent, loc); ob.rotation_euler = rot
    if outline: add_outline(ob, outline)
    return ob

def box(name, size, m, parent=None, loc=(0, 0, 0), bevel=0.0, rot=(0, 0, 0), seg=3, coll=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = mesh_ob(name, bm, m, parent, loc, smooth=bevel > 0, coll=coll); ob.rotation_euler = rot
    if bevel:
        b = ob.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
    return ob

def torus(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, rseg=12, arc=2 * math.pi, coll=None):
    bm = bmesh.new(); rows = []
    closed = arc >= 2 * math.pi - 1e-6
    n = seg if closed else seg + 1
    for i in range(n):
        a = arc * i / seg; row = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(seg):
        i2 = (i + 1) % n if closed else i + 1
        for j in range(rseg):
            bm.faces.new((rows[i][j], rows[i2][j], rows[i2][(j + 1) % rseg], rows[i][(j + 1) % rseg]))
    ob = mesh_ob(name, bm, m, parent, loc, coll=coll); ob.rotation_euler = rot
    return ob

def add_outline(ob, thick=0.03):
    om = outline_mat(); ob.data.materials.append(om)
    s = ob.modifiers.new("outline", "SOLIDIFY")
    s.thickness = thick; s.offset = 1.0; s.use_flip_normals = True; s.material_offset = len(ob.data.materials) - 1; s.use_rim = False
    return ob

def tube(name, pts, r, m, parent=None, res=3, smooth_pts=True, coll=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    if smooth_pts:
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
        for bp, c in zip(sp.bezier_points, pts):
            bp.co = c; bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.resolution_u = 8
    else:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new(name, cu); cu.materials.append(m)
    return link(ob, parent, coll)

def text(name, s, size, m, parent=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), extrude=0.01, align="CENTER", coll=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu); cu.materials.append(m); ob.location = loc; ob.rotation_euler = rot
    return link(ob, parent, coll)

def collection(name, hide=True):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    if hide:
        c.hide_render = True; c.hide_viewport = True
    return c

# ------------------------------------------------------------------ terrain + rocks + scatter
def grid_mesh(name, sx, sy, nx, ny, height, m, loc=(0, 0, 0), mask=None, coll=None):
    """heightfield mesh. height(x, y) -> z ; mask(x, y) -> scatter density 0..1 stored as attribute 'mask'"""
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = (i / nx - 0.5) * sx; y = (j / ny - 0.5) * sy
            row.append(bm.verts.new((x, y, height(x, y))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    ob = mesh_ob(name, bm, m, None, loc, coll=coll)
    if mask is not None:
        at = ob.data.attributes.new("mask", "FLOAT", "POINT")
        for k, v in enumerate(ob.data.vertices):
            at.data[k].value = mask(v.co.x, v.co.y)
    return ob

def rock_mesh(name, r, m, seed, sub=3, flat=0.7, rough=0.35, coll=None, loc=(0, 0, 0), parent=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    off = Vector((seed * 7.1, seed * 3.3, seed * 1.7))
    for v in bm.verts:
        d = v.co.normalized()
        n1 = noise.noise(d * 1.3 + off); n2 = noise.noise(d * 3.5 + off * 2)
        k = 1 + rough * n1 + rough * 0.35 * n2
        # facet-y chisel
        k += 0.12 * rough * abs(noise.noise(d * 7 + off))
        v.co = d * r * k
        v.co.z *= flat
    ob = mesh_ob(name, bm, m, parent, loc, coll=coll)
    return ob

def scatter(target, inst_coll, density, smin, smax, seed=0, use_mask=True, zrot_only=False, align=False, name="scatter"):
    """geometry-nodes scatter of collection instances on a mesh surface (instancing, not copies)"""
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; L = ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    dist.inputs["Seed"].default_value = seed
    L.new(gi.outputs[0], dist.inputs["Mesh"])
    if use_mask:
        na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = "mask"
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = density
        L.new(na.outputs["Attribute"], mul.inputs[0]); L.new(mul.outputs[0], dist.inputs["Density"])
    else:
        dist.inputs["Density"].default_value = density
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = inst_coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    iop = N.new("GeometryNodeInstanceOnPoints"); iop.inputs["Pick Instance"].default_value = True
    ri = N.new("FunctionNodeRandomValue"); ri.data_type = "INT"
    ri.inputs["Min"].default_value = 0; ri.inputs["Max"].default_value = 1000; ri.inputs["Seed"].default_value = seed + 3
    L.new(ri.outputs[0], iop.inputs["Instance Index"])
    rr = N.new("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"
    rr.inputs["Min"].default_value = (0, 0, 0)
    rr.inputs["Max"].default_value = (0.15, 0.15, 6.28) if zrot_only else (6.28, 6.28, 6.28)
    rr.inputs["Seed"].default_value = seed + 7
    if align: L.new(dist.outputs["Rotation"], iop.inputs["Rotation"])
    else: L.new(rr.outputs[0], iop.inputs["Rotation"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; rs.inputs["Seed"].default_value = seed + 11
    rs.inputs["Min"].default_value = 0.0; rs.inputs["Max"].default_value = 1.0
    sq = N.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.2
    L.new(rs.outputs[0], sq.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = smin; mr.inputs[4].default_value = smax
    L.new(sq.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], iop.inputs["Scale"])
    L.new(dist.outputs["Points"], iop.inputs["Points"]); L.new(ci.outputs[0], iop.inputs["Instance"])
    j = N.new("GeometryNodeJoinGeometry")
    L.new(gi.outputs[0], j.inputs[0]); L.new(iop.outputs[0], j.inputs[0])
    L.new(j.outputs[0], go.inputs[0])
    md = target.modifiers.new(name, "NODES"); md.node_group = ng
    return md

# ------------------------------------------------------------------ camera rig
class Cam:
    def __init__(self, lens=24):
        cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
        cd.clip_start = 0.02; cd.clip_end = 5000
        self.ob = link(bpy.data.objects.new("cam", cd))
        self.tg = empty("camTarget")
        self.focus = empty("camFocus")
        c = self.ob.constraints.new("TRACK_TO"); c.target = self.tg; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
        cd.dof.use_dof = True; cd.dof.focus_object = self.focus; cd.dof.aperture_fstop = 8.0
        bpy.context.scene.camera = self.ob
        self.roll = empty("camRoll")  # unused placeholder

    def k(self, t, pos, tgt, lens=None, focus=None, fstop=None, constant=False):
        key(self.ob, "location", t, Vector(pos), constant=constant)
        key(self.tg, "location", t, Vector(tgt), constant=constant)
        key(self.focus, "location", t, Vector(focus if focus is not None else tgt), constant=constant)
        if lens is not None: key(self.ob.data, "lens", t, lens, constant=constant)
        if fstop is not None: key(self.ob.data.dof, "aperture_fstop", t, fstop, constant=constant)

    def shot(self, t0, t1, keys_, lens=None, fstop=6.0):
        """keys_: list of (u in 0..1, pos, tgt, [lens], [focus]). Holds cut at both ends (constant before next shot)."""
        for i, kk in enumerate(keys_):
            u, pos, tgt = kk[0], kk[1], kk[2]
            ln = kk[3] if len(kk) > 3 and kk[3] else lens
            fo = kk[4] if len(kk) > 4 else None
            t = lerp(t0, t1 - 1.0 / FPS, u)
            self.k(t, pos, tgt, ln, fo, fstop, constant=(i == 0))

# ------------------------------------------------------------------ world helpers
def sky_world(elev_deg=6.0, rot_deg=0.0, strength=1.0, stars=0.0, air=1.0, dust=1.0):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.name = "Sky"; sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(elev_deg); sky.sun_rotation = math.radians(rot_deg); sky.sun_disc = False
    sky.air_density = air; sky.aerosol_density = dust
    bg = nt.nodes.new("ShaderNodeBackground"); bg.name = "BG"; bg.inputs[1].default_value = strength
    # star layer (camera rays only)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB"); rmp.color_ramp.elements[0].color = (1, 1, 1, 1); rmp.color_ramp.elements[1].position = 0.04
    rmp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vor.outputs["Distance"], rmp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vor.outputs["Color"], sep.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 5
    nt.links.new(sep.outputs[0], pw.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; nt.links.new(rmp.outputs[0], st.inputs[0]); nt.links.new(pw.outputs[0], st.inputs[1])
    # stars only above horizon, stronger higher up
    sepn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sepn.inputs[0])
    hz = nt.nodes.new("ShaderNodeMapRange"); hz.inputs[1].default_value = 0.0; hz.inputs[2].default_value = 0.35
    nt.links.new(sepn.outputs["Z"], hz.inputs[0])
    st2 = nt.nodes.new("ShaderNodeMath"); st2.operation = "MULTIPLY"; nt.links.new(st.outputs[0], st2.inputs[0]); nt.links.new(hz.outputs[0], st2.inputs[1])
    sv = nt.nodes.new("ShaderNodeValue"); sv.name = "StarAmt"; sv.outputs[0].default_value = stars
    st3 = nt.nodes.new("ShaderNodeMath"); st3.operation = "MULTIPLY"; nt.links.new(st2.outputs[0], st3.inputs[0]); nt.links.new(sv.outputs[0], st3.inputs[1])
    lp = nt.nodes.new("ShaderNodeLightPath")
    st4 = nt.nodes.new("ShaderNodeMath"); st4.operation = "MULTIPLY"; nt.links.new(st3.outputs[0], st4.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"], st4.inputs[1])
    starbg = nt.nodes.new("ShaderNodeEmission"); nt.links.new(st4.outputs[0], starbg.inputs[1])
    nt.links.new(sky.outputs[0], bg.inputs[0])
    # camera sees the sky at `strength`; lighting uses a fraction so the sun lamp keeps crisp shadows
    lmix = nt.nodes.new("ShaderNodeMath"); lmix.operation = "MULTIPLY_ADD"
    nt.links.new(lp.outputs["Is Camera Ray"], lmix.inputs[0]); lmix.inputs[1].default_value = 1.0 - 0.22; lmix.inputs[2].default_value = 0.22
    sv2 = nt.nodes.new("ShaderNodeValue"); sv2.name = "SkyStr"; sv2.outputs[0].default_value = strength
    lm2 = nt.nodes.new("ShaderNodeMath"); lm2.operation = "MULTIPLY"; nt.links.new(lmix.outputs[0], lm2.inputs[0]); nt.links.new(sv2.outputs[0], lm2.inputs[1])
    nt.links.new(lm2.outputs[0], bg.inputs[1])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(bg.outputs[0], add.inputs[0]); nt.links.new(starbg.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    return w

def space_world(strength=1.0, neb=(0.05, 0.03, 0.09), stars=1.0):
    w = bpy.data.worlds.new("space"); bpy.context.scene.world = w
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); bg.name = "BG"
    tc = nt.nodes.new("ShaderNodeTexCoord"); lp = nt.nodes.new("ShaderNodeLightPath")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 380
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB"); rmp.color_ramp.elements[0].color = (1, 1, 1, 1); rmp.color_ramp.elements[1].position = 0.045
    rmp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vor.outputs["Distance"], rmp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vor.outputs["Color"], sep.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 4
    nt.links.new(sep.outputs[0], pw.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; nt.links.new(rmp.outputs[0], st.inputs[0]); nt.links.new(pw.outputs[0], st.inputs[1])
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = 6 * stars; nt.links.new(st.outputs[0], sm.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 7
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.42; nr.color_ramp.elements[0].color = (0.004, 0.005, 0.012, 1)
    nr.color_ramp.elements[1].position = 0.8; nr.color_ramp.elements[1].color = (*neb, 1)
    nt.links.new(nz.outputs["Fac"], nr.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3): nt.links.new(sm.outputs[0], comb.inputs[i])
    ad = nt.nodes.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1
    nt.links.new(nr.outputs[0], ad.inputs[6]); nt.links.new(comb.outputs[0], ad.inputs[7])
    mc = nt.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"; nt.links.new(lp.outputs["Is Camera Ray"], mc.inputs[0])
    mc.inputs[6].default_value = (0.01, 0.012, 0.025, 1); nt.links.new(ad.outputs[2], mc.inputs[7])
    nt.links.new(mc.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w

def light(kind, loc, energy, color=(1, 1, 1), size=1.0, target=None, rot=None, name="L"):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    elif kind == "SUN": ld.angle = math.radians(size)
    else: ld.shadow_soft_size = size
    ob = link(bpy.data.objects.new(name, ld)); ob.location = loc
    if target is not None:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot is not None: ob.rotation_euler = rot
    return ob

def sun_dir_rot(elev_deg, rot_deg):
    """rotation for a SUN lamp so it shines FROM the sky-sun direction"""
    e = math.radians(elev_deg); r = math.radians(rot_deg)
    d = Vector((math.cos(e) * math.sin(r), math.cos(e) * math.cos(r), math.sin(e)))  # direction to sun (approx sky convention)
    return (-d).to_track_quat("-Z", "Y").to_euler(), d

def finalize():
    """smooth all non-constant keys: auto-clamped Bezier handles"""
    for idb in all_anim_ids():
        for fc in fcurves_of(idb):
            for kp in fc.keyframe_points:
                if kp.interpolation not in ("CONSTANT", "LINEAR"):
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()

# ------------------------------------------------------------------ v3 additions
def paper_mat(name="paper", layers_node=False):
    """white paper with fibres; optional fine layer stripes along object Z (keyable 'Layers' value)"""
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = nt.nodes.new("ShaderNodeValToRGB"); base.color_ramp.elements[0].color = hexc(0xe9e4d8); base.color_ramp.elements[1].color = hexc(0xfbf8f0)
    nt.links.new(nz.outputs["Fac"], base.inputs[0])
    col = base.outputs[0]
    if layers_node:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        lv = nt.nodes.new("ShaderNodeValue"); lv.name = "Layers"; lv.outputs[0].default_value = 1.0
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt.links.new(sep.outputs["Z"], mul.inputs[0]); nt.links.new(lv.outputs[0], mul.inputs[1])
        frc = nt.nodes.new("ShaderNodeMath"); frc.operation = "FRACT"; nt.links.new(mul.outputs[0], frc.inputs[0])
        ln = nt.nodes.new("ShaderNodeMapRange"); ln.inputs[1].default_value = 0.0; ln.inputs[2].default_value = 0.18; ln.inputs[3].default_value = 0.55; ln.inputs[4].default_value = 1.0
        nt.links.new(frc.outputs[0], ln.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
        nt.links.new(col, mix.inputs[6]); nt.links.new(ln.outputs[0], mix.inputs[7])
        col = mix.outputs[2]
    nt.links.new(col, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.85
    try: p.inputs["Subsurface Weight"].default_value = 0.05
    except Exception: pass
    return m

def tag(name, label, size, loc, cam_ob, fill=0xffd23f, ink=0x16121c, parent=None, pad=0.35):
    """a physical yellow label plate that always faces the camera (numbers live in the world)"""
    root = empty(name, loc, parent)
    c = root.constraints.new("TRACK_TO"); c.target = cam_ob; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    import bpy as _b
    tx = text(name + "_t", label, size, emis(name + "_tm", hexc(ink), 1.0), root, loc=(0, 0, 0.02 * size), rot=(0, 0, 0), extrude=0.0)
    _b.context.view_layer.update()
    w = max(0.5, len(label) * 0.62) * size + pad * size * 2
    plate = box(name + "_p", (w, size * 1.55, size * 0.12), toon(name + "_pm", hexc(fill), 0.75, 0.5), root, loc=(0, 0, -0.05 * size), bevel=size * 0.05)
    add_outline(plate, size * 0.04)
    return root

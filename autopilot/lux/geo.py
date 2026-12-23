"""spherical-triangle helper (peels, shells, globe slices)"""
import bmesh
from mathutils import Vector
from core import *

def sph_tri(name, R, A, B, Cc, m, n=14, parent=None, loc=(0, 0, 0), thick=0.0):
    """spherical triangle (great-circle edges) on a sphere of radius R around the object origin; A,B,C directions"""
    A, B, Cc = Vector(A).normalized(), Vector(B).normalized(), Vector(Cc).normalized()
    bm = bmesh.new(); idx = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            p = (A * i + B * j + Cc * k) / n
            idx[(i, j)] = bm.verts.new(p.normalized() * R)
    for i in range(n):
        for j in range(n - i):
            bm.faces.new((idx[(i, j)], idx[(i + 1, j)], idx[(i, j + 1)]))
            if i + j < n - 1: bm.faces.new((idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median()) < 0: bmesh.ops.reverse_faces(bm, faces=[f])
    ob = mesh_ob(name, bm, m, parent, loc)
    if thick:
        s = ob.modifiers.new("th", "SOLIDIFY"); s.thickness = thick; s.offset = -1.0
    return ob



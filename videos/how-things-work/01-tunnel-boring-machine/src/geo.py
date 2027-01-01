"""Mesh + material helpers. X is the tunnel axis (+X = direction of travel), Z up, metres."""
import math, random
import bpy, bmesh
from mathutils import Vector as V, Matrix as M, noise

TAU = math.tau
R = math.radians
SCROLL = []          # value nodes that slide the ground texture past the machine


# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]

def _noise(nt, scale, detail=4, vec=None, rough=0.6):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if vec: nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0]

def _ramp(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops):
        el.position = p; el.color = (*c, 1) if len(c) == 3 else c
    nt.links.new(src, r.inputs[0]); return r.outputs[0]

def _bump(nt, p, h, strength, dist):
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    nt.links.new(h, b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])

def _coord(nt):
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

def g(v): return (v, v, v)

def paint(name, col, rough=0.38, wear=0.5, dirt=(0.10, 0.07, 0.045)):
    """Industrial paint: grime in patches, bare-metal chips, slight orange-peel."""
    m, nt, p = _nodes(name); c = _coord(nt)
    n1 = _noise(nt, 1.3, 6, c, 0.7); n2 = _noise(nt, 9, 5, c, 0.7)
    d = tuple(a * 0.45 + b * 0.55 for a, b in zip(col, dirt))
    grime = _ramp(nt, n1, [(0.45, col), (0.45 + 0.35 / max(wear, .05) * .5, d)])
    nt.links.new(grime, p.inputs["Base Color"])
    chip = _ramp(nt, n2, [(0.70 - 0.06 * wear, g(0)), (0.72, g(0.9))]) if wear > .3 else None
    if chip: nt.links.new(chip, p.inputs["Metallic"])
    nt.links.new(_ramp(nt, n2, [(0.3, g(rough)), (0.75, g(rough + 0.25))]), p.inputs["Roughness"])
    _bump(nt, p, n2, 0.12, 0.01)
    return m

def steel(name, col=(0.55, 0.56, 0.58), rough=0.3, rust=0.0):
    m, nt, p = _nodes(name); c = _coord(nt)
    n = _noise(nt, 6, 6, c, 0.7)
    p.inputs["Metallic"].default_value = 1
    if rust:
        nt.links.new(_ramp(nt, n, [(0.62 - rust * .25, col), (0.75, (0.16, 0.07, 0.035))]), p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value = (*col, 1)
    nt.links.new(_ramp(nt, n, [(0.3, g(rough)), (0.7, g(min(1, rough + 0.22)))]), p.inputs["Roughness"])
    _bump(nt, p, n, 0.08, 0.01)
    return m

def concrete(name="concrete", col=(0.47, 0.46, 0.44)):
    m, nt, p = _nodes(name); c = _coord(nt)
    a = _noise(nt, 1.1, 8, c, 0.65); b = _noise(nt, 30, 3, c, 0.7)
    dk = tuple(x * 0.62 for x in col)
    nt.links.new(_ramp(nt, a, [(0.35, dk), (0.62, col)]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.78
    _bump(nt, p, b, 0.25, 0.01)
    return m

def soil(name, top=(0.20, 0.115, 0.06), low=(0.085, 0.07, 0.062), wet=0.0, scroll=True, strata=True, stones=True):
    """Layered ground. The texture can slide along X so the machine appears to advance."""
    m, nt, p = _nodes(name); c = _coord(nt)
    mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "ADD"
    nt.links.new(c, mp.inputs[0])
    if scroll:
        comb = nt.nodes.new("ShaderNodeCombineXYZ"); v = nt.nodes.new("ShaderNodeValue")
        nt.links.new(v.outputs[0], comb.inputs[0]); nt.links.new(comb.outputs[0], mp.inputs[1]); SCROLL.append(v)
    vec = mp.outputs[0]
    a = _noise(nt, 0.9, 8, vec, 0.68); b = _noise(nt, 5.5, 8, vec, 0.72)
    fac = a
    if strata:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vec, sep.inputs[0])
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"
        nt.links.new(sep.outputs[2], k.inputs[0]); k.inputs[1].default_value = 0.055; nt.links.new(a, k.inputs[2])
        fac = k.outputs[0]
    mid = tuple((x + y) / 2 * 1.15 for x, y in zip(top, low))
    colr = _ramp(nt, fac, [(0.12, low), (0.38, tuple(x * 1.35 for x in low)), (0.62, mid), (0.95, top)])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.75
    nt.links.new(colr, mx.inputs[6]); nt.links.new(_ramp(nt, b, [(0.3, g(0.35)), (0.7, g(1.3))]), mx.inputs[7])
    out = mx.outputs[2]; h = b
    if stones:
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.9
        nt.links.new(vec, vo.inputs["Vector"])
        mask = _ramp(nt, vo.outputs["Distance"], [(0.13, g(1)), (0.17, g(0))])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
        nt.links.new(mask, m2.inputs[0]); nt.links.new(out, m2.inputs[6]); m2.inputs[7].default_value = (0.135, 0.112, 0.092, 1)
        out = m2.outputs[2]
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"
        nt.links.new(mask, ad.inputs[0]); ad.inputs[1].default_value = 0.5; nt.links.new(b, ad.inputs[2]); h = ad.outputs[0]
    nt.links.new(out, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9 - 0.55 * wet
    _bump(nt, p, h, 0.7, 0.12)
    return m

def glow(name, col, strength):
    m, nt, p = _nodes(name)
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = strength
    return m

def plain(name, col, rough=0.5, metal=0.0):
    m, nt, p = _nodes(name); p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    return m

def ghost(name, col, alpha=0.12):
    """See-through shell: nearly clear face-on, tinted at grazing angles."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent")
    e = nt.nodes.new("ShaderNodeBsdfPrincipled"); e.inputs["Base Color"].default_value = (*col, 1)
    e.inputs["Roughness"].default_value = 0.15
    e.inputs["Emission Color"].default_value = (*col, 1); e.inputs["Emission Strength"].default_value = 0.25
    w = nt.nodes.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.35
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = 0.5; k.inputs[2].default_value = alpha
    nt.links.new(w.outputs["Facing"], k.inputs[0]); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(k.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0]); return m


# ------------------------------------------------------------------ meshes
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.parent = parent; return e

class Part:
    """Accumulates primitives into one mesh object with several materials."""
    def __init__(s, name): s.name = name; s.bm = bmesh.new(); s.mats = []
    def _mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def _paint(s, before, mat):
        i = s._mi(mat)
        for f in s.bm.faces:
            if f.index == -1 or f not in before: f.material_index = i
    def _merge(s, tmp, mat):
        i = s._mi(mat)
        for f in tmp.faces: f.material_index = i; f.smooth = True
        me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s, c, size, mat, rot=None, bev=0.02):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        bmesh.ops.scale(t, vec=size, verts=t.verts)
        b = min(bev, min(size) * 0.3)
        if b > 0.002: bmesh.ops.bevel(t, geom=t.edges[:], offset=b, segments=2, profile=0.5, affect="EDGES")
        m = M.Translation(c) @ (rot.to_4x4() if rot else M())
        bmesh.ops.transform(t, matrix=m, verts=t.verts); s._merge(t, mat); return s
    def cyl(s, a, b, r, mat, r2=None, seg=24, bev=0.0):
        a, b = V(a), V(b); d = b - a; t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        if bev:
            ed = [e for e in t.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
            bmesh.ops.bevel(t, geom=ed, offset=bev, segments=2, profile=0.5, affect="EDGES")
        q = V((0, 0, 1)).rotation_difference(d)
        bmesh.ops.transform(t, matrix=M.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=t.verts)
        s._merge(t, mat); return s
    def sph(s, c, r, mat, sub=2, scale=(1, 1, 1), jitter=0, seed=0):
        t = bmesh.new(); bmesh.ops.create_icosphere(t, subdivisions=sub, radius=r)
        for v in t.verts:
            if jitter: v.co *= 1 + jitter * noise.noise(v.co / r * 1.3 + V((seed * 7.1, seed, 0)))
            v.co = V((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + V(c)
        s._merge(t, mat); return s
    def sector(s, r0, r1, a0, a1, x0, x1, mat, n=None, bev=0.0):
        """Ring wedge about X. Angles in degrees: 0 = +Y, 90 = up, 180 = -Y (camera side)."""
        full = abs(a1 - a0) >= 359.99
        n = n or max(3, int(abs(a1 - a0) / 5)); t = bmesh.new(); rows = []
        for i in range(n if full else n + 1):
            a = R(a0 + (a1 - a0) * i / n); cy, cz = math.cos(a), math.sin(a)
            rows.append([t.verts.new((x, r * cy, r * cz)) for x, r in ((x0, r0), (x0, r1), (x1, r1), (x1, r0))])
        cnt = len(rows)
        for i in range(cnt if full else cnt - 1):
            p, q = rows[i], rows[(i + 1) % cnt]
            for j in range(4): t.faces.new((p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]))
        if not full: t.faces.new(rows[0][::-1]); t.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        if bev:
            ed = [e for e in t.edges if e.calc_face_angle(0) > 1.0]
            bmesh.ops.bevel(t, geom=ed, offset=bev, segments=2, profile=0.5, affect="EDGES")
        s._merge(t, mat); return s
    def tube(s, pts, r, mat, seg=10):
        pts = [V(p) for p in pts]
        for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, mat, seg=seg)
        for p in pts[1:-1]: s.sph(p, r, mat, 2)
        return s
    def verts(s, vs, fs, mat):
        t = bmesh.new(); q = [t.verts.new(v) for v in vs]
        for f in fs: t.faces.new([q[i] for i in f])
        s._merge(t, mat); return s
    def done(s, parent=None, angle=35, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        me.set_sharp_from_angle(angle=R(angle))
        o = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(o)
        o.parent = parent; o.location = loc; return o

def rx(deg): return M.Rotation(R(deg), 3, "X")
def polar(r, deg, x=0): return V((x, r * math.cos(R(deg)), r * math.sin(R(deg))))

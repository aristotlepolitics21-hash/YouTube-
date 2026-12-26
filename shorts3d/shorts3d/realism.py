"""Realistic figures for the history shots, assembled from CC0 sources and cached as a .blend.

Soldiers come from Blender's realistic human base mesh, posed, dressed in cloth built around the posed
body, and armed. The horse and the elephant start from Poly Haven scans. Everything faces +Y, stands on
z = 0 and is in metres."""

from __future__ import annotations

import json
import math
import random
import urllib.request
from pathlib import Path

import bmesh
import bpy
import mathutils
import numpy as np

from . import rig as rigmod

V = mathutils.Vector
M = mathutils.Matrix
R = math.radians
CACHE = Path("~/.cache/shorts3d").expanduser()
PH = CACHE / "ph"
VERSION = "v4"


# ------------------------------------------------------------------ assets
def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "shorts3d"}), timeout=120).read()


def _save(url, dest):
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(_get(url))
    return dest


def texture(asset, kind, res="1k"):
    """A Poly Haven (CC0) texture map: kind is Diffuse, nor_gl or Rough."""
    dest = PH / asset / f"{kind}.jpg"
    if not dest.exists():
        _save(json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))[kind][res]["jpg"]["url"], dest)
    return str(dest)


def model(asset):
    dest = PH / asset / f"{asset}.gltf"
    if not dest.exists():
        d = json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))["gltf"]["1k"]["gltf"]
        for k, v in d["include"].items():
            _save(v["url"], PH / asset / k)
        _save(d["url"], dest)
    return str(dest)


def hdri(asset):
    return str(_save(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/{asset}_2k.hdr", PH / "hdri" / f"{asset}.hdr"))


# --------------------------------------------------------------- materials
DYE = 0.0      # extra depth of dye, so that dark reds do not wash out to pink
VARY = 1.0     # how much the dye differs from one object to the next; lower it for uniforms and masonry


def pbr(name, asset, scale=1.0, tint=None, tint_mix=0.0, rough_add=0.0, metallic=0.0, bump=1.0, generated=False,
        res="1k", bright=1.0):
    """Box-projected photo texture, optionally dyed: the dye keeps the weave's light and dark."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    p = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    l.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, data):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(texture(asset, kind, res), check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        t.projection, t.projection_blend = "BOX", 0.3
        l.new(mp.outputs[0], t.inputs["Vector"])
        return t.outputs["Color"]
    col = img("Diffuse", False)
    if tint:
        bw = n.new("ShaderNodeRGBToBW")
        l.new(col, bw.inputs[0])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.02, 0.35
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.45, 1.35
        l.new(bw.outputs[0], mr.inputs["Value"])
        dye = n.new("ShaderNodeVectorMath")
        dye.operation = "SCALE"
        dye.inputs[0].default_value = tint
        inf = n.new("ShaderNodeObjectInfo")  # every man's cloth is dyed a little differently
        hs = n.new("ShaderNodeHueSaturation")
        for sock, lo, hi in (("Hue", 0.475, 0.525), ("Value", 0.55, 1.25), ("Saturation", 0.6, 1.05)):
            mid = {"Hue": 0.5, "Value": 0.95, "Saturation": 0.95}[sock]
            lo, hi = mid + (lo - mid) * VARY, mid + (hi - mid) * VARY
            q = n.new("ShaderNodeMapRange")
            q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = lo, hi
            fr = n.new("ShaderNodeMath")
            fr.operation = "FRACT"
            k = n.new("ShaderNodeMath")
            k.operation = "MULTIPLY"
            k.inputs[1].default_value = {"Hue": 7.13, "Value": 1.0, "Saturation": 3.77}[sock]
            l.new(inf.outputs["Random"], k.inputs[0])
            l.new(k.outputs[0], fr.inputs[0])
            l.new(fr.outputs[0], q.inputs["Value"])
            l.new(q.outputs[0], hs.inputs[sock])
        l.new(mr.outputs[0], dye.inputs["Scale"])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = min(1, tint_mix + DYE)
        l.new(col, mix.inputs[6])
        l.new(dye.outputs[0], hs.inputs["Color"])
        l.new(hs.outputs[0], mix.inputs[7])
        col = mix.outputs[2]
    if bright != 1.0:
        b = n.new("ShaderNodeVectorMath")
        b.operation = "SCALE"
        b.inputs["Scale"].default_value = bright
        l.new(col, b.inputs[0])
        col = b.outputs[0]
    l.new(col, p.inputs["Base Color"])
    ra = n.new("ShaderNodeMath")
    ra.inputs[1].default_value = rough_add
    l.new(img("Rough", True), ra.inputs[0])
    l.new(ra.outputs[0], p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = metallic
    nm = n.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = bump
    l.new(img("nor_gl", True), nm.inputs["Color"])
    l.new(nm.outputs[0], p.inputs["Normal"])
    return m


def noisy(name, c1, c2, scale=6.0, rough=0.6, metal=0.0, bump=0.3, detail=6, fine=None, sss=0.0, stretch=None):
    """Procedural two-tone surface with matching bump; `fine` adds a second, smaller bump scale."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    p = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    ns = n.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = scale, detail
    if stretch:  # wood grain: noise drawn out along one axis
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        l.new(mp.outputs[0], ns.inputs["Vector"])
    else:
        l.new(tc.outputs["Object"], ns.inputs["Vector"])
    rp = n.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.65
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    l.new(ns.outputs["Fac"], rp.inputs[0])
    l.new(rp.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = (0.02, 0.008, 0.004)
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.02
    l.new(ns.outputs["Fac"], b.inputs["Height"])
    if fine:
        v = n.new("ShaderNodeTexVoronoi")
        v.feature = "DISTANCE_TO_EDGE"
        v.inputs["Scale"].default_value = fine
        l.new(tc.outputs["Object"], v.inputs["Vector"])
        cl = n.new("ShaderNodeMath")
        cl.operation = "MINIMUM"
        cl.inputs[1].default_value = 0.12
        l.new(v.outputs["Distance"], cl.inputs[0])
        b2 = n.new("ShaderNodeBump")
        b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = 0.6, 0.05
        l.new(cl.outputs[0], b2.inputs["Height"])
        l.new(b.outputs[0], b2.inputs["Normal"])
        b = b2
    l.new(b.outputs[0], p.inputs["Normal"])
    return m


def mail(name="mail"):
    """Fine iron mail: staggered rows of small rings from a brick pattern."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 0.9, 0.42
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    at = n.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    l.new(sep.outputs["X"], at.inputs[0])
    l.new(sep.outputs["Y"], at.inputs[1])
    sc = n.new("ShaderNodeMath")
    sc.operation = "MULTIPLY"
    sc.inputs[1].default_value = 0.17
    l.new(at.outputs[0], sc.inputs[0])
    co = n.new("ShaderNodeCombineXYZ")
    l.new(sc.outputs[0], co.inputs["X"])
    l.new(sep.outputs["Z"], co.inputs["Y"])
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 0.0105, 0.0095
    br.inputs["Mortar Size"].default_value, br.inputs["Mortar Smooth"].default_value = 0.0024, 0.9
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (0.36, 0.35, 0.34, 1), (0.16, 0.155, 0.15, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.025, 0.02, 1)
    l.new(co.outputs[0], br.inputs["Vector"])
    l.new(br.outputs["Color"], p.inputs["Base Color"])
    b = n.new("ShaderNodeBump")
    b.invert = True
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 1.0, 0.004
    l.new(br.outputs["Fac"], b.inputs["Height"])
    l.new(b.outputs[0], p.inputs["Normal"])
    return m


# ------------------------------------------------------------ mesh helpers
def limb(bm, a, b, r1, r2, mi=0, seg=12, smooth=True):
    a, b = V(a), V(b)
    d = b - a
    mx = M.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d.length, matrix=mx)["verts"]
    slot(vs, mi, smooth)


def tube(bm, pts, r, mi=0, seg=8, cyclic=True, flat=1.0):
    """A smooth continuous tube through pts; flat < 1 squashes it radially like a wound cloth band."""
    pts = [V(p) for p in pts]
    n = len(pts)
    c = sum(pts, V()) / n
    rows = []
    for i, p in enumerate(pts):
        t = ((pts[(i + 1) % n] - pts[i - 1]) if cyclic else (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)])).normalized()
        out = p - c
        out = (out - t * out.dot(t)).normalized()
        up = t.cross(out)
        rad = r[i] if isinstance(r, (list, tuple)) else r
        rows.append([bm.verts.new(p + out * math.cos(a) * rad * flat + up * math.sin(a) * rad)
                     for a in (2 * math.pi * k / seg for k in range(seg))])
    for i in range(n if cyclic else n - 1):
        a, b = rows[i], rows[(i + 1) % n]
        for k in range(seg):
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
            f.material_index, f.smooth = mi, True


def rounded(pts, n=5):
    """Catmull-Rom points through pts, for curved wood and blades."""
    pts = [V(p) for p in pts]
    q = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n):
            t = k / n
            out.append(0.5 * ((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3))
    return out + [pts[-1]]


def ring(c, rx, ry, n=40, z=lambda a: 0.0):
    return [V((c[0] + rx * math.cos(a), c[1] + ry * math.sin(a), c[2] + z(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def ell(bm, loc, scale, rot=(0, 0, 0), mi=0, seg=20):
    mx = M.Translation(loc) @ mathutils.Euler([R(a) for a in rot]).to_matrix().to_4x4() @ M.Diagonal((*scale, 1))
    slot(bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1, matrix=mx)["verts"], mi)


def cube(bm, loc, size, mi=0, rot=(0, 0, 0)):
    mx = M.Translation(loc) @ mathutils.Euler([R(a) for a in rot]).to_matrix().to_4x4() @ M.Diagonal((*size, 1))
    slot(bmesh.ops.create_cube(bm, size=1, matrix=mx)["verts"], mi, False)


def slot(vs, mi, smooth=True):
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index, f.smooth = mi, smooth


def mesh_from(name, build, mats):
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def evaluated(obj):
    bpy.context.view_layer.update()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))


def remeshed(me, voxel, smooth=6, factor=0.5, decimate=None):
    o = bpy.data.objects.new("tmp", me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    if smooth:
        s = o.modifiers.new("s", "SMOOTH")
        s.factor, s.iterations = factor, smooth
    if decimate:
        d = o.modifiers.new("d", "DECIMATE")
        d.ratio = decimate
    out = evaluated(o)
    bpy.data.objects.remove(o)
    return out


def append_mesh(bm, me, mi):
    n0 = len(bm.faces)
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]:
        f.material_index, f.smooth = mi, True


# ----------------------------------------------------------------- people
SLOTS = ("skin", "coat", "trouser", "leather", "turban", "sash", "steel", "wood", "mail", "hair", "eye", "brass", "trim", "kulah")


def motif(m, colour, scale=34.0, size=0.15):
    """Small woven flower heads (butis) scattered over a dyed cloth."""
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    tc, vo, lt, mx = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeMath"), n.new("ShaderNodeMix")
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = scale, 0.25
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = size
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = (*colour, 1)
    l.new(tc.outputs["Object"], vo.inputs["Vector"])
    l.new(vo.outputs["Distance"], lt.inputs[0])
    l.new(lt.outputs[0], mx.inputs["Factor"])
    l.new(src, mx.inputs[6])
    l.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def people_materials(coat, sash, turban, kulah=(0.22, 0.02, 0.015)):
    return [noisy("skin", (0.24, 0.115, 0.06), (0.34, 0.175, 0.1), 9, 0.52, sss=0.12, bump=0.12),
            motif(pbr("coat", "denim_fabric", 3.0, coat, 0.95, 0.05), (0.20, 0.13, 0.05)), pbr("trouser", "denim_fabric", 3.0, (0.42, 0.36, 0.26), 0.9, 0.05),
            pbr("leather", "brown_leather", 2.5, bright=0.6), pbr("turban", "denim_fabric", 4.0, turban, 0.95, 0.05),
            pbr("sash", "denim_fabric", 4.0, sash, 0.95),
            noisy("steel", (0.22, 0.21, 0.2), (0.5, 0.49, 0.47), 14, 0.33, 1.0, 0.08), noisy("wood", (0.10, 0.05, 0.022), (0.2, 0.11, 0.05), 14, 0.55, bump=0.2), mail(),
            noisy("hair", (0.008, 0.006, 0.005), (0.03, 0.022, 0.016), 60, 0.55, bump=0.6),
            noisy("eye", (0.02, 0.012, 0.008), (0.03, 0.02, 0.012), 5, 0.08, bump=0), noisy("brass", (0.4, 0.24, 0.07), (0.62, 0.4, 0.13), 20, 0.35, 1.0, 0.1),
            noisy("trim", (0.32, 0.19, 0.05), (0.55, 0.36, 0.12), 70, 0.5, 0.35, 0.4), pbr("kulah", "denim_fabric", 4.0, kulah, 0.95)]


POSES = {
    "spear": dict(raise_arm={"L": -58, "R": -62}, arm_forward={"L": 22, "R": 14}, arm_inward={"L": 35, "R": -38}, elbow={"L": 78, "R": 80},
                  curl={"L": -60, "R": -78}, leg_forward={"L": 6, "R": -8}, knee={"L": 4, "R": 6}),
    "gun": dict(raise_arm={"L": -58, "R": -45}, arm_forward={"L": 66, "R": 48}, arm_inward={"L": 14, "R": 24}, elbow={"L": 30, "R": 100},
                curl={"L": -55, "R": -65}, leg_forward={"L": 20, "R": -14}, knee={"L": 12, "R": 6}, head_nod=6, spine_bend=5),
    "bow": dict(raise_arm={"L": -48, "R": -28}, arm_forward={"L": 78, "R": 62}, arm_inward={"L": 0, "R": 30}, elbow={"L": 6, "R": 128},
                curl={"L": -70, "R": -60}, leg_forward={"L": 16, "R": -14}, knee={"L": 6, "R": 4}),
    "ride": dict(raise_arm={"L": -60, "R": -35}, arm_forward={"L": 30, "R": 35}, arm_inward={"L": 20, "R": 0}, elbow={"L": 65, "R": 95},
                 curl={"L": -70, "R": -78}, spine_bend=8),
}


def soldier(kind, bundle, seed=1, armour=True, head_dress="turban", tail=False):
    """A soldier of about 1526 facing +Y, using SLOTS as material order (no materials attached yet).

    Babur's men: crossover coat (qaba) with gold armbands and hem, sash (patka), pointed riding boots, and for
    armoured men a mail shirt with plates, forearm guards (bazuband) and a spiked helmet with a mail curtain.
    Lodi's Afghans: unarmoured robe, turban wound on a pointed cap (kulah) with a hanging end."""
    ch = rigmod.load_character(bundle, name="s_" + kind)
    rg, body = ch["rig"], ch["body"]
    for o in ch["skel_objs"]:
        o.hide_viewport = True
    rigmod.rest(rg, 1)
    rigmod.body_pose(rg, 1, **POSES[kind])
    if kind == "ride":
        for s, k in (("L", 1), ("R", -1)):
            rigmod.pose_world(rg, 1, {f"thigh.{s}": [("x", -62), ("z", k * 34)], f"shin.{s}": [("x", 72)], f"foot.{s}": [("x", -8)]}
                              if f"foot.{s}" in rg.pose.bones else {f"thigh.{s}": [("x", -62), ("z", k * 34)], f"shin.{s}": [("x", 72)]})
    bpy.context.view_layer.update()
    turn = M.Rotation(math.pi, 4, "Z")
    me = evaluated(body)
    me.transform(turn @ body.matrix_world)
    names = {g.index: g.name for g in body.vertex_groups}
    dom = []
    for v in me.vertices:
        g = max(v.groups, key=lambda g: g.weight, default=None)
        dom.append(names.get(g.group, "") if g else "")
    top_z = max(v.co.z for v in me.vertices)
    chin_z = top_z - 0.225
    for i, b in enumerate(dom):  # the automatic weights give the jaw to the neck bone; go by height instead
        if b in ("head", "neck"):
            dom[i] = "head" if me.vertices[i].co.z > chin_z - 0.012 else "neck"
    bone = lambda b, end="head": turn @ rg.matrix_world @ getattr(rg.pose.bones[b], end)

    def part(test, inflate):
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        keep = [test(dom[v.index], v.co) for v in bm.verts]
        for v in bm.verts:
            v.co += v.normal * (inflate(v.co) if callable(inflate) else inflate)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts)], context="FACES")
        return bm

    def to_mesh(bm):
        out = bpy.data.meshes.new("p")
        bm.to_mesh(out)
        bm.free()
        return out
    hand = ("hand", "thumb", "index", "middle", "ring", "little")
    is_skin = lambda b, co: b.startswith(("head", "neck", "forearm") + hand)
    legs = lambda b, co: b.startswith(("thigh", "shin", "foot", "hips"))
    torso = lambda b, co: b.startswith(("spine", "shoulder", "upper_arm", "forearm", "hips")) or (b == "neck" and co.z < chin_z - 0.035)
    skin = to_mesh(part(lambda b, co: is_skin(b, co) or co.z > chin_z - 0.16 and b.startswith("spine"), 0.0))
    hips = bone("hips")
    waist_z = hips.z + 0.13
    rng = random.Random(seed)

    # the coat: inflated torso and sleeves fused with a flared, pleated skirt
    cbm = part(torso, lambda co: 0.022)
    if kind != "ride":
        hem, nseg = [], 72
        ph = [rng.uniform(0, 6.28) for _ in range(4)]
        for i in range(17):
            t = i / 16
            z = waist_z + 0.04 - t * 0.66
            row = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg
                fold = (0.55 * math.sin(9 * a + ph[0]) + 0.45 * math.sin(14 * a + ph[1] + t * 0.8)) * 0.028 * t ** 0.8
                rad = 0.165 + 0.17 * t ** 0.85 + fold
                row.append(cbm.verts.new((hips.x + 1.1 * rad * math.cos(a), hips.y + 0.95 * rad * math.sin(a), z)))
            hem.append(row)
        for r0, r1 in zip(hem, hem[1:]):
            for k in range(nseg):
                cbm.faces.new((r0[k], r0[(k + 1) % nseg], r1[(k + 1) % nseg], r1[k]))
        cbm.faces.new(hem[0][::-1])
        cbm.faces.new(hem[-1])
    else:
        bm2 = part(lambda b, co: b.startswith("thigh"), 0.05)
        tmp = to_mesh(bm2)
        cbm.from_mesh(tmp)
    # close open rims so the voxel remesher sees solid volumes
    edges = [e for e in cbm.edges if e.is_boundary]
    bmesh.ops.holes_fill(cbm, edges=edges, sides=0)
    coat = remeshed(to_mesh(cbm), 0.013, 5)
    co = np.empty(len(coat.vertices) * 3)
    coat.vertices.foreach_get("co", co)
    no = np.empty_like(co)
    coat.vertices.foreach_get("normal", no)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3)
    w = [mathutils.noise.noise(V((p[0] * 9, p[1] * 9, p[2] * 24 + seed))) + 0.5 * mathutils.noise.noise(V((p[0] * 24, p[1] * 24, p[2] * 40)))
         for p in co]  # wrinkles, tighter across the sleeves and waist
    co += no * (np.array(w)[:, None] * 0.010)
    coat.vertices.foreach_set("co", co.reshape(-1))
    trousers = to_mesh(part(lambda b, c: b.startswith(("thigh", "shin")), 0.02))
    shin = bone("shin.L")
    foot_l, foot_r = bone("foot.L"), bone("foot.R")

    def booted(b, c):
        if b.startswith("foot"):
            return True
        return b.startswith("shin") and min((c - foot_l).length, (c - foot_r).length) < 0.3
    bb = part(booted, 0.026)
    for v in bb.verts:  # pointed, upturned toes
        a = min((foot_l, foot_r), key=lambda f: (v.co - f).length)
        t = max(0.0, (v.co.y - a.y - 0.07) / 0.12) if v.co.z < 0.13 else 0.0
        if t and kind != "ride":
            v.co += V(((a.x - v.co.x) * min(0.7, 0.35 * t), 0.035 * t * t, 0.022 * t * t))
    boots = to_mesh(bb)
    from mathutils.bvhtree import BVHTree
    tree = lambda m_: BVHTree.FromPolygons([v.co for v in m_.vertices], [tuple(p.vertices) for p in m_.polygons])
    vest = None
    if armour:
        vb = part(lambda b, c: (b.startswith("spine") or b.startswith("shoulder")) and c.z > waist_z - 0.1 and c.z < chin_z - 0.07, 0.042)
        bmesh.ops.holes_fill(vb, edges=[e for e in vb.edges if e.is_boundary], sides=0)
        vest = remeshed(to_mesh(vb), 0.012, 8)

    head = [me.vertices[i].co for i, b in enumerate(dom) if b == "head"]
    top = max(head, key=lambda c: c.z)
    hx = sum(c.x for c in head) / len(head)
    crown = [c for c in head if c.z > top.z - 0.10]
    lo = V((min(c.x for c in crown), min(c.y for c in crown), 0))
    hi = V((max(c.x for c in crown), max(c.y for c in crown), 0))
    hc = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, top.z - 0.075))
    rx, ry = (hi.x - lo.x) / 2, (hi.y - lo.y) / 2
    chin = V((hx, 0, chin_z))
    front = max(c.y for c in head)
    hr, hl = bone("middle1.R"), bone("middle1.L")
    eyes = []
    for e in ch["eyes"]:
        em = evaluated(e)
        em.transform(turn @ e.matrix_world)
        eyes.append(em)

    def beard(bm):
        """Jaw-line hair: the lower face pushed out and roughened."""
        def zone(bn, c):
            if bn != "head" or c.y < hc.y - ry * 0.1:
                return False
            side = max(0.0, (hc.y + ry * 0.75 - c.y))          # climbs towards the ear
            lip = abs(c.x - hx) < 0.024 and chin.z + 0.036 < c.z < chin.z + 0.058
            return c.z < chin.z + 0.068 + side * 0.45 and not lip
        b = part(zone, 0.006)
        for v in b.verts:
            v.co += v.normal * mathutils.noise.noise(v.co * 90) * 0.006
            if v.co.z < chin.z + 0.02 and v.co.y > hc.y + ry * 0.4:
                v.co.z -= 0.028 * (1 - min(1, abs(v.co.x - hx) / 0.05))
        append_mesh(bm, to_mesh(b), 9)

    arms = {sd: (bone(f"upper_arm.{sd}"), bone(f"forearm.{sd}"), bone(f"hand.{sd}")) for sd in "LR"}
    hem = min(v.co.z for v in coat.vertices)
    coat_tree, vest_tree = tree(coat), tree(vest) if vest else None
    chest = (hips.x, hips.y)

    def trimmed(c):
        """Gold brocade: hem, crossover front edge, cuffs and the Timurid upper-arm bands."""
        if kind != "ride" and c.z < hem + 0.05:
            return True
        for sh, el, ha in arms.values():
            up = el - sh
            t = (c - sh).dot(up) / up.length_squared
            if 0.42 < t < 0.60 and (c - sh - up * t).length < 0.1:
                return True
            if (c - ha).length < 0.075:
                return True
        if c.y > chest[1] + 0.03 and c.z > waist_z:
            line = hips.x + 0.10 - (c.z - waist_z) * 0.42      # neck to the right armpit
            return abs(c.x - line) < 0.017 and c.z < chin_z - 0.09
        return kind != "ride" and c.y > chest[1] and abs(c.x - hips.x - 0.10) < 0.014 and c.z <= waist_z

    def build(bm):
        for m_, i in ((skin, 0), (coat, 1), (trousers, 2), (boots, 3)):
            append_mesh(bm, m_, i)
        for f in bm.faces:
            if f.material_index == 1 and trimmed(f.calc_center_median()):
                f.material_index = 12
        if vest:
            append_mesh(bm, vest, 8)
            for sg in (1, -1):  # rows of steel plates let into the mail, front and back
                for row in range(5):
                    for col in (-1.5, -0.5, 0.5, 1.5):
                        o_ = V((chest[0] + col * 0.066, chest[1] + sg * 0.6, waist_z + 0.02 + row * 0.066))
                        hit, nor, _, _ = vest_tree.ray_cast(o_, V((0, -sg, 0)))
                        if hit:
                            q = nor.to_track_quat("Y", "Z").to_matrix().to_4x4()
                            mx = M.Translation(hit + nor * 0.003) @ q @ M.Diagonal((0.060, 0.007, 0.058, 1))
                            slot(bmesh.ops.create_cube(bm, size=1, matrix=mx)["verts"], 6, False)
            for sh, el, ha in arms.values():  # bazuband
                a_, b_ = el.lerp(ha, 0.18), el.lerp(ha, 0.88)
                limb(bm, a_, b_, 0.062, 0.046, 6, 24)
                for t, q_ in ((0.18, 0.0645), (0.5, 0.056), (0.88, 0.048)):
                    limb(bm, el.lerp(ha, t - 0.02), el.lerp(ha, t + 0.02), q_ + 0.002, q_, 11, 24)
        for e in eyes:
            append_mesh(bm, e, 10)
        beard(bm)
        for sd in (-1, 1):  # moustache
            tube(bm, [(hx + sd * 0.003, front - 0.020, chin.z + 0.062), (hx + sd * 0.024, front - 0.026, chin.z + 0.058),
                      (hx + sd * 0.043, front - 0.042, chin.z + 0.046)], [0.006, 0.0055, 0.0015], 9, 8, False)
        if head_dress == "helmet":
            base = hc.z - 0.012
            prof = [(1.15, 0.0), (1.155, 0.03), (1.10, 0.065), (0.93, 0.10), (0.66, 0.135), (0.36, 0.162), (0.14, 0.185), (0.075, 0.205), (0.045, 0.25), (0.004, 0.31)]
            rows, nn = [], 48
            for q_, h in prof:
                rows.append([bm.verts.new((hc.x + (rx * q_ + (0.0022 if k % 4 < 2 and 0.02 < h < 0.17 else 0)) * math.cos(2 * math.pi * k / nn),
                                           hc.y + (ry * q_ + (0.0022 if k % 4 < 2 and 0.02 < h < 0.17 else 0)) * math.sin(2 * math.pi * k / nn), base + h))
                             for k in range(nn)])
            for ri, (a, b) in enumerate(zip(rows, rows[1:])):
                for k in range(nn):
                    f = bm.faces.new((a[k], a[(k + 1) % nn], b[(k + 1) % nn], b[k]))
                    f.smooth, f.material_index = True, 11 if ri in (0, 6) else 6
            tube(bm, ring((hc.x, hc.y, base + 0.004), rx * 1.165, ry * 1.165, 48), 0.006, 11, 8)
            cube(bm, (hx, hc.y + ry * 1.17, base - 0.022), (0.014, 0.007, 0.075), 6)       # nasal
            cur = []                                                                        # aventail
            for h, q_ in ((0.004, 1.13), (-0.05, 1.2), (-0.11, 1.32), (-0.165, 1.52)):
                cur.append([bm.verts.new((hc.x + rx * (q_ + 0.03 * math.sin(k * 1.1) * -h * 8) * math.cos(a), hc.y - 0.004 + ry * q_ * math.sin(a), base + h))
                            for k, a in enumerate(np.linspace(math.pi / 2 + R(52), math.pi / 2 + R(308), 44))])
            for a, b in zip(cur, cur[1:]):
                for k in range(43):
                    f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                    f.smooth, f.material_index = True, 8
            tip = V((hc.x, hc.y, base + 0.29))                                              # horsehair plume
            tube(bm, [tip, tip + V((0, -0.02, 0.05)), tip + V((0, -0.07, 0.05)), tip + V((0, -0.11, -0.01))], [0.006, 0.016, 0.018, 0.003], 13, 10, False)
        else:
            limb(bm, (hc.x, hc.y, hc.z + 0.03), (hc.x, hc.y - 0.008, hc.z + 0.215), rx * 0.86, 0.012, 13, 24)  # kulah
            for k in range(7):
                t = k / 6
                tilt = 14 * (1 if k % 2 else -1) + rng.uniform(-4, 4)
                rr = 1.08 + 0.20 * math.sin(math.pi * (0.2 + 0.7 * t)) - 0.42 * max(0, t - 0.55)
                mx = M.Translation((hc.x, hc.y - 0.004, hc.z + 0.004 + 0.082 * t)) @ mathutils.Euler((R(tilt * 0.6), R(tilt), 0)).to_matrix().to_4x4()
                tube(bm, [mx @ p for p in ring((0, 0, 0), rx * rr, ry * rr, 40, lambda a: 0.004 * math.sin(5 * a + k))], 0.023, 4, 10, True, 0.62)
            ell(bm, (hc.x, hc.y, hc.z + 0.02), (rx * 1.05, ry * 1.05, 0.075), mi=4)
            if tail:  # the hanging end down the back
                y0 = hc.y - ry * 1.2
                tube(bm, [(hc.x + 0.03, y0, hc.z + 0.03), (hc.x + 0.045, y0 - 0.03, hc.z - 0.05), (hc.x + 0.05, y0 - 0.035, hc.z - 0.17),
                          (hc.x + 0.055, y0 - 0.06, hc.z - 0.30), (hc.x + 0.06, y0 - 0.065, hc.z - 0.42)], [0.02, 0.03, 0.034, 0.038, 0.04], 4, 10, False, 0.35)
        # sash
        for k in range(4):
            tube(bm, ring((hips.x, hips.y, waist_z - 0.03 + 0.02 * k), 0.186 + 0.003 * k, 0.15 + 0.003 * k, 40,
                          lambda a: 0.009 * math.sin(a + k * 1.4)), 0.02, 5, 8, True, 0.6)
        if kind != "ride":  # hanging sash ends, lying on the coat
            for dx, ln in ((-0.018, 0.34), (0.03, 0.27)):
                pts = []
                for q_ in range(8):
                    z_ = waist_z - 0.03 - ln * q_ / 7
                    hit = coat_tree.ray_cast(V((hips.x + dx * (1 + q_ * 0.12), hips.y + 0.8, z_)), V((0, -1, 0)))[0]
                    if hit:
                        pts.append(hit + V((0, 0.012, 0)))
                n0 = len(bm.faces)
                tube(bm, pts, 0.026, 5, 10, False, 0.3)
                bm.faces.ensure_lookup_table()
                for f in bm.faces[n0:]:
                    if f.calc_center_median().z < waist_z - 0.03 - ln + 0.05:
                        f.material_index = 12
        if kind in ("bow", "ride"):  # quiver at the right hip, bow case at the left
            q0 = V((hips.x + 0.2, hips.y - 0.03, waist_z + (0.02 if kind == "bow" else 0.0)))
            limb(bm, q0 + V((0.0, 0.1, -0.33)), q0 + V((0, -0.07, 0.06)), 0.045, 0.075, 3, 14)
            limb(bm, q0 + V((0, -0.062, 0.045)), q0 + V((0, -0.074, 0.07)), 0.079, 0.079, 12, 14)
            for k in range(11):
                o_ = q0 + V((rng.uniform(-0.04, 0.04), -0.07 + rng.uniform(-0.035, 0.035), 0.05))
                e_ = o_ + V((rng.uniform(-0.01, 0.01), -0.075, 0.17 + rng.uniform(0, 0.03)))
                limb(bm, o_, e_, 0.0035, 0.0035, 7, 6)
                ell(bm, e_ - (e_ - o_) * 0.2, (0.010, 0.010, 0.032), (22, 0, 0), 4 if k % 3 else 13, 8)
        if kind == "ride":
            c0 = V((hips.x - 0.21, hips.y - 0.03, waist_z))
            limb(bm, c0 + V((0, 0.13, -0.36)), c0 + V((0, -0.05, 0.05)), 0.035, 0.085, 3, 12)
            tube(bm, [c0 + V((0, -0.03, 0.03)), c0 + V((0, -0.1, 0.17)), c0 + V((0, -0.09, 0.3)), c0 + V((0, -0.03, 0.39))], [0.014, 0.017, 0.013, 0.007], 7, 8, False)
        # sabre at the left hip
        if kind != "ride":
            a = V((hips.x - 0.21, hips.y + 0.12, waist_z - 0.02))
            q = [a + V((-0.02 * k, -0.11 * k, -0.085 * k + 0.008 * k * k)) for k in range(8)]
            tube(bm, rounded(q), 0.0165, 3, 10, False)
            limb(bm, a, a + V((0.01, 0.1, 0.06)), 0.013, 0.016, 11, 8)
        if kind == "spear":
            limb(bm, (hr.x, hr.y, 0.02), (hr.x, hr.y, 2.55), 0.016, 0.013, 7, 10)
            limb(bm, (hr.x, hr.y, 2.55), (hr.x, hr.y, 2.63), 0.02, 0.028, 6, 8)
            limb(bm, (hr.x, hr.y, 2.63), (hr.x, hr.y, 2.86), 0.028, 0.001, 6, 6, False)
            c = hl + V((-0.02, 0.05, 0))
            ell(bm, c, (0.27, 0.045, 0.27), mi=3, seg=32)
            for a in range(4):
                an = math.pi / 4 + a * math.pi / 2
                ell(bm, c + V((0.11 * math.cos(an), 0.045, 0.11 * math.sin(an))), (0.024, 0.014, 0.024), mi=11, seg=10)
            tube(bm, [c + V((0.27 * math.cos(a), 0, 0.27 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.011, 11, 8)
            for q_ in (0.1, 0.19):  # silk rings of the dhal
                tube(bm, [c + V((q_ * math.cos(a), 0.047 - q_ * q_ * 0.35, q_ * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)],
                     0.0075, 5, 6)
        elif kind == "bow":  # composite recurve bow at full draw
            d = (hl - hr).normalized()
            u = V((0, 0, 1)) - d * d.z
            u.normalize()
            half = [(0.0, 0.02), (0.16, 0.035), (0.34, -0.03), (0.47, -0.15), (0.55, -0.17), (0.61, -0.11)]
            for sg in (1, -1):
                tube(bm, rounded([hl + u * (sg * a) + d * b for a, b in half]), list(np.interp(np.linspace(0, 5, 26), range(6), [0.017, 0.018, 0.016, 0.013, 0.010, 0.007])), 7, 8, False)
                tube(bm, rounded([hl + u * (sg * a) + d * (b + 0.012) for a, b in half[1:4]]), 0.007, 12, 6, False)
                limb(bm, hl + u * (sg * 0.61) - d * 0.11, hr, 0.0018, 0.0018, 4, 5)
            limb(bm, hr, hl + d * 0.12, 0.0042, 0.0042, 7, 6)
            limb(bm, hl + d * 0.12, hl + d * 0.17, 0.009, 0.0005, 6, 6)
        elif kind == "gun":
            limb(bm, (hips.x + 0.2, hips.y + 0.02, waist_z - 0.02), (hips.x + 0.23, hips.y + 0.08, waist_z - 0.2), 0.04, 0.012, 11, 12)  # powder flask
            d = (hl - hr).normalized()
            d = V((d.x * 0.5, d.y, d.z * 0.6)).normalized()
            up = V((0, 0, 0.035))
            limb(bm, hr - d * 0.26 + V((0, 0, -0.05)), hr + d * 0.05 + up * 0.5, 0.045, 0.022, 7, 8)
            limb(bm, hr + up * 0.4, hr + d * 0.95 + up * 0.4, 0.022, 0.017, 7, 8)
            limb(bm, hr + up * 1.2, hr + d * 1.15 + up * 1.2, 0.0145, 0.012, 6, 10)
            for t in (0.3, 0.6, 0.88):
                limb(bm, hr + d * t + up * 0.8, hr + d * (t + 0.02) + up * 0.8, 0.029, 0.029, 11, 10)
        else:  # rider: curved sabre raised
            b0 = hr
            q = [b0 + V((0.0, 0.06 * k + 0.012 * k * k * 0.6, 0.1 * k)) for k in range(9)]
            for i, (u, v_) in enumerate(zip(q, q[1:])):
                r_ = 0.016 * (1 - i / 9)
                limb(bm, u, v_, r_ + 0.002, r_, 6, 4)
            limb(bm, b0 - V((0, 0.03, 0.07)), b0 + V((0, 0.01, 0.02)), 0.014, 0.014, 11, 8)
            cube(bm, b0 + V((0, 0.02, 0.05)), (0.02, 0.13, 0.015), 11)
    out = mesh_from("soldier_" + kind, build, [])
    if kind == "ride":  # origin at the seat
        out.transform(M.Translation(-hips))
    for o in [rg, *ch["body_objs"], *ch["skel_objs"]]:
        bpy.data.objects.remove(o)
    return out


# ---------------------------------------------------------------- animals
def _import(asset):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=model(asset))
    o = next(x for x in bpy.data.objects if x not in before and x.type == "MESH")
    me = o.data.copy()
    me.transform(o.matrix_world)
    for x in set(bpy.data.objects) - before:
        bpy.data.objects.remove(x)
    return me


def trim(bm, back, front, bottom):
    """Cut a cloth cleanly between two planes across the body and above a hem line."""
    for co, no in ((back, (0, -1, 0)), (front, (0, 1, 0)), ((0, 0, bottom), (0, 0, -1))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)


def horse():
    """The rearing statue, cut from its base and tipped forward into a gallop. Slots: hide, hair, leather, cloth."""
    me = _import("horse_statue_01")
    me.transform(M.Rotation(R(-90), 4, "Z") @ M.Scale(13.0, 4))
    bm = bmesh.new()
    bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, HORSE_CUT), plane_no=(0, 0, 1), clear_inner=True)
    out = bpy.data.meshes.new("horse")
    bm.to_mesh(out)
    bm.free()
    out.transform(M.Rotation(R(-HORSE_TIP), 4, "X"))
    lo = min(v.co.z for v in out.vertices)
    ys = [v.co.y for v in out.vertices]
    out.transform(M.Translation((-sum(v.co.x for v in out.vertices) / len(out.vertices), -(min(ys) + max(ys)) / 2, -lo + 0.12)))
    raw = out

    def hair(c):
        crest = 1.32 + (c.y - 0.25) * 0.95
        return c.y < -0.93 or (0.2 < c.y < 1.02 and c.z > crest + 0.05)
    cloth = bmesh.new()
    cloth.from_mesh(raw)
    for v in cloth.verts:
        v.co += v.normal * 0.018
    trim(cloth, (0, -0.55, 0), (0, 0.16, 0), 1.0)
    cm = bpy.data.meshes.new("cloth")
    cloth.to_mesh(cm)
    back = max(v.co.z for v in raw.vertices if abs(v.co.y + 0.12) < 0.05 and abs(v.co.x) < 0.1)

    def build(bm):
        append_mesh(bm, raw, 0)
        for f in bm.faces:
            if hair(f.calc_center_median()):
                f.material_index = 1
        append_mesh(bm, cm, 3)
        ell(bm, (0, -0.14, back + 0.02), (0.17, 0.27, 0.06), mi=2)
        ell(bm, (0, 0.1, back + 0.09), (0.07, 0.05, 0.1), mi=2)
        ell(bm, (0, -0.38, back + 0.09), (0.15, 0.05, 0.1), mi=2)
    out = mesh_from("horse", build, [])
    out["seat"] = [0.0, -0.13, back + 0.16]
    return out


HORSE_CUT, HORSE_TIP = 0.33, 38


def elephant():
    """The carving subdivided and thickened into a living animal, with a cloth, a howdah and tusks."""
    me = _import("carved_wooden_elephant")
    me.transform(M.Rotation(R(-90), 4, "Z") @ M.Scale(31.0, 4))
    out = remeshed(me, 0.045, 5)
    lo = min(v.co.z for v in out.vertices)
    ys = [v.co.y for v in out.vertices]
    out.transform(M.Translation((-sum(v.co.x for v in out.vertices) / len(out.vertices), -(min(ys) + max(ys)) / 2, -lo)))
    raw = out
    cloth = bmesh.new()
    cloth.from_mesh(raw)
    for v in cloth.verts:
        v.co += v.normal * (0.045 + 0.012 * math.sin(v.co.y * 16))
    trim(cloth, (0, -1.25, 0), (0, 0.1, 0), 1.3)
    cm = bpy.data.meshes.new("cloth")
    cloth.to_mesh(cm)
    back = max(v.co.z for v in raw.vertices if abs(v.co.y + 0.5) < 0.1 and abs(v.co.x) < 0.2)

    def build(bm):
        append_mesh(bm, raw, 0)
        append_mesh(bm, cm, 1)
        for sd in (-1, 1):
            pts = [(sd * 0.27, 1.02, 1.72), (sd * 0.33, 1.3, 1.55), (sd * 0.37, 1.58, 1.5), (sd * 0.35, 1.85, 1.6), (sd * 0.31, 2.02, 1.78)]
            tube(bm, pts, [0.075, 0.068, 0.055, 0.038, 0.006], 2, 12, False)
        z = back - 0.03
        cube(bm, (0, -0.5, z), (1.25, 1.35, 0.1), 3)
        for x in (-0.6, 0.6):
            for y in (-1.12, 0.12):
                cube(bm, (x, y, z + 0.32), (0.08, 0.08, 0.62), 3)
            for k in range(3):
                cube(bm, (x, -0.5, z + 0.18 + 0.19 * k), (0.045, 1.22, 0.14), 3)
        for y in (-1.12, 0.12):
            for k in range(3):
                cube(bm, (0, y, z + 0.18 + 0.19 * k), (1.18, 0.045, 0.14), 3)
    out = mesh_from("elephant", build, [])
    out["deck"] = [0.0, -0.5, back + 0.02]
    return out


def horse_materials(coat, cloth):
    lt = tuple(min(1, c * 1.6) for c in coat)
    return [noisy("hide", coat, lt, 3.5, 0.42, bump=0.08), noisy("mane", (0.012, 0.009, 0.007), (0.035, 0.024, 0.017), 40, 0.55, bump=0.5),
            pbr("saddle", "brown_leather", 2.0, bright=0.5), pbr("saddlecloth", "denim_fabric", 3.0, cloth, 0.95)]


def elephant_materials(cloth):
    return [noisy("elephant", (0.10, 0.088, 0.078), (0.17, 0.15, 0.13), 2.2, 0.85, bump=0.5, fine=13), pbr("caparison", "denim_fabric", 1.6, cloth, 0.95),
            noisy("tusk", (0.6, 0.5, 0.34), (0.78, 0.7, 0.54), 5, 0.35, bump=0.05), pbr("howdah", "brown_planks_05", 1.0, bright=0.8),
            noisy("rope", (0.2, 0.14, 0.08), (0.3, 0.22, 0.13), 40, 0.9)]


# ------------------------------------------------------------------ library
def library(bundle):
    """Figure meshes, built once and then loaded from the cache file."""
    path = CACHE / f"history_figures_{VERSION}.blend"
    if not path.exists():
        made = {"mughal_spear": soldier("spear", bundle, 1, True, "helmet"), "mughal_bow": soldier("bow", bundle, 2, False),
                "mughal_gun": soldier("gun", bundle, 3, False), "mughal_ride": soldier("ride", bundle, 4, True, "helmet"),
                "afghan_spear": soldier("spear", bundle, 5, False, tail=True), "afghan_mail": soldier("spear", bundle, 6, True, tail=True),
                "afghan_ride": soldier("ride", bundle, 7, False, tail=True), "horse": horse(), "elephant": elephant()}
        for k, me in made.items():
            for q in range(len(SLOTS)):  # placeholders keep the face slot numbers when the mesh is saved
                me.materials.append(bpy.data.materials.new(f"slot{q}"))
            me["figure"] = k
        tmp = path.with_suffix(f".{random.random()}.tmp.blend")
        bpy.data.libraries.write(str(tmp), set(made.values()), fake_user=True)
        tmp.replace(path)
        return made
    with bpy.data.libraries.load(str(path), link=False) as (_, dst):
        dst.meshes = list(_.meshes)
    return {me["figure"]: me for me in dst.meshes if me and "figure" in me}

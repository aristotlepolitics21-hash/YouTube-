"""Hammer Summoner: a hooded, armoured warrior on a crosswalk ignites a storm in one hand and
catches a hammer that flies in from the sky. 6 s, vertical. Original character design; the body
under the armour is the CC0 Human Base Meshes figure used by shorts3d.

  PYTHONPATH=shorts3d <blender-python> scene.py --out build/frames [--only 1,60] [--width 720 --samples 24]
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy  # must load before bmesh
import bmesh
import mathutils
from mathutils import Matrix, Vector as V

from shorts3d import fx, looks
from shorts3d.rig import body_pose, load_character, rest

FPS, FRAMES = 24, 144
IGNITE, CATCH, FLARE = 34, 58, 112
rad = math.radians


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_obj(name, verts, faces, mat, shade=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if shade:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def grid_faces(nu, nv, closed=False):
    """verts are indexed v * nu + u"""
    out = []
    for j in range(nv - 1):
        for i in range(nu if closed else nu - 1):
            k = (i + 1) % nu
            out.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    return out


def modifier(o, kind, **kw):
    m = o.modifiers.new(kind.lower(), kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def box(name, size, loc, mat, bevel=0.01, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    vs = [(a * x, b * y, c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, vs, fs, mat, False)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        modifier(o, "BEVEL", width=bevel, segments=3)
    return o


def ball(name, r, loc, mat, scale=(1, 1, 1), sub=4):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location, o.scale = loc, scale
    return o


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), n=32, r2=None, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, rot
    if bevel:
        modifier(o, "BEVEL", width=bevel, segments=3)
    return o


# -------------------------------------------------------------- materials
def textured(name, c1, c2, rough, metallic=0.0, scale=8.0, bump=0.1, detail=6, sheen=0.0, stretch=(1, 1, 1)):
    m = looks.principled(name, c1, rough, metallic=metallic)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.01
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs[0], ramp.inputs[0])
    nt.links.new(n.outputs[0], b.inputs["Height"])
    nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    p.inputs["Sheen Weight"].default_value = sheen
    return m


def brick():
    m = looks.principled("brick", (0.3, 0.16, 0.11), 0.85)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep, com = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.inputs["Color1"].default_value = (0.36, 0.19, 0.13, 1)
    b.inputs["Color2"].default_value = (0.24, 0.13, 0.1, 1)
    b.inputs["Mortar"].default_value = (0.4, 0.35, 0.3, 1)
    b.inputs["Scale"].default_value = 2.2
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs[0], add.inputs[0])
    nt.links.new(sep.outputs[1], add.inputs[1])
    nt.links.new(add.outputs[0], com.inputs[0])
    nt.links.new(sep.outputs[2], com.inputs[1])
    nt.links.new(com.outputs[0], b.inputs["Vector"])
    nt.links.new(b.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# -------------------------------------------------------------- city
def build_city(rng):
    asphalt = textured("asphalt", (0.055, 0.055, 0.06), (0.1, 0.098, 0.1), 0.8, scale=60, bump=0.5, detail=10)
    paint = textured("paint", (0.86, 0.80, 0.74), (0.66, 0.6, 0.56), 0.6, scale=14, bump=0.2)
    pave = textured("pave", (0.42, 0.4, 0.38), (0.55, 0.52, 0.49), 0.85, scale=9)
    glass = looks.principled("glass", (0.05, 0.08, 0.11), 0.08)
    frame = looks.principled("frame", (0.55, 0.5, 0.43), 0.6)
    pole = looks.principled("pole", (0.2, 0.22, 0.24), 0.4, metallic=0.8)
    lamp = looks.principled("lamp", (1, 0.95, 0.85), 0.3, emit=(1, 0.88, 0.7), emit_strength=5)
    bark = textured("bark", (0.16, 0.1, 0.07), (0.25, 0.17, 0.12), 0.9, scale=20, bump=0.6)
    leaf = looks.principled("leaf", (0.2, 0.3, 0.05), 0.5)
    leaf.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.3

    mesh_obj("road", [(-60, -30, 0), (60, -30, 0), (60, 120, 0), (-60, 120, 0)], [(0, 1, 2, 3)], asphalt, False)
    for i in range(-5, 8):  # zebra stripes, running away from the camera
        x = i * 0.95 + 0.1
        mesh_obj("stripe", [(x, -2.6, .004), (x + .48, -2.6, .004), (x + .48, 1.7, .004), (x, 1.7, .004)],
                 [(0, 1, 2, 3)], paint, False)
    for y in range(6, 60, 6):
        mesh_obj("lane", [(-1.6, y, .004), (-1.45, y, .004), (-1.45, y + 3, .004), (-1.6, y + 3, .004)],
                 [(0, 1, 2, 3)], paint, False)
    for sx in (-1, 1):
        box("walk", (6, 90, 0.16), (sx * 7.6 - (1.9 if sx > 0 else 0), 52, 0.08), pave, 0.02)
    brk = [brick(), textured("stone", (0.5, 0.42, 0.34), (0.6, 0.52, 0.43), 0.85, scale=3),
           textured("grey", (0.3, 0.3, 0.32), (0.38, 0.37, 0.38), 0.8, scale=3)]
    for sx, ys in ((1, (13, 27, 42, 58)), (-1, (34, 50, 68))):
        for k, y in enumerate(ys):
            h, d = rng.uniform(13, 24) + (6 if k == 0 else 0), 13
            x = sx * (10.3 if sx > 0 else 15)
            box("bld", (10, d, h), (x, y, h / 2), brk[k % 3], 0.05)
            box("cornice", (10.5, d + .5, .5), (x, y, h), frame, 0.05)
            fx0 = x - sx * 5
            for fl in range(int(h // 3)):
                z = 1.9 + fl * 3
                for w in range(5):
                    wy = y - d / 2 + 1.6 + w * 2.45
                    box("wf", (.16, 1.35, 1.95), (fx0, wy, z), frame, 0)
                    box("wg", (.2, 1.12, 1.7), (fx0, wy, z), glass, 0)
                for w in range(4):  # the face that looks at the camera
                    wx = x - 3.6 + w * 2.4
                    box("wf", (1.35, .16, 1.95), (wx, y - d / 2, z), frame, 0)
                    box("wg", (1.12, .2, 1.7), (wx, y - d / 2, z), glass, 0)
    for i in range(6):
        y = 8 + i * 8
        cyl("post", .07, 6.4, (-4.9, y, 3.2), pole, r2=.05)
        cyl("arm", .035, 1.6, (-4.1, y, 6.35), pole, (0, rad(90), 0))
        box("head", (.75, .26, .12), (-3.3, y, 6.32), lamp, 0.03)
    for i, (x, y) in enumerate(((3.7, 9.5), (3.9, 19), (3.7, 30), (-6.6, 14), (-6.6, 25))):
        cyl("trunk", .16, 3.4, (x, y, 1.7), bark, (0, rad(3), 0), r2=.09)
        vs, fs = [], []
        blobs = [(V((x + rng.gauss(0, .8), y + rng.gauss(0, .8), 4.2 + rng.gauss(0, .75))), rng.uniform(.6, 1.1))
                 for _ in range(11)]
        for _ in range(5200):
            c, r = rng.choice(blobs)
            d = V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            p = c + d * r * rng.uniform(.6, 1) ** .5
            a = V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * .085
            b = a.cross(d).normalized() * .05
            n = len(vs)
            vs += [p - a, p + b, p + a, p - b]
            fs.append((n, n + 1, n + 2, n + 3))
        mesh_obj("leaves", vs, fs, leaf, False)


def sky(scene):
    """Blue gradient sky for the camera and the fill light; a warm low sun does the rest."""
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc, sep, r = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.95, 0.78, 0.62, 1)
    e[1].position, e[1].color = 0.5, (0.02, 0.17, 0.68, 1)
    m = e.new(0.13)
    m.color = (0.25, 0.55, 0.98, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], r.inputs[0])
    nt.links.new(r.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.75
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.angle, s.color = 4.2, rad(1.2), (1, 0.82, 0.62)
    o = link(bpy.data.objects.new("sun", s))
    o.rotation_euler = V((0.62, 0.55, -0.62)).to_track_quat("-Z", "Y").to_euler()
    looks.area_light(scene, "rim", (2.4, 2.6, 3.0), (0, 0, 1.3), 170, 1.2, (0.7, 0.85, 1))


# -------------------------------------------------------------- the warrior
class Warrior:
    def __init__(self, bundle):
        self.ch = load_character(bundle)
        self.rig, self.body = self.ch["rig"], self.ch["body"]
        for o in self.ch["skel_objs"]:
            bpy.data.objects.remove(o)
        for o in self.ch["eyes"]:
            o.hide_render = True
        self.steel = textured("steel", (0.23, 0.24, 0.26), (0.42, 0.42, 0.43), 0.33, 1.0, 7, 0.12)
        self.dark = textured("dark", (0.035, 0.035, 0.04), (0.07, 0.065, 0.06), 0.6, 0.3, 40, 0.3)
        self.cloth = textured("cloth", (0.022, 0.022, 0.032), (0.045, 0.043, 0.06), 0.85, 0, 30, 0.25, sheen=0.3)
        self.cloak = textured("cloak", (0.16, 0.008, 0.012), (0.27, 0.018, 0.02), 0.9, 0, 22, 0.25, sheen=0.35)
        self.leather = textured("leather", (0.12, 0.05, 0.025), (0.22, 0.1, 0.05), 0.55, 0, 25, 0.3)
        self.gold = looks.principled("gold", (0.85, 0.5, 0.2), 0.28, metallic=1)
        self.visor = looks.principled("visor", (0, 0, 0), 0.4, emit=(1, 0.48, 0.12), emit_strength=6)
        looks.assign([o for o in self.ch["body_objs"]], self.dark)
        b = self.rig.data.bones
        self.J = {n: self.rig.matrix_world @ b[n].head_local for n in b.keys()}
        self.T = {n: self.rig.matrix_world @ b[n].tail_local for n in b.keys()}
        self.armour()
        self.tunic()
        self.helmet_and_hood()
        self.trim_body()
        self.build_cape()

    def attach(self, o, bone):
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = self.rig, "BONE", bone
        bpy.context.view_layer.update()
        o.matrix_world = mw
        return o

    def shell(self, name, bones, cuts, offset, thick, mat, rigid=None, bevel=0.003):
        """Copy the skin that belongs to `bones`, trim it with planes [(point, normal)] (the side
        the normal points to is removed), and push it outward so it becomes a plate or a garment."""
        me = self.body.data.copy()
        o = link(bpy.data.objects.new(name, me))
        o.matrix_world = self.body.matrix_world
        groups = {g.index: g.name for g in self.body.vertex_groups}
        for g in self.body.vertex_groups:
            o.vertex_groups.new(name=g.name)
        bm = bmesh.new()
        bm.from_mesh(me)
        dl = bm.verts.layers.deform.active
        gone = []
        for v in bm.verts:
            w = sum(x for g, x in v[dl].items() if groups.get(g) in bones)
            tot = sum(v[dl].values()) or 1
            if w / tot < 0.4:
                gone.append(v)
        bmesh.ops.delete(bm, geom=gone, context="VERTS")
        inv = o.matrix_world.inverted()
        for p, n in cuts:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ V(p),
                                   plane_no=(inv.to_3x3() @ V(n)).normalized(), clear_outer=True)
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        me.materials.append(mat)
        modifier(o, "SUBSURF", levels=1, render_levels=2)
        modifier(o, "DISPLACE", strength=offset, mid_level=0)
        modifier(o, "SOLIDIFY", thickness=thick, offset=1)
        if bevel:
            modifier(o, "BEVEL", width=bevel, segments=2, limit_method="ANGLE")
        if rigid:
            o.vertex_groups.clear()
            self.attach(o, rigid)
        else:
            modifier(o, "ARMATURE", object=self.rig)
        return o

    def limb(self, name, bone, t0, t1, offset, mat=None, thick=0.006, also=()):
        a, b = self.J[bone], self.T[bone]
        d = b - a
        return self.shell(name, {bone, *also}, [(a + d * t0, -d), (a + d * t1, d)], offset, thick,
                          mat or self.steel, bone)

    def cop(self, name, at, bone, r, scale, push):
        o = ball(name, r, at + V(push), self.steel, scale)
        self.attach(o, bone)

    def armour(self):
        for s, sx in (("L", 1), ("R", -1)):
            twist = {f"upper_arm.{s}", f"forearm.{s}"}
            self.limb("ua1" + s, f"upper_arm.{s}", .22, .55, .012, also=twist)
            self.limb("ua2" + s, f"upper_arm.{s}", .5, .86, .007, also=twist)
            self.limb("fa1" + s, f"forearm.{s}", .14, .66, .008, also=twist)
            self.limb("fa2" + s, f"forearm.{s}", .6, .98, .015, also=twist | {f"hand.{s}"})
            self.limb("fa3" + s, f"forearm.{s}", .56, .63, .019, self.gold, also=twist)
            legs = {f"thigh.{s}", f"shin.{s}", "hips"}
            self.limb("th1" + s, f"thigh.{s}", .3, .62, .012, also=legs)
            self.limb("th2" + s, f"thigh.{s}", .58, .87, .007, also=legs)
            self.limb("sh1" + s, f"shin.{s}", .1, .6, .010, also=legs)
            self.limb("sh2" + s, f"shin.{s}", .56, .93, .015, also=legs | {f"foot.{s}"})
            self.limb("sh3" + s, f"shin.{s}", .1, .15, .015, self.gold, also=legs)
            self.cop("elbow" + s, self.J[f"forearm.{s}"], f"forearm.{s}", .058, (1, 1, 1.05), (0, .005, 0))
            self.cop("knee" + s, self.J[f"shin.{s}"], f"shin.{s}", .066, (.95, .85, 1.2), (0, -.02, 0))
            sh = self.J[f"upper_arm.{s}"]
            for k in range(3):  # layered pauldron
                self.cop(f"paul{k}{s}", sh, f"upper_arm.{s}", .098 - .006 * k, (1, .95, .62),
                         (sx * (.012 + .018 * k), 0, .035 - .036 * k))
            fingers = {f"{f}{i}.{s}" for f in ("index", "middle", "ring", "little") for i in (1, 2, 3)}
            fingers |= {f"thumb1.{s}", f"thumb2.{s}"}
            self.shell("gaunt" + s, fingers | {f"hand.{s}"}, [], .003, .002, self.steel, bevel=0)
            self.sabaton(s)

    def trim_body(self):
        """Drop the base figure's head and feet: helmet and sabatons take their place."""
        bm = bmesh.new()
        bm.from_mesh(self.body.data)
        mw, top, low = self.body.matrix_world, self.J["neck"].z + .07, self.J["foot.L"].z
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not low < (mw @ v.co).z < top], context="VERTS")
        bm.to_mesh(self.body.data)
        bm.free()

    def sabaton(self, s):
        a, d = self.J[f"foot.{s}"], self.T[f"foot.{s}"] - self.J[f"foot.{s}"]
        d = V((d.x, d.y, 0)).normalized()
        side = V((-d.y, d.x, 0))
        nu, nv, vs = 40, 60, []
        for j in range(nv):
            t = j / (nv - 1)
            q = -.075 + .275 * t
            end = math.sqrt(max(.0002, 1 - abs(2 * t - 1) ** 5))
            w = (.040 + .016 * math.sin(math.pi * min(1, t * 1.15))) * end
            plate = .004 * (1 - (t * 7) % 1) if t > .38 else 0
            top = (.125 - .085 * smooth(.25, .95, t)) * end ** .5 + plate
            for i in range(nu):
                b = math.pi * i / (nu - 1)
                z = max(0, math.sin(b)) ** .75 * top
                vs.append(V((a.x, a.y, .003 + z)) + d * q + side * math.cos(b) * (w + plate))
        self.attach(mesh_obj("sabaton" + s, vs, grid_faces(nu, nv), self.steel), f"foot.{s}")

    def tunic(self):
        hip, neck = self.J["hips"], self.J["neck"]
        torso = {"hips", "spine1", "spine2", "shoulder.L", "shoulder.R", "neck", "thigh.L", "thigh.R"}
        self.shell("torso", torso, [((0, 0, hip.z - .06), (0, 0, -1)), ((0, 0, neck.z + .05), (0, 0, 1))],
                   .016, .006, self.cloth)
        z0, z1 = hip.z + .10, hip.z - .30  # pleated skirt
        nu, nv = 160, 24
        vs = []
        for j in range(nv):
            t = j / (nv - 1)
            for i in range(nu):
                a = 2 * math.pi * i / nu
                fold = 1 + .10 * t * math.sin(13 * a) + .03 * t * math.sin(23 * a + 1)
                vs.append((math.sin(a) * (.178 + .072 * t) * fold, .012 - math.cos(a) * (.138 + .085 * t) * fold,
                           z0 + (z1 - z0) * t))
        sk = mesh_obj("skirt", vs, grid_faces(nu, nv, True), self.cloth)
        modifier(sk, "SOLIDIFY", thickness=.008)
        self.attach(sk, "hips")

        def band(name, z, h, k, mat, rx=.186, ry=.147):
            v2 = [(math.sin(a) * rx * k, .012 - math.cos(a) * ry * k, z + dz) for dz in (-h / 2, h / 2)
                  for a in (2 * math.pi * i / 96 for i in range(96))]
            o = mesh_obj(name, v2, grid_faces(96, 2, True), mat)
            modifier(o, "SOLIDIFY", thickness=.010, offset=1)
            modifier(o, "BEVEL", width=.003, segments=2, limit_method="ANGLE")
            self.attach(o, "hips")
        band("belt", z0, .055, 1.02, self.leather)
        hv = []  # gold hem, following the pleats
        for t in (.955, 1.0):
            for i in range(nu):
                a = 2 * math.pi * i / nu
                fold = 1 + .10 * t * math.sin(13 * a) + .03 * t * math.sin(23 * a + 1)
                hv.append((math.sin(a) * ((.178 + .072 * t) * fold + .003),
                           .012 - math.cos(a) * ((.138 + .085 * t) * fold + .003), z0 + (z1 - z0) * t))
        hem = mesh_obj("hem", hv, grid_faces(nu, 2, True), self.gold)
        modifier(hem, "SOLIDIFY", thickness=.012, offset=0)
        self.attach(hem, "hips")
        y = .012 - .147 * 1.02 - .018
        for size, loc in (((.085, .014, .014), (0, y, z0 + .035)), ((.085, .014, .014), (0, y, z0 - .035)),
                          ((.014, .014, .084), (-.036, y, z0)), ((.014, .014, .084), (.036, y, z0)),
                          ((.04, .012, .010), (.012, y - .004, z0))):
            self.attach(box("buckle", size, loc, self.gold, .004), "hips")
        self.attach(box("pouch", (.05, .09, .12), (-.205, -.02, z0 - .06), self.leather, .014), "hips")

    def helmet_and_hood(self):
        h = self.J["head"]
        c = V((0, h.y - .030, h.z + .085))
        nu, nv, vs = 64, 48, []  # keeled helmet
        for j in range(nv):
            ph = math.pi * j / (nv - 1)
            for i in range(nu):
                a = 2 * math.pi * i / nu
                x, y, z = math.sin(ph) * math.sin(a), -math.sin(ph) * math.cos(a), math.cos(ph)
                front = max(0, -y)
                keel = .20 * front * math.exp(-(x / .22) ** 2)
                jaw = 1 - .34 * max(0, -z) ** 1.5
                vs.append(c + V((x * .090 * jaw, (y - keel) * .108, z * .135)))
        o = mesh_obj("helmet", vs, grid_faces(nu, nv, True), self.steel)
        self.attach(o, "head")

        self.attach(cyl("gorget", .082, .15, c + V((0, .035, -.135)), self.steel, r2=.068, bevel=.004), "neck")

        def on_face(x, z):  # helmet surface point, pushed out a little
            nx, nz = x / .090, z / .135
            if nz < 0:
                nx /= (1 - .34 * (-nz) ** 1.5)
            y = math.sqrt(max(0, 1 - nx * nx - nz * nz))
            return c + V((x, -(y + .20 * y * math.exp(-(nx * math.sqrt(max(.01, 1 - nz * nz)) / .22) ** 2)) * .108 - .0025, z))
        for sx in (-1, 1):  # slanted, glowing eye slits
            pts = [(on_face(sx * (.012 + .05 * t), .010 + .020 * t + dz * (1 - .5 * t))) for dz in (-.0065, .0065)
                   for t in [i / 11 for i in range(12)]]
            self.attach(mesh_obj("slit", pts, grid_faces(12, 2), self.visor), "head")
            for k in range(4):  # breathing vents
                pts = [on_face(sx * (.014 + .007 * k + .010 * t), -.045 - .012 * k + dz) for dz in (-.002, .002)
                       for t in (0, .5, 1)]
                self.attach(mesh_obj("vent", pts, grid_faces(3, 2), self.dark), "head")

        nu, nv, vs = 72, 30, []  # hood: arcs from the front rim to the back of the head
        for j in range(nv):
            v = j / (nv - 1)
            s = math.sqrt(max(.0004, 1 - (max(0, v - .22) / .80) ** 2.4))
            y = c.y - .135 + .30 * v
            for i in range(nu):
                a = rad(-152 + 304 * i / (nu - 1))
                peak = .024 * math.exp(-(a / .35) ** 2)
                low = max(0, -math.cos(a))
                x = math.sin(a) * (.132 + .045 * low) * s
                z = math.cos(a) * (.172 + peak + .03 * low) * s
                lean = -.028 * math.cos(a) if v < .2 else 0
                wob = .004 * math.sin(9 * a + 7 * v)
                vs.append(c + V((x + wob, y - c.y + lean * (1 - v / .2) + .02 * low, z - .012 * v)))
        hood = mesh_obj("hood", vs, grid_faces(nu, nv), self.cloak)
        modifier(hood, "SOLIDIFY", thickness=.010, offset=1)
        modifier(hood, "SUBSURF", levels=1, render_levels=1)
        self.attach(hood, "head")

        n = self.J["neck"]
        nu, nv, vs = 128, 26, []  # mantle over the shoulders
        for j in range(nv):
            t = j / (nv - 1)
            for i in range(nu):
                a = 2 * math.pi * i / nu
                fold = 1 + .035 * t * math.sin(13 * a + .6) + .015 * math.sin(6 * a) * t
                rx, ry = .092 + .165 * t ** .8, .105 + .055 * t ** .7
                vs.append((math.sin(a) * rx * fold, n.y - .012 - math.cos(a) * ry * fold,
                           n.z + .065 - .02 * t - .16 * t ** 2.1 - .035 * t * max(0, math.cos(a))))
        m = mesh_obj("mantle", vs, grid_faces(nu, nv, True), self.cloak)
        modifier(m, "SOLIDIFY", thickness=.010, offset=1)
        self.attach(m, "spine2")
        for sx in (-1, 1):  # six-sided clasps joined by a chain
            p = V((sx * .085, n.y - .180, n.z - .075))
            self.attach(cyl("clasp", .034, .014, p, self.gold, (rad(90), 0, 0), 6, bevel=.003), "spine2")
            self.attach(cyl("gem", .017, .02, p, self.steel, (rad(90), 0, 0), 6), "spine2")
        for k in range(11):
            t = k / 10
            p = V((-.06 + .12 * t, n.y - .188, n.z - .080 - .006 * math.sin(math.pi * t)))
            self.attach(ball("link", .0075, p, self.gold, sub=2), "spine2")

    # cape: rebuilt every frame
    NU, NV = 110, 60

    def cape_points(self, f):
        n = self.J["neck"]
        t = f / FPS
        gust = smooth(CATCH - 1, CATCH + 5, f) * (1 - smooth(CATCH + 14, CATCH + 50, f))
        charge = smooth(IGNITE, IGNITE + 14, f)
        out = []
        for j in range(self.NV):
            v = j / (self.NV - 1)
            for i in range(self.NU):
                u = -1 + 2 * i / (self.NU - 1)
                a = u * rad(98)
                ph = 5.2 * v - 4.2 * t
                fold = math.sin(8.5 * u + .5 * math.sin(2 * t + 3 * v)) * .032 * v ** .7
                fold += math.sin(19 * u + 1.3) * .010 * v
                sway = (.022 + .03 * charge + .05 * gust) * v ** 1.6
                w = .235 + .17 * v ** .8 + .10 * gust * v ** 1.5 + fold
                d = .115 + .16 * v ** .9 + (.62 * gust + .05 * charge) * v ** 1.8 + fold
                x = math.sin(a) * w + sway * math.sin(ph + 2 * u) * .8
                y = n.y + .02 + max(-.10, math.cos(a)) * d + sway * math.sin(ph * 1.2 + 3 * u)
                z = n.z - .03 - .035 * math.sin(a) ** 2 * (1 - v) - (n.z - .10) * v + (.42 * gust + .02 * charge) * v ** 2.4
                out.append((x, y, z + .012 * v * math.sin(6 * u + 2.4 * t)))
        return out

    def build_cape(self):
        self.cape = mesh_obj("cape", self.cape_points(1), grid_faces(self.NU, self.NV), self.cloak)
        modifier(self.cape, "SOLIDIFY", thickness=.010)

    def animate(self):
        idle = dict(raise_arm={"L": -30, "R": -30}, arm_forward={"L": 6, "R": 4}, elbow={"L": 16, "R": 18},
                    curl={"L": 28, "R": 30}, thumb={"L": 20, "R": 20}, leg_forward={"L": 0, "R": 0}, spine_twist=0.01,
                    head_nod=6, head_turn=0.01, twist={"L": 20, "R": 20})
        def mix(**kw):
            d = {k: (dict(v) if isinstance(v, dict) else v) for k, v in idle.items()}
            for k, v in kw.items():
                if isinstance(v, dict):
                    d[k].update(v)
                else:
                    d[k] = v
            return d
        up = dict(raise_arm={"L": -14, "R": -27}, arm_forward={"L": 62, "R": 2}, elbow={"L": 62, "R": 26})
        rest(self.rig, 1)
        for fr, p in ((1, idle), (16, mix(head_nod=9)), (24, mix(arm_forward={"L": -4}, head_nod=4, spine_twist=-4)),
                      (IGNITE + 2, mix(**up, curl={"L": 8, "R": 45}, head_turn=14, head_nod=-6, spine_twist=5)),
                      (CATCH - 3, mix(**up, curl={"L": 4, "R": 50}, head_turn=20, head_nod=-10, spine_twist=6)),
                      (CATCH + 2, mix(raise_arm={"L": -10, "R": -24}, arm_forward={"L": 54, "R": 0},
                                      elbow={"L": 74, "R": 30}, curl={"L": 72, "R": 62}, head_turn=8, spine_twist=11,
                                      spine_bend=-4)),
                      (CATCH + 14, mix(**up, curl={"L": 72, "R": 58}, head_turn=2, head_nod=4, spine_twist=3)),
                      (FLARE, mix(**up, curl={"L": 74, "R": 58}, head_nod=8, spine_twist=2)),
                      (FRAMES, mix(raise_arm={"L": -13, "R": -27}, arm_forward={"L": 66, "R": 2},
                                   elbow={"L": 62, "R": 26}, curl={"L": 74, "R": 62}, head_nod=11, spine_twist=0.01))):
            body_pose(self.rig, fr, **p)

    def hand(self):
        pb = self.rig.pose.bones
        a = self.rig.matrix_world @ pb["hand.L"].tail
        b = self.rig.matrix_world @ pb["middle2.L"].tail
        return (a + b) / 2


# -------------------------------------------------------------- the hammer
def build_hammer(w):
    """Origin sits at the grip. Six-sided iron head, bronze bands, glowing seams, an ochre strap."""
    root = link(bpy.data.objects.new("hammer", None))
    iron = textured("iron", (0.16, 0.13, 0.12), (0.3, 0.25, 0.23), 0.42, 1.0, 12, 0.35)
    rune = looks.principled("rune", (0, 0, 0), 0.4, emit=(0.3, 0.7, 1), emit_strength=4)
    parts = [cyl("handle", .017, .34, (0, 0, .03), w.leather, bevel=.002)]
    parts += [cyl("wrap", .0195, .008, (0, 0, -.10 + .032 * k), w.gold, bevel=.002) for k in range(8)]
    parts.append(cyl("pommel", .026, .03, (0, 0, -.15), w.gold, n=6, bevel=.004))
    ax = (0, rad(90), 0)
    parts.append(cyl("block", .088, .24, (0, 0, .27), iron, ax, 6, bevel=.008))
    for sx in (-1, 1):
        parts.append(cyl("bandH", .097, .028, (sx * .085, 0, .27), w.gold, ax, 6, bevel=.005))
        parts.append(cyl("face", .083, .035, (sx * .135, 0, .27), iron, ax, 6, bevel=.010))
        parts.append(cyl("ring", .045, .004, (sx * .1535, 0, .27), rune, ax, 6))
        parts.append(cyl("ringin", .037, .006, (sx * .1540, 0, .27), iron, ax, 6))
    parts.append(box("seam", (.10, .1545, .010), (0, 0, .27), rune, 0))
    for p in parts:
        p.parent = root
    root.rotation_mode = "QUATERNION"
    return root, rune


def hammer_state(f, hand):
    """World position and rotation of the hammer. It spins in from the sky, then sits in the hand."""
    final = mathutils.Euler((rad(6), rad(12), rad(28))).to_quaternion()
    if f < CATCH:
        t = max(0.0, (f - 12) / (CATCH - 12))
        k = t ** 1.5
        a, b, c = V((1.0, 46, 15)), V((1.7, 9, 4.6)), hand + V((.05, .1, 0))
        p = a * (1 - k) ** 2 + b * 2 * k * (1 - k) + c * k * k
        spin = mathutils.Quaternion((0.2, 1, 0), (1 - t) * 2 * math.pi * 4)
        return p, final @ spin
    d = f - CATCH
    kick = math.exp(-d / 5) * math.sin(d * 1.1) * .35
    hum = .012 * math.sin(d * 1.9)
    return hand.copy(), final @ mathutils.Quaternion((0, 1, 0), kick + hum)


def simulate_strap(states):
    """Verlet rope from the pommel; states: list of (pos, quat) per frame."""
    n, seg, sub = 26, .030, 6
    anchor0 = states[0][0] + states[0][1] @ V((0, 0, -.165))
    pts = [anchor0 - V((0, 0, seg * i)) for i in range(n)]
    old = [p.copy() for p in pts]
    out = []
    for k, (p, q) in enumerate(states):
        p0, q0 = states[max(0, k - 1)]
        for s in range(sub):
            t = (s + 1) / sub
            a = p0.lerp(p, t) + q0.slerp(q, t) @ V((0, 0, -.165))
            wind = V((.8 * math.sin(k * .31), 1.1, .3 * math.sin(k * .47))) * .9
            for i in range(1, n):
                vel = (pts[i] - old[i]) * .985
                old[i] = pts[i].copy()
                pts[i] = pts[i] + vel + (V((0, 0, -9.8)) + wind * (.5 + i / n)) * (1 / (FPS * sub)) ** 2
            pts[0] = a
            for _ in range(24):
                pts[0] = a
                for i in range(n - 1):
                    d = pts[i + 1] - pts[i]
                    L = d.length or 1e-6
                    c = d * ((L - seg) / L)
                    if i == 0:
                        pts[1] -= c
                    else:
                        pts[i] += c / 2
                        pts[i + 1] -= c / 2
        for i in range(1, n):  # no visible stretch, however fast the hammer moves
            d = pts[i] - pts[i - 1]
            if d.length > seg:
                pts[i] = pts[i - 1] + d.normalized() * seg
        out.append([x.copy() for x in pts])
    return out


def ribbon(pts, f):
    vs = []
    for i, p in enumerate(pts):
        a = .35 + .045 * i + .15 * math.sin(f * .12 + i * .2)
        side = V((math.cos(a), math.sin(a), 0)) * .016
        vs += [p - side, p + side]
    return vs


# -------------------------------------------------------------- energy
class Energy:
    def __init__(self, rng):
        self.rng = rng
        self.core, self.core_s = fx.emissive("e_core", (1.0, .50, .16), 5)
        self.arc, self.arc_s = fx.emissive("e_arc", (.22, .52, 1.0), 9)
        self.sparkm, self.spark_s = fx.emissive("e_spark", (1.0, .62, .25), 24)
        self.ringm, self.ring_s = fx.emissive("e_ring", (.35, .62, 1.0), 4)
        self.halo = looks.xray("halo", (.4, .7, 1.0), 2.4, .22)
        self.ball = ball("core", 1, (0, 0, 0), self.core)
        self.shell = ball("halo", 1, (0, 0, 0), self.halo)
        self.rest = [v.co.copy() for v in self.ball.data.vertices]
        L = bpy.data.lights.new("eL", "POINT")
        L.color, L.shadow_soft_size = (.55, .78, 1), .08
        self.light = link(bpy.data.objects.new("eL", L))
        self.ring = mesh_obj("shock", [(math.cos(a) * r, 0, math.sin(a) * r) for r in (.982, 1) for a in
                                       (2 * math.pi * i / 96 for i in range(96))], grid_faces(96, 2, True), self.ringm)
        self.temp = []
        self.sparks = []
        for _ in range(170):  # (birth frame, velocity, life, size)
            burst = rng.random() < .55
            born = CATCH + rng.randint(0, 2) if burst else rng.randint(IGNITE, FRAMES)
            d = V((rng.gauss(0, 1), rng.gauss(0, 1) - .3, rng.gauss(.35, 1))).normalized()
            self.sparks.append((born, d * rng.uniform(1.0, 4.2) * (1 if burst else .35), rng.randint(9, 26),
                                rng.uniform(.0022, .005)))
        self.spark_obj = mesh_obj("sparks", [(0, 0, 0)] * 3, [(0, 1, 2)], self.sparkm)

    def update(self, f, c, cam, hand_at):
        for o in self.temp:
            d = o.data
            bpy.data.objects.remove(o)
            bpy.data.curves.remove(d)
        self.temp = []
        on = smooth(IGNITE - 2, IGNITE + 12, f)
        burst = math.exp(-abs(f - CATCH - 1) / 4.5) if f >= CATCH - 2 else 0
        flare = smooth(FLARE, FLARE + 16, f)
        rng = random.Random(f * 7 + 1)
        flick = .85 + .3 * rng.random()
        level = on * (.75 + 1.7 * burst + .45 * flare) * flick
        r = .034 * on * (1 + 1.1 * burst + .35 * flare)
        self.shell.hide_render = True  # glow comes from the bloom pass in finish.py
        for o in (self.ball, self.light):
            o.hide_render = on < .02
            o.location = c
        for v, p in zip(self.ball.data.vertices, self.rest):
            v.co = p * (r * (1 + .55 * mathutils.noise.noise(p * 2.1 + V((0, 0, f * .35)))))
        self.ball.data.update()
        self.shell.scale = (r * 2.0,) * 3
        self.light.data.energy = 26 * level
        self.light.location = c + V((0, -.14, .03))
        if on > .05:
            for k in range(int(7 + 9 * burst + 6 * flare)):
                d = V((rng.gauss(0, 1), rng.gauss(-.4, .8), rng.gauss(0, 1))).normalized()
                L = rng.uniform(.10, .24) * on * (1 + 1.6 * burst + .7 * flare)
                self.temp.append(fx._curve("arc", fx._jagged(c + d * r * .5, c + d * L, rng, 9, .16),
                                           rng.uniform(.0004, .0011) * (c - cam).length ** .8, self.arc))
        # sparks: motion-stretched slivers
        vs, fs = [], []
        for born, vel, life, size in self.sparks:
            age = f - born
            if not 0 <= age < life:
                continue
            t = age / FPS
            base = hand_at[born]
            p = base + vel * t * (1 - .35 * t) + V((0, 0, -2.6)) * t * t
            v = vel + V((0, 0, -5.2)) * t
            if p.z < .01 or (p - cam).length < 2.0 or (p - base).length > 1.6:
                continue
            tail = p - v * .016
            side = v.cross(p - cam).normalized() * size * (1 - age / life)
            n = len(vs)
            vs += [p - side, p + side, tail]
            fs.append((n, n + 1, n + 2))
        me = self.spark_obj.data
        me.clear_geometry()
        me.from_pydata([tuple(v) for v in vs] or [(0, 0, -5)] * 3, [], fs or [(0, 1, 2)])
        s = f - CATCH
        self.ring.hide_render = not 0 <= s < 9
        self.ring.location = c
        if s >= 0:
            self.ring_s.default_value = 5 * max(0, 1 - s / 9) ** 1.5
        self.ring.scale = (.08 + .24 * max(0, s) ** .85,) * 3
        self.ring.rotation_euler = (c - cam).to_track_quat("Y", "Z").to_euler()
        return level


def camera_state(f):
    """Full-body hero framing, a push in for the catch, then a slow creep to the face."""
    keys = [(1, V((.42, -5.1, .92)), V((.06, 0, 1.0)), 50), (30, V((.40, -4.8, .92)), V((.08, 0, 1.03)), 50),
            (CATCH - 2, V((.30, -4.3, 1.0)), V((.12, 0, 1.16)), 50), (CATCH + 5, V((.32, -4.5, 1.0)), V((.10, 0, 1.13)), 48),
            (FLARE - 6, V((-.40, -3.5, 1.15)), V((.14, 0, 1.32)), 52), (FRAMES, V((-.30, -2.75, 1.30)), V((.20, 0, 1.52)), 54)]
    for (a, p, q, l), (b, p2, q2, l2) in zip(keys, keys[1:]):
        if f <= b:
            t = smooth(a, b, f)
            pos, aim, lens = p.lerp(p2, t), q.lerp(q2, t), l + (l2 - l) * t
            break
    k = math.exp(-(f - CATCH) / 5) if f >= CATCH else 0
    n = mathutils.noise.noise
    jit = V((n(V((f * .9, 0, 0))), 0, n(V((0, f * .9, 4))))) * (.004 + .075 * k)
    return pos + jit, aim + jit * .6, lens


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", default=str(Path("~/.cache/shorts3d/human_base_meshes_bundle.blend").expanduser()))
    ap.add_argument("--only", default="")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, FRAMES
    looks.render_settings(scene, a.width, a.width * 16 // 9, a.samples, FPS)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.cycles.transparent_max_bounces = 12
    if a.threads:
        scene.render.threads_mode, scene.render.threads = "FIXED", a.threads
    rng = random.Random(11)
    sky(scene)
    build_city(rng)
    w = Warrior(a.bundle)
    w.animate()
    hammer, rune = build_hammer(w)
    cam = looks.camera(scene, (0, -5, 1), (0, 0, 1), 50)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 0.9
    strap = mesh_obj("strap", [(0, 0, 0)] * 52, grid_faces(2, 26), looks.principled("strapm", (.75, .36, .08), .6))
    modifier(strap, "SOLIDIFY", thickness=.004)
    modifier(strap, "SUBSURF", levels=1, render_levels=2)
    en = Energy(rng)

    hands, states = {}, []
    for f in range(1, FRAMES + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        hands[f] = w.hand()
        states.append(hammer_state(f, hands[f]))
    for k, (p, q) in enumerate(states):  # keyed, so the fast flight gets motion blur
        if k and q.dot(states[k - 1][1]) < 0:
            q.negate()
        hammer.location, hammer.rotation_quaternion = p, q
        hammer.keyframe_insert("location", frame=k + 1)
        hammer.keyframe_insert("rotation_quaternion", frame=k + 1)
    fx._linear(hammer)
    scene.render.use_motion_blur, scene.render.motion_blur_shutter = True, 0.4
    ropes = simulate_strap(states)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in [int(x) for x in a.only.split(",") if x] or range(1, FRAMES + 1):
        dest = out / f"{f:05d}.png"
        if dest.exists():
            continue
        scene.frame_set(f)
        pos, aim, lens = camera_state(f)
        looks.aim(cam, pos, aim)
        cam.data.lens = lens
        cam.data.dof.focus_distance = (V((0, -.1, 1.2)) - pos).length
        for v, p in zip(strap.data.vertices, ribbon(ropes[f - 1], f)):
            v.co = p
        strap.data.update()
        for v, p in zip(w.cape.data.vertices, w.cape_points(f)):
            v.co = p
        w.cape.data.update()
        lvl = en.update(f, hands[f], pos, hands)
        rune.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3 + 9 * lvl
        w.visor.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
            4 + 5 * smooth(IGNITE, IGNITE + 10, f) + 26 * smooth(FLARE, FLARE + 14, f)
        scene.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)


if __name__ == "__main__":
    sys.exit(main())

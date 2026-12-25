"""History shots: a relief map built from real elevation data, a miniature battlefield and a revision card.

visual.type:
  "map"     relief map of Central Asia and North India. Keys: places, route, realms, texts, camera.
  "battle"  toy-soldier battlefield. Keys: babur, lodi, carts, guns, fire, sweep, texts, camera.
  "slabs"   stone slabs with dates and names popping in one by one (revision cards).
Times are fractions of the shot. Map positions are [lon, lat]. On the battlefield Babur's army looks
along +Y and Ibrahim Lodi's along -Y."""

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

from . import fx, kit, looks, props

V = mathutils.Vector
M = mathutils.Matrix
R = math.radians
CACHE = Path("~/.cache/shorts3d").expanduser()
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/6/{x}/{y}.png"
RIVERS = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
          "ne_50m_rivers_lake_centerlines.geojson")

GOLD = (1.0, 0.72, 0.22)
TEAL = (0.02, 0.42, 0.5)
RED = (0.62, 0.05, 0.04)


# ------------------------------------------------------------------ common
def _begin(frames, ctx):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    looks.render_settings(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["fps"])
    return scene


def _grade(scene):
    """Plain sRGB output: AgX washes out the flat toy colours and the title text."""
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"


def _type(o, size):
    """Lighter bevel and wider tracking so heavy 3D letters stay readable when small."""
    o.data.bevel_depth = size * 0.006
    o.data.space_character = 1.06
    return o


def _sun(scene, direction, energy, color, angle=3):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.color, l.angle = energy, color, R(angle)
    o = bpy.data.objects.new("sun", l)
    o.rotation_euler = V(direction).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


def _camera(scene, cam, frames, conv=lambda p: V(p)):
    tgt = kit.empty("cam_target")
    c = looks.camera(scene, tuple(conv(cam["from"])), tuple(conv(cam["target"])), lens=cam.get("lens", 35))
    c.data.clip_end = 500
    tc = c.constraints.new("TRACK_TO")
    tc.target, tc.track_axis, tc.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, a, b in ((1, "from", "target"), (frames, "to", "target_to")):
        props.key(c, f, location=conv(cam.get(a, cam["from"])))
        props.key(tgt, f, location=conv(cam.get(b, cam["target"])))
    return c


def _label(cam, text, loc, size, color, frames, pop=None, glow=0.9):
    """3D text that always faces the camera."""
    o = fx.text(text, looks.principled("lbl", (0, 0, 0), 0.9, emit=color, emit_strength=glow), loc, size=size, depth=size * 0.12)
    c = o.constraints.new("COPY_ROTATION")
    c.target = cam
    _type(o, size)
    o.visible_shadow = False
    if pop is not None:
        fx.pop_in(o, kit.key_frac(frames, pop))
    return o


def _screen_texts(scene, cam, texts, frames):
    """Titles fixed to the camera: at = [x, y] in half-frame units (-1..1), size relative to the frame width."""
    bpy.context.view_layer.update()
    d = 1.0
    sx = d * 36 / cam.data.lens / 2 * scene.render.resolution_x / scene.render.resolution_y
    sy = d * 36 / cam.data.lens / 2
    for t in texts:
        col = tuple(t.get("color", GOLD))
        m = looks.principled("title", (0, 0, 0), 0.9, emit=col, emit_strength=0.85)
        o = fx.text(t["text"], m, (t["at"][0] * sx, t["at"][1] * sy, -d), size=t["size"] * sx, depth=0.004, rotation=(0, 0, 0))
        _type(o, t["size"] * sx)
        o.parent = cam
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        if t.get("pop") is not None:
            fx.pop_in(o, kit.key_frac(frames, t["pop"]))


# --------------------------------------------------------------------- map
LON0, LON1, LAT0, LAT1 = 62.0, 90.0, 12.5, 42.8
KX = math.cos(R(31.5))
ZS = 0.95 / 6000.0
_DEM: dict = {}


def _fetch(url, dest):
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as r:
            dest.write_bytes(r.read())
    return dest


def _dem():
    if "z" not in _DEM:
        from PIL import Image
        x0, x1, y0, y1 = 42, 48, 23, 30
        big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                p = _fetch(TILES.format(x=x, y=y), CACHE / "dem" / f"6_{x}_{y}.png")
                a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
                big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = \
                    a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        k = np.ones(3) / 3
        for ax in (0, 1):
            big = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, big)
        _DEM.update(z=big, x0=x0, y0=y0)
    return _DEM


def elevation(lon, lat):
    d = _dem()
    lon, lat = np.asarray(lon, float), np.radians(np.asarray(lat, float))
    px = (lon + 180) / 360 * 64 * 256 - d["x0"] * 256
    py = (1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / math.pi) / 2 * 64 * 256 - d["y0"] * 256
    h, w = d["z"].shape
    return d["z"][np.clip(py.astype(int), 0, h - 1), np.clip(px.astype(int), 0, w - 1)]


def geo(lon, lat, lift=0.0):
    return V(((lon - 76) * KX, lat - 31.5, max(0.0, float(elevation(lon, lat))) * ZS + lift))


def _inside(poly, X, Y):
    r = np.zeros(X.shape, bool)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        r ^= ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1 + 1e-12) + x1)
    return r


# Rough extents around 1525, for teaching: not surveyed borders.
REALMS = {
    "lodi": [[73.2, 32.6], [74.6, 32.7], [76.2, 31.6], [77.6, 30.4], [79.6, 29.0], [82.0, 27.6], [84.6, 27.0], [86.3, 26.2],
             [86.3, 25.0], [84.0, 24.7], [81.5, 24.9], [79.6, 25.2], [78.0, 25.9], [76.9, 27.0], [75.8, 28.3], [74.2, 29.6], [72.6, 30.6]],
    "babur": [[66.0, 34.6], [67.6, 35.6], [69.5, 35.7], [71.2, 35.2], [71.4, 34.0], [70.2, 33.0], [68.6, 32.2], [66.8, 32.0], [65.2, 32.4]],
}


def _terrain(frames, realms):
    nx, ny = 520, 660
    lon, lat = np.meshgrid(np.linspace(LON0, LON1, nx), np.linspace(LAT0, LAT1, ny))
    e = elevation(lon, lat)
    sea = e <= 0
    z = np.where(sea, -0.03, e * ZS)
    co = np.stack([(lon - 76) * KX, lat - 31.5, z], -1).reshape(-1, 3)
    i = np.arange(nx * ny).reshape(ny, nx)
    faces = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("terrain")
    me.from_pydata(co.tolist(), [], faces.tolist())
    me.shade_smooth()
    stops = [0, 150, 500, 1500, 3000, 4600, 5600]
    cols = np.array([(0.20, 0.27, 0.10), (0.33, 0.33, 0.13), (0.42, 0.31, 0.15), (0.36, 0.23, 0.12), (0.30, 0.20, 0.13),
                     (0.45, 0.38, 0.32), (0.92, 0.93, 0.96)])
    rgb = np.stack([np.interp(e, stops, cols[:, k]) for k in range(3)], -1)
    rgb[sea] = (0.02, 0.10, 0.17)
    ca = me.color_attributes.new("base", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.concatenate([rgb, np.ones((ny, nx, 1))], -1).reshape(-1).astype(np.float32))
    o = bpy.data.objects.new("terrain", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("terrain")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.85
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "base"
    out = at.outputs["Color"]
    blur = np.ones(9) / 9
    for name, r in realms.items():
        mask = _inside(REALMS[name], lon, lat).astype(np.float32)
        for ax in (0, 1):
            mask = np.apply_along_axis(lambda v: np.convolve(v, blur, "same"), ax, mask)
        edge = np.clip(1 - np.abs(mask - 0.5) * 2.6, 0, 1)
        a = me.attributes.new("realm_" + name, "FLOAT", "POINT")
        a.data.foreach_set("value", (mask * 0.5 + edge * 0.5).reshape(-1).astype(np.float32))
        an = nt.nodes.new("ShaderNodeAttribute")
        an.attribute_name = "realm_" + name
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(an.outputs["Fac"], mul.inputs[0])
        t0 = r.get("at", 0)
        kit.glow_keys(mul.inputs[1], frames, ((0, 0.0 if t0 else 1.0), (t0, 0.0 if t0 else 1.0), (min(1, t0 + 0.12), 1.0)))
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(mul.outputs[0], mix.inputs["Factor"])
        nt.links.new(out, mix.inputs[6])
        mix.inputs[7].default_value = (*r["color"], 1)
        out = mix.outputs[2]
    nt.links.new(out, p.inputs["Base Color"])
    me.materials.append(m)
    # a dark plinth under the relief
    kit.box("plinth", (((LON0 + LON1) / 2 - 76) * KX, (LAT0 + LAT1) / 2 - 31.5, -0.36),
            ((LON1 - LON0) * KX + 0.3, LAT1 - LAT0 + 0.3, 0.6), kit.mat("plinth", (0.05, 0.03, 0.02), 0.5), 0.05)


def _rivers():
    data = json.loads(_fetch(RIVERS, CACHE / "rivers.geojson").read_text())
    m = kit.mat("river", (0.04, 0.3, 0.5), 0.25, emit=0.12)
    for f in data["features"]:
        g = f["geometry"]
        if not g:
            continue
        for line in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
            pts = [geo(c[0], c[1], 0.012) for c in line if LON0 < c[0] < LON1 and LAT0 < c[1] < LAT1]
            if len(pts) > 2:
                kit.curve_obj("river", pts, 0.02, m)


def build_map(spec, frames, ctx):
    scene = _begin(frames, ctx)
    fx.gradient_world(scene, horizon=(0.03, 0.07, 0.13), zenith=(0.3, 0.36, 0.5), strength=0.9)
    _sun(scene, (0.75, -0.45, -0.55), 4.2, (1.0, 0.86, 0.68))
    _terrain(frames, spec.get("realms", {}))
    _rivers()
    cs = spec["camera"]
    cam = _camera(scene, cs, frames, lambda p: geo(p[0], p[1]) + V((0, 0, p[2] if len(p) > 2 else 0)))
    for r in spec.get("routes", []):
        pts = []
        w = r["via"]
        for a, b in zip(w, w[1:]):
            n = max(6, int(math.dist(a, b) * 9))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        pts.append(tuple(w[-1]))
        zs = [geo(*p).z for p in pts]
        zs = [max(zs[max(0, i - 4):i + 5]) for i in range(len(zs))]
        zs = [sum(zs[max(0, i - 3):i + 4]) / len(zs[max(0, i - 3):i + 4]) for i in range(len(zs))]
        pts = [V((geo(*p).x, geo(*p).y, z + 0.09)) for p, z in zip(pts, zs)]
        col = tuple(r.get("color", GOLD))
        c = kit.curve_obj("route", pts, r.get("width", 0.055), kit.mat("route", col, 0.4, emit=0.8))
        t0, t1 = r.get("draw", (0.1, 0.8))
        kit.draw_on(c, frames, t0, t1)
        c.data.bevel_factor_mapping_end = "SPLINE"
    for p in spec.get("places", []):
        g = geo(*p["at"])
        col = tuple(p.get("color", (1, 0.95, 0.85)))
        s = p.get("size", 0.5)
        root = kit.empty("pin")
        root.location = g
        kit.cyl("pole", (0, 0, 0.3 * s), 0.035 * s, 0.6 * s, kit.mat("pole", (0.9, 0.9, 0.9), 0.3), parent=root)
        kit.sph("head", (0, 0, 0.7 * s), 0.17 * s, kit.mat("pin", col, 0.3, emit=1.2), parent=root)
        if p.get("pop") is not None:
            fx.pop_in(root, kit.key_frac(frames, p["pop"]))
        dx, dy = p.get("off", (0, 0))
        _label(cam, p["name"], g + V((dx, dy, 0.7 * s + 0.62 * s)), s, col, frames, p.get("pop"))
    _screen_texts(scene, cam, spec.get("texts", []), frames)
    _grade(scene)
    return scene


# --------------------------------------------------------------- miniatures
def _ell(bm, loc, scale, rot=(0, 0, 0), mi=0, seg=16):
    mx = M.Translation(loc) @ mathutils.Euler([R(a) for a in rot]).to_matrix().to_4x4() @ M.Diagonal((*scale, 1))
    vs = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1, matrix=mx)["verts"]
    _slot(vs, mi)


def _limb(bm, a, b, r1, r2, mi=0, seg=10):
    a, b = V(a), V(b)
    d = b - a
    mx = M.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d.length, matrix=mx)["verts"]
    _slot(vs, mi)


def _cube(bm, loc, size, mi=0, rot=(0, 0, 0)):
    mx = M.Translation(loc) @ mathutils.Euler([R(a) for a in rot]).to_matrix().to_4x4() @ M.Diagonal((*size, 1))
    _slot(bmesh.ops.create_cube(bm, size=1, matrix=mx)["verts"], mi)


def _slot(vs, mi):
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi
        f.smooth = True


def _mesh(name, build, mats):
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def _fused(name, build, material, voxel):
    """Join overlapping primitives into one smooth clay-like skin."""
    me = _mesh(name + "_raw", build, [material])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("remesh", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = o.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.5, 6
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return out


class Kit:
    """Shared meshes for one side. Everything faces +Y and stands on z = 0; 1 unit is about a metre."""

    def __init__(self, coat, accent, turban):
        self.m = [kit.mat("coat", coat, 0.7), kit.mat("skin", (0.42, 0.24, 0.14), 0.6), kit.mat("turban", turban, 0.7),
                  kit.mat("steel", (0.65, 0.67, 0.7), 0.3, 0.9), kit.mat("wood", (0.22, 0.11, 0.05), 0.7),
                  kit.mat("accent", accent, 0.6), kit.mat("leather", (0.09, 0.05, 0.03), 0.6)]
        self.foot = _mesh("foot", self._foot, self.m)
        self.gunner = _mesh("gunner", self._gunner, self.m)
        self.rider = _mesh("rider", self._rider, self.m)
        self._c = {}

    def _man(self, bm, z=0.0, legs=True):
        if legs:
            for x in (-0.11, 0.11):
                _limb(bm, (x, 0, z), (x, 0, z + 0.6), 0.07, 0.1, 6)
                _ell(bm, (x, 0.07, z + 0.05), (0.08, 0.16, 0.06), mi=6, seg=8)
        _limb(bm, (0, 0, z + 0.42), (0, 0, z + 0.95), 0.32, 0.19, 0, 14)
        _ell(bm, (0, 0, z + 1.15), (0.25, 0.17, 0.32), mi=0)
        _limb(bm, (0, 0, z + 0.9), (0, 0, z + 0.99), 0.215, 0.205, 5, 14)
        _limb(bm, (0, 0, z + 1.4), (0, 0, z + 1.55), 0.07, 0.07, 1)
        _ell(bm, (0, 0.01, z + 1.65), (0.125, 0.14, 0.16), mi=1)
        _ell(bm, (0, 0.07, z + 1.56), (0.09, 0.09, 0.09), mi=6, seg=8)
        _ell(bm, (0, -0.01, z + 1.76), (0.185, 0.19, 0.11), mi=2)
        _ell(bm, (0, 0, z + 1.85), (0.1, 0.1, 0.1), mi=2, seg=8)

    def _arm(self, bm, sh, el, ha):
        _limb(bm, sh, el, 0.08, 0.065, 0)
        _limb(bm, el, ha, 0.06, 0.045, 0)
        _ell(bm, ha, (0.055, 0.055, 0.055), mi=1, seg=8)

    def _foot(self, bm):
        self._man(bm)
        self._arm(bm, (0.26, 0, 1.32), (0.36, 0.12, 1.08), (0.33, 0.34, 1.12))
        self._arm(bm, (-0.26, 0, 1.32), (-0.36, 0.1, 1.05), (-0.22, 0.3, 1.0))
        _limb(bm, (0.33, 0.34, 0.05), (0.33, 0.34, 2.5), 0.02, 0.018, 4, 6)
        _limb(bm, (0.33, 0.34, 2.5), (0.33, 0.34, 2.8), 0.05, 0.0, 3, 6)
        _ell(bm, (-0.22, 0.38, 1.05), (0.3, 0.05, 0.3), mi=5)
        _ell(bm, (-0.22, 0.43, 1.05), (0.08, 0.05, 0.08), mi=3, seg=8)

    def _gunner(self, bm):
        self._man(bm)
        self._arm(bm, (0.26, 0, 1.32), (0.3, 0.2, 1.12), (0.14, 0.32, 1.36))
        self._arm(bm, (-0.26, 0, 1.32), (-0.2, 0.32, 1.18), (0.08, 0.62, 1.38))
        _limb(bm, (0.13, 0.05, 1.38), (0.1, 0.5, 1.42), 0.05, 0.035, 4, 6)
        _limb(bm, (0.12, 0.3, 1.45), (0.06, 1.35, 1.48), 0.03, 0.026, 3, 8)

    def _rider(self, bm):
        z = 0.72
        self._man(bm, z, legs=False)
        for s in (-1, 1):
            _limb(bm, (s * 0.16, 0.0, z + 0.55), (s * 0.36, 0.22, z + 0.35), 0.13, 0.09, 6)
            _limb(bm, (s * 0.36, 0.22, z + 0.35), (s * 0.36, 0.08, z - 0.08), 0.085, 0.06, 6)
        self._arm(bm, (-0.26, 0, z + 1.32), (-0.38, 0.3, z + 1.2), (-0.12, 0.72, z + 1.3))
        self._arm(bm, (0.26, 0, z + 1.32), (0.42, 0.0, z + 1.2), (0.12, 0.16, z + 1.32))
        pts = [(-0.12 , 0.72 - 0.2 * abs(k) ** 2, z + 1.3 + 0.55 * k) for k in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
        for a, b in zip(pts, pts[1:]):
            _limb(bm, a, b, 0.022, 0.022, 4, 6)
        _limb(bm, (0.0, 0.1, z + 1.32), (-0.12, 0.95, z + 1.31), 0.012, 0.01, 4, 5)

    def put(self, mesh, at, turn=0, scale=1.0, parent=None):
        o = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.scale = at, (0, 0, R(turn)), (scale,) * 3
        if parent:
            o.parent = parent
        return o

    def horse(self, coat=(0.16, 0.07, 0.03), phase=0):
        key = ("horse", coat, phase)
        if key not in self._c:
            hide = kit.mat("hide", coat, 0.5)

            def body(bm):
                _ell(bm, (0, 0, 1.12), (0.27, 0.62, 0.3))
                _ell(bm, (0, 0.45, 1.15), (0.25, 0.3, 0.32))
                _ell(bm, (0, -0.48, 1.16), (0.27, 0.32, 0.32))
                _limb(bm, (0, 0.55, 1.25), (0, 0.98, 1.72), 0.23, 0.13)
                _ell(bm, (0, 1.02, 1.74), (0.12, 0.17, 0.15))
                _limb(bm, (0, 1.02, 1.75), (0, 1.36, 1.48), 0.12, 0.075)
                _ell(bm, (0, 1.36, 1.48), (0.08, 0.09, 0.085))
                for s in (-1, 1):
                    _limb(bm, (s * 0.07, 0.95, 1.83), (s * 0.08, 0.95, 2.0), 0.05, 0.015)
                g = ((0.45, 0.75), (0.15, -0.25), (-0.2, -0.55), (0.5, 0.1)) if phase == 0 else \
                    ((-0.1, -0.35), (0.35, 0.7), (0.35, 0.05), (-0.3, -0.65))
                for (x, y0), (k, f) in zip(((0.15, 0.5), (-0.15, 0.5), (0.16, -0.55), (-0.16, -0.55)), g):
                    kn = (x, y0 + k * 0.45, 0.62)
                    _limb(bm, (x, y0, 1.05), kn, 0.15, 0.08)
                    _limb(bm, kn, (x, y0 + f * 0.62, 0.12), 0.075, 0.05)
                    _ell(bm, (x, y0 + f * 0.62, 0.09), (0.065, 0.085, 0.08))

            fused = _fused("horse", body, hide, 0.035)

            def full(bm):
                bm.from_mesh(fused)
                for f in bm.faces:
                    f.smooth = True
                for k in range(7):  # mane and tail
                    t = k / 6
                    _ell(bm, (0, 0.58 + 0.36 * t, 1.5 + 0.42 * t), (0.035, 0.11, 0.13), mi=1, seg=8)
                _limb(bm, (0, -0.76, 1.3), (0, -1.05, 1.05), 0.05, 0.08, 1)
                _limb(bm, (0, -1.05, 1.05), (0, -1.15, 0.6), 0.08, 0.02, 1)
                _ell(bm, (0, -0.02, 1.32), (0.3, 0.38, 0.16), mi=2)
            self._c[key] = _mesh("horse", full, [hide, self.m[6], self.m[5]])
        return self._c[key]

    def elephant(self):
        if "ele" not in self._c:
            grey = kit.mat("elephant", (0.17, 0.155, 0.15), 0.75)

            def body(bm):
                _ell(bm, (0, -0.1, 2.0), (0.88, 1.35, 0.95))
                _ell(bm, (0, 0.7, 2.15), (0.75, 0.7, 0.8))
                _ell(bm, (0, 1.6, 2.55), (0.58, 0.6, 0.66))
                _ell(bm, (0, 1.65, 2.95), (0.42, 0.42, 0.3))
                tr = [(0, 2.05, 2.4), (0, 2.4, 1.95), (0, 2.52, 1.4), (0, 2.5, 0.9), (0, 2.68, 0.55), (0, 2.95, 0.55)]
                rad = [0.3, 0.24, 0.19, 0.15, 0.12, 0.1]
                for a, b, r1, r2 in zip(tr, tr[1:], rad, rad[1:]):
                    _limb(bm, a, b, r1, r2)
                    _ell(bm, b, (r2, r2, r2))
                for x, y in ((0.5, 0.85), (-0.5, 0.7), (0.5, -0.95), (-0.5, -0.8)):
                    _limb(bm, (x, y, 0.0), (x, y, 1.6), 0.29, 0.36)
                for s in (-1, 1):
                    _ell(bm, (s * 0.88, 1.32, 2.45), (0.5, 0.09, 0.68), (0, 0, s * -28))
                _limb(bm, (0, -1.4, 2.2), (0, -1.6, 1.2), 0.07, 0.05)

            fused = _fused("elephant", body, grey, 0.06)
            steel, wood, acc = self.m[3], self.m[4], self.m[5]

            def full(bm):
                bm.from_mesh(fused)
                for f in bm.faces:
                    f.smooth = True
                for s in (-1, 1):
                    _limb(bm, (s * 0.3, 2.05, 2.15), (s * 0.38, 2.6, 1.85), 0.09, 0.07, 1)
                    _limb(bm, (s * 0.38, 2.6, 1.85), (s * 0.34, 3.05, 2.0), 0.07, 0.015, 1)
                    _ell(bm, (s * 0.46, 2.0, 2.65), (0.05, 0.06, 0.06), mi=4, seg=8)
                _ell(bm, (0, -0.1, 2.08), (0.93, 0.95, 0.95), mi=3, seg=24)          # caparison
                _ell(bm, (0, 1.95, 2.95), (0.3, 0.2, 0.26), mi=3)
                _cube(bm, (0, -0.1, 3.12), (1.15, 1.2, 0.16), 2)
                for x in (-0.55, 0.55):
                    _cube(bm, (x, -0.1, 3.4), (0.07, 1.2, 0.45), 2)
                for y in (-0.68, 0.48):
                    _cube(bm, (0, y, 3.4), (1.15, 0.07, 0.45), 2)
            self._c["ele"] = _mesh("elephant", full, [grey, kit.mat("tusk", (0.85, 0.78, 0.62), 0.35), wood, acc,
                                                      kit.mat("eye", (0.01, 0.01, 0.01), 0.1)])
        return self._c["ele"]

    def cannon(self):
        def full(bm):
            _limb(bm, (0, -0.8, 0.82), (0, 1.35, 1.05), 0.24, 0.16, 0, 24)
            _limb(bm, (0, 1.25, 1.04), (0, 1.42, 1.058), 0.21, 0.21, 0, 24)
            _limb(bm, (0, 1.36, 1.05), (0, 1.43, 1.06), 0.115, 0.115, 2, 20)
            for t in (0.12, 0.45, 0.75):
                y = -0.8 + 2.15 * t
                z = 0.82 + 0.23 * t
                _limb(bm, (0, y - 0.05, z), (0, y + 0.05, z + 0.01), 0.27 - 0.07 * t, 0.27 - 0.07 * t, 0, 24)
            _ell(bm, (0, -0.86, 0.81), (0.2, 0.14, 0.2), mi=0)
            for s in (-1, 1):
                _cube(bm, (s * 0.3, -0.45, 0.6), (0.12, 1.9, 0.28), 1, (12, 0, 0))
                _wheel(bm, (s * 0.52, 0.1, 0.55), 0.55, 1, 2)
            _limb(bm, (-0.6, 0.1, 0.55), (0.6, 0.1, 0.55), 0.06, 0.06, 2)
        return _mesh("cannon", full, [kit.mat("bronze", (0.5, 0.27, 0.09), 0.32, 0.95), self.m[4], self.m[6]])

    def cart(self):
        def full(bm):
            _cube(bm, (0, 0, 0.8), (1.9, 1.1, 0.12), 0)
            for k in range(6):  # tall front boards act as a shield
                _cube(bm, (-0.8 + 0.32 * k, 0.55, 1.3), (0.29, 0.09, 1.05 + 0.08 * (k % 2)), 0)
            _cube(bm, (0, 0.61, 1.1), (1.9, 0.05, 0.1), 1)
            _cube(bm, (0, 0.61, 1.55), (1.9, 0.05, 0.1), 1)
            for s in (-1, 1):
                _wheel(bm, (s * 1.03, 0, 0.6), 0.6, 0, 1)
            _limb(bm, (0, -0.5, 0.75), (0, -1.7, 0.2), 0.06, 0.05, 0)
        return _mesh("cart", full, [kit.mat("cartwood", (0.33, 0.17, 0.07), 0.75), self.m[6]])


def _wheel(bm, c, r, wood, iron):
    n = 20
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        _limb(bm, (c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)), (c[0], c[1] + r * math.cos(b), c[2] + r * math.sin(b)),
              0.055, 0.055, wood, 8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        _limb(bm, c, (c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)), 0.035, 0.03, wood, 6)
    _limb(bm, (c[0] - 0.1, c[1], c[2]), (c[0] + 0.1, c[1], c[2]), 0.11, 0.11, iron, 12)


def _flag(at, height, color, parent=None, turn=0):
    root = kit.empty("flag")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    kit.cyl("pole", (0, 0, height / 2), 0.035, height, kit.mat("pole", (0.25, 0.13, 0.06), 0.6), parent=root, verts=8)
    n = 12
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        h = 1.15 * (1 - t)
        y = math.sin(t * 7) * 0.12 * t
        vs += [(t * 1.9, y, height - 0.05 - 0.55 + h / 2), (t * 1.9, y, height - 0.05 - 0.55 - h / 2)]
    for i in range(n):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("cloth")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(kit.mat("cloth", color, 0.7, emit=0.15))
    o = bpy.data.objects.new("cloth", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    if parent:
        root.parent = parent
    return root


def _smoke_mat(color=(0.75, 0.7, 0.64), density=0.5):
    m = bpy.data.materials.new("smoke")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.6
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = density, 0.0
    d = nt.nodes.new("ShaderNodeBsdfDiffuse")
    d.inputs["Color"].default_value = (*color, 1)
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mr.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(d.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def _shot_fired(at, frames, t, smoke, flash, seed):
    """Muzzle flash, then a rolling bank of smoke drifting forward."""
    rng = random.Random(seed)
    f0 = kit.key_frac(frames, t)
    fl = kit.sph("flash", at, 1.0, flash, scale=(1, 1, 1))
    for f, s in ((1, 0), (f0 - 1, 0), (f0, 0.75), (f0 + 2, 0.45), (f0 + 4, 0)):
        props.key(fl, max(1, f), scale=(s * 0.7, s * 1.6, s * 0.7))
    l = bpy.data.lights.new("flash", "POINT")
    l.color, l.shadow_soft_size = (1, 0.6, 0.25), 0.4
    lo = bpy.data.objects.new("flash_light", l)
    lo.location = V(at) + V((0, 0.8, 0.6))
    bpy.context.scene.collection.objects.link(lo)
    for f, e in ((1, 0), (f0 - 1, 0), (f0, 2500), (f0 + 5, 0)):
        l.energy = e
        l.keyframe_insert("energy", frame=max(1, f))
    for k in range(16):
        o = kit.sph("puff", at, 1.0, smoke)
        d = V((rng.uniform(-1.1, 1.1), rng.uniform(0.5, 4.2), rng.uniform(-0.3, 1.1)))
        r = rng.uniform(0.35, 0.8)
        props.key(o, 1, scale=(0, 0, 0), location=at)
        props.key(o, max(1, f0 - 1), scale=(0, 0, 0), location=at)
        props.key(o, f0 + 5, scale=(r * 0.7,) * 3, location=V(at) + d * 0.6)
        props.key(o, f0 + 40, scale=(r * 1.5,) * 3, location=V(at) + d * 1.3 + V((0, 0, 0.7)))


def _ground():
    m = bpy.data.materials.new("plain")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 0.35, 8
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.68
    ramp.color_ramp.elements[0].color = (0.27, 0.19, 0.08, 1)
    ramp.color_ramp.elements[1].color = (0.47, 0.33, 0.17, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.35
    nt.links.new(n.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    props.floor(m, size=600)


def _along(path, t):
    """Point and heading on a polyline at t (0..1)."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = max(0.0, min(1.0, t)) * sum(seg)
    for a, b, s in zip(path, path[1:], seg):
        if d <= s or (a, b) == (path[-2], path[-1]):
            k = d / s
            return V((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 0)), math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
        d -= s


def _smooth(path, n=4):
    for _ in range(n):
        out = [path[0]]
        for a, b in zip(path, path[1:]):
            out += [[a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]]
        path = out + [path[-1]]
    return path


COATS = ((0.16, 0.07, 0.03), (0.05, 0.035, 0.03), (0.45, 0.4, 0.35))


def build_battle(spec, frames, ctx):
    scene = _begin(frames, ctx)
    fx.gradient_world(scene, **{"horizon": (1.0, 0.62, 0.34), "zenith": (0.16, 0.3, 0.55), "strength": 0.75, **spec.get("sky", {})})
    _sun(scene, spec.get("sun", (0.7, 0.35, -0.42)), spec.get("sun_energy", 4.0), (1.0, 0.8, 0.58), 2)
    _ground()
    A = Kit(TEAL, GOLD, (0.85, 0.82, 0.74))
    B = Kit(RED, (0.75, 0.45, 0.06), (0.16, 0.05, 0.04))
    rng = random.Random(spec.get("seed", 4))
    jit = lambda s=0.18: rng.uniform(-s, s)
    smoke = _smoke_mat()
    flash = kit.mat("flash", (1, 0.65, 0.25), 1, emit=30)

    def cavalry(K, root, x, y, turn=0):
        h = K.put(K.horse(rng.choice(COATS), rng.randint(0, 1)), (x, y, 0), turn, 1.0, root)
        K.put(K.rider, (0, -0.02, 0), 0, 1.0, h)
        return h

    carts = spec.get("carts")
    if carts:  # wagons lashed together across the front, guns in the gaps
        n, gap, y = carts.get("n", 6), carts.get("gap", 4.6), carts.get("y", 0)
        cm, gm = A.cart(), A.cannon()
        chain = kit.mat("chain", (0.12, 0.1, 0.09), 0.4, 0.6)
        fire = carts.get("fire", [])
        for i in range(n):
            x = (i - (n - 1) / 2) * gap
            A.put(cm, (x, y, 0), jit(3))
            if i < n - 1:
                pts = [(x + 1.0 + (gap - 2.0) * k / 10, y + 0.55, 1.15 - 0.45 * math.sin(math.pi * k / 10)) for k in range(11)]
                kit.curve_obj("rope", pts, 0.055, chain)
                gx = x + gap / 2
                A.put(gm, (gx, y - 0.9, 0), 0, 0.95)
                for dx, dy in ((-0.95, -1.9), (0.95, -2.1)):
                    A.put(A.foot if carts.get("spears") else A.gunner, (gx + dx, y + dy, 0), jit(8))
                if i < len(fire) and fire[i] is not None:
                    _shot_fired((gx, y + 0.75, 1.05), frames, fire[i], smoke, flash, i)
            for dx in (-0.55, 0.45):
                A.put(A.gunner, (x + dx, y - 1.0 + jit(0.1), 0), jit(6))
    for K, side, turn in ((A, "babur", 0), (B, "lodi", 180)):
        for blk in spec.get(side, []):
            root = kit.empty("block")
            cx, cy = blk["at"]
            root.location = (cx, cy, 0)
            nx, ny, sp = blk["cols"], blk["rows"], blk.get("gap", 1.3)
            for i in range(nx):
                for j in range(ny):
                    p = ((i - (nx - 1) / 2) * sp + jit(), (j - (ny - 1) / 2) * sp * blk.get("deep", 1.0) + jit(), 0)
                    if blk["kind"] == "horse":
                        cavalry(K, root, p[0], p[1], turn + jit(5))
                    elif blk["kind"] == "elephant":
                        e = K.put(K.elephant(), p, turn + jit(7), blk.get("scale", 1.0), root)
                        for dx, dy in ((-0.25, 0.1), (0.28, -0.3)):
                            K.put(K.foot, (dx, dy, 2.75), 0, 0.85, e)
                    else:
                        K.put(K.foot, p, turn + jit(6), 1.0, root)
            for k in range(blk.get("flags", 0)):
                _flag(((k + 0.5) / blk["flags"] * nx * sp - nx * sp / 2, 0.4, 0), blk.get("flag_h", 4.2), GOLD if K is A else RED, root,
                      jit(15))
            mv = blk.get("move")
            if mv:
                for t, dx, dy, dturn in [[0, 0, 0, 0], *mv]:
                    props.key(root, kit.key_frac(frames, t), location=(cx + dx, cy + dy, 0), rotation_euler=(0, 0, R(dturn)))
    for s in spec.get("sweeps", []):  # cavalry wheeling round a flank, following an arrow drawn on the ground
        path = _smooth(s["path"])
        n, lanes = s.get("n", 10), s.get("lanes", 2)
        t0, t1 = s.get("t", (0.1, 0.95))
        length = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
        riders = [(cavalry(A, None, 0, 0), k // lanes * 2.7 / length, (k % lanes - (lanes - 1) / 2) * 1.7, rng.random() * 6) for k in range(n)]
        reach = 1 - (n - 1) // lanes * 2.7 / length
        for f in range(1, frames + 1, 2):
            u = looks.ease(((f - 1) / max(1, frames - 1) - t0) / (t1 - t0)) * reach
            for h, back, lane, ph in riders:
                p, head = _along(path, u + (n - 1) // lanes * 2.7 / length - back)
                side = V((math.cos(R(head)), math.sin(R(head)), 0)) * lane
                p = p + side
                p.z = abs(math.sin(f * 0.55 + ph)) * 0.14 if 0 < u < reach else 0
                props.key(h, f, location=p, rotation_euler=(0, 0, R(head)))
        if s.get("arrow", True):
            m = kit.mat("arrow", GOLD, 0.5, emit=0.7)
            pts = [V((*p, 0.12)) for p in path]
            c = kit.curve_obj("arrow", pts, 0.28, m)
            kit.draw_on(c, frames, max(0, t0 - 0.05), t0 + (t1 - t0) * 0.6)
            d = (pts[-1] - pts[-2]).normalized()
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.1, depth=2.0, location=pts[-1] + d)
            hd = bpy.context.active_object
            hd.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            hd.data.materials.append(m)
            fx.pop_in(hd, kit.key_frac(frames, t0 + (t1 - t0) * 0.6))
    for d in spec.get("dust", []):
        for k in range(d.get("n", 10)):
            r = rng.uniform(0.8, 2.0) * d.get("size", 1)
            o = kit.sph("dust", (d["at"][0] + rng.uniform(-1, 1) * d["spread"][0], d["at"][1] + rng.uniform(-1, 1) * d["spread"][1],
                                 r * 0.25), r, dust_mat(), scale=(1.5, 1, 0.7))
            x, y, z = o.location
            props.key(o, 1, location=(x, y, z))
            props.key(o, frames, location=(x + rng.uniform(0.3, 1.6), y, z + 0.3))
    cam = _camera(scene, spec["camera"], frames)
    for t in spec.get("labels", []):
        _label(cam, t["text"], V(t["at"]), t["size"], tuple(t.get("color", GOLD)), frames, t.get("pop"))
    _screen_texts(scene, cam, spec.get("texts", []), frames)
    _grade(scene)
    return scene


def dust_mat():
    return bpy.data.materials.get("dust_cloud") or _dust()


def _dust():
    m = _smoke_mat((0.72, 0.52, 0.32), 0.35)
    m.name = "dust_cloud"
    return m


# ---------------------------------------------------------- revision cards
def build_slabs(spec, frames, ctx):
    scene = _begin(frames, ctx)
    fx.gradient_world(scene, horizon=(0.05, 0.16, 0.2), zenith=(0.01, 0.03, 0.06), strength=0.9)
    looks.area_light(scene, "key", (-3, -5, 5), (0, 0, 0), 650, 3, (1, 0.88, 0.7))
    looks.area_light(scene, "rim", (4, 2, 4), (0, 0, 0), 700, 2, (0.4, 0.8, 1.0))
    wall = props.floor(kit.mat("wall", (0.025, 0.06, 0.075), 0.7), size=40)
    wall.rotation_euler, wall.location = (R(90), 0, 0), (0, 0.6, 0)
    stone = kit.mat("stone", tuple(spec.get("slab_color", (0.42, 0.13, 0.07))), 0.65)
    trim = kit.mat("trim", GOLD, 0.3, 0.9)
    for s in spec["slabs"]:
        root = kit.empty("slab")
        root.location = (s.get("x", 0), 0, s["z"])
        w, h = s.get("w", 3.4), s.get("h", 0.72)
        kit.box("trim", (0, 0.05, 0), (w + 0.08, 0.2, h + 0.08), trim, 0.04, root)
        kit.box("face", (0, 0, 0), (w, 0.24, h), stone, 0.04, root)
        for t in s["text"]:
            col = tuple(t.get("color", (1, 0.95, 0.86)))
            o = fx.text(t["t"], looks.principled("st", (0, 0, 0), 0.9, emit=col, emit_strength=0.9), (t.get("x", 0), -0.14, t.get("z", 0)),
                        size=t["size"], depth=0.05)
            _type(o, t["size"])
            o.data.align_x = t.get("align", "CENTER")
            o.parent = root
        if s.get("pop") is not None:
            fx.pop_in(root, kit.key_frac(frames, s["pop"]))
    cam = _camera(scene, spec.get("camera", {"from": [0.5, -9.2, 0.2], "to": [-0.4, -8.7, 0.2], "target": [0, 0, 0]}), frames)
    _screen_texts(scene, cam, spec.get("texts", []), frames)
    _grade(scene)
    return scene


BUILDERS = {"map": build_map, "battle": build_battle, "slabs": build_slabs}

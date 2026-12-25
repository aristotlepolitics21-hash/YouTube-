"""History shots: a satellite relief map built from real elevation data, a battlefield and revision cards.

visual.type:
  "map"     relief map of Central Asia and North India. Keys: places, route, realms, texts, camera.
  "battle"  battlefield with realistic figures (realism.py). Keys: babur, lodi, carts, guns, fire, sweep, texts, camera.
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

from . import fx, kit, looks, props, realism

V = mathutils.Vector
M = mathutils.Matrix
R = math.radians
CACHE = Path("~/.cache/shorts3d").expanduser()
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/6/{x}/{y}.png"
IMAGERY = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1"
           "&LAYERS=BlueMarble_NextGeneration&SRS=EPSG:4326&BBOX=62,12.5,90,42.8&WIDTH=4096&HEIGHT=4432&FORMAT=image/jpeg")
RIVERS = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
          "ne_50m_rivers_lake_centerlines.geojson")

GOLD = (1.0, 0.72, 0.22)
TEAL = (0.010, 0.055, 0.095)
RED = (0.20, 0.014, 0.011)


# ------------------------------------------------------------------ common
def _begin(frames, ctx):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    looks.render_settings(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["fps"])
    return scene


def _grade(scene, exposure=0.35):
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure


def _sky(scene, name, strength=1.0, turn=0):
    w = bpy.data.worlds.new("sky")
    scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    tc, mp, e = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
    mp.inputs["Rotation"].default_value = (0, 0, R(turn))
    e.image = bpy.data.images.load(realism.hdri(name))
    l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs[0], e.inputs["Vector"])
    l.new(e.outputs[0], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = strength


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


# --------------------------------------------------------------------- map
LON0, LON1, LAT0, LAT1 = 62.0, 90.0, 12.5, 42.8
KX = math.cos(R(31.5))
ZS = 0.8 / 6000.0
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
    px, py = np.clip(px - 0.5, 0, w - 2), np.clip(py - 0.5, 0, h - 2)
    x, y = px.astype(int), py.astype(int)
    fx_, fy = px - x, py - y
    z = d["z"]
    return (z[y, x] * (1 - fx_) + z[y, x + 1] * fx_) * (1 - fy) + (z[y + 1, x] * (1 - fx_) + z[y + 1, x + 1] * fx_) * fy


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
    nx, ny = 760, 960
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
    uv = me.uv_layers.new(name="geo")
    vi = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    flat = np.stack([(lon - LON0) / (LON1 - LON0), (lat - LAT0) / (LAT1 - LAT0)], -1).reshape(-1, 2)
    uv.data.foreach_set("uv", flat[vi].reshape(-1).astype(np.float32))
    o = bpy.data.objects.new("terrain", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("terrain")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.85
    at = nt.nodes.new("ShaderNodeTexImage")  # NASA Blue Marble, public domain
    at.image = bpy.data.images.load(str(_fetch(IMAGERY, CACHE / "bluemarble.jpg")))
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 1.05, 1.5
    nt.links.new(at.outputs["Color"], hs.inputs["Color"])
    out = hs.outputs[0]
    blur = np.ones(11) / 11
    for name, r in realms.items():
        mask = _inside(REALMS[name], lon, lat).astype(np.float32)
        for ax in (0, 1):
            mask = np.apply_along_axis(lambda v: np.convolve(v, blur, "same"), ax, mask)
        edge = np.clip(1 - np.abs(mask - 0.5) * 2.6, 0, 1)
        a = me.attributes.new("realm_" + name, "FLOAT", "POINT")
        a.data.foreach_set("value", (mask * 0.30 + edge * 0.62).reshape(-1).astype(np.float32))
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
                kit.curve_obj("river", pts, 0.012, m)


def build_map(spec, frames, ctx):
    scene = _begin(frames, ctx)
    fx.gradient_world(scene, horizon=(0.10, 0.17, 0.27), zenith=(0.3, 0.38, 0.5), strength=0.8)
    _sun(scene, (0.75, -0.45, -0.5), 4.6, (1.0, 0.9, 0.76), 1)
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
    _grade(scene)
    return scene


# ----------------------------------------------------------------- figures
class Kit:
    """One side's figures, sharing meshes. Everything faces +Y, stands on z = 0 and is in metres."""

    def __init__(self, bundle, side, coat, sash, turban, trappings, kulah):
        self.lib = realism.library(bundle)
        self.people = realism.people_materials(coat, sash, turban, kulah)
        self.trappings = trappings
        self._c = {}
        d = lambda n: self._dress(n, self.people)
        if side == "mughal":
            self.ranks, self.gunner, self.rider = [d("mughal_spear"), d("mughal_spear"), d("mughal_bow")], d("mughal_gun"), d("mughal_ride")
        else:
            self.ranks, self.rider = [d("afghan_spear"), d("afghan_spear"), d("afghan_mail")], d("afghan_ride")

    def _dress(self, name, mats):
        me = self.lib[name].copy()
        for i, m in enumerate(mats):
            me.materials[i] = m
        return me

    def put(self, mesh, at, turn=0, scale=1.0, parent=None):
        o = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.scale = at, (0, 0, R(turn)), (scale,) * 3
        if parent:
            o.parent = parent
        return o

    def horse(self, coat):
        if coat not in self._c:
            self._c[coat] = self._dress("horse", realism.horse_materials(coat, self.trappings))
        return self._c[coat]

    def mounted(self, coat, at, turn=0, parent=None):
        h = self.put(self.horse(coat), at, turn, 1.0, parent)
        self.put(self.rider, tuple(self.lib["horse"]["seat"]), 0, 1.0, h)
        return h

    def elephant(self, at, turn=0, scale=1.0, parent=None):
        if "ele" not in self._c:
            self._c["ele"] = self._dress("elephant", realism.elephant_materials(self.trappings))
        e = self.put(self._c["ele"], at, turn, scale, parent)
        x, y, z = self.lib["elephant"]["deck"]
        for dx, dy, me in ((-0.24, 0.28, self.ranks[-1]), (0.24, -0.25, self.ranks[0])):
            self.put(me, (x + dx, y + dy, z), 0, 0.92, e)
        return e

    def cannon(self):
        L, C = realism.limb, realism.cube

        def full(bm):
            prof = [(-0.86, 0.2), (-0.8, 0.27), (-0.72, 0.27), (-0.7, 0.24), (-0.2, 0.225), (-0.18, 0.25), (-0.1, 0.25), (-0.08, 0.21),
                    (0.5, 0.19), (0.52, 0.215), (0.6, 0.215), (0.62, 0.18), (1.2, 0.16), (1.26, 0.2), (1.4, 0.215), (1.42, 0.2)]
            for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
                L(bm, (0, y0, 0.82 + 0.107 * (y0 + 0.8)), (0, y1, 0.82 + 0.107 * (y1 + 0.8)), r0, r1, 0, 32)
            L(bm, (0, 1.36, 1.051), (0, 1.426, 1.058), 0.11, 0.11, 2, 24)
            realism.ell(bm, (0, -0.95, 0.8), (0.085, 0.09, 0.085), mi=0)
            for s in (-1, 1):
                C(bm, (s * 0.31, -0.55, 0.56), (0.12, 2.1, 0.26), 1, (13, 0, 0))
                _wheel(bm, (s * 0.56, 0.1, 0.6), 0.6, 1, 2)
                for y in (-0.9, -0.2, 0.3):
                    C(bm, (s * 0.31, y, 0.56 + 0.23 * (y + 0.55)), (0.135, 0.06, 0.28), 2, (13, 0, 0))
            for y in (-1.3, -0.6, 0.2):
                C(bm, (0, y, 0.5 + 0.23 * (y + 0.55)), (0.55, 0.12, 0.1), 1)
            L(bm, (-0.66, 0.1, 0.6), (0.66, 0.1, 0.6), 0.055, 0.055, 2)
        return realism.mesh_from("cannon", full, [
            realism.noisy("bronze", (0.13, 0.075, 0.03), (0.34, 0.2, 0.08), 7, 0.36, 1.0, 0.12), _planks(0.8),
            realism.noisy("iron", (0.03, 0.028, 0.026), (0.1, 0.085, 0.075), 16, 0.55, 0.8, 0.2)])

    def cart(self):
        L, C = realism.limb, realism.cube
        rng = random.Random(9)

        def full(bm):
            for k in range(5):
                C(bm, (0, -0.44 + 0.22 * k, 0.86), (2.0, 0.21, 0.06), 0)
            for y in (-0.45, 0.45):
                C(bm, (0, y, 0.77), (2.0, 0.1, 0.12), 0)
            for k in range(9):  # tall front boards act as a shield
                h = 1.15 + rng.uniform(-0.09, 0.09)
                C(bm, (-0.9 + 0.225 * k, 0.57 + rng.uniform(-0.01, 0.01), 0.72 + h / 2), (0.21, 0.055, h), 0, (0, rng.uniform(-1.5, 1.5), 0))
            for z in (1.05, 1.6):
                C(bm, (0, 0.62, z), (2.0, 0.05, 0.09), 1)
            for s in (-1, 1):
                _wheel(bm, (s * 1.12, 0, 0.66), 0.66, 0, 1)
                L(bm, (s * 0.35, -0.5, 0.8), (s * 0.12, -2.3, 0.12), 0.05, 0.04, 0)
            L(bm, (-1.2, 0, 0.66), (1.2, 0, 0.66), 0.05, 0.05, 1)
        return realism.mesh_from("cart", full, [_planks(0.9), realism.noisy("cartiron", (0.03, 0.028, 0.026), (0.1, 0.085, 0.075), 16, 0.55, 0.8, 0.2)])


def _planks(scale):
    return realism.noisy("planks", (0.085, 0.045, 0.02), (0.24, 0.15, 0.08), 2.2 * scale, 0.75, bump=0.5, detail=9, stretch=(14, 14, 1.6))


def _wheel(bm, c, r, wood, iron):
    c = V(c)
    pt = lambda a, q: c + V((0, q * math.cos(a), q * math.sin(a)))
    n = 48
    for q, w, mi in ((r - 0.06, 0.055, wood), (r - 0.005, 0.03, iron)):
        realism.tube(bm, [pt(2 * math.pi * k / n, q) for k in range(n)], w, mi, 8, True, 1.0 if mi == wood else 0.5)
    for k in range(10):
        a = 2 * math.pi * k / 10
        realism.limb(bm, c, pt(a, r - 0.07), 0.036, 0.026, wood, 8)
    realism.limb(bm, c - V((0.13, 0, 0)), c + V((0.13, 0, 0)), 0.1, 0.1, wood, 20)
    for s in (-1, 1):
        realism.limb(bm, c + V((s * 0.09, 0, 0)), c + V((s * 0.13, 0, 0)), 0.108, 0.108, iron, 20)


def _flag(at, height, color, parent=None, turn=0):
    root = kit.empty("flag")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    kit.cyl("pole", (0, 0, height / 2), 0.035, height, kit.mat("pole", (0.25, 0.13, 0.06), 0.6), parent=root, verts=8)
    n = 28
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        h = 1.15 * (1 - t)
        y = math.sin(t * 7 + at[0]) * 0.2 * t
        vs += [(t * 1.9, y, height - 0.05 - 0.55 + h / 2), (t * 1.9, y, height - 0.05 - 0.55 - h / 2)]
    for i in range(n):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("cloth")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(realism.pbr("cloth", "denim_fabric", 1.2, color, 0.95))
    o = bpy.data.objects.new("cloth", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    if parent:
        root.parent = parent
    return root


def _smoke_mat(color=(0.7, 0.68, 0.65), density=0.42):
    """Ragged, noise-shaped smoke for the camera-facing cards made by _puff."""
    m = bpy.data.materials.new("smoke")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    n, l = nt.nodes, nt.links

    def math_(op, a, b):
        x = n.new("ShaderNodeMath")
        x.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                x.inputs[k].default_value = v
            else:
                l.new(v, x.inputs[k])
        return x.outputs[0]
    tc, oi, ns, ln = (n.new("ShaderNode" + k) for k in ("TexCoord", "ObjectInfo", "TexNoise", "VectorMath"))
    ns.noise_dimensions = "4D"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value, ns.inputs["Roughness"].default_value = 1.5, 7, 0.62
    l.new(tc.outputs["Object"], ns.inputs["Vector"])
    l.new(math_("MULTIPLY", oi.outputs["Random"], 50.0), ns.inputs["W"])
    ln.operation = "LENGTH"
    l.new(tc.outputs["Object"], ln.inputs[0])
    body = math_("SUBTRACT", math_("ADD", 0.72, math_("MULTIPLY", math_("SUBTRACT", ns.outputs[0], 0.5), 2.2)), ln.outputs["Value"])
    mr = n.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.75
    mr.inputs["To Max"].default_value = density
    l.new(body, mr.inputs["Value"])
    fade = n.new("ShaderNodeMapRange")  # nothing may reach the edge of the card
    fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 0.99, 0.75
    l.new(ln.outputs["Value"], fade.inputs["Value"])
    bp, d, tl, ad, t, mx, out = (n.new("ShaderNode" + k) for k in ("Bump", "BsdfDiffuse", "BsdfTranslucent", "MixShader", "BsdfTransparent", "MixShader", "OutputMaterial"))
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.5
    l.new(body, bp.inputs["Height"])
    for q in (d, tl):
        q.inputs["Color"].default_value = (*color, 1)
        l.new(bp.outputs[0], q.inputs["Normal"])
    l.new(d.outputs[0], ad.inputs[1])
    l.new(tl.outputs[0], ad.inputs[2])
    l.new(math_("MULTIPLY", mr.outputs[0], fade.outputs[0]), mx.inputs[0])
    l.new(t.outputs[0], mx.inputs[1])
    l.new(ad.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    return m


def _puff(name, at, m, scale=(1, 1, 1)):
    """A smoke card that always faces the camera."""
    me = bpy.data.meshes.get("puff_card")
    if not me:
        me = bpy.data.meshes.new("puff_card")
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new(name, me)
    if not me.materials:
        me.materials.append(None)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m
    o.location, o.scale = at, scale
    o.visible_shadow = False
    bpy.context.scene.collection.objects.link(o)
    c = o.constraints.new("COPY_ROTATION")
    c.target = bpy.context.scene.camera
    return o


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
        o = _puff("puff", at, smoke)
        d = V((rng.uniform(-1.1, 1.1), rng.uniform(0.5, 4.2), rng.uniform(-0.3, 1.1)))
        r = rng.uniform(0.6, 1.3)
        props.key(o, 1, scale=(0, 0, 0), location=at)
        props.key(o, max(1, f0 - 1), scale=(0, 0, 0), location=at)
        props.key(o, f0 + 5, scale=(r * 0.7,) * 3, location=V(at) + d * 0.6)
        props.key(o, f0 + 40, scale=(r * 1.5,) * 3, location=V(at) + d * 1.3 + V((0, 0, 0.7)))


def _ground(grass_at=(0, 0), n=420, seed=2):
    """Dry April farmland with haze toward the horizon and scattered tufts near the camera."""
    m = realism.pbr("plain", "dry_mud_field_001", 0.22, (0.27, 0.175, 0.085), 0.85, 0.1, res="2k")
    nt = m.node_tree
    nd, l = nt.nodes, nt.links
    out = nd["Material Output"]
    cd = nd.new("ShaderNodeCameraData")
    mr = nd.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 45, 420
    mr.inputs["To Max"].default_value = 0.92
    l.new(cd.outputs["View Distance"], mr.inputs["Value"])
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.60, 0.55, 0.47, 1)
    mx = nd.new("ShaderNodeMixShader")
    l.new(mr.outputs[0], mx.inputs[0])
    l.new(nd["Principled BSDF"].outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs["Surface"])
    props.floor(m, size=3000)
    if not n:
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=realism.model("grass_medium_01"))
    new = [o for o in bpy.data.objects if o not in before]
    tufts = [o.data for o in new if o.type == "MESH"]
    for o in new:
        bpy.data.objects.remove(o)
    for mt in {mt for t in tufts for mt in t.materials if mt}:  # straw rather than lawn
        p = mt.node_tree.nodes.get("Principled BSDF")
        lk = p.inputs["Base Color"].links
        if lk:
            hs = mt.node_tree.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 0.44, 0.75, 1.9
            src = lk[0].from_socket
            mt.node_tree.links.new(src, hs.inputs["Color"])
            mt.node_tree.links.new(hs.outputs[0], p.inputs["Base Color"])
    rng = random.Random(seed)
    for _ in range(n):
        a, d = rng.uniform(0, 2 * math.pi), 24 * rng.random() ** 0.7
        o = bpy.data.objects.new("tuft", rng.choice(tufts))
        o.location = (grass_at[0] + d * math.cos(a), grass_at[1] + d * math.sin(a), 0)
        o.rotation_euler, o.scale = (0, 0, rng.uniform(0, 6)), (rng.uniform(0.5, 1.1),) * 3
        bpy.context.scene.collection.objects.link(o)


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


COATS = ((0.10, 0.04, 0.018), (0.022, 0.016, 0.013), (0.30, 0.27, 0.24), (0.16, 0.08, 0.035))


def build_battle(spec, frames, ctx):
    scene = _begin(frames, ctx)
    _sky(scene, spec.get("sky", "farm_field_puresky"), spec.get("sky_strength", 0.9), spec.get("sky_turn", 0))
    _sun(scene, spec.get("sun", (0.7, 0.35, -0.42)), spec.get("sun_energy", 3.6), (1.0, 0.82, 0.62), 1)
    cam = _camera(scene, spec["camera"], frames)  # before the smoke cards, which turn toward it
    scene.cycles.transparent_max_bounces = 40
    c0 = spec["camera"]["from"]
    _ground((c0[0], c0[1] + 9), spec.get("grass", 420))
    A = Kit(ctx["bundle"], "mughal", TEAL, (0.42, 0.13, 0.02), (0.62, 0.57, 0.47), (0.02, 0.09, 0.13), (0.25, 0.02, 0.015))
    B = Kit(ctx["bundle"], "afghan", RED, (0.36, 0.2, 0.03), (0.42, 0.33, 0.2), (0.30, 0.02, 0.018), (0.05, 0.05, 0.03))
    rng = random.Random(spec.get("seed", 4))
    jit = lambda s=0.18: rng.uniform(-s, s)
    smoke = _smoke_mat()
    flash = kit.mat("flash", (1, 0.65, 0.25), 1, emit=30)

    def cavalry(K, root, x, y, turn=0):
        return K.mounted(rng.choice(COATS), (x, y, 0), turn, root)

    carts = spec.get("carts")
    if carts:  # wagons lashed together across the front, guns in the gaps
        n, gap, y = carts.get("n", 6), carts.get("gap", 4.6), carts.get("y", 0)
        cm, gm = A.cart(), A.cannon()
        chain = realism.noisy("hide_rope", (0.12, 0.075, 0.04), (0.22, 0.15, 0.09), 30, 0.85)
        fire = carts.get("fire", [])
        for i in range(n):
            x = (i - (n - 1) / 2) * gap
            A.put(cm, (x, y, 0), jit(3))
            if i < n - 1:
                pts = [(x + 1.0 + (gap - 2.0) * k / 10, y + 0.55, 1.15 - 0.45 * math.sin(math.pi * k / 10)) for k in range(11)]
                kit.curve_obj("rope", pts, 0.035, chain)
                gx = x + gap / 2
                A.put(gm, (gx, y - 0.9, 0), 0, 0.95)
                for dx, dy in ((-0.95, -1.9), (0.95, -2.1)):
                    A.put(A.gunner, (gx + dx, y + dy, 0), jit(8))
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
                        K.elephant(p, turn + jit(7), blk.get("scale", 1.0), root)
                    else:
                        K.put(rng.choice(K.ranks), p, turn + jit(9), rng.uniform(0.95, 1.05), root)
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
            o = _puff("dust", (d["at"][0] + rng.uniform(-1, 1) * d["spread"][0], d["at"][1] + rng.uniform(-1, 1) * d["spread"][1],
                                 r * 0.25), dust_mat(), scale=(2.2 * r, 1.1 * r, 1))
            x, y, z = o.location
            props.key(o, 1, location=(x, y, z))
            props.key(o, frames, location=(x + rng.uniform(0.3, 1.6), y, z + 0.3))
    for t in spec.get("labels", []):
        _label(cam, t["text"], V(t["at"]), t["size"], tuple(t.get("color", GOLD)), frames, t.get("pop"))
    _grade(scene)
    return scene


def dust_mat():
    return bpy.data.materials.get("dust_cloud") or _dust()


def _dust():
    m = _smoke_mat((0.55, 0.43, 0.31), 0.22)
    m.name = "dust_cloud"
    return m


# ---------------------------------------------------------- revision cards
def build_slabs(spec, frames, ctx):
    scene = _begin(frames, ctx)
    fx.gradient_world(scene, horizon=(0.05, 0.16, 0.2), zenith=(0.01, 0.03, 0.06), strength=0.9)
    looks.area_light(scene, "key", (-3, -5, 5), (0, 0, 0), 650, 3, (1, 0.88, 0.7))
    looks.area_light(scene, "rim", (4, 2, 4), (0, 0, 0), 700, 2, (0.4, 0.8, 1.0))
    wall = props.floor(realism.pbr("wall", "large_sandstone_blocks_01", 0.16, bright=0.32), size=40)
    wall.rotation_euler, wall.location = (R(90), 0, 0), (0, 0.6, 0)
    stone = realism.pbr("stone", "old_sandstone_02", 0.35, tuple(spec.get("slab_color", (0.26, 0.07, 0.04))), 0.8)
    trim = realism.noisy("trim", (0.3, 0.17, 0.045), (0.62, 0.38, 0.11), 6, 0.32, 1.0, 0.1)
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
    _grade(scene)
    return scene


BUILDERS = {"map": build_map, "battle": build_battle, "slabs": build_slabs}

"""Quarry floor that can be dug, loose soil, flying clods and dust. Everything is a pure function of time, so frames render in any order."""
import math, bpy, numpy as np
from mathutils import Vector as V, noise
from geo import *; from geo import _nodes, _noise, _ramp, _bump
import model as T, kin
def nz(x, y, s, k=0): return noise.noise(V((x * s + k * 17.3, y * s - k * 5.1, k * 3.7)))
def fbm(x, y, s, o=4, k=0): return sum(nz(x, y, s * 2**i, k + i) / 2**i for i in range(o))
def ground_mat():
    """Dry stony surface that turns to fresh brown earth where the 'cut' attribute is 1."""
    m, nt, p = _nodes("digground"); L = nt.links.new; tc = nt.nodes.new("ShaderNodeTexCoord"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "cut"; out = {}
    def tex(t, n, cs, sc):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sc,) * 3; L(tc.outputs["Object"], mp.inputs[0]); k = nt.nodes.new("ShaderNodeTexImage"); k.image = bpy.data.images.load(f"{T.AS}/{t}_{n}.jpg", check_existing=True); k.image.colorspace_settings.name = cs; k.projection = "BOX"; k.projection_blend = .3; L(mp.outputs[0], k.inputs[0]); return k.outputs[0]
    for n, cs in (("col", "sRGB"), ("disp", "Non-Color"), ("rough", "Non-Color")):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(at.outputs["Fac"], mx.inputs[0]); L(tex("dry_ground_rocks", n, cs, .28), mx.inputs[6]); L(tex("brown_mud_dry", n, cs, .55), mx.inputs[7]); out[n] = mx.outputs[2]
    big = _noise(nt, .30, 4, tc.outputs["Object"], .6); mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L(out["col"], mu.inputs[6]); L(_ramp(nt, big, [(.3, (.70, .74, .78)), (.7, (1.02, 1.08, 1.14))]), mu.inputs[7]); L(mu.outputs[2], p.inputs["Base Color"]); L(out["rough"], p.inputs["Roughness"]); _bump(nt, p, out["disp"], .9, .07); return m
class Ground:
    """Fine patch x 1.5..10.5, y -5..5 around the dig, surrounded by the wide quarry floor."""
    def __init__(s, pile=None, predig=0., res=.055, x0=1.5, x1=10.5, hw=4.5):
        s.mat = ground_mat(); X = np.arange(x0, x1 + .001, res); Y = np.arange(-hw, hw + .001, res); s.nx, s.ny = len(X), len(Y); s.X, s.Y = np.meshgrid(X, Y, indexing="ij"); edge = np.minimum.reduce([s.X - X[0], X[-1] - s.X, s.Y - Y[0], Y[-1] - s.Y]); e = np.clip(edge / .6, 0, 1)
        s.n = np.array([[fbm(x, y, .8, 5) for y in Y] for x in X]); s.n2 = np.array([[fbm(x, y, 2.6, 4, 9) for y in Y] for x in X]); s.H0 = e * (.05 * s.n + .035 * s.n2); s.c0 = np.zeros_like(s.H0)
        if pile: px, py, r, h = pile; d = np.hypot(s.X - px, s.Y - py) / r; k = np.clip(1.06 - d + .10 * s.n, 0, 1); s.H0 += e * h * (k**1.1) * (1 + .22 * s.n2); s.c0 = np.maximum(s.c0, np.clip(k * 9, 0, 1))
        s.me = bpy.data.meshes.new("dig"); i = np.arange(s.nx * s.ny).reshape(s.nx, s.ny); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); s.v = np.stack([s.X, s.Y, s.H0], -1).reshape(-1, 3).astype(np.float32); s.me.from_pydata(s.v.tolist(), [], f.tolist()); s.me.materials.append(s.mat); s.me.shade_smooth(); s.at = s.me.attributes.new("cut", "FLOAT", "POINT"); s.o = bpy.data.objects.new("dig", s.me); bpy.context.scene.collection.objects.link(s.o)
        if predig: s.H0, s.c0 = s.carve([(8.3, .1), (8.0, -.3), (7.2, -predig), (5.6, -predig * 1.04), (4.3, -.35), (3.9, .1)])
        s.show(s.H0, s.c0); B = 260; g = Part("floor")
        for a, b, c, d in ((-B, X[0], -B, B), (X[-1], B, -B, B), (X[0], X[-1], -B, Y[0]), (X[0], X[-1], Y[-1], B)): g.verts([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], [(0, 1, 2, 3)], s.mat)
        g.done(); m = Part("mounds"); rng = np.random.default_rng(3)
        for k in range(26):                                                                      # low berms far away break up the horizon
            a = rng.uniform(0, TAU); d = rng.uniform(34, 75); r = rng.uniform(4, 11); m.sph((d * math.cos(a), d * math.sin(a), -.3 * r * .3), r, s.mat, 4, (1, 1, rng.uniform(.14, .26)), .5, k)
        for k in range(170):
            a = rng.uniform(0, TAU); d = 2.5 + 16 * rng.random()**.8; r = rng.uniform(.025, .09) * (1 + 1.5 * (rng.random() > .93)); x, y = d * math.cos(a) + 3, d * math.sin(a)
            if abs(y) < 1.0 and 2 < x < 9.5 or abs(y) < 1.7 and -2.6 < x < 2.6: continue
            m.sph((x, y, r * .3), r, s.mat, 2, (1, rng.uniform(.6, 1), rng.uniform(.5, .8)), .6, k)
        m.done()
    def carve(s, path, hw=.60):
        """Lower the ground to the swept tooth path [(x, z)...]; earth heaves a little beside the cut."""
        P = np.array(path); H, c = s.H0.copy(), s.c0.copy()
        if len(P) < 2: return H, c
        xs = s.X[:, 0]; z = np.full(s.nx, 9.)
        for (xa, za), (xb, zb) in zip(P, P[1:]):
            lo, hi = min(xa, xb), max(xa, xb); k = (xs >= lo - .03) & (xs <= hi + .03); u = np.clip((xs[k] - xa) / (xb - xa + 1e-9), 0, 1); z[k] = np.minimum(z[k], za + (zb - za) * u)
        dep = np.clip(-z, 0, 9)[:, None]; w = np.clip((hw + .10 + .07 * s.n2 + .12 * np.clip(dep, 0, 1) - np.abs(s.Y)) / .16, 0, 1); w = w * w * (3 - 2 * w); cut = np.where(z[:, None] < 8, z[:, None], 9) + .035 * s.n2; on = (z[:, None] < 0); H = np.where(on, H + (np.minimum(H, cut) - H) * w, H); c = np.maximum(c, np.where(on, np.clip(w * 2.2, 0, 1), 0))
        from scipy.ndimage import gaussian_filter as G; sh = G(np.where(on, np.clip(w * 3, 0, 1), 0) * np.clip(dep / .4, 0, 1), 4); lip = np.clip(sh * 2.2, 0, 1) * (1 - np.where(on, np.clip(w * 3, 0, 1), 0)); H = H + lip * (.10 + .10 * s.n2); c = np.maximum(c, np.clip(lip * 1.8 + s.n2 * .5 * (lip > .05), 0, 1)); return H, c
    def show(s, H, c): s.v[:, 2] = H.ravel(); s.me.vertices.foreach_set("co", s.v.ravel()); s.at.data.foreach_set("value", c.astype(np.float32).ravel()); s.me.update(); s.H = H
    def dig(s, path): s.show(*s.carve(path))
    def z(s, x, y): i = np.clip(((x - s.X[0, 0]) / (s.X[1, 0] - s.X[0, 0])).astype(int), 0, s.nx - 1); j = np.clip(((y - s.Y[0, 0]) / (s.Y[0, 1] - s.Y[0, 0])).astype(int), 0, s.ny - 1); return s.H[i, j]
class Clods:
    """n lumps of earth in one mesh, flying on real ballistic arcs and staying where they land."""
    def __init__(s, n, mat, seed=1, r=(.015, .07)):
        rng = s.rng = np.random.default_rng(seed); import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); base = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); k = len(base); s.n, s.k = n, k
        q = np.stack([base * (1 + .55 * np.array([noise.noise(V(p) * 1.1 + V((i * 3.3, i, 0))) for p in base]))[:, None] * rng.uniform(.6, 1, 3) for i in range(n)]); s.r = r[0] + (r[1] - r[0]) * rng.random(n)**2.6; s.q = q * s.r[:, None, None]; s.ax = rng.standard_normal((n, 3)); s.ax /= np.linalg.norm(s.ax, axis=1)[:, None]; s.sp = rng.uniform(2, 11, n)
        s.me = bpy.data.meshes.new("clods"); s.me.from_pydata(s.q.reshape(-1, 3).tolist(), [], (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3).tolist()); s.me.materials.append(mat); s.me.shade_smooth(); s.o = bpy.data.objects.new("clods", s.me); bpy.context.scene.collection.objects.link(s.o)
    def fly(s, t, t0, P0, V0, zg):
        """t0, zg: (n,), P0, V0: (n, 3)"""
        g_ = 9.81; vz, h = V0[:, 2], P0[:, 2] - zg; ti = (vz + np.sqrt(np.maximum(0, vz * vz + 2 * g_ * np.maximum(h, 0)))) / g_; u = np.clip(t - t0, 0, ti); P = P0 + V0 * u[:, None]; P[:, 2] -= .5 * g_ * u * u; on = (t >= t0).astype(float); s.place(P, s.sp * u, on)
    def place(s, P, a, sc):
        c, n = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; x = s.ax[:, None, :]; q = s.q; v = q * c + np.cross(np.broadcast_to(x, q.shape), q) * n + x * (q * x).sum(2, keepdims=True) * (1 - c); v = v * sc[:, None, None] + P[:, None, :]; s.me.vertices.foreach_set("co", v.astype(np.float32).ravel()); s.me.update()
class Dust:
    """Soft camera-facing puffs."""
    def __init__(s, n, cam, seed=2, col=(.62, .48, .34)):
        s.cam, s.o = cam, []; s.rng = np.random.default_rng(seed); m = bpy.data.materials.new("dust"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*col, 1); tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs[0].default_value = (*col, 1); ad = nt.nodes.new("ShaderNodeMixShader"); L(d.outputs[0], ad.inputs[1]); L(tl.outputs[0], ad.inputs[2])
        tc = nt.nodes.new("ShaderNodeTexCoord"); oi = nt.nodes.new("ShaderNodeObjectInfo"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0]); rad = _ramp(nt, ln.outputs["Value"], [(0, g(1)), (.45, g(.55)), (.98, g(0))]); ov = nt.nodes.new("ShaderNodeVectorMath"); ov.operation = "ADD"; L(tc.outputs["Object"], ov.inputs[0]); cm = nt.nodes.new("ShaderNodeCombineXYZ"); mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 37; L(oi.outputs["Random"], mr.inputs[0]); L(mr.outputs[0], cm.inputs[2]); L(cm.outputs[0], ov.inputs[1]); nn = _noise(nt, 1.7, 5, ov.outputs[0], .6); nr = _ramp(nt, nn, [(.36, g(0)), (.68, g(1))])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L(rad, a.inputs[0]); L(nr, a.inputs[1]); b = nt.nodes.new("ShaderNodeMath"); b.operation = "MULTIPLY"; L(a.outputs[0], b.inputs[0]); L(oi.outputs["Alpha"], b.inputs[1]); mx = nt.nodes.new("ShaderNodeMixShader"); L(b.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
        me = bpy.data.meshes.new("puff"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
        for i in range(n): q = bpy.data.objects.new("puff", me); bpy.context.scene.collection.objects.link(q); q.rotation_mode = "QUATERNION"; q.visible_shadow = False; s.o.append(q)
        s.j = s.rng.standard_normal((n, 3)); s.u = s.rng.random(n)
    def set(s, t, t0, P0, vel, life=2.2, size=.5, grow=.7, dens=.5):
        for i, q in enumerate(s.o):
            a = t - t0[i]; on = 0 < a < life; q.hide_render = not on
            if not on: continue
            k = a / life; p = P0[i] + vel * a + s.j[i] * (.10 + .22 * a) * (1, 1, .6); q.location = p; q.rotation_quaternion = s.cam.rotation_quaternion; q.scale = ((size * (.7 + .6 * s.u[i]) + grow * a),) * 3; q.color = (1, 1, 1, dens * min(1, a * 7) * (1 - k)**1.4)
class Load:
    """Earth in the bucket, in bucket coordinates."""
    def __init__(s, m, bucket, seed=0):
        s.U = np.linspace(0, 1, 30); s.W = np.linspace(-1, 1, 26); sh = np.array([tuple(q) for q in T.spline(T.SHELL, 8)]); s.x = .12 + 1.27 * s.U; i = np.argsort(sh[:, 0]); s.zs = np.interp(s.x, sh[i, 0], sh[i, 1]); s.n = np.array([[fbm(u * 1.3, w * .6, 2.4, 4, seed) for w in s.W] for u in s.U])
        i = np.arange(30 * 26).reshape(30, 26); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); s.me = bpy.data.meshes.new("load"); s.v = np.zeros((780, 3), np.float32); s.me.from_pydata(s.v.tolist(), [], f.tolist()); s.me.materials.append(m["soilb"]); s.me.shade_smooth(); s.o = bpy.data.objects.new("load", s.me); bpy.context.scene.collection.objects.link(s.o); s.o.parent = bucket
    def set(s, f, slump=0.):
        s.o.hide_render = f < .03; y = s.W * .565; X = np.repeat(s.x[:, None], 26, 1); hp = -(.10 + .25 * np.sin(np.pi * np.clip(s.U * .94 + .06, 0, 1))[:, None] * np.cos(s.W * 1.35)[None]) + .11 * s.n; z = s.zs[:, None] * (1 - f) + hp * f + slump * (s.U[:, None] - .5) * .5; z = np.minimum(z, s.zs[:, None] - .004); s.v[:, 0] = X.ravel(); s.v[:, 1] = np.tile(y, 30); s.v[:, 2] = z.ravel(); s.me.vertices.foreach_set("co", s.v.ravel()); s.me.update()
# one digging cycle: (bucket pivot x, z, tip direction)
KEY = [(-1, 7.9, 3.0, -52), (0, 7.72, 1.56, -70), (1, 7.15, .92, -95), (2, 6.2, .68, -120), (3, 5.25, .82, -150), (4, 5.0, 1.7, -180), (5, 5.5, 3.2, -184), (6, 5.9, 3.7, -184)]
from scipy.interpolate import PchipInterpolator as PI; _K = np.array(KEY); _pi = PI(_K[:, 0], _K[:, 1:], axis=0)
def digpose(u): return kin.ik(*_pi(np.clip(u, -1, 6)))
def teeth(u): J = kin.pose(*digpose(u)); return float(J["teeth"][0]), float(J["teeth"][1])
def cutpath(u, du=.04): return [teeth(k) for k in np.arange(-.3, min(u, 3.3) + 1e-6, du)]

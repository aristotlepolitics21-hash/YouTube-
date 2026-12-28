"""MIRCHI core: meshes, fur, materials, a small pose graph and keyframe baking."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Quaternion, Matrix, Euler
RNG = np.random.default_rng(7)
pi = math.pi
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, x):
    x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)
def npsm(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def V(*a): return Vector(a)
def E(x=0, y=0, z=0): return Euler((math.radians(x), math.radians(y), math.radians(z))).to_quaternion()

# ---------- noise
def _h(ix, iy, iz):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.
def noise(x, y, z=0.):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    i = [np.floor(a).astype(np.int64) for a in (x, y, z)]
    f = [a - b for a, b in zip((x, y, z), i)]; f = [a * a * (3 - 2 * a) for a in f]; r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
                r = r + w * _h(i[0] + dx, i[1] + dy, i[2] + dz)
    return r * 2 - 1
def fbm(x, y, z=0., o=4):
    r = 0; a = .5
    for k in range(o): r = r + a * noise(x * 2 ** k + 17 * k, y * 2 ** k, np.asarray(z) * 2 ** k); a *= .5
    return r

# ---------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); NODES.clear(); BAKE.clear()
MATS = {}; NODES = []; BAKE = []
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh_np(name, v, f, smooth_=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in np.asarray(v)], [], [tuple(int(i) for i in q) for q in f]); me.update()
    if smooth_: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return me
def grid_mesh(name, X, Y, Z):
    n, m = X.shape; v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n * m).reshape(n, m)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(len(f)) * 4); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return me
def obj(name, me, mat=None):
    o = bpy.data.objects.new(name, me)
    if mat: me.materials.clear(); me.materials.append(mat)
    return link(o)

_bm = bmesh.new(); bmesh.ops.create_icosphere(_bm, subdivisions=3, radius=1)
_iv = np.array([v.co[:] for v in _bm.verts]); _if = np.array([[v.index for v in f.verts] for f in _bm.faces]); _bm.free()
def evaluated(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return me
def ball(c, r, rot=None):
    r = np.array([r] * 3 if np.isscalar(r) else r, float); v = _iv * r
    if rot is not None: v = v @ np.array(rot.to_matrix()).T
    return v + np.array(c, float)
def limb(pts, rad, n=9):
    out = []; pts = [np.array(p, float) for p in pts]
    for a in range(len(pts) - 1):
        for k in range(n):
            t = k / (n - 1); out.append(ball(lerp(pts[a], pts[a + 1], t), lerp(rad[a], rad[a + 1], t)))
    return out
def blob(balls, vox, it=6):
    v = np.concatenate(balls); f = np.concatenate([_if + i * len(_iv) for i in range(len(balls))])
    o = obj("tmp", mesh_np("tmp", v, f))
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; m.use_smooth_shade = True
    s = o.modifiers.new("s", "SMOOTH"); s.iterations = it; s.factor = .5
    return evaluated(o)
def tube(pts, rad, segs=10, closed=False, name="tube", flat=1.):
    pts = [Vector(p) for p in pts]; n = len(pts); rad = [rad] * n if np.isscalar(rad) else rad
    vs = []; fs = []; up = Vector((0, 0, 1)); prev = None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if (closed or i > 0) else p; b = pts[(i + 1) % n] if (closed or i < n - 1) else p
        t = (b - a).normalized()
        if prev is None: x = t.cross(up); x = x if x.length > .1 else t.cross(Vector((1, 0, 0)))
        else: x = prev - t * prev.dot(t)
        x.normalize(); prev = x; y = t.cross(x)
        for k in range(segs):
            an = 2 * pi * k / segs; vs.append(p + (x * math.cos(an) * flat + y * math.sin(an)) * rad[i])
    for i in range(n if closed else n - 1):
        for k in range(segs):
            j = (i + 1) % n; fs.append((i * segs + k, i * segs + (k + 1) % segs, j * segs + (k + 1) % segs, j * segs + k))
    if not closed: fs += [tuple(range(segs))[::-1], tuple(range((n - 1) * segs, n * segs))]
    return mesh_np(name, vs, fs)
def box(size, bevel=.01, c=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0] + c[0], v.co.y * size[1] + c[1], v.co.z * size[2] + c[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new("box"); bm.to_mesh(me); bm.free(); return me
def join(meshes):
    bm = bmesh.new()
    for m in meshes: bm.from_mesh(m)
    me = bpy.data.meshes.new("join"); bm.to_mesh(me); bm.free(); return me
def xform(me, loc=(0, 0, 0), rot=None, sc=1.):
    s = Matrix.Diagonal((*([sc] * 3 if np.isscalar(sc) else sc), 1))
    me.transform(Matrix.Translation(loc) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ s); return me
def shell(src, planes, off, thick):
    """Clothing: copy of a body mesh cut by planes (point, normal pointing to the removed side)."""
    bm = bmesh.new(); bm.from_mesh(src)
    for p, n in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n, clear_outer=True)
    bm.normal_update()
    d = [(v, v.normal.copy()) for v in bm.verts]
    for v, n in d: v.co += n * off
    me = bpy.data.meshes.new("shell"); bm.to_mesh(me); bm.free(); o = obj("tmp", me)
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = 1
    me = evaluated(o); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return me

# ---------- fur
def fur(me, count, length, col, comb=(-.6, 0, -.35), lift=.55, rad=.0018, mask=None, rough=.22, pts=4):
    me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles])
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
    a, b, c = co[T[:, 0]], co[T[:, 1]], co[T[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); rng = np.random.default_rng(count)
    k = rng.choice(len(T), count, p=ar / ar.sum()); u = rng.random((count, 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]
    w = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    P = (co[T[k]] * w[:, :, None]).sum(1); N = (no[T[k]] * w[:, :, None]).sum(1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    if mask is not None: q = mask(P, N); P, N = P[q], N[q]
    n = len(P); L = (length(P, N) if callable(length) else np.full(n, length)) * rng.uniform(.65, 1.2, n)
    C = np.asarray(comb(P, N) if callable(comb) else np.tile(np.array(comb, float), (n, 1)))
    C = C - N * np.minimum(0, (C * N).sum(1))[:, None]
    clump = np.stack([noise(P[:, 0] * 45, P[:, 1] * 45, P[:, 2] * 45 + s) for s in (0, 50, 99)], 1)
    D = N * lift + C + clump * rough * 1.6 + rng.normal(0, rough * .5, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9
    D0 = N * .8 + D * .5; D0 /= np.linalg.norm(D0, axis=1)[:, None]
    t = np.linspace(0, 1, pts)[None, :, None]
    Q = P[:, None] + (D0[:, None] * t * (1 - t * .5) + D[:, None] * t * t * .6) * L[:, None, None]
    h = bpy.data.hair_curves.new("fur"); h.add_curves([pts] * n)
    h.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
    r = h.attributes.new("radius", "FLOAT", "POINT"); r.data.foreach_set("value", np.tile(rad * np.linspace(1, .12, pts), n).astype(np.float32))
    cc = np.broadcast_to(col(P, N), (n, 3)) * rng.uniform(.72, 1.28, (n, 1)); at = h.attributes.new("col", "FLOAT_COLOR", "CURVE")
    at.data.foreach_set("color", np.concatenate([cc, np.ones((n, 1))], 1).astype(np.float32).ravel())
    h.materials.append(mat_attr()); return link(bpy.data.objects.new("fur", h))
def paint(me, col):
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
    c = np.broadcast_to(col(co, no), (len(co), 3)); a = me.attributes.new("col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([c, np.ones((len(co), 1))], 1).astype(np.float32).ravel()); return me
def flat(c): c = np.array(c, float); return lambda P, N: np.tile(c, (len(P), 1))

# ---------- materials
def newmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes["Principled BSDF"]
def mat_attr():
    if "attr" in MATS: return MATS["attr"]
    m, nt, b = newmat("attr"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .62; b.inputs["Specular IOR Level"].default_value = .25
    MATS["attr"] = m; return m
def mat(name, col=(.5, .5, .5), rough=.6, metal=0., bump=0., scale=40., stretch=(1, 1, 1), vary=.0, emit=0., wave=False, coat=0.):
    if name in MATS: return MATS[name]
    m, nt, b = newmat(name); L = nt.links
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Base Color"].default_value = (*col, 1)
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if bump or vary:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
        L.new(tc.outputs["Object"], mp.inputs[0])
        n = nt.nodes.new("ShaderNodeTexWave" if wave else "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; L.new(mp.outputs[0], n.inputs["Vector"])
        if wave: n.inputs["Distortion"].default_value = 1.5
        else: n.inputs["Detail"].default_value = 5
        fac = n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0]
        if vary:
            r = nt.nodes.new("ShaderNodeMix"); r.data_type = "RGBA"
            r.inputs[6].default_value = (*[c * (1 - vary) for c in col], 1); r.inputs[7].default_value = (*[min(1, c * (1 + vary)) for c in col], 1)
            L.new(fac, r.inputs[0]); L.new(r.outputs[2], b.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
            L.new(fac, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    MATS[name] = m; return m
def mat_eye(name, iris, pupil=.30, ir=.62, white=(.75, .7, .6)):
    """Eye looks down +X in object space (unit sphere)."""
    if name in MATS: return MATS[name]
    m, nt, b = newmat(name); L = nt.links; tc = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], s.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.interpolation = "LINEAR"
    ci, cp = math.sqrt(1 - ir * ir), math.sqrt(1 - pupil * pupil)
    pts = [(0, white), (ci - .03, white), (ci, tuple(c * .15 for c in iris)), (lerp(ci, cp, .35), iris), (cp - .012, tuple(min(1, c * 1.5) for c in iris)), (cp, (.003, .003, .003))]
    e.elements[0].position = 0; e.elements[0].color = (*white, 1); e.elements[1].position = 1; e.elements[1].color = (.003, .003, .003, 1)
    for p, c in pts[1:]: q = e.elements.new(p); q.color = (*c, 1)
    L.new(s.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .06; b.inputs["Coat Weight"].default_value = 1
    MATS[name] = m; return m
def mat_puff(name, col, dens=1., glow=.95):
    """Soft dust ball: opaque in the middle, noisy fade at the rim, object colour alpha = life."""
    if name in MATS: return MATS[name]
    m, nt, b = newmat(name); L = nt.links; N = nt.nodes
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L.new(lw.outputs["Facing"], inv.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.7; L.new(inv.outputs[0], pw.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); mp = N.new("ShaderNodeVectorMath"); L.new(tc.outputs["Object"], mp.inputs[0])
    rnd = N.new("ShaderNodeVectorMath"); rnd.operation = "SCALE"; rnd.inputs[0].default_value = (31, 17, 9); L.new(oi.outputs["Random"], rnd.inputs["Scale"]); L.new(rnd.outputs[0], mp.inputs[1])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 5; L.new(mp.outputs[0], n.inputs["Vector"])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = .32; r.inputs[2].default_value = .66; L.new(n.outputs[0], r.inputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(pw.outputs[0], m1.inputs[0]); L.new(r.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(oi.outputs["Alpha"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = dens; m3.use_clamp = True; L.new(m2.outputs[0], m3.inputs[0])
    d = N.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*col, 1); tl = N.new("ShaderNodeEmission"); tl.inputs[0].default_value = (*col, 1); tl.inputs[1].default_value = glow
    a = N.new("ShaderNodeMixShader"); a.inputs[0].default_value = .45; L.new(d.outputs[0], a.inputs[1]); L.new(tl.outputs[0], a.inputs[2])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(m3.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(a.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs[0]); MATS[name] = m; return m

# ---------- pose graph (world matrices are computed here, then baked to keyframes)
class Node:
    def __init__(s, parent=None, loc=(0, 0, 0), rot=None, sc=1.):
        s.p = parent; s.loc = Vector(loc); s.rest = Vector(loc); s.rot = rot or Quaternion(); s.sc = sc; s.objs = []; s.vis = True; s.ovr = None; NODES.append(s)
    def add(s, *os):
        for o in os: o.rotation_mode = "QUATERNION"; s.objs.append(o)
        return s
    def world(s):
        if s.ovr is not None: return s.ovr
        sc = s.sc if not np.isscalar(s.sc) else (s.sc,) * 3
        m = Matrix.LocRotScale(s.loc, s.rot, Vector(sc)); return s.p.world() @ m if s.p else m
    def pos(s, v=(0, 0, 0)): return s.world() @ Vector(v)
    def visible(s): return s.vis and (s.p.visible() if s.p else True)
    def reset(s): s.loc = s.rest.copy(); s.rot = Quaternion(); s.ovr = None
def frame_from(zdown, pole):
    """Rotation whose local -Z points along zdown and +X leans to pole."""
    z = -zdown.normalized(); x = pole - z * pole.dot(z); x = x if x.length > 1e-4 else Vector((1, .01, 0)); x.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()
def ik(up, lo, a, b, target, pole, end=None):
    """Two-bone reach. up/lo are Nodes with bones along local -Z of length a, b (unscaled)."""
    up.ovr = lo.ovr = None; S = up.pos(); s = up.p.world().to_scale().x; A, B = a * s, b * s; d = Vector(target) - S; L = clamp(d.length, abs(A - B) + 1e-3, (A + B) * .999); d.normalize()
    ca = clamp((A * A + L * L - B * B) / (2 * A * L), -1, 1); pole = Vector(pole); q = pole - d * pole.dot(d); q.normalize()
    El = S + d * A * ca + q * A * math.sqrt(1 - ca * ca); T = S + d * L
    f = -q
    up.ovr = Matrix.LocRotScale(S, frame_from(El - S, f).to_quaternion(), Vector((s,) * 3))
    lo.ovr = Matrix.LocRotScale(El, frame_from(T - El, f).to_quaternion(), Vector((s,) * 3))
def bake(update, frames, fps):
    sc = bpy.context.scene; last = {}; lv = {}
    for f in range(-1, frames + 2):
        update(f / fps)
        for n in NODES:
            if not n.objs: continue
            vis = n.visible(); l, q, s = n.world().decompose()
            for o in n.objs:
                k = o.name
                if k in last: q = q.copy(); q.make_compatible(last[k])
                last[k] = q
                # keep the mesh transform relative to its node
                o.location = l; o.rotation_quaternion = q; o.scale = s
                o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); o.keyframe_insert("scale", frame=f)
                if lv.get(k) != vis: o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f); lv[k] = vis
        for fn in BAKE: fn(f, f / fps)

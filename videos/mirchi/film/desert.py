"""Thar ravine, sky, haze, dust, sun."""
from cast import *
from cast import _if_, _sph
HAZE = (.80, .50, .29); SUNPOS = V(.50, -.62, .56).normalized()
def height(x, y, edge=None):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); a = np.abs(y)
    z = .10 * fbm(x * .5, y * .5, 0, 3) * npsm(1.2, 3, a) + .5 * npsm(2.2, 9, a) * (.6 + fbm(x * .13, y * .13, 3, 3)) - .05 * np.exp(-((a - 1.08) / .16) ** 2) + .014 * noise(x * 3.1, y * 3.1)
    n = fbm(x * .055, y * .03, 9, 4)
    for s, e0, H in ((1, 9.5, 15.), (-1, 17., 4.5)):
        e = e0 + 9 * n + 1.6 * fbm(x * .35, y * .1, 5, 3); d = y * s - e; h = H * (1 + .9 * fbm(x * .035, 0, 21 + s, 2)); u = np.clip(d / (5.5 if s > 0 else 4), 0, 1); k = 5; st = (np.floor(u * k) + npsm(.0, .45, (u * k) % 1)) / k
        z = z + h * st * (d > 0) + (d > 0) * .5 * fbm(x * .5, y * .5, 7, 3)
    if edge is not None:
        d = x - (edge + .35 * noise(y * 1.3, 0, 2) + .0 * y); u = np.clip(d / 3.2, 0, 1); z = np.where(d > 0, z * (1 - u) - 46 * npsm(0, .5, d / 3.2) + 1.2 * fbm(x * .7, y * .7, 4, 3) * u, z)
    return z
def hz(x, y, edge=None): return float(height(np.array([x]), np.array([y]), edge)[0])
def hazed(m, dist=230.):
    nt = m.node_tree; L = nt.links; out = nt.nodes["Material Output"]; src = out.inputs[0].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData"); a = nt.nodes.new("ShaderNodeMath"); a.operation = "DIVIDE"; a.inputs[1].default_value = -dist; L.new(cd.outputs["View Distance"], a.inputs[0])
    e = nt.nodes.new("ShaderNodeMath"); e.operation = "EXPONENT"; L.new(a.outputs[0], e.inputs[0]); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*HAZE, 1); em.inputs[1].default_value = .95
    mx = nt.nodes.new("ShaderNodeMixShader"); L.new(e.outputs[0], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return m
def mat_ground():
    if "ground" in MATS: return MATS["ground"]
    m, nt, b = newmat("ground"); L = nt.links; N = nt.nodes; g = N.new("ShaderNodeNewGeometry"); sn = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], sn.inputs[0])
    st = N.new("ShaderNodeMapRange"); st.inputs[1].default_value = .93; st.inputs[2].default_value = .72; L.new(sn.outputs[2], st.inputs[0])
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.10, .10, 1.5); L.new(g.outputs["Position"], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.3; n.inputs["Detail"].default_value = 6; L.new(mp.outputs[0], n.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp; e.elements[0].position = .30; e.elements[0].color = (.20, .065, .028, 1); e.elements[1].position = .72; e.elements[1].color = (.62, .30, .14, 1); q = e.elements.new(.5); q.color = (.42, .155, .062, 1); L.new(n.outputs[0], r.inputs[0])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .7; n2.inputs["Detail"].default_value = 8; L.new(g.outputs["Position"], n2.inputs["Vector"])
    s = N.new("ShaderNodeValToRGB"); e = s.color_ramp; e.elements[0].position = .34; e.elements[0].color = (.40, .185, .075, 1); e.elements[1].position = .66; e.elements[1].color = (.63, .35, .165, 1); L.new(n2.outputs[0], s.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(st.outputs[0], mx.inputs[0]); L.new(s.outputs[0], mx.inputs[6]); L.new(r.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .95; b.inputs["Specular IOR Level"].default_value = .1
    n3 = N.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 5; n3.inputs["Detail"].default_value = 9; n3.inputs["Roughness"].default_value = .65; L.new(g.outputs["Position"], n3.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .09; L.new(n3.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    MATS["ground"] = hazed(m); return m
def rock_mesh(seed):
    v = _ivr(); n = 1 + .55 * fbm(v[:, 0] * 1.3 + seed * 7, v[:, 1] * 1.3, v[:, 2] * 1.3 + seed, 4); v = v * n[:, None] * np.array([1.2, 1, .7]); return mesh_np("rock", v, _if_())
def _ivr():
    from core import _iv; return _iv.copy()
def tuft_mesh(seed):
    rng = np.random.default_rng(seed); n = 260; h = bpy.data.hair_curves.new("tuft"); h.add_curves([5] * n); a = rng.uniform(0, 6.28, n); r = rng.uniform(0, .10, n); le = rng.uniform(.14, .42, n); sp = rng.uniform(.15, .95, n); t = np.linspace(0, 1, 5)
    P = np.zeros((n, 5, 3)); P[..., 0] = (np.cos(a) * r)[:, None] + (np.cos(a) * sp * le)[:, None] * t ** 1.6; P[..., 1] = (np.sin(a) * r)[:, None] + (np.sin(a) * sp * le)[:, None] * t ** 1.6; P[..., 2] = le[:, None] * (t - .3 * sp[:, None] * t ** 2)
    h.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(.0055 * np.linspace(1, .15, 5), n).astype(np.float32)); h.materials.append(mat("grass", (.42, .29, .10), .8)); return h
def tree_mesh(seed):
    rng = np.random.default_rng(seed); parts = [tube([(0, 0, -.3), (.12, .05, .8), (-.05, .1, 1.6), (.1, 0, 2.3)], [.20, .15, .12, .09], 10)]; tips = []
    for i in range(9):
        a = i * 2.4; z = 1.4 + .1 * i; e = V(math.cos(a) * rng.uniform(.9, 1.7), math.sin(a) * rng.uniform(.9, 1.7), z + rng.uniform(.7, 1.3)); parts.append(tube([(0, .05, z), V(0, 0, z).lerp(e, .5) + V(0, 0, .12), e], [.07, .045, .02], 7)); tips.append(e)
    vs, fs = [], []
    for e in tips:
        for c in range(4):
            q = np.array(e) + rng.normal(0, .33, 3) * [1, 1, .55]
            for k in range(170):
                d = rng.normal(0, 1, 3); d /= np.linalg.norm(d); p = q + d * rng.uniform(.2, 1) ** .5 * np.array([.52, .52, .30]); u = rng.normal(0, 1, 3); u /= np.linalg.norm(u); w = np.cross(u, d); s = rng.uniform(.03, .06); i = len(vs); vs += [p - u * s, p + w * s * .4, p + u * s, p - w * s * .4]; fs.append((i, i + 1, i + 2, i + 3))
    return join(parts), mesh_np("leaf", vs, fs, False)
def fort():
    m = hazed(mat("fort", (.55, .30, .15), .9), 260); P = [box((70, 26, 14), 0, (0, 0, 7)), box((44, 20, 14), 0, (6, 0, 18)), box((20, 16, 10), 0, (10, 0, 29))]
    for x in (-35, -18, 0, 18, 35): P.append(xform(tube([(0, 0, 0), (0, 0, 20)], [5, 4.4], 16), (x, 13, 0))); P.append(xform(tube([(0, 0, 0), (0, 0, 20)], [5, 4.4], 16), (x, -13, 0)))
    for x, z, r in ((-6, 25, 3), (18, 25, 3), (10, 34, 4.5)): P.append(mesh_np("d", ball((x, 0, z + 1), (r, r, r * 1.1)), _if_()))
    for i in range(24): P += [box((1.7, 1.5, 2), 0, (-34 + i * 3, y, 14.8)) for y in (-13, 13)]
    return join(P), m
def build(cx=0, edge=None):
    """World around track position cx."""
    ys = np.concatenate([np.linspace(-60, -20, 40)[:-1], np.linspace(-20, -4, 60)[:-1], np.linspace(-4, 4, 70)[:-1], np.linspace(4, 26, 110)[:-1], np.linspace(26, 60, 34)]); xs = np.arange(cx - 62, cx + 62, .32)
    if edge is not None: xs = np.concatenate([np.arange(cx - 62, edge - 1.5, .32), np.arange(edge - 1.5, edge + 4, .09), np.arange(edge + 4, edge + 40, 1.)])
    X, Y = np.meshgrid(xs, ys, indexing="ij"); obj("ground", grid_mesh("ground", X, Y, height(X, Y, edge)), mat_ground())
    c = np.sinh(np.linspace(-3.4, 3.4, 220)) / np.sinh(3.4) * 900; X, Y = np.meshgrid(c, c, indexing="ij"); d = np.maximum(np.abs(X) / 1.05, np.abs(Y)); n = fbm(X * .006 + 3, Y * .006, 4, 4)
    Z = (-2.5 if edge is None else -48) + npsm(70, 160, d) * (2.5 if edge is None else 8) * (1 + n) + 60 * npsm(.12, .17, n) * npsm(130, 260, d) * (1 + .3 * fbm(X * .02, Y * .02, 1, 2)) + 4 * fbm(X * .03, Y * .03, 2, 3) * npsm(70, 160, d)
    far = obj("far", grid_mesh("far", X, Y, Z), mat_ground()); far.location.x = cx
    rng = np.random.default_rng(int(abs(cx)) + 5); tr = [tree_mesh(i) for i in range(2)]; bark, leaf = mat("bark", (.14, .08, .045), .9, bump=.8, scale=12), mat("leaf", (.13, .16, .045), .7, vary=.4, scale=3); tu = [tuft_mesh(i) for i in range(4)]; ro = [rock_mesh(i) for i in range(5)]; rm = mat_ground()
    for r in ro: r.materials.append(rm)
    for t, l in tr: t.materials.append(bark); l.materials.append(leaf)
    def put(me, x, y, s, name, sink=0.): o = link(bpy.data.objects.new(name, me)); o.location = (x, y, hz(x, y, edge) - sink * s); o.scale = (s,) * 3; o.rotation_euler = (0, 0, rng.uniform(0, 6.28)); return o
    lim = edge - .8 if edge is not None else cx + 60
    for i in range(330):
        x = rng.uniform(cx - 55, lim); y = rng.choice([1, -1]) * (1.75 + rng.gamma(1.6, 2.6)); put(tu[i % 4], x, y, rng.uniform(.6, 1.5), "tuft")
    for i in range(420): x = rng.uniform(cx - 55, lim); y = rng.choice([1, -1]) * (1.6 + rng.gamma(1.8, 2.8)); put(ro[i % 5], x, y, rng.uniform(.03, .16) * (1 + (abs(y) > 6) * rng.uniform(0, 4)), "rock", .2)
    for i in range(13):
        x = cx - 52 + i * 8.5 + rng.uniform(-2, 2); y = rng.uniform(5.2, 7.5) if i % 3 else rng.uniform(-14, -11)
        if x < lim: a = rng.uniform(1, 1.45); o = put(tr[i % 2][0], x, y, a, "tree"); p = link(bpy.data.objects.new("leaf", tr[i % 2][1])); p.location, p.scale, p.rotation_euler = o.location, o.scale, o.rotation_euler
    f, fm = fort(); 
    for x, y, z, s in ((cx - 210, 26, 16, 1.), (cx + 330, 60, -10 if edge is not None else 22, 1.5)): o = obj("fort", f, fm); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = (0, 0, 1.2)
def light():
    sc = bpy.context.scene; s = bpy.data.lights.new("sun", "SUN"); s.energy = 5.2; s.angle = .02; s.color = (1, .80, .56); o = link(bpy.data.objects.new("sun", s)); o.rotation_euler = SUNPOS.to_track_quat("Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp; e.elements[0].position = 0; e.elements[0].color = (*HAZE, 1); e.elements[1].position = .75; e.elements[1].color = (.035, .16, .30, 1)
    for p, c in ((.10, (.74, .56, .40)), (.28, (.26, .43, .50))): q = e.elements.new(p); q.color = (*c, 1)
    L.new(sp.outputs[2], r.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2, 1.2, 7); L.new(tc.outputs["Generated"], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.7; n.inputs["Detail"].default_value = 7; L.new(mp.outputs[0], n.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .52; mr.inputs[2].default_value = .80; mr.inputs[4].default_value = .6; L.new(n.outputs[0], mr.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.95, .78, .60, 1); L.new(mx.outputs[2], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = 1.05

# ---------- particles
class Puffs:
    """Each puff: birth time, start, velocity, life, size0, size1, alpha."""
    def __init__(s, items, m, drag=2.2, grav=0., floor=True):
        s.it = items; s.o = []; s.drag = drag; s.g = grav; s.floor = floor
        if "puff" not in MATS:
            v = _ivr(); bm = bmesh.new(); bm.from_mesh(mesh_np("p", v * (1 + .28 * fbm(v[:, 0] * 1.6, v[:, 1] * 1.6, v[:, 2] * 1.6, 3))[:, None], _if_())); me = bpy.data.meshes.new("puff"); bm.to_mesh(me); bm.free(); MATS["puff"] = me
        for i in items: me = MATS["puff"]; o = bpy.data.objects.new("puff", me); link(o); (me.materials.append(m) if not me.materials else None); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; r = random3(i[0] * 91 + i[1][0] * 7 + i[1][2]); o.rotation_euler = r * 6; o.visible_shadow = True; s.o.append(o)
        BAKE.append(s.key)
    def key(s, f, t):
        for o, (tb, p, v, life, s0, s1, a) in zip(s.o, s.it):
            k = (t - tb) / life; on = 0 <= k < 1; o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
            if not (-.15 <= k < 1.15): continue
            k = clamp(k); g = k * life; q = Vector(p) + Vector(v) * (1 - math.exp(-s.drag * g)) / s.drag + V(0, 0, -.5 * s.g * g * g); r = lerp(s0, s1, 1 - (1 - k) ** 2.4)
            if s.floor: q.z = max(q.z, r * .25)
            o.location = q; o.scale = (r, r, r * .85); o.color = (1, 1, 1, a * smooth(0, .06, k) * (1 - k) ** 1.3)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert("color", frame=f)
def random3(s): return V(*[(math.sin(s * k) * 43758.5) % 1 for k in (12.9, 78.2, 37.7)])
SANDC = (.66, .40, .21)
def sand(): return mat_puff("sandpuff", SANDC, 1.0)
def chili(): return mat_puff("redpuff", (.70, .035, .012), 2.6, .22)
def trail(emit, dur, rate=14, life=1.5, s0=.12, s1=.8, a=.55, seed=1, pre=1.4, back=(-1.2, 0, .7), spread=.7, m=None):
    rng = np.random.default_rng(seed); it = []
    for i in range(int((dur + pre) * rate)):
        tb = -pre + i / rate; p = Vector(emit(tb)) + V(*(rng.normal(0, .12, 3))); it.append((tb, p, Vector(back) + V(*(rng.normal(0, spread, 3) * [1, 1, .5])), life * rng.uniform(.7, 1.2), s0, s1 * rng.uniform(.6, 1.3), a * rng.uniform(.6, 1.1)))
    return Puffs(it, m or sand())
def burst(t0, p, n=60, speed=5., s1=1.6, life=2.5, a=1., seed=2, up=1., m=None, dirv=None, cone=.5, s0=.15, drag=2.4, span=.12, grav=0., floor=True):
    rng = np.random.default_rng(seed); it = []
    for i in range(n):
        d = rng.normal(0, 1, 3); d[2] = abs(d[2]) * up; d /= np.linalg.norm(d)
        if dirv is not None: d = np.array(Vector(dirv).normalized()) + d * cone
        it.append((t0 + rng.uniform(0, span), Vector(p) + V(*(rng.normal(0, .1, 3))), V(*(d * speed * rng.uniform(.25, 1.1))), life * rng.uniform(.6, 1.15), s0, s1 * rng.uniform(.5, 1.25), a))
    return Puffs(it, m or chili(), drag, grav, floor)
class Grit:
    """Small solid specks on ballistic paths."""
    def __init__(s, t0, p, n, speed, m, size=.012, seed=4, dirv=(0, 0, 1), cone=.8, g=9.8, floor=.02, life=9, scale_t=1.):
        rng = np.random.default_rng(seed); me = rock_mesh(seed); me.materials.append(m); s.o = []; s.t0 = t0; s.g = g; s.fl = floor; s.life = life; s.st = scale_t
        for i in range(n):
            o = link(bpy.data.objects.new("grit", me)); o.scale = (size * rng.uniform(.4, 1.6),) * 3; o.rotation_euler = rng.uniform(0, 6, 3); d = np.array(Vector(dirv).normalized()) + rng.normal(0, cone, 3); s.o.append((o, Vector(p), V(*(d * speed * rng.uniform(.4, 1.1)))))
        BAKE.append(s.key)
    def key(s, f, t):
        g = (t - s.t0) * s.st
        for o, p, v in s.o:
            o.hide_render = not (0 <= g < s.life); o.keyframe_insert("hide_render", frame=f); k = max(0, g); q = p + v * k + V(0, 0, -.5 * s.g * k * k); q.z = max(q.z, s.fl); o.location = q; o.keyframe_insert("location", frame=f)
class Rope:
    def __init__(s, r=.012): s.n = Node(); s.n.add(obj("rein", tube([(0, 0, 0), (0, 0, -1)], r, 6), mat("rope2", (.18, .11, .05), .9, bump=.6, scale=60)))
    def set(s, a, b): d = Vector(b) - Vector(a); s.n.ovr = Matrix.LocRotScale(Vector(a), frame_from(d, V(0, .3, 1)).to_quaternion(), Vector((1, 1, d.length)))

"""The shots. Each function builds its scene and returns (update(t), labels)."""
import math, numpy as np, bpy
from mathutils import Vector as V, Matrix as M
from geo import *; from stage2 import *; import model as T
def ease(u): u = max(0., min(1., u)); return u * u * u * (u * (6 * u - 15) + 10)
def soft(t, a, b): return ease((t - a) / (b - a))
def mix(a, b, u): return V(a).lerp(V(b), u) if isinstance(a, (tuple, V)) else a + (b - a) * u
def lin(t, d): return max(0., min(1., t / d))
def cr(t, D, k=.05): return ease(lin(t, D) * (1 - 2 * k) + k)
def L(text, at, on, off=None, dx=150, dy=-90, sub="", size=1.0): return dict(kind="label", text=text, at=at, on=on, off=off, dx=dx, dy=dy, sub=sub, size=size)
def stat(text, sub, on, y=170, off=None, **k): return dict(kind="stat", text=text, sub=sub, on=on, off=off, y=y, **k)
def arrow(a, b, on, off=None, w=1.4): return dict(kind="arrow", a=a, b=b, on=on, off=off, w=w)
def look(cam, loc, tgt, lens, up=(0, 0, 1)):
    aim(cam, loc, tgt, lens); f = (V(tgt) - V(loc)).normalized(); r = f.cross(V(up)).normalized(); u = r.cross(f); cam.rotation_quaternion = M((r, u, -f)).transposed().to_quaternion()
def studio(k=1.):
    sky("studio", 20, .55 * k, show=False); area((-2.5, -5, 4.5), (1.5, 0, -.3), 330 * k, 2.6, (1, .95, .88)); area((6, -3, 4), (1.5, 0, -.3), 240 * k, 2.2, (.55, .75, 1)); area((1.5, -4, -3.5), (1.5, 0, -.5), 90 * k, 2.5, (.9, .95, 1))
X12 = T.SYNC["s12"]; CZ = -T.A; W = 62.                                          # W: countershaft speed in degrees a second, slowed for the eye
def floor(z=-1.66, blocks=True):
    """Dark workshop floor that fades into the backdrop."""
    from geo import _nodes, _noise, _ramp, _coord
    f, nt, p = _nodes("floor"); n = _noise(nt, 1.4, 3, _coord(nt), .65); nt.links.new(_ramp(nt, n, [(.3, (.058, .061, .068)), (.7, (.075, .078, .085))]), p.inputs["Base Color"]); nt.links.new(_ramp(nt, n, [(.3, g(.22)), (.7, g(.42))]), p.inputs["Roughness"]); N = nt.nodes.new; gc = N("ShaderNodeTexCoord"); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 2.2; mr.inputs[2].default_value = 9.; mr.interpolation_type = "SMOOTHSTEP"; em = N("ShaderNodeEmission"); em.inputs[0].default_value = (.010, .014, .022, 1); mx = N("ShaderNodeMixShader"); nt.links.new(gc.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); f.cycles.emission_sampling = "NONE"
    o = T.solid("floor", [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], f); o.location = (1.5, 0, z)
    if blocks: w = plain("rubb", (.025, .025, .028), .6); q = Part("bl"); [q.box((x, 0, (z - 1.56) / 2), (.34, 1.1, abs(z + 1.56)), w, bev=.01) for x in (.5, 2.6)]; q.done()
class Drive:
    """Plays a list of gear changes (time, gear). The main shaft keeps its own speed (the car rolls on) and the engine side changes speed to match, as in a real shift.
    Teeth are lined up at the moment the sleeve goes in. gear 0 = neutral."""
    def __init__(s, D, keys, w=None, c0=3., tm=.62):
        n = int(D * 30) + 8; k0 = keys[0][1]; G = lambda g: T.GEARS[T.LOCK[g]]; rate = lambda g: G(g)[1] / G(g)[0]; an = lambda g, c: -90 - 360 * (.5 - G(g)[1] * (90 - c) / 360) / G(g)[0]
        w = w or W * (rate(k0) if k0 else 1); w = w if callable(w) else (lambda t, w=w: w); s.c = np.zeros(n); s.psi = np.zeros(n); s.sh = [{} for _ in range(n)]; s.sel = np.zeros(n); g = k0; s.c[0] = c0; s.psi[0] = an(g, c0) if g else 0
        for i in range(1, n): s.psi[i] = s.psi[i - 1] - w(i / 30) / 30
        ev = keys[1:] + [(99, None)]; i = 1; e = 0
        while i < n:
            t = i / 30; t1, g1 = ev[e]
            if t < t1 or g1 is None: s.c[i] = s.c[i - 1] + (w(t) / rate(g) if g else W) / 30; i += 1; continue
            m = max(2, round(tm * 30)); a, b = (w(t) / rate(g) if g else W), w(t1 + tm) / rate(g1); u = np.array([ease(j / (m - 1)) for j in range(m)]); st = (a + (b - a) * u) / 30; c = s.c[i - 1] + np.cumsum(st); j = min(i + int(m * .70), n - 1); err = (s.psi[j] - an(g1, c[min(int(m * .70), m - 1)]) + 5) % 10 - 5; cor = np.array([ease(k / (m * .70)) for k in range(m)]) * -err / rate(g1); c += cor; h = min(m, n - i); s.c[i:i + h] = c[:h]; i += h; g = g1; e += 1
        for i in range(n):
            t = i / 30; p = [k for k in keys if k[0] <= t] or [keys[0]]; g = p[-1][1]; o = p[-2][1] if len(p) > 1 else g; u = (t - p[-1][0]) / tm if len(p) > 1 else 1.; y = lambda q: T.RAILY[T.GATE[q][0]] if q else 0.
            if u < .42 and o: s.sh[i] = {T.GATE[o][0]: T.GATE[o][1] * (1 - ease(u / .38))}
            elif u >= .42 and g: s.sh[i] = {T.GATE[g][0]: T.GATE[g][1] * ease((u - .62) / .38)}
            s.sel[i] = mix(y(o), y(g), ease((u - .30) / .32))
    def at(s, t): i = min(int(round(t * 30)), len(s.c) - 1); return s.c[i], s.psi[i], s.sh[i], s.sel[i]
def path(m, g, u=1.):
    """Orange marks the parts that carry the engine's power in gear g."""
    for k in list(T.GEARS): T.act(m, "m_" + k, 0)
    T.act(m, "m_inp", u); T.act(m, "cnt", u if g != 4 else 0); T.act(m, "main", u)
    if g: T.act(m, "m_" + T.LOCK[g], u)
# ---------------------------------------------------------------- 1. the lever moves, the gears stay
def s01a(m, cam, D):
    sky("studio", 200, .35, show=False); area((3.4, -2.2, 4.2), (1.6, 0, 2.2), 85, 1.0, (1, .84, .66)); area((-.8, 2.0, 3.8), (1.6, 0, 2.0), 130, 1.0, (.42, .62, 1)); area((2.6, -3.0, 3.4), (1.6, 0, 2.2), 75, 1.5, (1, .95, .9)); boot = T.console(m); b = T.Box(m, case=False, forks=False, only=["inp"], counter=False); k = V((0, 0, .98)); dr = Drive(D, [(0, 1), (.42, 2)], tm=.55)
    for e in (b.cnt, b.main, b.g["inp"]):
        for o in e.children_recursive: o.hide_render = True
    r = np.random.default_rng(8); cols = ((1, .10, .04), (1, .72, .38), (.35, .6, 1)); G = [glow(f"bk{i}", c, 7) for i, c in enumerate(cols)]; p = Part("bokeh")
    for mm in G: mm.cycles.emission_sampling = "NONE"
    for i in range(26): p.sph((r.uniform(-7.5, -4.5), r.uniform(-.6, 4.6), r.uniform(.8, 3.6)), .075, G[i % 3], 2)
    p.done()
    def up(t): c, p, sh, se = dr.at(t); b.set(c, 0, sh, se); bpy.context.view_layer.update(); boot(b.lev.matrix_world @ k); s = cr(t, D); e, q = mix((3.45, -1.25, 3.12), (3.00, -1.05, 3.02), s), mix((1.55, .0, 2.02), (1.58, 0, 2.05), s); look(cam, e, q, 31); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (b.lev.matrix_world @ V((0, 0, 1.25)) - e).length; cam.data.dof.aperture_fstop = .30
    return up, []
def s01b(m, cam, D):
    studio(); b = T.Box(m, lever=False, forks=False)
    def up(t): b.set(W * t, 0); s = cr(t, D); look(cam, mix((3.2, -2.0, .55), (2.1, -1.75, .35), s), mix((1.35, 0, -.42), (1.25, 0, -.42), s), 30, (-.10, 0, 1))
    return up, []
def s02(m, cam, D):
    studio(); b = T.Box(m, lever=False, forks=False)
    def up(t): b.set(W * .8 * t, 0); s = cr(t, D); look(cam, mix((-.30, -1.55, -.02), (2.15, -1.55, .12), s), mix((.42, 0, -.40), (2.25, 0, -.40), s), 32, (.10, 0, 1))
    return up, [L("हमेशा जुड़े दांत", lambda t: V((1.30, -.16, -.42)), 1.5, 3.1, 60, -420)]
def s03(m, cam, D):
    studio(.9); floor(); b = T.Box(m); dr = Drive(D, [(0, 1)])
    def up(t): c, p, sh, se = dr.at(t); b.set(c, p, sh, se); s = lin(t, D); look(cam, mix((6.2, -4.9, 2.0), (5.4, -5.6, 1.9), s), mix((1.70, 0, .30), (1.65, 0, .30), s), 28)
    return up, [dict(kind="q", text="तो बदलता क्या है?", at=(0, 0, 0), on=.15, off=None)]
# ---------------------------------------------------------------- 2. opened up
def s04(m, cam, D):
    studio(1.); floor(); b = T.Box(m, front=True, bell=True)
    def up(t):
        u = soft(t, .10, .95); q = soft(t, .60, 1.45); b.set(W * t, 0); b.front.location = (-6.4 * u, -1.5 * min(1, 3 * u), .0); b.case.location = (0, 1.1 * q, .0); b.main.location.z = .55 * q
        for e in b.g.values(): e.location.z = .55 * q
        for e in b.fk.values(): e.location.z = 1.05 * q
        b.lev.location.z = T.PIV.z + 1.15 * q; s = cr(t, D); look(cam, mix((-3.2, -6.2, 2.0), (-2.3, -6.6, 1.9), s), mix((1.15, 0, .25), (1.40, 0, .45), s), 25)
    return up, []
# ---------------------------------------------------------------- 3. two shafts, one job
def s05a(m, cam, D):
    studio(); floor(); b = T.Box(m, forks=False, lever=False)
    def up(t): b.set(W * t, 0); T.act(m, "m_inp", soft(t, .15, .6)); T.act(m, "cnt", soft(t, .55, 1.1)); s = cr(t, D); look(cam, mix((-2.5, -3.1, .95), (-1.9, -3.5, .95), s), mix((.50, 0, -.46), (.85, 0, -.46), s), 27, (-.12, 0, 1))
    return up, [L("इंजन से", lambda t: V((-.45, -.14, 0)), .15, 1.6, 30, -330), L("नीचे वाली शाफ़्ट", lambda t: V((1.60, -.155, CZ)), 1.0, None, 0, 330)]
def s05b(m, cam, D):
    studio(); floor(); b = T.Box(m, forks=False, lever=False, prop=True); dr = Drive(D, [(0, 1)], w=W * .45)
    def up(t): c, p, sh, se = dr.at(t); b.set(c, p, sh, se); path(m, 1); T.act(m, "main", soft(t, .0, .5)); T.act(m, "m_g1", soft(t, .0, .3)); s = cr(t, D); look(cam, mix((4.1, -3.2, 1.05), (6.4, -3.3, 1.25), s), mix((2.10, 0, -.20), (3.25, 0, -.12), s), 27, (.10, 0, 1))
    return up, [L("ऊपर वाली शाफ़्ट", lambda t: V((2.20, -.13, 0)), .35, 1.5, -40, -330), L("पहियों की तरफ़", lambda t: V((4.6, -.24, 0)), 1.60, None, 0, 330)]
def s06(m, cam, D):
    studio(1.05); z2, z1, x, u = T.GEARS["g1"]; mt = 2 * T.A / (z1 + z2); a, b = empty("a"), empty("b", (0, 0, CZ)); T.gear("big", z2, mt, .24, -1, .137, m["m_g1"], a, 0, boss=.26); T.gear("small", z1, mt, .24, 1, .10, m["m_inp"], b, 0, boss=.17); T.rev("sa", [(-1.5, .001), (-1.5, .135), (.30, .135), (.32, .115), (.32, .001)], m["main"], a, 64); T.rev("sb", [(-1.5, .001), (-1.5, .10), (.30, .10), (.32, .08), (.32, .001)], m["rail"], b, 64); T.act(m, "m_inp", 1)
    p = Part("mk"); p.cyl((.10, 0, .40), (.1215, 0, .40), .042, m["white"], seg=40); p.done(a); p = Part("mk2"); p.cyl((.10, 0, .165), (.1225, 0, .165), .022, m["white"], seg=32); p.done(b)
    def up(t): c = 75 * t + 30; b.rotation_euler[0] = R(c); a.rotation_euler[0] = R(-90 - 360 * (.5 - z1 * (90 - c) / 360) / z2); T.act(m, "m_g1", soft(t, .9, 1.5)); s = cr(t, D); look(cam, mix((3.0, -1.5, -.15), (3.35, -.55, .05), s), (0, 0, -.38), mix(37, 33, s))
    return up, [L("छोटा गियर", lambda t: V((.12, -.10, CZ - .10)), .15, 2.1, -250, 190, "15 दांत"), L("बड़ा गियर", lambda t: V((.12, -.25, .22)), .95, 2.3, -200, -390, "34 दांत"), L("रफ़्तार कम, ज़ोर ज़्यादा", lambda t: V((.12, .22, .25)), 2.55, None, 0, -430)]
def s07(m, cam, D):
    studio(); floor(); b = T.Box(m, lever=False); dr = Drive(D, [(0, 1)])
    def up(t): c, p, sh, se = dr.at(t); b.set(c, p, sh, se); [T.act(m, k, soft(t, o, o + .45)) for k, o in (("m_inp", .0), ("cnt", .25), ("m_g1", .55), ("main", .85))]; s = cr(t, D); look(cam, mix((-1.6, -3.9, 1.25), (-.6, -4.5, 1.3), s), mix((1.25, 0, -.18), (1.55, 0, -.16), s), 27, (-.10, 0, 1))
    return up, [stat("≈ 3.5 गुना ज़ोर", "पहले गियर में", 1.15), L("पहला गियर", lambda t: V((1.92, -.45, .33)), .55, None, 40, -250)]
# ---------------------------------------------------------------- 4. the secret
def s08(m, cam, D):
    studio(.85); b = T.Box(m, lever=False, forks=False)
    def up(t): b.set(W * t, 0); s = ease(lin(t, D)); look(cam, mix((3.6, -3.6, 1.7), (.95, -1.20, .62), s), mix((1.6, 0, -.1), (1.56, -.02, .05), s), mix(29, 32, s), (-.10, 0, 1))
    return up, []
def s09(m, cam, D):
    studio(); b = T.Box(m, lever=False, forks=False, case=False); p = Part("mk"); p.cyl((2.005, .41, 0), (2.0125, .41, 0), .040, m["white"], seg=36); p.done(b.g["g1"]); q = Part("ln"); q.box((2.22, 0, .1425), (.36, .030, .006), m["white"], bev=0); q.done(b.main)
    def up(t): b.set(W * 1.15 * t + 70, 52); s = cr(t, D); look(cam, mix((3.15, -1.75, .95), (2.72, -1.30, .70), s), mix((2.02, 0, .0), (2.06, -.02, .03), s), 32, (.10, 0, 1))
    return up, [L("शाफ़्ट रुकी है", lambda t: V((2.17, -.10, .10)), .9, None, 120, 430), L("गियर घूम रहा है", lambda t: V((2.01, -.30, .30)), 2.5, None, -60, -360)]
def s10(m, cam, D):
    studio(); b = T.Box(m, lever=False, forks=False, case=False)
    def up(t): b.set(W * .6 * t, -10 * t); s = cr(t, D); u = soft(t, .1, 1.1); [T.act(m, k, 0) for k in ("main",)]; look(cam, mix((.75, -1.50, .75), (2.25, -1.35, .62), s), mix((1.58, 0, .02), (1.62, -.02, .03), s), 32)
    return up, [L("स्लीव", lambda t: V((X12 + .07, -.28, .20)), 1.75, None, 40, -380)]
def s11(m, cam, D):
    studio(); b = T.Box(m, case=False); dr = Drive(D, [(0, 2), (.35, 1)], w=W * .5, tm=1.35); kx = lambda t: b.lev.matrix_world @ V((0, 0, 1.3))
    def up(t): c, p, sh, se = dr.at(t); b.set(c, p, sh, max(se, .1)); s = cr(t, D); look(cam, mix((3.9, -5.0, 1.7), (3.3, -4.9, 1.55), s), mix((1.58, 0, .46), (1.60, 0, .46), s), 28)
    return up, [L("लीवर", kx, .05, None, 260, 60), L("फ़ोर्क", lambda t: b.fk["s12"].matrix_world @ V((X12, -.20, .33)), .55, None, -290, -120), L("स्लीव", lambda t: b.sl["s12"].matrix_world.translation + V((X12 - .07, -.30, -.16)), .85, None, -230, 300)]
CUT = (112, 184)                                                                  # degrees of the sleeve cut away, facing the camera
def s12(m, cam, D):
    """Section through the sleeve: its inner teeth slide over the small teeth on the gear."""
    studio(); b = T.Box(m, lever=False, forks=False, case=False, cut=CUT); an = lambda c: b.spin(c)["g1"]; tl = 1.0; w = lambda t: 30 * (t + .0); r = T.GEARS["g1"][1] / T.GEARS["g1"][0]; lag = lambda t: 14 * (1 - soft(t, -.8, tl)); f = lambda t: -6 * t if t < 2.3 else -6 * t - 62 * r * ((t - 2.3)**2 / 1.6 if t < 3.1 else .4 + (t - 2.7) - .0)
    f = lambda t: -(6 * t + (0 if t < 2.3 else 34 * (t - 2.3)**2 / 1.6 if t < 3.1 else 34 * (t - 2.7)))
    def up(t): psi = f(t); ga = psi - lag(t); c0 = 3.; c = c0 - (ga - 0) / r; d = (an(c) - ga) % 10; c += d / r; b.set(c, psi, {"s12": mix(.18, .36, soft(t, .1, .9)) if t < tl else mix(.36, 1, soft(t, tl, 1.9))}); [T.act(m, k, soft(t, 1.85, 2.25)) for k in ("m_g1", "cnt", "m_inp")]; T.act(m, "main", soft(t, 2.3, 2.9)); s = soft(t, 0, 2.2); z = soft(t, 2.1, D); look(cam, mix(mix((1.48, -1.12, .66), (1.60, -.95, .60), s), (1.0, -2.3, .95), z), mix(mix((1.70, -.10, .10), (1.71, -.12, .10), s), (1.72, 0, -.02), z), 34)
    return up, [L("स्लीव के दांत", lambda t: V((X12 + .105, -.112, .248)), .10, 1.75, -270, -300), L("गियर के दांत", lambda t: V((X12 + .168, -.25, .12)), .40, 1.75, 150, 430), L("गियर अब शाफ़्ट से जुड़ा", lambda t: V((1.92, -.38, .38)), 2.9, None, -60, -260)]
def sparks(n=46):
    m = glow("spark", (1, .55, .16), 14); m.cycles.emission_sampling = "NONE"; r = np.random.default_rng(4); O = []
    for i in range(n): p = Part("s"); p.box((0, 0, 0), (.022, .0032, .0032), m, bev=0); O.append((p.done(), r.uniform(0, 1), V((r.uniform(-.5, .3), r.uniform(-1.6, -.5), r.uniform(.2, 1.5))), R(r.uniform(150, 215)), r.uniform(.14, .30)))
    return O
def s13(m, cam, D):
    """The same section without the brass ring: the gear runs past the sleeve and the tooth tips strike each other."""
    studio(.9); b = T.Box(m, lever=False, forks=False, case=False, cut=CUT); [setattr(o, "hide_render", True) for bl in b.bl["s12"].values() for o in bl.children]; S = sparks(); hit = lambda t: soft(t, 1.35, 1.7) * (1 - soft(t, 2.75, 3.0))
    def up(t):
        h = hit(t); j = abs(math.sin(t * 40)) * .07 * h; b.set(100 * t, -5 * t + .6 * h * math.sin(t * 90), {"s12": mix(.0, .47, soft(t, .7, 1.45)) - j}); s = cr(t, D); k = V((math.sin(t * 71), math.sin(t * 83 + 1), math.sin(t * 97))) * .0035 * h; look(cam, mix((1.40, -1.25, .72), (1.55, -1.00, .62), s) + k, mix((1.72, -.06, .08), (1.72, -.12, .10), s) + k, 34)
        for o, p, v, a, life in S: u = ((t - 1.5) / life + p) % 1 * life; on = h > .5 and t > 1.5; o.hide_render = not on; q = V((X12 + .142, .275 * math.cos(a), .275 * math.sin(a))) + v * u + V((0, 0, -4.9)) * u * u; o.location = q; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (v + V((0, 0, -9.8)) * u).to_track_quat("X", "Z"); o.scale = (1 - u / life,) * 3
    return up, [L("अलग रफ़्तार", lambda t: V((1.83, -.36, .30)), .35, 1.45, 20, -330), L("टकराते दांत", lambda t: V((X12 + .14, -.24, .13)), 1.65, None, 130, 430)]
def s14a(m, cam, D):
    studio(); b = T.Box(m, lever=False, forks=False, case=False, counter=False, only=["g1"]); g, r = b.g["g1"], b.bl["s12"][1]
    def up(t): u = 1 - soft(t, 2.0, D); b.set(0, 4); g.rotation_euler[0] = R(-40 * t); g.location.x = .46 * u; b.set; r.location.x = .20 * u; s = cr(t, D); look(cam, mix((.70, -1.45, .70), (1.05, -1.15, .55), s), mix((1.88, 0, .0), (1.78, 0, .04), s), 30)
    return up, [L("पीतल की रिंग", lambda t: r.matrix_world @ V((X12 + .12, 0, 0)) + V((0, -.16, .215)), .75, None, -130, -400), L("गियर का कोन", lambda t: g.matrix_world @ V((X12 + .115, 0, 0)) + V((0, -.21, -.07)), 1.25, None, 130, 420)]
def s14b(m, cam, D):
    """Seen from the turning main shaft, so the shaft side stands still and the gear slows down to it. Same section cut."""
    studio(); b = T.Box(m, lever=False, forks=False, case=False, counter=False, only=["g1"], cut=CUT); te = 1.42; w0 = 75.; f = lambda t: -(w0 * (t - t * t / (2 * te)) if t < te else w0 * te / 2)
    def up(t): b.set(0, 0, {"s12": mix(.06, .22, soft(t, .1, .5)) if t < 1.55 else mix(.22, 1, soft(t, 1.55, 2.2))}); b.g["g1"].rotation_euler[0] = R(f(t) - f(te)); b.bl["s12"][1].location.x = .007 * soft(t, .1, .5); T.act(m, "brass", .45 * soft(t, .3, .8) * (1 - soft(t, 1.3, 1.7))); s = cr(t, D); look(cam, mix((1.44, -1.10, .68), (1.58, -.90, .60), s), mix((1.70, -.08, .10), (1.71, -.12, .11), s), 34)
    return up, [L("रगड़", lambda t: V((X12 + .125, -.135, .195)), .15, 1.20, 190, -330), stat("रफ़्तार बराबर", "अब दांत आराम से फंसते हैं", 1.37)]
# ---------------------------------------------------------------- 5. all of it, and out
def s15(m, cam, D):
    studio(); floor(); b = T.Box(m); K = [(0, 1), (.55, 2), (1.65, 3), (2.60, 4)]; dr = Drive(D, K, w=lambda t: W * (.42 + .07 * t), tm=.60); tm = .6
    def up(t):
        c, p, sh, se = dr.at(t); b.set(c, p, sh, se); q = [k for k in K if k[0] <= t]; g = q[-1][1]; u = (t - q[-1][0]) / tm if len(q) > 1 else 1.; [T.act(m, "m_" + k, 0) for k in T.GEARS]; T.act(m, "m_inp", 1); T.act(m, "cnt", 1 if g != 4 else 1 - soft(u, .2, .5)); o = q[-2][1] if len(q) > 1 else g; T.act(m, "main", 1 - soft(u, 0, .3) + soft(u, .75, 1.0))
        if o != 4: T.act(m, "m_" + T.LOCK[o], 1 - soft(u, 0, .3))
        T.act(m, "m_" + T.LOCK[g], 1 if g == 4 else max(soft(u, .75, 1.0), 0)); s = cr(t, D); look(cam, mix((-.6, -4.3, 1.5), (3.6, -4.9, 1.75), s), mix((1.50, 0, .10), (1.62, 0, .20), s), 26)
    return up, [L("पहला", lambda t: V((1.92, -.45, .33)), .0, .6, 120, -330), L("दूसरा", lambda t: V((1.30, -.40, .24)), 1.1, 1.75, -140, -330), L("तीसरा", lambda t: V((.92, -.33, .20)), 2.2, 2.7, -140, -330), L("चौथा", lambda t: V((.30, -.28, .12)), 3.1, None, -60, -330)]
def s16(m, cam, D):
    studio(1.); floor(); b = T.Box(m, front=True, bell=True); dr = Drive(D, [(0, 4), (1.2, 5)], w=W)
    def up(t): c, p, sh, se = dr.at(t); b.set(c, p, sh, se); u = 1 - soft(t, .0, 1.5); b.front.location = (-6.4 * u, -1.5 * min(1, 3 * u), .0); s = ease(lin(t, D) * .8 + .1); look(cam, mix((-2.3, -7.4, 1.5), (-4.1, -6.4, 2.3), s), mix((1.15, 0, .45), (1.0, 0, .45), s), 26)
    return up, [dict(kind="end", at=(0, 0, 0), text="", on=.5, off=None)]
ALL = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit()}

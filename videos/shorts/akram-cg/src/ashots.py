"""python ashots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from kit92 import *
import shots as S
from atable import SHOTS as T
Vc = lambda P, f, k='root': P[f - 1][k]
def sink(o, N): bpy.data.objects[o]
def inhand(o, P, upto=None, side='L'):
    for f, q in enumerate(P, 1):
        if upto and f > upto: break
        o.location = q[f'finger3-1.{side}'] * .5 + q.get(f'finger3-2.{side}', q[f'finger3-1.{side}']) * .5 + V((0, -.03, .02)); o.keyframe_insert('location', frame=f)
def fly(o, kind, r0, keys, N, f0=1, tail=None, col=(1, .55, .08)):
    """keys (frame, s); returns positions per frame"""
    out = [path(kind, max(0, min(1, warp_at(keys, f))), r0) for f in range(1, N + 1)]
    if tail: out = [tail(f) or p for f, p in enumerate(out, 1)]
    for f, p in enumerate(out, 1): o.location = p; o.rotation_euler = (-f * .55, .25, .1); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o); return out
def warp_at(keys, f):
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if f <= b: return u + (v - u) * (f - a) / (b - a)
    return keys[-1][1]
R1, R2 = V((1.02, 5.35, GZ + 2.12)), V((1.32, 5.35, GZ + 2.12))
YT, WT, RT = lambda: mat('ty', (1, .72, .05), .35, emit=.9), lambda: mat('tw_', (.95, .95, .95), .35, emit=.7), lambda: mat('tr', (.95, .03, .03), .35, emit=.8)
def board(N, y=-.6, old='4', new=None, f=42, target=18, score=60, z0=.8):
    """electronic scoreboard with both flags"""
    K = mat('board', (.004, .006, .010), .5); Fm = mat('bframe', (.10, .105, .12), .4, .7); G = lambda n, c, e: mat(n, c, .4, emit=e); W, H = 3.0, 2.7; zc = GZ + z0 + H / 2; box('bd', (0, y, zc), (W, .16, H), K, .02)
    for s_, c in (((W + .16, .24, .09), (0, zc + H / 2)), ((W + .16, .24, .09), (0, zc - H / 2)), ((.09, .24, H), (W / 2 + .04, zc)), ((.09, .24, H), (-W / 2 - .04, zc))): box('f', (c[0], y, c[1]), s_, Fm, .01)
    for x in (-1.15, 1.15): box('leg', (x, y + .02, GZ + z0 / 2), (.14, .14, z0 + .1), Fm, .01)
    Y_, W_ = G('dy', (1, .62, .04), 2.2), G('dw', (.85, .9, 1), 1.5); yy = y - .095; tx = lambda s, x, z, k, m: text(s, (x, yy, z), k, m, .004)
    tx('WORLD CUP FINAL 1992', 0, zc + 1.06, .195, W_); fl = waving('eng', .62, 2, (-1.30, yy - .02, zc + .55), 0, .02); tx('ENGLAND', .32, zc + .43, .36, W_)
    a = tx('141 -', -.28, zc - .42, .78, Y_); b = tx(old, .82, zc - .42, .78, Y_); c = tx('TARGET  250', 0, zc - 1.10, .30, W_)
    def show(o, g): 
        for q, h in ((1, True), (g - 1, True), (g, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=q)
    if new:
        n = text(new, (.82, yy - .01, zc - .42), .78, G('dr', (1, .06, .03), 3), .004); show(n, f); b.keyframe_insert('hide_render', frame=1); b.hide_render = False; b.keyframe_insert('hide_render', frame=f - 1); b.hide_render = True; b.keyframe_insert('hide_render', frame=f)
        for g, k in ((f, 1.9), (f + 5, .92), (f + 8, 1)): n.scale = (k,) * 3; n.keyframe_insert('scale', frame=g)
        o5 = None
    else: [show(o, score) for o in (a, b)]; show(c, target)
    return zc
def spark(p, f, n=14, seed=2):
    m = mat('spark', (1, .75, .3), .4, emit=16); r = random.Random(seed)
    for i in range(n):
        o = lathe('sp', [(0, -.03), (.0035, 0), (0, .03)], m, 6); d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d); l = r.uniform(.12, .32)
        for g, k, s in ((f - 1, 0, 0), (f, .1, 1), (f + 9, 1, 0)): o.location = p + d * l * k; o.scale = (s,) * 3; o.keyframe_insert('location', frame=g); o.keyframe_insert('scale', frame=g)
def aloft(a, fs=(1, 14), w=.26, dz=.56, pump=.03):
    def f(fr, p, fl):
        W, P = a.fk(*p); k = smooth((fr - fs[0]) / max(1, fs[1] - fs[0]))
        for sd, s in (('L', 1), ('R', -1)): p[0][f'clavicle.{sd}'] = Q((0, 1, 0), -s * .28 * k) @ p[0][f'clavicle.{sd}']; W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * w, -.10, dz + pump * math.sin(fr * .55))), elbow=V((s, -.2, 0)), hand=(V((s * .15, -.1, 1)).normalized(), V((0, -1, 0))), w=k)
        return p
    return f
def runner(a, N, x, y, t0=0, speed=1., post=None, yaw=0, travel=1.0):
    c = cycle(); place(a, x, y, yaw=yaw); T_ = c[1] - c[0]; h0 = a.play(RUN, c[0], c[0] + t0, loop=c, travel=1.1)[1]; lo = min(a.sole(a.play(RUN, c[0], c[0] + T_ * i / 12, loop=c, travel=1.1)) for i in range(12)); out = []; Mw = M.Translation(a.arm.location) @ M.Rotation(yaw, 4, 'Z')
    for f in range(1, N + 1):
        p = a.play(RUN, c[0], c[0] + t0 + (f - 1) / 24 * speed, loop=c, travel=1.1); p = (dict(p[0]), V(((p[1].x - h0.x) * .5, (p[1].y - h0.y) * travel, p[1].z - lo))); p = post(f, p, 0) if post else p; w, P = a.key(f, p); out.append({k: Mw @ P[k] for k in ('head', 'root', 'spine02', 'wrist.L', 'wrist.R', 'finger3-1.L', 'finger3-1.R')})
    return out
def pole(o, w, loc):
    p = lathe('pole', [(0, 0), (.028, 0), (.022, 4.2), (0, 4.2)], mat('pole', (.7, .7, .72), .3, .9), 16); p.location = loc; return p
def cup(s=1.):
    """generic crystal globe trophy"""
    e = link(bpy.data.objects.new('cup', None)); g = bpy.data.materials.new('crystal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.82, .92, 1, 1); b.inputs['Roughness'].default_value = .03; b.inputs['Metallic'].default_value = .92; b.inputs['Coat Weight'].default_value = 1; b.inputs['Emission Color'].default_value = (.7, .85, 1, 1); b.inputs['Emission Strength'].default_value = .10
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.105, location=(0, 0, .36)); o = bpy.context.object; o.data.materials.append(g); o.parent = e
    for o in (lathe('stem', [(0, .06), (.075, .06), (.05, .09), (.028, .14), (.024, .2), (.05, .25), (.07, .275), (0, .275)], g, 12), lathe('base', [(0, 0), (.095, 0), (.095, .05), (.085, .06), (0, .06)], mat('plinth', (.02, .012, .008), .2, coat=.6), 40)): o.parent = e
    e.scale = (s,) * 3; return e
def confet(N, c, n=170, f0=1):
    confetti(n, c, f0, N + 40, spread=(3.2, 2.5)); [setattr(bpy.data.materials[f'cf{i}'].node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', (*q, 1)) for i, q in enumerate((PAKG, (.9, .9, .9), DGRN, (.95, .7, .1)))]

def unhide_at(o, f):
    for q in [o] + list(o.children_recursive):
        for g, k in ((0, True), (f - 1, True), (f, False)): q.hide_render = k; q.keyframe_insert('hide_render', frame=g)
def a01(N):   # Melbourne, 1992, under lights
    mcg(N, near=(0, -9, 4), wk=True, grass=6000); Wicket(); a = man('akram', face_=False); runner(a, N, 1.0, 11.5, travel=.35, speed=.6); b = man('lamb', True, False); batter(b, N, ((1, 'stance'), (N, 'stance')))
    t = text('MELBOURNE', (0, 0, 0), 1.25, WT(), .15); drop(t, 9, (0, 9.6, GZ + 7.7), 5); unhide_at(t, 8); u = text('1992', (0, 0, 0), 2.1, YT(), .22); drop(u, 20, (0, 9.4, GZ + 5.55), 5); unhide_at(u, 19); v = text('WORLD CUP FINAL', (0, 0, 0), .84, WT(), .1); drop(v, 58, (0, 9.2, GZ + 4.5), 5); unhide_at(v, 57)
    cam([(1, (5.2, -19.5, 8.5), (0, 2, 4.0), 34), (N, (.8, -14.6, 3.6), (0, 4, 3.9), 34)])
def a02(N):   # the two flags
    mcg(N, near=(0, -8, 4), wk=False, grass=5000)
    for k, x, n, m, f in (('pak', -1.42, 'PAKISTAN', YT, 5), ('eng', .12, 'ENGLAND', WT, 26)): pole(0, 0, (x, -7, GZ)); waving(k, 1.32, N, (x + .02, -7, GZ + 3.15), 0, .09, .30); t = text(n, (0, 0, 0), .235, m(), .03); drop(t, f, (x + .66, -7.2, GZ + 2.32), 2.5, 6); unhide_at(t, f - 1)
    cam([(1, (.5, -14.2, 1.5), (0.02, -7, 2.5), 40), (N, (-.15, -13.4, 1.6), (0.02, -7, 2.55), 40)])
def toss(a, N, o, fs, side='L', h=.42):
    """hand in front, ball flicked up and caught"""
    s = 1 if side == 'L' else -1
    def f(fr, p, fl):
        W, P = a.fk(*p); u = 0
        for g in fs: u += .05 * math.exp(-((fr - g) / 2.2) ** 2) - .04 * math.exp(-((fr - g - 15) / 2.5) ** 2)
        return a.reach(*p, side, P[f'upperarm01.{side}'] + V((s * .02, -.33, -.20 + u)), elbow=V((s * .5, .5, -1)), hand=(V((-s * .1, -1, .12)).normalized(), V((0, 0, 1))))
    def key_(P):
        for i, q in enumerate(P, 1):
            z = 0
            for g in fs:
                if g <= i <= g + 14: t = (i - g) / 14; z = 4 * h * t * (1 - t)
            o.location = q[f'finger3-1.{side}'] + V((0, -.02, .045 + z)); o.rotation_euler = (i * .4, .2, 0); o.keyframe_insert('location', frame=i); o.keyframe_insert('rotation_euler', frame=i)
        linear(o)
    return f, key_
def a03(N):   # Wasim Akram, ball in hand
    mcg(N, near=(0, 5, 4), wk=False, ends=(1,), grass=3000); a = man('akram'); place(a, 0, 6, yaw=.1); o = wball(); f, k = toss(a, N, o, (6, 34)); P = act(a, N, '113_21', 1., speed=.6, post=f); k(P); face(a, 1, smile=.3); face(a, 40, smile=.3); face(a, 52, smile=.8); blink(a, 18); blink(a, 48)
    h = P[0]['head']; cam([(1, (h.x + .5, 2.9, 1.55), (h.x, 6, 1.42), 46), (N, (h.x + .1, 3.45, 1.62), (h.x, 6, 1.52), 46)], (5, None))
def a04(N):   # the name on his back
    mcg(N, near=(0, 0, 3), wk=False, ends=(1,), grass=3000, key=(-.75, .1, .5)); a = man('akram', face_=False); place(a, 0, 3.0, yaw=math.pi); P = act(a, N, '82_11', 2.3, travel=5.3, speed=.8); a.curl(1., 'L'); o = wball(); inhand(o, P)
    t = text('SULTAN', (0, 0, 0), .80, YT(), .12); drop(t, 9, (0, 9.5, GZ + 4.35), 4); u = text('OF SWING', (0, 0, 0), .80, YT(), .12); drop(u, 20, (0, 9.4, GZ + 3.35), 4)
    y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; cam([(1, (.35, y0 - 2.6, 1.55), (0, y0, 1.42), 44), (N, (.0, y1 - 4.4, 1.6), (0, y1, 1.75), 44)])
def a05(N):   # what England need
    mcg(N, near=(0, -3, 3), wk=False, grass=5000); zc = board(N, target=17, score=63); cam([(1, (1.3, -8.2, 1.7), (0, -.6, zc), 40), (N, (-.35, -6.9, 1.95), (0, -.6, zc), 40)])
def tap(N, f0=10, T_=16, last=None):
    k = [(1, 'stance')]; hi = ((-.08, -.28, .88), (-.30, 0, -.95)); f = f0
    while f + 8 < (last or N): k += [(f, 'stance'), (f + 5, hi), (f + 9, 'stance')]; f += T_
    return tuple(k + [((last or N), 'stance')])
def a06(N):   # Allan Lamb takes guard
    mcg(N, near=(0, -8, 3), ends=(1,), grass=5000, key=(.7, -.5, -.2)); Wicket(); a = man('lamb', True); P = batter(a, N, tap(N)); h = P[0]['head']; blink(a, 30)
    cam([(1, (-3.0, -10.4, 1.75), (-.45, -7.0, 1.05), 40), (N, (-2.75, -9.2, 1.5), (-.42, -7.0, 1.15), 44)])
def runin(N, who, x, taus, rel, r0):
    a = man(who); P = bowl(a, taus, 0, 0); f = min(range(N), key=lambda i: abs(taus[i])); q = P[f]['finger3-2.L']; dx, dy = r0.x - q.x, r0.y - q.y; a.arm.location.x += dx; a.arm.location.y += dy
    for p in P:
        for k in p: p[k] = p[k] + V((dx, dy, 0))
    return a, P, f + 1
def a07(N):   # round the wicket: run-up and release
    mcg(N, near=(0, 6, 4), ends=(1,), grass=6000); W = warp(N, ((1, -1.92), (36, -.47), (56, 0), (N, .07))); a, P, fr = runin(N, 'akram', 0, W, 56, R1); o = wball(); inhand(o, P, fr); face(a, 1, browdn=.4, open=.1); face(a, 40, browdn=.6, open=.2); face(a, fr, browdn=.7, open=.5)
    for f in range(fr + 1, N + 1): o.location = path(1, (f - fr) * .013, P[fr - 1]['finger3-2.L']); o.keyframe_insert('location', frame=f)
    linear(o); y = [Vc(P, f).y for f in (1, 36, N)]; cam([(1, (.3, y[0] - 6.2, .75), (1.0, y[0], 1.25), 46), (36, (.25, y[1] - 4.2, .75), (.95, y[1], 1.4), 42), (N, (.2, y[2] - 4.0, .8), (.9, y[2], 1.5), 40)])
def chase(kind, N, keys, who, bk, cam_, col, bx=-.55, base=None, r0=R1):
    mcg(N, near=(0, -6, 4), ends=(-1,), grass=7000, key=(-.8, .1, .5)); Wicket(); keeper(N); a = man(who, True, False); batter(a, N, bk, x=bx, base=base or ((1, 7.1),)); o = wball(); o.scale = (1.4,) * 3; p = fly(o, kind, r0, keys, N); trail(p, N, col, tail=1.5); sm = lambda i, c: sum(p[max(0, min(N - 1, i + j))][c] for j in range(-9, 10)) / 19; K_ = []
    for f in list(range(1, N, 6)) + [N]: x, y, z = sm(f - 1, 0), p[f - 1].y, sm(f - 1, 2); u = f / N; K_.append((f, (x * .55 + .30 * (1 - u) + .30 * u, y + 2.1 + .5 * u, max(1.3, z + .45)), (x * (.75 - .35 * u), y - 3.2, z * .55 + .25 + .22 * u), 38 + 4 * u))
    cam(K_); return p
DR1 = ((.30, -.56, .94), (-.06, -.08, -1))
def a08(N):   # it angles in ... then swings away, late
    p = chase(1, N, ((1, 0), (50, .52), (N, .872)), 'lamb', ((1, 'stance'), (56, 'stance'), (82, 'lift'), (90, 'lift'), (112, DR1)), None, (.15, .75, 1), bx=-.72, base=((1, 7.1), (70, 7.3), (N, 8.15)))
def a09(N):   # past the bat, off stump
    mcg(N, near=(0, -9, 3), ends=(1,), grass=6000); w = Wicket(); a = man('lamb', True); P = batter(a, N, ((1, ((.12, -.34, 1.0), (-.45, 0, -.4))), (14, DR1), (30, DR1), (58, 'through')), x=-.72, base=((1, 8.12), (18, 8.32), (N, 8.42)), look=((1, 1.), (40, 1.), (62, -.6))); face(a, 1, open=.1); face(a, 46, open=.1); face(a, 58, open=.6, browup=.8)
    H = 43; tl = lambda f: path(1, 1, R1) + V((.35, -1.5, .5)) * ((f - H) * .012) * 1.6 if f > H else None; o = wball(); o.scale = (1.4,) * 3; p = fly(o, 1, R1, ((1, .872), (22, .935), (H, 1)), N, tail=tl); full = [path(1, s / 60, R1) for s in range(0, 53)] + p[:H]; t = trail(full, N, (.15, .75, 1)); cu = t.data; cu.animation_data_clear(); L_ = [0]; [L_.append(L_[-1] + (b - a_).length) for a_, b in zip(full, full[1:])]
    for f in range(1, H + 1): cu.bevel_factor_end = L_[52 + f] / L_[-1]; cu.keyframe_insert('bevel_factor_end', frame=f)
    w.hit(H, N, .0125, (2,)); spark(p[H - 1] + V((0, .04, 0)), H); cam([(1, (.95, -11.0, .95), (-.05, -7.2, .92), 42), (H, (.75, -10.6, .80), (-.02, -7.6, .80), 42), (N, (.95, -11.2, .85), (0, -7.8, .95), 40)])
def a10(N):   # Chris Lewis
    mcg(N, near=(0, -8, 3), ends=(1,), grass=5000, key=(.7, -.5, -.2)); Wicket(); a = man('lewis', True); P = batter(a, N, tap(N, 26, 18), look=((1, .2), (20, .2), (36, 1.))); blink(a, 14); blink(a, 50)
    cam([(1, (-2.55, -8.9, 1.55), (-.5, -7.0, 1.22), 48), (30, (-2.35, -8.7, 1.52), (-.45, -7.0, 1.2), 48), (N, (-1.7, -9.8, 1.5), (-.3, -7.0, 1.12), 44)])
def a11(N):   # the second ball, from behind
    mcg(N, near=(0, 5, 4), ends=(-1,), grass=6000, key=(-.8, .1, .5)); W = warp(N, ((1, -1.10), (14, -.50), (34, 0), (N, .10))); a, P, fr = runin(N, 'akram', 0, W, 34, R2); Wicket(); b = man('lewis', True, False); batter(b, N, ((1, 'stance'), (N, 'stance'))); o = wball(); inhand(o, P, fr)
    for f in range(fr + 1, N + 1): o.location = path(2, (f - fr) * .02, P[fr - 1]['finger3-2.L']); o.keyframe_insert('location', frame=f)
    linear(o); y = [Vc(P, f).y for f in (1, 14, N)]; cam([(1, (.75, y[0] + 4.1, 1.75), (1.0, y[0], 1.35), 42), (14, (.6, y[1] + 3.8, 1.85), (.95, y[1], 1.45), 42), (N, (.5, y[2] + 4.2, 2.1), (.85, y[2], 1.45), 40)])
DR2 = ((.30, -.62, .92), (-.05, -.08, -1))
def a12(N):   # starts wide, swings back in
    p = chase(2, N, ((1, .04), (N, .875)), 'lewis', ((1, 'stance'), (16, 'lift'), (26, 'lift'), (56, DR2)), None, (1, .45, .05), bx=-.30, base=((1, 7.1), (24, 7.3), (N, 8.12)), r0=R2)
def a13(N):   # inside edge, bowled
    mcg(N, near=(0, -8, 3), ends=(1,), grass=6000); w = Wicket(); a = man('lewis', True); P = batter(a, N, ((1, ((.22, -.56, .95), (-.35, 0, -.6))), (12, DR2), (30, DR2), (62, ((.40, -.55, 1.05), (.5, -.2, -.85)))), x=-.30, base=((1, 8.10), (14, 8.30), (N, 8.40)), look=((1, 1.), (38, 1.), (60, -.7))); face(a, 1, open=.1); face(a, 44, open=.1); face(a, 56, open=.7, browup=.9); face(a, 78, open=.1, browup=0)
    H = 44; E_ = path(2, .915, R2); Z = V((-.02, -7.99, GZ + .50)); 
    def tl(f):
        if f <= 12: return None
        if f <= H: u = (f - 12) / (H - 12); return E_.lerp(Z, u) + V((0, 0, .03 * math.sin(math.pi * u)))
        return Z + V((-.5, -1.6, .4)) * ((f - H) * .012)
    o = wball(); o.scale = (1.4,) * 3; p = fly(o, 2, R2, ((1, .875), (12, .915), (13, .915)), N, tail=tl); full = [path(2, s / 60, R2) for s in range(0, 53)] + p[:H]; t = trail(full, N, (1, .45, .05), r=.018); cu = t.data; cu.animation_data_clear(); L_ = [0]; [L_.append(L_[-1] + (b - a_).length) for a_, b in zip(full, full[1:])]
    for f in range(1, H + 1): cu.bevel_factor_end = L_[52 + f] / L_[-1]; cu.keyframe_insert('bevel_factor_end', frame=f)
    spark(E_, 12); spark(Z, H, 20, 5); w.hit(H, N, .0115, (1, 2), seed=4); cam([(1, (2.3, -9.6, 1.15), (.05, -7.0, .85), 42), (H, (2.0, -9.9, .95), (.0, -7.5, .72), 44), (N, (1.6, -11.0, .95), (0, -7.7, .95), 42)])
def a14(N):   # arms aloft
    mcg(N, near=(0, 0, 4), wk=False, ends=(1,), grass=5000); a = man('akram'); P = runner(a, N, 0, 3.2, speed=.72, post=aloft(a, (1, 10))); face(a, 1, smile=.6, open=.6); face(a, 20, smile=1, open=1.); face(a, 44, smile=1, open=.5)
    for i, (w, x, y) in enumerate((('pk1', -1.05, 4.6), ('pk2', 1.1, 4.9), ('pk3', -.35, 6.0))): b = man(w, face_=i < 2); runner(b, N, x, y, t0=.17 * (i + 1), speed=.74, post=aloft(b, (1, 8)) if i != 1 else raised92(b)); i < 2 and face(b, 1, smile=1, open=.6)
    t = text('2 BALLS', (0, 0, 0), .8, WT(), .1); drop(t, 12, (0, 5.5, GZ + 5.35), 4); u = text('2 WICKETS', (0, 0, 0), .8, YT(), .1); drop(u, 36, (0, 5.4, GZ + 4.5), 4); y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.5, y0 - 4.6, .95), (0, y0, 1.7), 38), (N, (-.2, y1 - 4.9, 1.0), (0, y1, 2.1), 36)])
def raised92(a):
    return aloft(a, (1, 8), w=.12, dz=.5)
def a15(N):   # 141 for 6
    mcg(N, near=(0, -3, 3), wk=False, grass=5000); zc = board(N, new='6', f=41); cam([(1, (-1.0, -7.6, 1.8), (0, -.6, zc), 40), (N, (.25, -6.7, 1.95), (0, -.6, zc), 40)])
def a16(N):   # champions
    mcg(N, near=(0, 0, 4), wk=False, ends=(1,), grass=5000); confet(N, (0, -.5))
    for i, (w, x, y, c, t0) in enumerate((('akram', -.42, .1, '79_69', 1.5), ('pk1', .45, .3, '22_16', 1.95), ('pk2', -1.25, 1.0, '79_69', 6.6), ('pk3', 1.25, 1.1, '79_69', 2.4))): b = man(w); place(b, x, y, yaw=-x * .12); act(b, N, c, t0, ref=0 if c == '22_16' else t0, speed=.6); face(b, 1, smile=1, open=.6); blink(b, 20 + 9 * i)
    waving('pak', 1.5, N, (-2.5, 2.6, GZ + 3.1), 0, .09, .28); pole(0, 0, (-2.52, 2.6, GZ)); t = text('PAKISTAN WON', (0, 0, 0), .60, WT(), .08); drop(t, 36, (.0, 2.4, GZ + 4.75), 4); u = text('BY 22 RUNS', (0, 0, 0), .72, YT(), .09); drop(u, 62, (.0, 2.3, GZ + 3.95), 4)
    cam([(1, (.5, -6.0, 1.0), (0, .2, 1.6), 40), (N, (.1, -7.2, 1.1), (0, .3, 2.25), 40)])
def a17(N):   # the cup
    mcg(N, near=(0, 0, 4), wk=False, ends=(1,), grass=5000); confet(N, (0, -.3), 150); a = man('pk1'); place(a, 0, 0); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.10, dz=.40, ramp=(1, 20))); face(a, 1, smile=.8); face(a, 18, smile=1, open=.6); blink(a, 40); c = cup(1.15); follow(c, [q + V((0, -.02, -.02)) for q in mid(P)])
    for i, (w, x, y, c_, t0) in enumerate((('akram', -.95, .5, '79_69', 1.5), ('pk2', .95, .6, '79_69', 6.6))): b = man(w); place(b, x, y, yaw=-x * .15); act(b, N, c_, t0, speed=.6); face(b, 1, smile=1, open=.6)
    t = text('CHAMPIONS', (0, 0, 0), .60, YT(), .08); drop(t, 8, (0, 2.2, GZ + 3.75), 4); u = text('OF THE WORLD', (0, 0, 0), .42, WT(), .06); drop(u, 24, (0, 2.1, GZ + 3.15), 4); cam([(1, (-.7, -4.7, 1.3), (0, .1, 1.75), 40), (N, (.1, -5.1, 1.2), (0, .1, 2.02), 40)])
def finale(N, taus, d):
    mcg(N, near=(0, -1, 4), wk=False, ends=(1,), grass=6000); a, P, fr = runin(N, 'akram', 0, taus, 0, V((.45, -.6, 2.3))); o = wball(); inhand(o, P); face(a, 1, browdn=.5, open=.25); waving('pak', 1.5, N, (.80, 4.0, GZ + 2.9), 0, .09, .25); pole(0, 0, (.78, 4.0, GZ)); return a, P
def a18(N):   # the Sultan of Swing
    a, P = finale(N, warp(N, ((1, -.60), (50, -.20), (100, -.03), (N, .0))), 0); t = text('WASIM AKRAM', (0, 0, 0), .60, WT(), .08); drop(t, 41, (0, 2.6, GZ + 4.7), 4); u = text('SULTAN OF SWING', (0, 0, 0), .52, YT(), .08); drop(u, 80, (0, 2.5, GZ + 3.95), 4)
    y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.75, y0 - 3.2, .95), (.05, y0, 1.35), 40), (60, (.35, y1 - 4.6, .9), (.05, y1, 1.75), 38), (N, (-.1, y1 - 5.8, .9), (0, y1, 2.1), 38)])
def cv(N):
    a, P = finale(N, [-.05, -.05], 0); face(a, 1, browdn=.6, open=.4); y = P[0]['root'].y; t = text('SULTAN', (0, 3.0, GZ + 4.65), 1.0, YT(), .12); u = text('OF SWING', (0, 2.9, GZ + 3.75), .82, YT(), .1); cam([(1, (.5, y - 5.0, .8), (.05, y, 2.0), 38)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()

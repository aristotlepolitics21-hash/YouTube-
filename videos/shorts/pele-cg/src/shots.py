"""python shots.py <shot> [--frames 1,20] [--w 720] [--spp 16]   -> /root/work/frames/<shot>/NNNN.png"""
import sys, os, math, time, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from cast import *; from sets import *
FPS = 24; GZ = .22; R = math.radians
from shots_table import SHOTS

def place(a, x=0, y=0, z=GZ, yaw=0): a.arm.location = (x, y, z); a.arm.rotation_euler = (0, 0, yaw)
def act(a, N, clip, t0, speed=1., loop=None, travel=None, post=None, ground=True, step=1, still=False, ref=None):
    """key a clip for the whole shot; returns world head/hand positions per frame"""
    ts = [t0 + (f - 1) / FPS * speed for f in range(1, N + 1)]; ps = [a.play(clip, t0 if ref is None else ref, t, travel=travel, loop=loop) for t in ts]
    lo = min(a.sole(p) for p in ps[::3]); out = []
    for f, p in enumerate(ps, 1):
        fl = -lo if ground != 'frame' else -a.sole(p)
        if post: p = (dict(p[0]), p[1].copy()); p = post(f, p, fl) or p
        w, P = a.key(f, p, floor=fl); M_ = M.Translation(a.arm.location) @ M.Rotation(a.arm.rotation_euler.z, 4, 'Z')
        out.append({k: M_ @ P[k] for k in ('head', 'wrist.L', 'wrist.R', 'finger3-1.L', 'finger3-1.R', 'foot.L', 'foot.R', 'toe1-1.R', 'toe1-1.L', 'spine02')} | {'headq': (M_.to_quaternion() @ w['head'] @ a.rest['head'].inverted())})
    return out
def overhead(a, w=.11, dz=.47, dy=-.04, ramp=None):
    """both hands lift something above the head"""
    def f(fr, p, fl):
        W, P = a.fk(*p); k = 1 if not ramp else max(0, min(1, (fr - ramp[0]) / (ramp[1] - ramp[0]))); k = k * k * (3 - 2 * k)
        c = P['spine01'] + (P['head'] - P['spine01']) * .3; h = -.32 + k * (dz + .32 + .07)
        c = V((c.x, P['spine02'].y - .30 * (1 - k) + dy, P['shoulder01.L'].z + h))
        fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize()
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, c + fw * w * s, elbow=V((s * .9, -.5, -.3)), hand=(V((-s * .35, -.15 - .4 * (1 - k), 1)).normalized(), V((-s, 0, 0))))
        return p
    return f
def hug(a, c, w=.095):
    def f(fr, p, fl):
        W, P = a.fk(*p); m = P['spine02'] + V(c)
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, m + V((s * (w + .045), .06, -.03)), elbow=V((s * .8, .5, -1)), hand=(V((-s * .28, -1, .15)).normalized(), V((-s, -.2, .1))))
        return p
    return f
def follow(o, pts, off=(0, 0, 0), spin=None):
    for f, p in enumerate(pts, 1):
        o.location = p + V(off); o.keyframe_insert('location', frame=f)
        if spin: o.rotation_euler = spin(f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o)
def mid(P, dz=0): return [(q['finger3-1.L'] + q['finger3-1.R']) / 2 + V((0, 0, dz)) for q in P]
def key(o, f, **k):
    for n, v in k.items(): setattr(o, n, v); o.keyframe_insert(n, frame=f)
def drop(o, f, to, h=2.5, d=9, squash=False):
    """fall in with a little bounce"""
    x, y, z = to; key(o, max(f - d, 0) - 1, location=(x, y, z + h)); g = [(f - d, h), (f, 0), (f + 3, .10), (f + 6, 0), (f + 8, .025), (f + 10, 0)]
    for a, b in g: key(o, a, location=(x, y, z + b))
    linear(o)
def cam(keys, dof=None, shake=0):
    """keys: (frame, position, target, lens); eased"""
    sc = bpy.context.scene; c = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); t = link(bpy.data.objects.new('tgt', None)); sc.camera = c; c.data.clip_end = 900; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36
    k = c.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    for f, p, g, l in keys: key(c, f, location=p); key(t, f, location=g); c.data.lens = l; c.data.keyframe_insert('lens', frame=f)
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_object = t if dof[1] is None else dof[1]; c.data.dof.aperture_fstop = dof[0]
    return c, t

def pitch(warm=0, goal_=True, stand=True, N=60, near=(0, 0, 4), sky=0., grass=9000, cols=26, rows=7):
    world(sky, warm=warm, sun_rot=(.85, .12, -.65) if not warm else (1.12, .1, -.8)); grid_floor()
    isl = island('pitch', 7.6, 8.1, GZ, grass_mat(), soil(), rough=.03, sq=5, seed=2); isl.location.y = 3.0; z = GZ + .006
    line((-7, -4.4), (-7, 9), z); line((7, -4.4), (7, 9), z); line((-7, 9), (7, 9), z); line((-7, -4.4), (7, -4.4), z); line((-7, 1), (7, 1), z); arc((0, 1), 2.6, 0, 6.283, z); line((-4.6, 9), (-4.6, 5), z); line((4.6, 9), (4.6, 5), z); line((-4.6, 5), (4.6, 5), z)
    if grass: tufts(7, 11, GZ, grass, near=near, ymin=-4.75)
    ob = None
    if goal_: ob = goal(9, GZ); net_solid(ob) if goal_ is True else None
    if stand: cheer(crowd(cols, rows, 0, 13.6, -.2), 1, N)
    return ob
def village(N=60, near=(0, -.5, 3)):
    world(1.2); grid_floor(); g = texmat('dirt', 'Ground054', .45, tint=(1.35, .85, .55), bump=1.3, val=1.5); island('yard', 5.2, 4.4, GZ, g, soil(), rim=.13, rough=.10, seed=4)
    house((-1.7, 2.1, GZ), .16, seed=0); house((2.6, 2.7, GZ), -.22, wall=(.45, .75, .85), seed=1, s=.92); tree((.65, 3.1, GZ), 4.6, 2, 1.7); tree((-4.1, 1.1, GZ), 3.4, 5, 1.1)
def ballspin(pts, r=.11):
    d = [0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + (b - a).length * (1 if b.y < a.y else -1))
    return lambda f: (d[f - 1] / r, .3, .2)

def s01(N):   # three trophies slam down in front of the champion
    pitch(N=N, near=(0, -2, 3)); a = player('hero'); place(a, 0, -1.2); P = act(a, N, '79_69', .75); face(a, 1, smile=.3); face(a, 30, smile=1, open=.25)
    for i, x in enumerate((-.62, 0, .62)): t = trophy(f't{i}', 1.55); drop(t, 9 + i * 9, (x, -2.35, GZ))
    cam([(1, (.5, -7.0, .75), (0, -1.4, 1.12), 50), (N, (-.25, -5.9, .85), (0, -1.4, 1.18), 50)])
def s02(N):   # dribbling run
    pitch(N=N, near=(0, -1, 4.5)); a = player('hero'); place(a, .1, 4.0); P = act(a, N, '09_01', 0, loop=(.12, .82), travel=1.1); face(a, 1, open=.25, smile=.3)
    b = ball(); C = [(q['foot.L'] + q['foot.R']) / 2 for q in P]; pts = [V((.02 + .05 * math.sin(f * .35), P[f]['spine02'].y - .95 - .22 * math.sin(f * .55), GZ + .11)) for f in range(N)]; follow(b, pts, spin=ballspin(pts))
    d = player('def', 'arg', 4, 'ycm', CA, 'short04', (.5, .4, .3), face=False); place(d, 1.25, 5.3, yaw=-.08); act(d, N, '35_17', .3, loop=(.2, .9), travel=1.2, speed=1.02)
    y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; cam([(1, (-1.5, y0 - 3.6, .55), (.15, y0, 1.05), 42), (N, (-.9, y1 - 3.0, .5), (.1, y1, 1.05), 42)])
def s03(N):   # the crown comes down
    pitch(N=N, near=(0, 0, 2), grass=0); a = player('hero'); place(a, 0, 0); P = act(a, N, '140_06', 3, post=None) if 0 else act(a, N, '79_69', .2, speed=.5); face(a, 1, smile=.15, browup=0); face(a, 17, smile=.15, browup=.2); face(a, 26, smile=1, browup=.7, open=.12); blink(a, 21); blink(a, 40)
    c = crown(); top = lambda q: q['head'] + q['headq'] @ V((0, .018, .10))
    for f, q in enumerate(P, 1):
        k = max(0, 1 - f / 20); c.location = top(q) + V((0, 0, .75 * k * k)); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = q['headq'] @ Q((1, 0, 0), .10) @ Q((0, 0, 1), k * 3); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    h = P[20]['head']; cam([(1, (.42, h.y - 1.75, h.z - .02), (0, h.y, h.z + .07), 62), (N, (-.18, h.y - 1.32, h.z + .02), (0, h.y, h.z + .06), 62)], (4, None))
def s04(N):   # Tres Coracoes
    village(); a = boy(); place(a, .1, -1.5); P = act(a, N, '09_02', 0, loop=(.1, .78), travel=1., speed=.8); a.arm.location = (2.0, .1, GZ); a.arm.rotation_euler.z = R(-28); P = act(a, N, '09_02', 0, loop=(.1, .78), travel=1., speed=.72); face(a, 1, smile=.9, open=.3)
    b = ball(old=True); dr = V((math.sin(R(-28)), -math.cos(R(-28)), 0)); pts = [V((*(P[f]['spine02'] + dr * (.62 + .13 * math.sin(f * .5)))[:2], GZ + .11)) for f in range(N)]; follow(b, pts, spin=ballspin(pts))
    t = text('1940', (0, -1.1, GZ - .06), 1.0, mat('tx', (.95, .5, .02), .35), .1); t.location = (.05, 1.0, 3.55 + GZ); drop(t, 26, (.05, .5, 3.75), 3)
    cam([(1, (4.5, -12, 4.2), (.6, .3, 1.7), 40), (N, (.9, -8.2, 1.9), (.35, 0, 2.0), 38)])
def s05(N):   # the boy waves
    village(); a = boy(); place(a, 0, -1.3); P = act(a, N, '141_16', .05, speed=.85); face(a, 1, smile=.5); face(a, 14, smile=1, open=.3, browup=.4); blink(a, 10); blink(a, 38)
    b = ball(old=True); b.location = (-.38, -1.55, GZ + .11); h = P[10]['head']; b.location.x = h.x - .4; cam([(1, (h.x + .75, h.y - 3.1, 1.0), (h.x - .1, h.y, h.z - .33), 50), (N, (h.x + .2, h.y - 1.9, 1.25), (h.x - .12, h.y, h.z - .1), 50)], (5, None))
def s06(N):   # family, everybody calls him Dico
    village(); a = boy(); place(a, 0, -1.6); P = act(a, N, '79_69', .3); face(a, 1, smile=.8); b = ball(old=True); act(a, N, '79_69', .3, speed=.5, post=hug(a, (0, -.24, -.10))); P = act(a, N, '79_69', .3, speed=.5, post=hug(a, (0, -.24, -.10))); follow(b, mid(P), (0, -.02, .02))
    f = player('dad', 'old', 9, 'oaf', AF, 'short01', (.2, .2, .2), age=.62); place(f, -.82, -1.15, yaw=.35); act(f, N, '141_16', .1, speed=.8); face(f, 1, smile=.9, open=.2); m = mother(); place(m, .8, -1.1, yaw=-.4); act(m, N, '79_69', 3.6, speed=.6); face(m, 1, smile=1, open=.1); blink(m, 12); blink(a, 20); blink(f, 28)
    t = text('DICO', (0, -1.2, 0), .42, mat('tx', (.95, .5, .02), .35), .06); drop(t, 13, (0, -.7, GZ + 1.98), 2)
    cam([(1, (.5, -7.6, 1.35), (0, -1.2, 1.28), 46), (N, (-.3, -6.7, 1.3), (0, -1.2, 1.28), 46)])
def strike(P, r=.11, speed=.40, lift=.22, first=4, g=.004):
    """ball path from the fastest frame of the kicking toe"""
    v = lambda i, s: P[i][f'toe1-1.{s}'] - P[i - 1][f'toe1-1.{s}']; k, s = max(((i, s) for i in range(first, len(P)) for s in 'LR'), key=lambda q: v(*q).length); d = V((v(k, s).x, v(k, s).y, 0)).normalized(); c = P[k][f'toe1-1.{s}'] + d * .15
    c = V((c.x, c.y, GZ + r)); d.z = lift; return k, s, c, d, [c if i <= k else c + d * (i - k) * speed - V((0, 0, g * (i - k) ** 2)) for i in range(len(P))]
def s07(N):   # father was a footballer too
    village(); f = player('dad', 'old', 9, 'oaf', AF, 'short01', (.2, .2, .2), age=.62); place(f, .3, .5, yaw=R(-25)); P = act(f, N, '10_03', .18, speed=.85); face(f, 1, smile=.4)
    b = ball(old=True); k, sd, tp, d, pts = strike(P, speed=.24); print('KICK', k, sd, tuple(tp), tuple(d)); follow(b, pts, spin=lambda f: (max(0, f - k) * .5, 0, 0))
    m = P[k]['spine02']; cam([(1, (m.x - 1.6, m.y - 4.9, .7), (P[0]['spine02'].x, P[0]['spine02'].y, 1.05), 38), (k, (m.x - 1.2, m.y - 4.7, .6), (m.x, m.y - .1, 1.0), 38), (N, (m.x - .9, m.y - 4.7, .55), (P[-1]['spine02'].x, P[-1]['spine02'].y, 1.05), 38)])
def s08(N):   # the ball becomes his best friend
    village(); a = boy(); place(a, 0, -1.6); P = act(a, N, '79_69', .2, speed=.3, post=hug(a, (0, -.215, .015))); b = ball(old=True); follow(b, mid(P), (0, -.015, .015)); face(a, 1, smile=.3); face(a, 30, smile=1, browup=.4); face(a, 60, smile=1, open=.22); blink(a, 24); blink(a, 55)
    c = mid(P)[0]; h = P[0]['head']; cam([(1, (.4, c.y - 1.15, c.z + .16), c + V((0, .05, .17)), 50), (26, (.32, c.y - 1.2, c.z + .2), c + V((0, .05, .2)), 50), (N, (-.22, h.y - 1.75, h.z - .02), (0, h.y, h.z - .07), 50)], (4, None))
def s09(N):   # sixteen, first cap
    pitch(N=N, near=(0, -3, 4)); a = player('hero', age=.38, muscle=.62); place(a, -.15, 2.6); P = act(a, N, '35_22', .1, speed=.62, loop=(.15, .85), travel=1.2); face(a, 1, smile=.2, browdn=.3)
    d = player('d1', 'arg', 6, 'mcm', CA, 'short01', (.4, .3, .25), face=False); place(d, 1.05, 3.4); act(d, N, '35_17', .3, speed=.62, loop=(.2, .9), travel=1.2); e = player('d2', 'yellow', 8, 'ycm', MX, 'short04', (.3, .25, .2), face=False); place(e, -1.35, 3.6); act(e, N, '16_35', .3, speed=.62, loop=(.2, .9), travel=1.2)
    t = text('16', (0, 6.5, GZ), 2.7, mat('tx', (.95, .55, .01), .35), .25); drop(t, 12, (0, 5.5, GZ + 2.35), 5); y1 = P[-1]['spine02'].y
    cam([(1, (.6, -4.4, .8), (0, 3, 1.55), 42), (N, (.35, y1 - 3.1, 1.15), (0, y1, 1.35), 42)])
def kick(N, t0, a, spd=1.): return act(a, N, '10_02', t0, speed=spd)
def s10(N):   # boot meets ball
    pitch(N=N, near=(0, 0, 2.6), grass=16000, goal_=False, stand=True); a = player('hero', age=.38, muscle=.62); place(a, 0, 0); P = act(a, N, '10_02', 2.42, speed=.75)
    k, sd, tp, d, pts = strike(P, speed=.27); b = ball(); follow(b, pts, spin=lambda f: (max(0, f - k) * .8, 0, 0)); print('KICK', k, sd, tuple(tp), tuple(d))
    q = V((d.y, -d.x, 0)).normalized(); q = q if q.y < 0 else -q
    cam([(1, tp + q * 2.3 + d * .5 + V((0, 0, .32)), tp + V((0, 0, .42)), 38), (N, tp + q * 1.9 + d * .9 + V((0, 0, .15)), tp + V((0, 0, .36)), 38)], (5, None))
def s11(N):   # into the net, seen from behind the goal
    ob = pitch(N=N, near=(0, 5, 4), goal_='raw', stand=False); k = 12; hit = V((-1.25, 10.05, GZ + 1.45))
    for o in ob[:1]:
        o.shape_key_add(name='b'); s = o.shape_key_add(name='hit')
        for i, v in enumerate(o.data.vertices): d = (v.co - hit).length; s.data[i].co = v.co + V((0, .62, .05)) * math.exp(-(d / .55) ** 2)
        for f, x in ((k, 0), (k + 4, 1), (k + 9, .45), (k + 14, .7), (N, .5)): s.value = x; s.keyframe_insert('value', frame=f)
    net_solid(ob); st = V((.8, 1.5, GZ + .11)); b = ball(); pts = []
    for i in range(N):
        u = i / k; pts.append(st.lerp(hit, u) + V((0, 0, .5 * u * (1 - u) * 1.5)) if i <= k else hit + V((0, .5 * min(1, (i - k) / 4) - .35 * max(0, min(1, (i - k - 4) / 10)), -.018 * max(0, i - k - 3) ** 1.6)))
    pts = [V((p.x, p.y, max(p.z, GZ + .11))) for p in pts]; follow(b, pts, spin=lambda f: (f * .7, f * .2, 0))
    g = player('gk', 'keeper', None, 'ycm', CA, 'short02', (.4, .3, .2), face=False); place(g, .3, 8.6); act(g, N, '22_16', 2.15, speed=.45, ground=True)
    for f, x, z, rr in ((1, .35, GZ, 0), (5, .1, GZ, -.25), (14, -.85, GZ + .45, -1.15), (N, -1.5, GZ + .12, -1.5)): key(g.arm, f, location=(x, 8.55, z), rotation_euler=(0, rr, 0))
    a = player('hero', age=.38, muscle=.62); place(a, .9, 1.9, yaw=math.pi); act(a, N, '10_02', 2.9); 
    cam([(1, (-.2, 14.6, 1.5), (-.55, 8.5, 1.35), 40), (N, (-1.0, 13.4, 1.45), (-1.0, 8.7, 1.3), 38)])
def team(N, kit, xs, n0=2, clips=('22_16', '79_69', '22_16', '79_69'), warm=False, seed=0):
    ty = [('ycm', MX, 'short04', (.3, .25, .2)), ('maf', AF, 'short01', (.2, .2, .2)), ('mcm', CA, 'short02', (.35, .3, .25)), ('yaf', AF, 'culturalibre_hair_02', (.2, .2, .2))]; o = []
    for i, (x, y) in enumerate(xs):
        s, r, h, k = ty[(i + seed) % 4]; p = player(f'tm{i}', kit, n0 + i, s, r, h, k, height=.45 + .05 * (i % 3)); place(p, x, y, yaw=-x * .12); c = clips[i % len(clips)]; act(p, N, c, {'22_16': .1 + .25 * i, '79_69': 1.6 + .5 * (i % 3)}[c], ref=0, speed=.9); face(p, 1, smile=1, open=.5); o.append(p)
    return o
def s12(N):   # Sweden 1958
    pitch(N=N, near=(0, -2, 4), sky=2.2); a = player('hero', 'blue', 10, age=.40, muscle=.62); place(a, 0, -1.4); P = act(a, N, '79_69', .3, speed=.5, post=overhead(a, ramp=(10, 30))); face(a, 1, smile=.6); face(a, 26, smile=1, open=.4, browup=.4)
    t = trophy('cup', 1.0); follow(t, mid(P), (0, 0, .02)); team(N, 'blue', [(-1.05, -.7), (1.05, -.75), (-1.9, .3), (1.95, .25)]); tx = text('1958', (0, 0, 0), 1.35, mat('tx', (.95, .55, .01), .35), .16); drop(tx, 14, (0, 1.2, GZ + 3.4), 4); confetti(170, (0, -1.2), 24, N + 60)
    cam([(1, (1.3, -8.2, .75), (0, -1, 1.85), 43), (N, (-.5, -7.5, .95), (0, -1, 2.0), 42)])
def s13(N):   # only 17
    pitch(N=N, near=(0, 0, 2), grass=0, sky=2.2); a = player('hero', 'blue', 10, age=.40, muscle=.62); place(a, 0, 0); P = act(a, N, '79_69', .3, speed=.4); face(a, 1, smile=.35, browup=.1); face(a, 24, smile=1, open=.15, browup=.5); blink(a, 14); confetti(110, (0, .2), 1, N + 40, spread=(1.2, 1.4), top=2.4, z0=.8, fall=.9)
    t = text('17', (0, 0, 0), 1.0, mat('tx', (.95, .55, .01), .35), .15); drop(t, 12, (.42, 1.5, GZ + 1.95), 2); h = P[0]['head']; cam([(1, (-.5, h.y - 1.9, h.z - .05), (.06, h.y, h.z + .02), 56), (N, (-.25, h.y - 1.5, h.z), (.07, h.y, h.z + .03), 56)], (6, None))
def s14(N):   # champions
    pitch(N=N, near=(0, -2, 4), sky=2.2); a = player('hero', 'blue', 10, age=.40, muscle=.62); place(a, 0, -1.8); act(a, N, '22_16', 1.9, ref=0); face(a, 1, smile=1, open=.6); team(N, 'blue', [(-.95, -1.1), (.95, -1.0), (-1.8, -.2), (1.8, -.1)], clips=('22_16',), seed=1); confetti(170, (0, -1.5), 1, N + 60, z0=.1)
    cam([(1, (0, -7.4, .45), (0, -1.4, 1.35), 38), (N, (.4, -6.2, .5), (0, -1.4, 1.35), 38)])
def s15(N):   # 1962 ... 1970
    pitch(N=N, near=(1.5, -2, 4), warm=.5, sky=3.5); k = mat('ped', (.8, .8, .78), .3, coat=.4); ym = mat('tx', (.95, .55, .01), .35); X = (-1.5, .1, 1.7)
    for x, y, f in zip(X, ('1958', '1962', '1970'), (-20, 9, 50)):
        H = .95; box('ped', (x, -2, GZ + H / 2), (.72, .72, H), k, .02); t = trophy('t' + y, 1.5); drop(t, f, (x, -2, GZ + H), 3) if f > 0 else setattr(t, 'location', (x, -2, GZ + H)); q = text(y, (x, -2.375, GZ + .52), .26, ym, .02)
    a = player('hero'); place(a, 2.55, -1.3, yaw=-.35); act(a, N, '79_69', 1.1, speed=.55); face(a, 1, smile=1, open=.2); e = team(N, 'yellow', [(-2.6, -.9)], clips=('79_69',)); 
    cam([(1, (-1.2, -5.0, 1.45), (-.75, -2, 1.35), 46), (14, (-.1, -4.7, 1.45), (.05, -2, 1.38), 46), (46, (.25, -4.5, 1.45), (.15, -2, 1.38), 46), (60, (1.55, -4.8, 1.45), (1.7, -2, 1.38), 44), (N, (1.4, -5.6, 1.4), (1.85, -2, 1.4), 44)])
def s16(N):   # third cup, his own
    pitch(N=N, near=(0, -2, 4), warm=.5, sky=3.5); a = player('hero'); place(a, 0, -1.6); P = act(a, N, '79_69', .3, speed=.6, post=overhead(a)); face(a, 1, smile=1, open=.45, browup=.4); t = trophy('cup', 1.0); follow(t, mid(P), (0, 0, .02))
    for x in (-.62, .62): q = trophy('g', 1.3); q.location = (x, -2.2, GZ)
    team(N, 'yellow', [(-1.1, -.8), (1.1, -.8)], clips=('22_16',)); confetti(150, (0, -1.4), 1, N + 60); cam([(1, (-.9, -4.6, .55), (0, -1.6, 1.45), 36), (N, (.5, -5.4, .7), (0, -1.6, 1.4), 36)])
def s17(N):   # 92 matches, 77 goals: 77 balls rain down
    pitch(N=N, near=(0, -2, 4), grass=7000); a = player('hero'); place(a, 0, -1.4); P = act(a, N, '79_69', .3, speed=.75, ref=.3); face(a, 1, smile=.6); face(a, 45, smile=1, open=.3, browup=.6)
    sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = N + 2; rw.substeps_per_frame = 12
    def rb(o, ty, sh, **k):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=ty); o.rigid_body.collision_shape = sh
        for q, v in k.items(): setattr(o.rigid_body, q, v)
    fl = box('col', (0, 0, GZ - .5), (18, 24, 1), None, 0); fl.hide_render = True; rb(fl, 'PASSIVE', 'BOX', restitution=.55, friction=.8); bd = lathe('bodycol', [(0, 0), (.24, 0), (.24, 1.85), (0, 1.85)], None, 16); bd.location = (0, -1.4, GZ); bd.hide_render = True; rb(bd, 'PASSIVE', 'CONVEX_HULL', restitution=.5)
    b0 = ball(); r = random.Random(7); bs = []
    for i in range(77):
        o = b0 if i == 0 else link(b0.copy()); a_ = r.random() * 6.28; rr = .45 + 1.7 * r.random() ** .6; o.location = (rr * math.cos(a_), -1.5 + rr * math.sin(a_) * .8, GZ + 2.6 + i * .115 + 1.2); o.rotation_euler = [r.random() * 6 for _ in 'xyz']; bs.append(o)
    for o in bs: rb(o, 'ACTIVE', 'SPHERE', restitution=.55, friction=.6, mass=.43, linear_damping=.1, angular_damping=.3)
    ym = mat('tx', (.95, .55, .01), .35); wm = mat('txw', (.85, .85, .85), .35); f92, f77 = 20, 50
    t1 = text('92', (0, 0, 0), 1.0, wm, .14); t1b = text('matches', (0, 0, 0), .34, wm, .05); t2 = text('77', (0, 0, 0), 1.0, ym, .14); t2b = text('goals', (0, 0, 0), .34, ym, .05); x = .82
    drop(t1, f92, (-x, .8, GZ + 2.75), 4); drop(t1b, f92, (-x, .8, GZ + 2.36), 4); drop(t2, f77, (x, .8, GZ + 2.75), 4); drop(t2b, f77, (x, .8, GZ + 2.36), 4)
    cam([(1, (.7, -8.0, 1.2), (0, -1.2, 1.7), 44), (N, (-.4, -7.2, 1.0), (0, -1.2, 1.66), 44)])
def s18(N):   # Pele, portrait
    pitch(N=N, near=(0, 0, 2), grass=0, warm=.45, sky=3.5); a = player('hero'); place(a, 0, 0, yaw=0); P = act(a, N, '79_69', .3, speed=.35); c = crown(); face(a, 1, smile=.25); face(a, 34, smile=1, browup=.35); blink(a, 12); blink(a, 46)
    for f, q in enumerate(P, 1): c.rotation_mode = 'QUATERNION'; c.location = q['head'] + q['headq'] @ V((0, .018, .10)); c.rotation_quaternion = q['headq'] @ Q((1, 0, 0), .10); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    h = P[0]['head']; cam([(1, (1.0, h.y - 1.1, h.z - .05), (0, h.y, h.z + .05), 62), (N, (.12, h.y - 1.75, h.z), (0, h.y, h.z - .01), 56)], (4, None))
def s19(N):   # pull back: the whole diorama on the endless grid
    pitch(N=N, near=(0, 1.5, 9), warm=.45, sky=3.5, rows=8, cols=30, grass=30000); a = player('hero'); place(a, 0, -2.6); P = act(a, N, '79_69', 1.2, speed=.62, ref=0); face(a, 1, smile=1, open=.2); c = crown()
    for f, q in enumerate(P, 1): c.rotation_mode = 'QUATERNION'; c.location = q['head'] + q['headq'] @ V((0, .018, .10)); c.rotation_quaternion = q['headq'] @ Q((1, 0, 0), .10); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    for x in (-.62, 0, .62): q = trophy('g', 1.4); q.location = (x, -3.5, GZ)
    team(N, 'yellow', [(-1.15, -2.0), (1.15, -2.0), (-2.1, -1.4), (2.1, -1.4)]); confetti(200, (0, -2.8), 1, N + 40, spread=(4, 3)); ym = mat('tx', (.95, .55, .01), .35)
    t = text('PELÉ', (0, 0, 0), 2.1, ym, .25); drop(t, 50, (0, 2.0, GZ + 5.75), 7, 12); u = text('1940 – 2022', (0, 0, 0), .8, mat('txw', (.01, .05, .35), .35), .1); drop(u, 60, (0, 2.0, GZ + 4.75), 7, 12)
    cam([(1, (.35, -6.6, 1.2), (0, -2.6, 1.3), 40), (66, (1.3, -15.0, 4.0), (0, 0, 3.0), 36), (N, (1.0, -16.6, 4.5), (0, 0, 3.1), 36)])

def main():
    import argparse; p = argparse.ArgumentParser(); p.add_argument('shot'); p.add_argument('--frames'); p.add_argument('--w', type=int, default=720); p.add_argument('--spp', type=int, default=16); p.add_argument('--out', default='/root/work/frames'); p.add_argument('--threads', type=int, default=0); p.add_argument('--part'); g = p.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True); a, b = SHOTS[g.shot]; N = b - a; sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N; t = time.time(); globals()[g.shot](N); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = g.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'; sc.render.use_persistent_data = True
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 1
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .55
    sc.render.resolution_x = g.w; sc.render.resolution_y = g.w * 16 // 9; sc.render.image_settings.file_format = 'PNG'; sc.render.use_simplify = False
    if g.threads: sc.render.threads_mode = 'FIXED'; sc.render.threads = g.threads
    fr = [int(x) for x in g.frames.split(',')] if g.frames else list(range(1, N + 1)); need = set(fr)
    if g.part: i, n = map(int, g.part.split('/')); m = len(fr); need = set(fr[m * i // n:m * (i + 1) // n])
    print('BUILD', g.shot, N, round(time.time() - t, 1), flush=True); os.makedirs(f'{g.out}/{g.shot}', exist_ok=True); phys = sc.rigidbody_world is not None; t = time.time(); k = 0
    if phys: bpy.ops.ptcache.bake_all(bake=True)
    for f in fr:
        q = f'{g.out}/{g.shot}/{f:04d}.png'
        if f not in need or os.path.exists(q): continue
        sc.frame_set(f); sc.render.filepath = q; bpy.ops.render.render(write_still=True); k += 1
    print('DONE', g.shot, k, round((time.time() - t) / max(k, 1), 2), 's/frame', flush=True)
if __name__ == '__main__': main()

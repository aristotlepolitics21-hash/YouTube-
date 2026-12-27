"""python rshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from duel import *
import shots as S
from rtable import SHOTS as T
def runner(a, N, x, y, clip='09_01', t0=0, speed=1., yaw=0, travel=1.1, loop=(.12, .82), post=None):
    place(a, x, y, yaw=yaw); return act(a, N, clip, t0, loop=loop, travel=travel, speed=speed, post=post)
def dribble(P, side=.05, ahead=.62, wob=.5, d=V((0, -1, 0)), r=.11, sway=.05):
    q = V((-d.y, d.x, 0)); return [V((*(p['spine02'] + d * (ahead + .2 * math.sin(f * wob)) + q * (side + sway * math.sin(f * .35)))[:2], GZ + r)) for f, p in enumerate(P)]
def rollball(pts, name='ball'): b = ball(name); follow(b, pts, spin=ballspin(pts)); return b
def idle(a, N, x, y, yaw=0, t0=2., speed=.6, post=None, nod=None): place(a, x, y, yaw=yaw); return act(a, N, '113_21', t0, speed=speed, post=post, nod=nod)
def crossed(a, k=1.):
    """arms folded across the chest"""
    def f(fr, p, fl):
        W_, P = a.fk(*p); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; w = fw.length; fw.normalize(); n = V((fw.y, -fw.x, 0)); c = P['spine02'] * .5 + (P['upperarm01.L'] + P['upperarm01.R']) * .25
        for sd, s, dz, dy in (('L', 1, -.01, .235), ('R', -1, -.05, .275)): p = a.reach(*p, sd, c + fw * (-s * w * .16) + n * dy * k + V((0, 0, dz - .05)), elbow=fw * s * .9 + V((0, 0, -.7)) + n * .3, hand=((fw * -s + V((0, 0, .15))).normalized(), -n))
        return p
    return f
def down_wide(a, ramp, w=.52, dz=-.50, dy=.12):
    """arms thrown down and out, a landing pose"""
    def f(fr, p, fl):
        W_, P = a.fk(*p); k = smooth((fr - ramp[0]) / (ramp[1] - ramp[0])); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize(); n = V((fw.y, -fw.x, 0))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + fw * s * w * .7 + V((0, 0, dz)) - n * dy, elbow=-n + V((0, 0, -.2)), hand=((fw * s * .5 + V((0, 0, -1))).normalized(), -fw * s), w=k)
        return p
    return f
def aloft_(a, ramp=(1, 10), w=.34, dz=.50):
    """both fists in the air"""
    def f(fr, p, fl):
        W_, P = a.fk(*p); k = smooth((fr - ramp[0]) / (ramp[1] - ramp[0])); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize(); n = V((fw.y, -fw.x, 0))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + fw * s * w * .6 + V((0, 0, dz - .03 * math.sin(fr * .5))) + n * .10, elbow=fw * s + n * .4, hand=(V((0, 0, 1)), n), w=k)
        return p
    return f
def confet(N, c, n=150, f0=1): confetti(n, c, f0, N + 60, spread=(3, 2.4), z0=.2)
def stat(name, val, m, x, y, z, f, s=1.0, rot=0): return title(val, m, s, (x, y, z), f, 3, rot)
def two(xc=.62, y=0, yawc=.12): return star('cr'), star('lm')

def r01(N):   # they walk out towards each other
    night(N, near=(0, 0, 3), goal_=False, rows=9); flash(N); a, b = two(); PA = runner(a, N, -1.55, 0, '10_04', 1.6, .58, R(90), travel=3.4, loop=None); PB = runner(b, N, 1.55, 0, '10_04', 1.9, .58, R(-90), travel=3.4, loop=None); face(a, 1, browdn=.5); face(b, 1, browdn=.5)
    o = ball(); o.location = (0, -.1, GZ + .11); cam([(1, (0, -5.6, .55), (0, 0, 1.15), 34), (N, (0, -4.4, .7), (0, 0, 1.2), 34)])
def r02(N):   # eye to eye
    night(N, near=(0, 0, 3), goal_=False, grass=0); flash(N, 18, 3); a, b = two(); PA = idle(a, N, -.33, 0, R(90)); PB = idle(b, N, .33, 0, R(-90), t0=5.); face(a, 1, browdn=.8); face(b, 1, browdn=.8); face(b, N, browdn=.6, smile=.15); blink(a, 14); blink(b, 30)
    h = (PA[0]['head'] + PB[0]['head']) / 2; cam([(1, (.0, h.y - 2.0, h.z + .02), (0, h.y, h.z - .02), 52), (N, (.0, h.y - 1.55, h.z + .02), (0, h.y, h.z + .0), 52)], (5, None))
def r03(N):   # Ronaldo at speed
    night(N, near=(0, 0, 4.5)); a = star('cr'); P = runner(a, N, 0, 3.6); face(a, 1, open=.25, browdn=.4); pts = dribble(P); rollball(pts); d = rival('d1'); runner(d, N, 1.15, 4.9, '35_17', .3, 1.02, travel=1.2, loop=(.2, .9)); e = rival('d2', num=6, skin=('yaf', AF, 'short01', (.15,) * 3)); runner(e, N, -1.3, 5.6, '16_35', .3, 1., travel=1.2, loop=(.2, .9))
    y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; cam([(1, (-1.3, y0 - 3.7, .5), (.05, y0, 1.1), 40), (N, (.9, y1 - 3.0, .45), (.05, y1, 1.1), 40)])
def shoot(a, N, x, y, yaw, t0, speed=.8, bs=.36, lift=.2, clip='10_02'):
    place(a, x, y, yaw=yaw); P = act(a, N, clip, t0, speed=speed); k, sd, tp, d, pts = strike(P, speed=bs, lift=lift); print('KICK', k, sd, tuple(round(v, 2) for v in tp), tuple(round(v, 2) for v in d)); b = ball(); follow(b, pts, spin=lambda f: (max(0, f - k) * .8, 0, 0)); return P, k, tp, d, pts
def r04(N):   # the strike, 992
    night(N, near=(0, 0, 3), ends=(1,), goal_=False); a = star('cr'); P, k, tp, d, pts = shoot(a, N, 0, .4, 0, 2.15, .75); face(a, 1, browdn=.7, open=.2)
    X = lambda f: P[f - 1]['spine02'].x; Yy = lambda f: P[f - 1]['spine02'].y; t = title('992', RT(), 1.3, (.3, 5.0, GZ + 4.0), 18, 4)
    cam([(1, (X(1) + 1.2, Yy(1) - 4.6, .5), (X(1), Yy(1), 1.5), 36), (k, (X(k) + .8, Yy(k) - 4.6, .45), (X(k), Yy(k), 1.75), 36), (N, (X(N) - .1, Yy(N) - 5.0, .5), (X(N) - .1, Yy(N), 2.05), 36)])
def netshot(N, k, hit, start, bend=0., who='gk', near=(0, 6, 4), ends=(-1,)):
    """ball flies in and bulges the net; seen from behind the goal"""
    ob = night(N, near=near, goal_='raw', ends=ends); 
    for o in ob[:1]:
        o.shape_key_add(name='b'); s = o.shape_key_add(name='hit')
        for i, v in enumerate(o.data.vertices): q = (v.co - hit).length; s.data[i].co = v.co + V((0, .62, .05)) * math.exp(-(q / .55) ** 2)
        for f, x in ((k, 0), (k + 4, 1), (k + 9, .45), (k + 14, .7), (N, .5)): s.value = x; s.keyframe_insert('value', frame=f)
    net_solid(ob); pts = []
    for i in range(N):
        u = min(i / k, 1); p = start.lerp(hit, u) + V((bend * 4 * u * (1 - u), 0, 1.4 * u * (1 - u)))
        if i > k: p = hit + V((0, .5 * min(1, (i - k) / 4) - .35 * max(0, min(1, (i - k - 4) / 10)), -.018 * max(0, i - k - 3) ** 1.6))
        pts.append(V((p.x, p.y, max(p.z, GZ + .11))))
    b = ball(); follow(b, pts, spin=lambda f: (f * .7, f * .2, 0)); g = keeper_(); place(g, .3, 8.55); act(g, N, '22_16', 2.15, speed=.45); sg = 1 if hit.x > 0 else -1
    for f, x, z, rr in ((1, .2 * sg, GZ, 0), (max(2, k - 7), .3 * sg, GZ, .25 * sg), (k + 2, 1.0 * sg, GZ + .45, 1.15 * sg), (min(N, k + 14), 1.6 * sg, GZ + .12, 1.5 * sg)): key(g.arm, f, location=(x, 8.55, z), rotation_euler=(0, rr, 0))
    return pts
def r05(N):   # Messi curls one in, 937, seen over his shoulder
    pts = netshot(N, 30, V((-1.75, 10.05, GZ + 1.6)), V((.55, 1.4, GZ + .11)), bend=.9, near=(0, 1, 5), ends=(1,)); a = star('lm', face_=False); place(a, 0, 0, yaw=math.pi); P = act(a, N, '10_02', 2.15, speed=.8); k, sd, tp, d, _ = strike(P); print('KICK', k, tuple(tp), tuple(d))
    dx = pts[0] - V((tp.x, tp.y, 0)); a.arm.location = (dx.x, dx.y, GZ); b = bpy.data.objects['ball']; b.animation_data_clear(); q = [pts[0]] * k + pts; q = q[:N]; follow(b, q, spin=lambda f: (-max(0, f - k) * .7, 0, max(0, f - k) * .3))
    for o in bpy.data.objects:      # the net and the keeper answer the later arrival
        for cs in ([o.data.shape_keys] if o.type == 'MESH' and o.data.shape_keys and 'hit' in o.data.shape_keys.key_blocks else []) + ([o] if o.name == 'gk_rig' else []):
            for c in curves(cs):
                for kp in c.keyframe_points: kp.co.x += k if cs is not o else k * .8
    title('937', BT(), 1.35, (.1, 9.2, GZ + 4.0), 16, 4); cam([(1, (1.0, -3.6, 1.25), (.2, 3, 1.75), 36), (N, (.6, -3.3, 1.35), (.0, 4, 2.0), 36)])
def r06(N):   # Ronaldo celebrates, one nil
    night(N, near=(0, 0, 4)); flash(N, 16, 4); a = star('cr'); P = runner(a, N, 0, 3.0, speed=.72, post=aloft_(a, (4, 16))); face(a, 1, smile=.6, open=.5); face(a, 20, smile=1, open=.9)
    y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; cam([(1, (.6, y0 - 4.3, .7), (0, y0, 1.45), 38), (N, (-.3, y1 - 3.9, .75), (0, y1, 1.55), 38)])
def r07(N):   # the golden ball
    night(N, near=(0, 0, 2), grass=7000, goal_=False); flash(N, 18, 5); g = gball(3.2); box('ped', (0, 0, GZ + .2), (.8, .8, .4), mat('ped', (.02, .02, .025), .2, coat=.6), .03); g.location = (0, 0, GZ + .4)
    for f, rz in ((1, 0), (N, 2.2)): key(g, f, rotation_euler=(0, 0, rz))
    linear(g); confet(N, (0, .4), 110); cam([(1, (.9, -3.4, .8), (0, 0, 1.0), 44), (N, (-.5, -2.5, 1.0), (0, 0, 1.0), 44)], (5, None))
def r08(N):   # five against eight
    night(N, near=(0, -1.5, 3)); a, b = two(); idle(a, N, -.86, 0, R(8), post=crossed(a)); idle(b, N, .86, 0, R(-8), t0=5., post=crossed(b)); face(a, 1, smile=.15, browdn=.2); face(b, 1, smile=.2); face(a, 60, browdn=.6, smile=0); face(b, 60, smile=1, open=.15); blink(a, 20); blink(b, 34); blink(a, 70)
    g = gball(1.35); K = mat('ped', (.02, .02, .025), .2, coat=.6)
    for x in (-.86, .86): box('ped', (x, -1.25, GZ + .12), (1.28, .8, .24), K, .02)
    def spots(n): 
        o = []
        for r_, c in ((0, 4), (1, 4)) if n == 8 else ((0, 3), (1, 2)): o += [((i - (c - 1) / 2) * (.29 if n == 8 else .36), -1.43 + r_ * .34, GZ + .24 + .24 * r_) for i in range(c)]
        return o
    for x in (-.86, .86): box('ped', (x, -1.09, GZ + .24), (1.28, .34, .48), K, .02)
    for x, n, f0, dt in ((-.86, 5, 6, 3), (.86, 8, 34, 2.6)):
        for i, (dx, y, z) in enumerate(spots(n)): q = clone(g); drop(q, int(f0 + i * dt), (x + dx, y, z), 5.5, 7)
    g.location = (0, 0, -9); title('5', RT(), 1.05, (-.9, 1.2, GZ + 2.75), 16); title('8', BT(), 1.05, (.9, 1.2, GZ + 2.75), 51)
    cam([(1, (.0, -7.9, 1.7), (0, -.3, 1.6), 38), (N, (.25, -7.3, 1.6), (.02, -.3, 1.6), 38)])
def r09(N):   # the big-eared cup
    night(N, near=(0, 0, 2), grass=6000, goal_=False); flash(N, 18, 7); g = bigears(3.4); g.location = (0, 0, GZ + .02)
    for f, rz in ((1, -.9), (N, .5)): key(g, f, rotation_euler=(0, 0, rz))
    linear(g); cam([(1, (.6, -4.3, .5), (0, 0, 1.0), 42), (N, (-.3, -3.4, .7), (0, 0, 1.12), 42)], (5, None))
def r10(N):   # four against five
    night(N, near=(0, -1.5, 3)); a, b = two(); idle(a, N, -.86, 0, R(8), t0=4.); idle(b, N, .86, 0, R(-8), t0=2.); face(a, 1, browdn=.2); face(b, 1, smile=.5); face(a, 52, smile=1, open=.2, browdn=0); face(b, 56, smile=0); blink(a, 16); blink(b, 40)
    g = bigears(1.12); K = mat('ped', (.02, .02, .025), .2, coat=.6)
    for x in (-.86, .86): box('ped', (x, -1.25, GZ + .12), (1.45, .8, .24), K, .02)
    for x in (-.86, .86): box('ped', (x, -1.05, GZ + .28), (1.45, .36, .56), K, .02)
    for x, n, f0, dt in ((.86, 4, 3, 3), (-.86, 5, 32, 4.0)):
        for i in range(n): c = i < 3; q = clone(g); q.scale = g.scale; drop(q, int(f0 + i * dt), (x + ((i - 1) * .45 if c else (i - 3 - (n - 4) / 2) * .45 ), -1.42 if c else -1.06, GZ + (.24 if c else .56)), 5.5, 7)
    g.location = (0, 0, -9); title('5', RT(), 1.05, (-.9, 1.2, GZ + 2.75), 50); title('4', BT(), 1.05, (.9, 1.2, GZ + 2.75), 14)
    cam([(1, (.25, -8.2, 1.6), (.02, -.3, 1.6), 38), (N, (-.2, -7.7, 1.6), (0, -.3, 1.6), 38)])
def r11(N):   # leap and land
    night(N, near=(0, 0, 3)); flash(N, 18, 8); a = star('cr'); place(a, 0, 0); L = 21
    P = act(a, N, '113_21', 2., speed=.6, post=lambda f, p, fl: leap(a, f, p, L)); face(a, 1, open=.4, browdn=.4); face(a, L, open=1., browdn=.6); face(a, N, open=.8, smile=.6)
    for f in range(1, N + 1):
        u = max(0, min(1, (f - 5) / (L - 5))); key(a.arm, f, location=(0, 0, GZ + 4 * .62 * u * (1 - u)), rotation_euler=(0, 0, math.pi * 2 * smooth(u)))
    linear(a.arm); cam([(1, (.5, -4.7, .45), (0, 0, 1.3), 36), (N, (-.2, -4.2, .5), (0, 0, 1.3), 36)])
def leap(a, f, p, L):
    """crouch, arms up in the air, then thrown down and wide on landing"""
    u = max(0, min(1, (f - 5) / (L - 5))); up = math.sin(math.pi * u) if 0 < u < 1 else 0; W_, P = a.fk(*p); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize(); n = V((fw.y, -fw.x, 0))
    land = smooth((f - L + 3) / 4)
    for sd, s in (('L', 1), ('R', -1)):
        S0 = P[f'upperarm01.{sd}']; hi = S0 + fw * s * .28 + V((0, 0, .42)) + n * .2; lo = S0 + fw * s * .30 + V((0, 0, -.42)) - n * .16; mid_ = S0 + fw * s * .2 + V((0, 0, -.4)); t = mid_.lerp(hi, smooth(up * 1.3)) if f < L - 3 else hi.lerp(lo, land)
        p = a.reach(*p, sd, t, elbow=fw * s - n * .3, hand=((t - S0).normalized(), -fw * s))
        if up:   # heels flick back
            q = Q(fw, .55 * up); 
            for b_ in ('lowerleg01', 'lowerleg02', 'foot'): p[0][f'{b_}.{sd}'] = Q(fw, .9 * up) @ p[0][f'{b_}.{sd}']
        if f >= L - 2:   # wide stance
            for b_ in ('upperleg01', 'upperleg02', 'lowerleg01', 'lowerleg02'): p[0][f'{b_}.{sd}'] = Q(n, s * .24 * land) @ p[0][f'{b_}.{sd}']
    if f >= L - 2: p = (p[0], p[1] - V((0, 0, .035 * land)))
    return p
def lifted(N, ramp=(1, 20), y=-1.4, s=1.15):
    a = star('lm'); place(a, 0, y); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.085, dz=.40, ramp=ramp)); t = trophy('cup', s); follow(t, [q + V((0, -.01, .0)) for q in mid(P)]); return a, P, t
def r12(N):   # 2022
    night(N, near=(0, -1, 4)); flash(N, 22, 9); a, P, t = lifted(N, (3, 26)); face(a, 1, smile=.7); face(a, 40, smile=1, open=.7, browup=.4); blink(a, 16); confet(N, (0, -1.2), 210, 26)
    for i, (x, y, c, t0, sk) in enumerate(((-1.0, -.55, '22_16', .1, ('ycm', CA, 'short04', (.3, .25, .2))), (1.0, -.6, '79_69', 1.6, ('mcm', MX, 'short01', (.2,) * 3)), (-1.75, .4, '79_69', 2.4, ('ycm', MX, 'short02', (.15,) * 3)), (1.8, .35, '22_16', .5, ('mcm', CA, 'short04', (.35, .25, .2))))): q = player(f'm{i}', 'arg', (9, 5, 7, 11)[i], *sk); place(q, x, y, yaw=-x * .12); act(q, N, c, t0, ref=0, speed=.8); face(q, 1, smile=1, open=.5)
    title('2022', GT(), 1.15, (0, 1.6, GZ + 3.55), 57, 4); cam([(1, (.9, -5.4, 1.1), (0, -1.3, 1.45), 38), (44, (.3, -6.2, 1.0), (0, -1.2, 1.7), 38), (N, (-.3, -7.4, 1.0), (0, -1.1, 2.05), 38)])
def r13(N):   # Ronaldo walks past the cup
    night(N, near=(0, 0, 4), rows=8); a = star('cr'); P = runner(a, N, .95, 2.9, '10_04', 1.6, .85, travel=3.6, loop=None, post=bow(a)); face(a, 1, browdn=.3, browup=.3); blink(a, 12); blink(a, 36)
    box('ped', (-.55, -.9, GZ + .5), (.62, .62, 1.0), mat('ped', (.02, .02, .025), .2, coat=.6), .02); t = trophy('cup', 1.7); t.location = (-.55, -.9, GZ + 1.0); y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y
    cam([(1, (-1.0, -4.6, 1.2), (.15, .6, 1.35), 42), (N, (-.6, -4.4, 1.2), (.15, .3, 1.35), 42)])
def bow(a):
    def f(fr, p, fl):
        fw = p[0]['spine01'] @ V((1, 0, 0))
        for b, w in (('neck01', .25), ('neck02', .5), ('neck03', .8), ('head', 1)): p[0][b] = Q(fw, .42 * w) @ p[0][b]
        return p
    return f
def r14(N):   # flags
    night(N, near=(0, 0, 3), rows=9, grass=5000)
    for k, x, ph in (('por', -1.42, 1), ('arg', .12, 1)): waving(k, 1.35, N, (x, 1.0, GZ + 2.25), 0, .10, .34)
    K = mat('pole', (.75, .75, .78), .3, .8)
    for x in (-1.45, .09): o = lathe('pole', [(0, 0), (.022, 0), (.022, 2.8), (0, 2.82)], K, 14); o.location = (x, 1.0, GZ)
    cam([(1, (.5, -3.9, .8), (0, 1, 2.0), 38), (N, (0, -3.1, 1.0), (0, 1, 2.05), 38)])
def r15(N):   # Messi on the run, 126
    night(N, near=(0, 0, 4.5)); a = star('lm'); P = runner(a, N, 0, 3.4); face(a, 1, open=.25, smile=.2); rollball(dribble(P, ahead=.52)); y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; t = title('126', BT(), 1.05, (.0, y0 + 3.0, GZ + 3.95), 11, 3)
    cam([(1, (-.9, y0 - 3.8, .5), (0, y0, 1.35), 38), (N, (-.3, y1 - 4.0, .55), (0, y1, 1.55), 38)])
def r16(N):   # Ronaldo, 146
    ob = night(N, near=(0, 0, 4)); a = star('cr'); P, k, tp, d, pts = shoot(a, N, 0, .8, 0, 1.75, .72, bs=.4, lift=.16); face(a, 1, browdn=.6, open=.2); face(a, 50, smile=1, open=.6, browdn=0); title('146', RT(), 1.3, (.3, 5.4, GZ + 4.05), 24, 4); X = lambda f: P[f - 1]['spine02'].x; Yy = lambda f: P[f - 1]['spine02'].y
    cam([(1, (X(1) - 1.5, Yy(1) - 4.6, .5), (X(1), Yy(1), 1.45), 36), (k, (X(k) - .9, Yy(k) - 4.4, .45), (X(k), Yy(k), 1.75), 36), (N, (X(N), Yy(N) - 5.2, .6), (X(N) - .1, Yy(N), 2.05), 36)])
def r17(N):   # last round: the cup in the centre circle, both run past
    night(N, near=(0, 0, 4), rows=9); flash(N, 18, 11); t = trophy('cup', 2.1); box('ped', (0, 0, GZ + .3), (.6, .6, .6), mat('ped', (.02, .02, .025), .2, coat=.6), .02); t.location = (0, 0, GZ + .6); [key(t, f, rotation_euler=(0, 0, r_)) for f, r_ in ((1, 0), (N, 1.6))]; linear(t)
    a, b = two(); runner(a, N, -1.0, 5.4, speed=.55); runner(b, N, 1.0, 5.4, t0=.3, speed=.60); face(a, 1, browdn=.5, open=.2); face(b, 1, browdn=.5, open=.2); cam([(1, (.5, -3.6, .7), (0, 0, 1.25), 38), (N, (-.1, -4.7, .8), (0, 0, 1.3), 38)])
def r18(N):   # eleven
    night(N, near=(0, 0, 3)); a = star('cr'); P = idle(a, N, 0, 0, R(-6), post=crossed(a)); face(a, 1, browdn=.4); face(a, 20, smile=.4, browdn=.1); blink(a, 22); title('11', RT(), 1.2, (0, 1.6, GZ + 2.55), 16, 3); cam([(1, (.5, -4.1, 1.2), (0, 0, 1.6), 42), (N, (.1, -3.8, 1.25), (0, 0, 1.68), 42)])
def r19(N):   # Messi through two defenders, twenty-one
    night(N, near=(0, 0, 4.5)); a = star('lm'); P = runner(a, N, 0, 4.2, speed=.95); face(a, 1, open=.25); face(a, 25, smile=1, open=.4); rollball(dribble(P, ahead=.5, sway=.16)); y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y
    for i, (x, y, c, sk) in enumerate(((-1.1, 3.3, '35_17', ('ycm', CA, 'short02', (.3, .2, .15))), (1.15, 2.2, '16_35', ('yaf', AF, 'short01', (.15,) * 3)))): d = rival(f'd{i}', num=(5, 3)[i], skin=sk); runner(d, N, x, y, c, .3, .35, travel=1.2, loop=(.2, .9))
    title('21', GT(), 1.5, (0, y0 - 1., GZ + 2.9), 25, 4); cam([(1, (1.0, y0 - 4.4, .5), (0, y0, 1.2), 38), (22, (.5, (y0 + y1) / 2 - 4.4, .5), (0, (y0 + y1) / 2, 1.4), 38), (N, (.1, y1 - 5.2, .6), (0, y1, 1.95), 38)])
def r20(N):   # three all, back to back
    night(N, near=(0, 0, 3)); flash(N, 26, 12); a, b = two(); PA = idle(a, N, -.30, .0, R(-62), post=crossed(a)); PB = idle(b, N, .30, .0, R(62), t0=5., post=crossed(b)); face(a, 1, browdn=.4); face(b, 1, browdn=.3, smile=.15); blink(a, 25); blink(b, 40); blink(a, 66)
    title('3', RT(), 1.5, (-.95, 1.7, GZ + 2.65), 8, 4); title('–', WW(), 1.0, (0, 1.7, GZ + 2.8), 12, 4); title('3', BT(), 1.5, (.95, 1.7, GZ + 2.65), 16, 4); confet(N, (0, .2), 130, 8); cam([(1, (.9, -4.6, 1.0), (0, 0, 1.55), 40), (N, (-.6, -5.0, 1.0), (0, 0, 1.75), 40)])
def r21(N):   # you decide
    night(N, near=(0, -.5, 4), rows=9); flash(N, 30, 13); a, b = two(); PA = idle(a, N, -.72, 0, R(10), t0=3., post=crossed(a)); PB = idle(b, N, .72, 0, R(-10), t0=6., post=crossed(b)); face(a, 1, browdn=.3); face(b, 1, browdn=.2); face(a, 40, smile=.6, browdn=.1); face(b, 60, smile=.7); blink(a, 20); blink(b, 34); blink(a, 70); blink(b, 88)
    o = ball(); o.location = (0, -.75, GZ + .11); title('YOU DECIDE', GT(), .62, (0, 2.0, GZ + 3.6), 9, 4); title('RONALDO', RT(), .46, (-1.0, 1.9, GZ + 2.75), 28, 3); title('MESSI', BT(), .46, (1.2, 1.9, GZ + 2.75), 57, 3)
    cam([(1, (.4, -4.3, 1.1), (0, 0, 1.45), 40), (60, (0, -5.3, 1.0), (0, 0, 1.85), 38), (N, (0, -5.9, 1.0), (0, 0, 1.9), 38)])
def cv(N):
    night(N, near=(0, 0, 3), rows=9); flash(N, 1); a, b = two(); idle(a, N, -.50, 0, R(28), post=crossed(a)); idle(b, N, .50, 0, R(-28), t0=5., post=crossed(b)); face(a, 1, browdn=.6); face(b, 1, browdn=.6)
    title('RONALDO', RT(), .72, (0, 2.0, GZ + 3.45)); title('VS', WW(), .5, (0, 1.9, GZ + 2.98)); title('MESSI', BT(), .72, (0, 1.8, GZ + 2.36)); cam([(1, (0, -4.3, .95), (0, 0, 1.72), 40)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()

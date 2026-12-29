"""python mshots.py <shot> [--frames 1,20] [--w 576] [--spp 4] [--out dir]"""
from barrio import *
from mtable import SHOTS as T, at
def yy(P, f, k='spine02'): return P[max(0, min(len(P), f) - 1)][k]
def walk(a, N, x, y, speed=.7, t0=1.6, yaw=0, post=None): return runner(a, N, x, y, '10_04', t0, speed, yaw, travel=3.6, loop=None, post=post)
def m01(N):   # the penalty goes over the bar, seen over his shoulder
    ob = night(N, near=(0, 1, 5), rows=9); flash(N, 22, 5); a = star('lm', face_=False); place(a, 0, 0, yaw=math.pi); P = act(a, N, '10_02', 1.55, speed=.72); k, sd, tp, d, _ = strike(P); print('KICK', k, tuple(tp), tuple(d)); s = V((.25, 1.2, GZ + .11)); a.arm.location = (s.x - tp.x, s.y - tp.y, GZ); dx = V((s.x - tp.x, s.y - tp.y, 0))
    q = []
    for f in range(1, N + 1):
        t = max(0, f - k); u = t / 17; q.append(V((s.x - 1.15 * u, s.y + 7.8 * u, max(GZ + .11, s.z + 3.35 * u - .42 * u * u))))
    b = ball(); follow(b, q, spin=lambda f: (-max(0, f - k) * .6, 0, 0)); g = keeper_(); place(g, .1, 8.6); act(g, N, '22_16', 2.15, speed=.45)
    for f, x, z, rr in ((1, .1, GZ, 0), (k - 2, .15, GZ, .05), (k + 11, 1.0, GZ + .40, 1.1), (k + 22, 1.5, GZ + .10, 1.5)): key(g.arm, f, location=(x, 8.6, z), rotation_euler=(0, rr, 0))
    title('MISSED!', RT(), .95, (-.35, 9.4, GZ + 3.75), k + 24, 3); X = lambda f: yy(P, f).x + dx.x; Y_ = lambda f: yy(P, f).y + dx.y; cam([(1, (X(1) + 1.3, Y_(1) - 3.6, 1.0), (X(1) + .1, 3, 1.55), 36), (k, (X(k) + .8, Y_(k) - 3.4, 1.0), (.1, 4, 1.75), 36), (k + 16, (X(k) + .7, Y_(k) - 3.4, 1.0), (-.5, 7, 2.75), 36), (N, (X(k) + .6, Y_(k) - 3.1, 1.05), (-.3, 7, 2.5), 36)])
def m02(N):   # in tears on the grass
    night(N, near=(0, -.4, 2.6), goal_=False, rows=9, grass=9000); a = star('lm'); place(a, 0, 0, yaw=R(-10)); P = act(a, N, '113_21', 2., speed=.5, post=sitting(a, .13, legs=((-118, -36), (-112, -44)), lean=(-2, 20, 22), hands='knee', sob=.05))
    sad(a, 1, .6, browup=.8, blink=.4, open=.3); sad(a, 30, .8, browup=1, blink=.65, open=.5); sad(a, N, .65, browup=.9, blink=.35, open=.25); tears(a, P, N, 6, 1, 16)
    h = P[N // 2]['head']; cam([(1, (-.75, h.y - 2.9, .95), (0, h.y - .1, h.z - .20), 40), (N, (-.28, h.y - 1.35, h.z - .02), (0, h.y, h.z + .02), 46)], (4.5, None))
def m03(N):   # did the story end here?
    night(N, near=(0, 0, 3), rows=9, goal_=False); flash(N, 18, 7); t = trophy('cup', 2.2); box('ped', (0, 0, GZ + .4), (.62, .62, .8), PED(), .02); t.location = (0, 0, GZ + .8)
    for f, r_ in ((1, -.5), (N, .7)): key(t, f, rotation_euler=(0, 0, r_))
    linear(t); title('?', GT(), 2.6, (0, 1.6, GZ + 2.35), at('m03', 8.4), 4); a = star('lm', face_=False); walk(a, N, -.95, .6, .55, yaw=R(-165), post=bow(a)); cam([(1, (.7, -4.0, 1.1), (-.05, 0, 1.35), 38), (N, (-.15, -4.9, 1.0), (-.05, 0, 1.75), 38)])
def m04(N):   # Rosario
    street(N, near=(0, 0, 4)); a = child(); P = runner(a, N, .15, 4.4, speed=.95); face(a, 1, smile=.9, open=.3); rollball([V((p.x, p.y, p.z - .01)) for p in dribble(P, ahead=.5, r=.10)]); title('ROSARIO', GT(), .82, (0, 5.4, GZ + 3.75), at('m04', 10.6), 4); title('1987', WW(), .60, (0, 5.4, GZ + 3.1), at('m04', 11.0), 3)
    b_ = yy(P, N).y; cam([(1, (1.7, -10.5, 3.6), (0, 3, 2.3), 36), (N, (.8, b_ - 5.6, 1.2), (.05, b_, 1.75), 36)])
def m05(N):   # small boy, one ball, past the bigger ones
    street(N, near=(0, 0, 4)); a = child(); P = runner(a, N, 0, 3.4, speed=1.0); face(a, 1, smile=.6, open=.3); face(a, 40, smile=1, open=.5); rollball(dribble(P, ahead=.46, sway=.15, wob=.7, r=.10)); a_, b_ = yy(P, 1).y, yy(P, N).y
    for i, (x, y, c, v) in enumerate(((-1.0, 2.5, '35_17', .55), (1.1, 1.9, '16_35', .35), (-1.3, 5.0, '16_35', .95))): d = bigkid(i); runner(d, N, x, y, c, .3, v, travel=1.2, loop=(.2, .9)); face(d, 1, open=.3, browdn=.4)
    cam([(1, (1.2, a_ - 3.6, .55), (0, a_, 1.05), 38), (N, (-.9, b_ - 2.9, .5), (0, b_, 1.02), 38)])
def m06(N):   # the others grow, he does not
    street(N, near=(0, -1, 3)); W_ = mat('wallp', (.80, .74, .62), .9, bump=(9, .4)); box('wall', (0, .62, GZ + 1.25), (3.1, .14, 2.5), W_, .02); I = mat('ink', (.06, .06, .07), .6); [box('tk', (-1.06, .54, GZ + .1 * i), (.30 if i % 5 == 0 else .16, .012, .014), I, 0) for i in range(4, 24)]
    a = child(); b = bigkid(0); c = bigkid(1); P = idle(a, N, 0, 0, 0, t0=2.); f0, f1 = at('m06', 16.2), at('m06', 17.6)
    for q, x, t0 in ((b, -.60, 4.), (c, .62, 6.)):
        idle(q, N, x, .05, 0, t0=t0); face(q, 1, smile=.5); face(q, f1, smile=1, open=.2); blink(q, 20 + int(t0) * 3)
        for f, s in ((1, .80), (f0, .80), (f1, 1.10), (f1 + 4, 1.06)): key(q.arm, f, scale=(s,) * 3)
    sad(a, 1, .1); sad(a, f0, .3, browup=.6); sad(a, f1, .7, browup=1, blink=.2); blink(a, 14); hz_ = P[0]['head'].z + .24; L_ = box('lvl', (0, .50, hz_), (2.9, .03, .035), RT(), 0); [key(L_, f, scale=(s, 1, 1)) for f, s in ((1, 0), (max(2, f0 - 16), 0), (f0 - 6, 1))]
    cam([(1, (.7, -4.9, 1.2), (0, 0, 1.15), 40), (f0, (.35, -4.6, 1.1), (0, 0, 1.12), 40), (N, (0, -4.2, 1.1), (0, 0, 1.18), 40)])
def m07(N):   # the doctor finds a missing hormone
    clinic(); a = child(); place(a, -.28, .30); P = act(a, N, '113_21', 2., speed=.4, post=sitting(a, .62, legs=((-84, -4), (-82, 4)), lean=(4, 14, 10), hands='lap')); sad(a, 1, .5, browup=.9); blink(a, 20); d = civil('doc', 'male_casualsuit01', tint=(.95, .97, .98), k=5.5, age=.66, hair='short02', hk=(.45, .44, .42)); place(d, -.90, .10, yaw=R(24)); Q_ = act(d, N, '113_21', 1., speed=.8, post=carry(d, dy=-.30, dz=-.24, w=.12)); cb = box('clip', (0, 0, 0), (.24, .32, .012), mat('cb', (.35, .18, .07), .6), .004); pp = box('pp', (0, 0, .009), (.21, .28, .004), mat('ppr', (.9, .9, .88), .8), 0); pp.parent = cb; cb.rotation_euler = (.45, 0, R(24)); follow(cb, mid(Q_), (0, 0, .03)); sad(d, 1, .1, browup=.3, open=.2); face(d, 14, open=.5); face(d, 24, open=.15); face(d, 32, open=.45)
    gauge(N, .60, .25, GZ + .72, 1.05, 6, 26); cam([(1, (.5, -4.2, 1.5), (-.16, .2, 1.32), 38), (N, (.15, -3.7, 1.4), (-.14, .2, 1.32), 38)])
def m08(N):   # an injection in the leg, every night
    room(); bed(0, .55); a = child(); place(a, .05, .10); T0 = V((-.055, -.22, GZ + .648)); e, pl, lq = syringe(1.7); ax = V((-.10, -.18, 1)).normalized(); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = V((0, 0, 1)).rotation_difference(ax); hgt = lambda f: .11 * (1 - smooth((f - 3) / 12)); tip = lambda f: T0 + ax * (.080 + hgt(f)); u = lambda f: smooth((f - 17) / 16)
    H = lambda f: tip(f) + ax * (.17 + .05 * (1 - u(f))) + V((-.035, -.01, .015))
    P = act(a, N, '113_21', 2., speed=.4, post=chain(sitting(a, .52, legs=((-84, 2), (-80, 6)), lean=(8, 30, 40)), spot(a, 'R', H, (-1, .5, .1), (V((.45, -.45, -.65)).normalized(), V((.4, .2, -.8)))), spot(a, 'L', (.17, -.30, GZ + .66), (1, .4, -.1), (V((-.5, -.8, -.1)).normalized(), V((0, 0, -1))))))
    for f in range(1, N + 1): key(e, f, location=tip(f)); key(pl, f, location=(0, 0, .012 + .070 * (1 - u(f)))); key(lq, f, scale=(1, 1, .012 + .070 * (1 - u(f))))
    sad(a, 1, .5, browup=.9, blink=.2); sad(a, 18, .7, browup=1, blink=.8); sad(a, N, .6, browup=1, blink=.4); b = ball(r=.10); b.location = (-.72, -.35, GZ + .10); print('KNEE', [tuple(round(c, 2) for c in P[0][k]) for k in ('head', 'finger3-1.R')]); cam([(1, (.75, -2.6, 1.45), (0, -.05, .93), 40), (N, (.42, -1.75, 1.22), (0, -.1, .86), 42)])
def m09(N):   # a thousand dollars every month
    room(strength=.2); light('warm', (.6, -2.2, 2.6), (0, -.6, 1.), 70, .7, (1, .82, .60)); m = civil('mum', 'female_casualsuit01', skin='ycf', gender=0., age=.55, hair='bob01', weight=.5); f = civil('dad', 'male_casualsuit01', age=.6, hair='short04', hk=(.14, .10, .08))
    for a, x, t0 in ((m, -.40, .05), (f, .42, .3)): place(a, x, .15, yaw=R(-x * 18)); P = act(a, N, '113_21', 2 + x * 5, speed=.6, nod=lambda f_: .10, post=chest(a, (4, 16), .14) if x < 0 else bow(a)); sad(a, 1, .3, browup=.7); sad(a, at('m09', 23.6), .6, browup=1, open=.2); blink(a, 18 + int(x * 10))
    top = desk((0, -.75, GZ), w=1.9, d=.7, h=.76); f0 = at('m09', 22.6); n = 0
    for l in range(4):
        for i in range(3 if l < 3 else 3): o = wad((0, 0, 0), .06 * ((i * 7 + l * 3) % 5 - 2), 1.75); drop(o, 3 + n * 3, ((i - 1) * .33, -.88, top + .012 + (.011 + l * .0225) * 1.75), 1.6, 7); n += 1
    title('$1000', GT(), .62, (0, .85, GZ + 2.10), at('m09', 23.65), 3); cam([(1, (.5, -3.7, 1.75), (0, -.1, 1.45), 40), (N, (-.2, -3.35, 1.65), (0, -.1, 1.52), 40)])
def m10(N):   # a contract on a paper napkin
    world(0, strength=.22, sun=0); gloomy(.8, .4); box('floor', (0, 0, GZ - .05), (9, 9, .1), texmat('wood', 'WoodFloor051', .7, bump=.3), 0); box('back', (0, 2.6, GZ + 1.7), (9, .1, 3.5), mat('bk', (.16, .06, .04), .8), 0); light('key', (-1.4, -1.6, 2.6), (0, 0, .8), 90, .6, (1, .86, .66)); light('rim', (1.6, 1.5, 2.2), (0, 0, 1), 55, .8, (.6, .75, 1))
    top = desk((0, 0, GZ), w=1.8, d=.95, h=.76, front=False); z = top + .006; W_ = mat('nap', (.90, .89, .86), .95, bump=(160, .25)); K = mat('ink', (.02, .05, .30), .4)
    n = 24; o = mesh('napkin', [(((i / n) - .5) * .42, ((j / n) - .5) * .42, .0025 * math.sin(i * .9) * math.sin(j * .7) * (abs(i / n - .5) > .42 or abs(j / n - .5) > .42)) for j in range(n + 1) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], W_, True); o.location = (0, -.22, z)
    r = random.Random(4); rows = []
    for y, x0, x1, amp in ((.13, -.15, .15, .010), (.085, -.16, .13, .010), (.04, -.15, .16, .010), (-.005, -.16, .05, .010)):
        q = []; x = x0; ph = 0
        while x < x1: q.append((x, y + amp * math.sin(ph) * (.5 + .6 * r.random()))); x += .0024 + .0012 * math.cos(ph); ph += .85
        rows.append(q)
    rows.append([(-.14 + .20 * t + .022 * math.sin(t * 26), -.09 + .035 * math.sin(t * 15) * (1 - .5 * t)) for t in (i / 90 for i in range(91))]); path = []; f0, f1 = 3, N - 8; tot = sum(map(len, rows)); c = 0
    for q in rows:
        s = stroke(q, K, .0016); s.location = (0, -.22, z + .003); a_, b_ = f0 + (f1 - f0) * c / tot, f0 + (f1 - f0) * (c + len(q)) / tot; c += len(q); cu = s.data
        for f, v in ((a_, 0), (b_, 1)): cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
        linear(cu) if cu.animation_data else None; path += q
    pen = lathe('pen', [(0, 0), (.0015, .004), (.0045, .02), (.0055, .03), (.0055, .135), (.004, .14), (0, .141)], mat('pen', (.01, .02, .10), .2, coat=.8), 20); pen.rotation_mode = 'QUATERNION'; ax = V((-.35, .42, 1)).normalized(); pen.rotation_quaternion = V((0, 0, 1)).rotation_difference(ax); pen.scale = (1.25,) * 3
    def nib(f): i = int(max(0, min(1, (f - f0) / (f1 - f0))) * (len(path) - 1)); return V((path[i][0], path[i][1] - .22, z + .004))
    a = civil('dir', 'male_casualsuit01', age=.64, hair='short02', hk=(.40, .38, .36), tint=(.05, .06, .10), k=1.); place(a, .02, .60); H = lambda f: nib(f) + ax * .085 + V((-.025, .055, .03))
    P = act(a, N, '113_21', 2., speed=.4, post=chain(sitting(a, .50, legs=((-84, 4), (-84, 4)), lean=(14, 24, 40)), spot(a, 'R', H, (-1, .6, -.1), (V((.25, -.85, -.45)).normalized(), V((.55, 0, -.8)))), spot(a, 'L', (.24, -.02, z + .04), (1, .6, -.1), (V((-.4, -.9, -.1)).normalized(), V((0, 0, -1)))))); face(a, 1, smile=.2, browdn=.2); blink(a, 22)
    for f in range(1, N + 1): key(pen, f, location=nib(f))
    cup = lathe('cup', [(0, 0), (.03, 0), (.042, .06), (.039, .06), (.028, .006), (0, .006)], mat('cer', (.85, .85, .83), .2, coat=.5), 32); cup.location = (-.40, -.10, z); cof = lathe('cof', [(0, 0), (.037, 0)], mat('cof', (.05, .02, .01), .1), 30); cof.location = (-.40, -.10, z + .05); sa = lathe('sau', [(0, .002), (.04, .002), (.072, .012), (.07, .015), (0, .006)], bpy.data.materials['cer'], 32); sa.location = (-.40, -.10, z)
    cam([(1, (.35, -1.75, 1.95), (0, .10, 1.02), 40), (N, (.05, -.86, 1.62), (0, -.12, .80), 40)])
def m11(N):   # thirteen, across the ocean
    world(1.2, sun_rot=(.85, .12, -.5)); mesh('sea', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], mat('sea', (.004, .10, .20), .12, bump=(.5, .35), coat=.4)); p = plane(1.); C = mat('cloud', (.95, .95, .96), 1., emit=.06); r = random.Random(5)
    for i in range(24):
        x, y, z = r.uniform(-14, 18), r.uniform(7, 34), r.uniform(1.5, 7)
        for j in range(12): q = lathe('cl', [(math.sin(t * math.pi / 8), -math.cos(t * math.pi / 8) * .55) for t in range(9)], C, 18); dx = r.uniform(-1.9, 1.9); s = r.uniform(.45, .8) * (1.35 - .38 * abs(dx)); q.scale = (s * 1.05, s, s * 1.5); q.location = (x + dx, y + r.uniform(-.7, .7), z + s * .45)
    for f in range(1, N + 1): key(p, f, location=(-3.2 + .062 * f, 0, 7.0 + .012 * f), rotation_euler=(.10 * math.sin(f * .05), -.10, -.42))
    linear(p); title('13', GT(), 2.0, (.2, 3.2, 9.0), at('m11', 28.0), 5); cam([(1, (-1.2, -9.5, 7.4), (-1.4, 0, 7.9), 40), (N, (1.0, -8.6, 7.0), (.2, 0, 8.2), 40)])
def m12(N):   # ninety-one goals in a year
    night(N, near=(0, 0, 3), goal_=False); flash(N, 14, 3); a = leo(age=.44); P, k, tp, d, pts = shoot(a, N, 0, .8, 0, 1.95, .80, bs=.42, lift=.18); face(a, 1, browdn=.6, open=.2); face(a, min(N, k + 12), smile=.9, open=.6, browdn=0); X = lambda f: yy(P, f).x; Y_ = lambda f: yy(P, f).y
    title('91', GT(), 1.7, (.0, 5.0, GZ + 3.85), at('m12', 31.3), 4); cam([(1, (X(1) + 1.2, Y_(1) - 4.5, .5), (X(1), Y_(1), 1.5), 36), (k, (X(k) + .6, Y_(k) - 4.5, .45), (X(k), Y_(k), 1.75), 36), (N, (X(N), Y_(N) - 5.0, .5), (X(N) - .05, Y_(N), 2.05), 36)])
def m13(N):   # eight golden balls
    night(N, near=(0, -1.2, 3), rows=8); flash(N, 12, 6); a = leo(); P = idle(a, N, 0, .15, post=crossed(a)); face(a, 1, smile=.4); face(a, 20, smile=1, open=.1); g = gball(1.75); K = PED(); box('ped', (0, -1.25, GZ + .13), (1.9, .46, .26), K, .02); box('ped2', (0, -.80, GZ + .30), (1.9, .45, .60), K, .02)
    for i in range(8): q = clone(g); drop(q, 3 + i * 2, ((i % 4 - 1.5) * .43, (-1.27, -.80)[i // 4], GZ + (.26, .60)[i // 4]), 4.5, 6)
    g.location = (0, 0, -9); title('8', GT(), 1.5, (0, 1.8, GZ + 2.75), 10, 3); cam([(1, (.4, -5.0, 1.35), (0, -.4, 1.45), 38), (N, (-.1, -4.9, 1.45), (0, -.4, 1.62), 38)])
def m14(N):   # but for his country?
    night(N, near=(0, 0, 3), rows=8, fill=.6); a = star('lm'); K = PED(); box('ped', (.55, -.6, GZ + .5), (.62, .62, 1.0), K, .02); t = trophy('cup', 1.6); t.location = (.55, -.6, GZ + 1.0); P = walk(a, N, -.62, 1.7, .60, post=bow(a)); sad(a, 1, .4, browup=.8); sad(a, N, .6, browup=1, blink=.35); blink(a, 20); light('spot', (.55, -1.5, 5), (.55, -.6, 1), 220, .5, (1, .95, .8)); title('4', RT(), 1.5, (0, 3.2, GZ + 2.75), at('m14', 35.0), 4)
    cam([(1, (.9, -4.8, 1.3), (0, 0, 1.45), 40), (N, (.3, -4.5, 1.3), (0, 0, 1.62), 40)])
def m15(N):   # lost, lost, lost, lost
    night(N, near=(0, 0, 3), rows=8, fill=.5, goal_=False); a = star('lm'); P = idle(a, N, 0, .2, post=bow(a)); sad(a, 1, .6, browup=1, blink=.4); X_ = RT(); W0 = WW(); S0 = PED(); f0 = at('m15', 36.4)
    for i, y in enumerate(('2007', '2014', '2015', '2016')):
        x, z = (-.74, .74)[i % 2], (3.0, 2.2)[i // 2]; title(y, W0, .60, (x, .9, GZ + z), 1 + i * 4, 2.5)
        for s in (-1, 1): b = box('x', (x, .78, GZ + z + .21), (1.15, .05, .075), X_, .01); b.rotation_euler.y = s * .42; ff = f0 + i * 4; [key(b, f, scale=(q,) * 3) for f, q in ((1, 0), (ff - 1, 0), (ff, 1.7), (ff + 3, 1))]
    cam([(1, (.3, -4.7, 1.1), (0, 0, 1.75), 38), (N, (0, -4.4, 1.1), (0, 0, 1.78), 38)])
def m16(N):   # back to that night: alone, the others celebrate behind him
    night(N, near=(0, -1, 4), rows=9); flash(N, 22, 15); a = star('lm'); place(a, 0, -1.2); P = act(a, N, '113_21', 2., speed=.5, post=chain(bow(a))); sad(a, 1, .7, browup=1, blink=.5, open=.2); tears(a, P, N, 2, 1, 16)
    for i, (x, y) in enumerate(((-1.5, 3.2), (-.5, 3.8), (.6, 3.4), (1.6, 3.9))): m = mate(i, (3, 7, 8, 17)[i], 'red', face_=False); place(m, x, y, yaw=-x * .2); act(m, N, ('22_16', '79_69')[i % 2], .1 + .5 * i, ref=0, speed=1.)
    cam([(1, (0, -3.0, 1.55), (0, -1.2, 1.55), 42), (N, (.55, -5.6, 2.1), (0, -.8, 1.55), 38)])
def m17(N):   # broken, but he came back
    night(N, near=(0, 0, 4), rows=9); flash(N, 26, 16); a = star('lm'); P = walk(a, N, 0, 2.4, 1.0); sad(a, 1, .3, browup=.5); face(a, 24, browdn=.8, browup=0, smile=0); face(a, N, browdn=.8, smile=.15); blink(a, 12)
    for i, (x, dy) in enumerate(((-1.05, 1.0), (1.05, 1.2), (-.45, 2.2), (.6, 2.4))): m = player(f'm{i}', 'arg', (4, 9, 5, 7)[i], *(('ycm', CA, 'short04', (.3, .25, .2)), ('mcm', MX, 'short01', (.2,) * 3), ('ycm', MX, 'short02', (.15,) * 3), ('mcm', CA, 'short04', (.35, .25, .2)))[i]); walk(m, N, x, 2.4 + dy, 1.0, 1.6 + .2 * i); face(m, 1, browdn=.4)
    a_, b_ = yy(P, 1).y, yy(P, N).y; cam([(1, (.8, a_ - 4.4, .7), (0, a_, 1.3), 38), (N, (-.2, b_ - 2.5, 1.35), (0, b_, 1.58), 38)])
def m18(N):   # 2021, the first big trophy
    night(N, near=(0, -1, 4)); flash(N, 26, 9); a = star('lm'); place(a, 0, -1.4); r0 = at('m18', 43.6); P = act(a, N, '113_21', 1., speed=.6, post=lift(a, h0=-.74, ramp=(r0 - 8, r0 + 10))); t = silver_cup(.95); follow(t, [q + V((0, -.01, 0)) for q in mid(P)]); face(a, 1, smile=.5, browup=.4); face(a, r0 + 8, smile=1, open=.8, browup=.5); blink(a, 16); confet(N, (0, -1.2), 170, r0 - 10)
    for i, (x, y, c, t0) in enumerate(((-1.0, -.55, '22_16', .1), (1.0, -.6, '79_69', 1.6), (-1.75, .4, '79_69', 2.4), (1.8, .35, '22_16', .5))): arg(i, x, y, c, t0, N)
    title('2021', GT(), 1.1, (0, 1.6, GZ + 3.85), at('m18', 41.9), 4); cam([(1, (.8, -5.6, 1.0), (0, -1.2, 1.85), 38), (r0, (.3, -6.1, 1.0), (0, -1.2, 1.95), 38), (N, (-.3, -7.0, 1.0), (0, -1.1, 2.05), 38)])
def m19(N):   # the World Cup final
    night(N, near=(0, 0, 5), rows=9); flash(N, 34, 21); a = star('lm'); P = runner(a, N, 0, 4.4, speed=1.); face(a, 1, browdn=.4, open=.25); rollball(dribble(P, ahead=.5, sway=.14)); a_, b_ = yy(P, 1).y, yy(P, N).y
    for i, (x, y, k) in enumerate(((-1.05, 3.2, .5), (1.15, 5.1, .95), (-1.8, 5.8, .95))): d = mate(i, (5, 8, 14)[i], 'blue', face_=False); runner(d, N, x, y, ('35_17', '16_35', '35_17')[i], .3, k, travel=1.2, loop=(.2, .9))
    title('2022', GT(), 1.3, (0, 7.0, GZ + 4.75), at('m19', 45.7), 4); title('FINAL', WW(), .75, (0, 7.0, GZ + 3.95), at('m19', 46.3), 4); cam([(1, (1.3, a_ - 5.0, .7), (0, a_, 1.6), 38), (N, (-.6, b_ - 4.8, .7), (0, b_, 1.85), 38)])
def m20(N):   # two goals
    netshot(N, 12, V((-1.55, 10.05, GZ + .75)), V((.5, 2.4, GZ + .4)), bend=.35, near=(0, 6, 4), ends=(-1,)); a = star('lm'); place(a, 1.0, 4.6, yaw=math.pi); act(a, N, '22_16', 2.0, ref=0, speed=1.); face(a, 1, open=.3); face(a, 18, smile=1, open=.9)
    title('2 GOALS', GT(), .92, (-.5, 7.2, GZ + 3.25), 14, 3, rot=math.pi); cam([(1, (.3, 14.8, 1.5), (-.25, 8.6, 1.55), 38), (N, (-1.0, 14.2, 1.4), (-.75, 8.6, 1.75), 38)])
def m21(N):   # shoot-out
    ob = night(N, near=(0, 3, 4), rows=9); flash(N, 20, 24); a = player('mon', 'arg', 4, 'ycm', CA, 'short01', (.2, .15, .1), face=False); place(a, 0, 0, yaw=math.pi); P = act(a, N, '10_02', 2.15, speed=1.0); k, sd, tp, d, _ = strike(P); print('KICK', k); s = V((0, 5.0, GZ + .11)); dx = V((s.x - tp.x, s.y - tp.y, 0)); a.arm.location = (dx.x, dx.y, GZ); q = []
    for f in range(1, N + 1): u = min(1, max(0, f - k) / 7); q.append(V((s.x - 1.75 * u, s.y + 5.0 * u, GZ + .11 + .75 * u - (.02 * max(0, f - k - 7) ** 1.5 if u == 1 else 0)))); q[-1].z = max(q[-1].z, GZ + .11)
    b = ball(); follow(b, q, spin=lambda f: (-max(0, f - k) * .8, 0, 0)); g = keeper_(); place(g, .1, 8.6); act(g, N, '22_16', 2.15, speed=.45)
    for f, x, z, rr in ((1, .1, GZ, 0), (max(2, k - 2), .15, GZ, .1), (k + 7, 1.1, GZ + .42, 1.2), (k + 14, 1.6, GZ + .10, 1.5)): key(g.arm, f, location=(x, 8.6, z), rotation_euler=(0, rr, 0))
    title('4 – 2', GT(), 1.25, (0, 9.4, GZ + 3.5), min(N - 8, k + 7), 3); cam([(1, (1.1, 1.2, 1.1), (.0, 6, 1.5), 36), (N, (.7, 1.4, 1.1), (-.1, 7, 1.85), 36)])
def m22(N):   # champions
    night(N, near=(0, 0, 3)); flash(N, 26, 8); a = star('lm'); place(a, 0, 0); P = act(a, N, '113_21', 2., speed=.6, post=lambda f, p, fl: leap(a, f, p, 19)); face(a, 1, open=.8, smile=.6); face(a, 17, open=1.1, smile=1); H = lambda f: GZ + 4 * .42 * (lambda u: u * (1 - u))(max(0, min(1, (f - 5) / 14)))
    [key(a.arm, f, location=(0, 0, H(f))) for f in range(1, N + 1)]; linear(a.arm)
    for i, (x, y, c) in enumerate(((-1.1, .8, '22_16'), (1.1, .8, '22_16'), (-1.9, 1.7, '79_69'), (1.9, 1.7, '79_69'))): arg(i, x, y, c, .1 + .3 * i, N)
    title('CHAMPIONS', GT(), .62, (0, 2.2, GZ + 3.2), at('m22', 51.4), 3); confet(N, (0, .2), 130, 4); cam([(1, (.6, -4.8, .5), (0, 0, 1.55), 36), (N, (.1, -5.1, .6), (0, 0, 1.8), 36)])
def m23(N):   # the one who had quit lifts the World Cup
    night(N, near=(0, -1, 4)); flash(N, 30, 19); a = star('lm'); place(a, 0, -1.4); r0 = at('m23', 54.2); P = act(a, N, '113_21', 1., speed=.6, post=lift(a, h0=-.76, ramp=(r0 - 8, r0 + 8))); t = trophy('cup', 1.1); follow(t, [q + V((0, -.01, 0)) for q in mid(P)]); sad(a, 1, .1, browup=.7, open=.2); face(a, r0 - 6, smile=.8, browup=.6); face(a, r0 + 8, smile=1, open=.8, browup=.6); tears(a, P, N, 3, 1, 18); confet(N, (0, -1.2), 220, 8)
    for i, (x, y, c, t0) in enumerate(((-1.0, -.55, '22_16', .1), (1.0, -.6, '79_69', 1.6), (-1.75, .4, '79_69', 2.4), (1.8, .35, '22_16', .5))): arg(i, x, y, c, t0, N)
    title('2022', GT(), 1.1, (0, 1.6, GZ + 4.0), at('m23', 54.7), 4); h = P[0]['head']; cam([(1, (.35, h.y - 2.3, h.z - .1), (0, h.y, h.z - .12), 40), (r0 - 8, (.40, h.y - 3.0, 1.3), (0, h.y, 1.5), 40), (N, (-.3, h.y - 5.9, 1.0), (0, h.y, 2.0), 38)])
def m24(N):   # 937
    night(N, near=(0, 0, 4.5)); flash(N, 14, 31); a = star('lm'); P = runner(a, N, 0, 3.9, speed=.8); face(a, 1, open=.2, smile=.2); face(a, 36, smile=.8); rollball(dribble(P, ahead=.52)); a_, b_ = yy(P, 1).y, yy(P, N).y; title('937', BT(), 1.5, (0, b_ + 3.4, GZ + 3.45), at('m24', 55.9), 4)
    cam([(1, (-1.2, a_ - 4.4, .55), (0, a_, 1.35), 38), (N, (.2, b_ - 4.7, .6), (0, b_, 1.85), 38)])
def m25(N):   # who is the greatest?
    night(N, near=(0, -.5, 4), rows=9); flash(N, 30, 13); a, b = two(); idle(a, N, .72, 0, R(-10), t0=3., post=crossed(a)); idle(b, N, -.72, 0, R(10), t0=6., post=crossed(b)); face(a, 1, browdn=.3); face(b, 1, browdn=.2); face(b, 30, smile=.6, browdn=.1); face(a, 50, smile=.7); blink(a, 20); blink(b, 34); blink(a, 60)
    o = ball(); o.location = (0, -.75, GZ + .11); title('GOAT?', GT(), .95, (0, 2.0, GZ + 3.45), 6, 4); title('MESSI', BT(), .46, (-1.1, 1.9, GZ + 2.75), at('m25', 58.9), 3); title('RONALDO', RT(), .46, (1.05, 1.9, GZ + 2.75), at('m25', 59.7), 3); cam([(1, (-.4, -4.5, 1.1), (0, 0, 1.6), 40), (N, (0, -5.6, 1.0), (0, 0, 1.88), 38)])
def m26(N):   # next story
    night(N, near=(0, 0, 4), rows=9); flash(N, 26, 33); a = foot('ney', 'bra', 10, None, face_=False, skin='mcm', hair='short02', hk=(.1, .07, .05), tone=(.78, .60, .48), muscle=.6, height=.52); P = walk(a, N, 0, -.6, .75, yaw=math.pi); b = ball(); b.location = (.42, 3.4, GZ + .11); a_, b_ = yy(P, 1).y, yy(P, N).y; title('NEXT', WW(), .62, (0, 6.0, GZ + 4.15), 3, 3); title('NEYMAR', GT(), .98, (0, 6.0, GZ + 3.2), at('m26', 61.75), 4)
    cam([(1, (.5, a_ - 3.3, 1.2), (0, a_, 1.55), 38), (N, (0, b_ - 4.4, 1.2), (0, b_, 1.75), 38)])
def cv(N):
    night(N, near=(0, 0, 3), rows=9); flash(N, 1); a = star('lm'); idle(a, N, .32, .25, R(-12), post=bow(a)); sad(a, 1, .7, browup=1, blink=.3); b = child(); P = idle(b, N, -.42, -.25, R(16), t0=4., post=hug(b, (0, -.22, -.10))); sad(b, 1, .5, browup=1); o = ball(r=.10); follow(o, mid(P), (0, -.015, .015))
    title('MESSI', BT(), 1.02, (0, 2.0, GZ + 3.22)); title('2016: WHY DID HE QUIT?', GT(), .265, (0, 1.9, GZ + 2.82)); cam([(1, (0, -4.2, 1.0), (0, 0, 1.68), 40)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()

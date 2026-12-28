"""python pshots.py <shot> [--frames 1,20] [--w 576] [--spp 5] [--out dir]"""
from story import *
from ptable import SHOTS as T, at
def yy(P, f, k='spine02'): return P[max(0, min(len(P), f) - 1)][k]
def walk(a, N, x, y, speed=.7, t0=1.6, yaw=0, post=None): return runner(a, N, x, y, '10_04', t0, speed, yaw, travel=3.6, loop=None, post=post)

def p01(N):   # hurt, crying on the grass
    night(N, near=(0, -.4, 2.6), goal_=False, rows=9, grass=9000); a = foot('ron', bandage=True); place(a, 0, 0, yaw=R(12)); P = act(a, N, '113_21', 2., speed=.5, post=sitting(a, .13, legs=((-128, -24), (-92, -74)), lean=(-4, 16, 20), hands='knee', sob=.05))
    sad(a, 1, .55, browup=.7, blink=.25, open=.25); sad(a, 24, .75, browup=1, blink=.6, open=.5); sad(a, N, .6, browup=.8, blink=.35, open=.3); tears(a, P, N, 3, 1, 16)
    h = P[N // 2]['head']; cam([(1, (.75, h.y - 2.7, .95), (.02, h.y - .1, h.z - .22), 40), (N, (.32, h.y - 1.35, h.z - .02), (.01, h.y, h.z + .02), 46)], (4.5, None))
def p02(N):   # carried off on a stretcher
    night(N, near=(0, -1, 4.5), rows=9, goal_=True); y0 = 2.0; Y_ = mat('hiv', (.75, .85, .02), .6)
    ps = []
    for i, y in enumerate((0, 2.75)): b = civil(f'med{i}', 'male_casualsuit04', skin=('mcm', 'ycm')[i], hair=('short04', 'short01')[i], tint=(.75, .95, .05), k=2.2, age=.5); ps.append(walk(b, N, 0, y0 + y, .85, post=grips(b, dy=.10 if i == 0 else -.12)))
    e = link(bpy.data.objects.new('str', None)); K = mat('rod', (.75, .75, .78), .3, .9); O = mat('canvas', (.82, .22, .02), .8, bump=(90, .3)); [setattr(o, 'parent', e) for o in [box('cl', (0, 0, 0), (.52, 2.0, .035), O, .012)] + [box('rod', (s * .27, 0, 0), (.035, 2.75, .035), K, .012) for s in (-1, 1)]]
    a = foot('ron', bandage=True); a.arm.rotation_mode = 'XYZ'
    def lie(fr, p, fl):
        R_ = p[0]
        for b in ('root', 'spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R'): R_[b] = XR(5 if 'neck' in b or b == 'head' else 0)
        for sd in 'LR':
            for b in ('upperleg01', 'upperleg02'): R_[f'{b}.{sd}'] = XR(-34 if sd == 'L' else -3)
            for b in ('lowerleg01', 'lowerleg02'): R_[f'{b}.{sd}'] = XR(38 if sd == 'L' else 0)
            R_[f'foot.{sd}'] = XR(30 if sd == 'L' else 18)
        W_, P = a.fk(R_, p[1]); H = P['head']; q = .006 * math.sin(fr * .8); p = a.reach(R_, p[1], 'R', H + V((-.055, -.145 + q, .065)), elbow=V((-1, -.2, -.3)), hand=(V((.9, -.1, .2)).normalized(), V((0, 1, 0)))); return a.reach(*p, 'L', P['spine02'] + V((.10, -.20, -.02)), elbow=V((1, .3, -.4)), hand=(V((-1, -.1, -.1)).normalized(), V((0, 1, 0))))
    act(a, N, '113_21', 2., speed=.3, post=lie); sad(a, 1, .7, browup=1, open=.4, blink=.8)
    for f in range(1, N + 1):
        y = (ps[0][f - 1]['spine02'].y + ps[1][f - 1]['spine02'].y) / 2; z = GZ + .80 + .010 * math.sin(f * .55); key(e, f, location=(0, y, z)); key(a.arm, f, location=(0, y - .98, z + .135), rotation_euler=(-math.pi / 2, 0, 0))
    linear(e); linear(a.arm); m = mate(1, 14); walk(m, N, -.95, y0 + 2.1, .85); sad(m, 1, .4, browup=.6)
    ya, yb = (ps[0][0]['spine02'].y + 1.3, ps[0][-1]['spine02'].y + 1.2); cam([(1, (2.7, ya - 3.9, 1.75), (0, ya, 1.05), 36), (N, (2.05, yb - 3.6, 1.95), (0, yb, 1.05), 36)])
def p03(N):   # did the dream end here?
    night(N, near=(0, 0, 3), rows=9, goal_=False); flash(N, 18, 7); t = silver_cup(2.0); box('ped', (0, 0, GZ + .4), (.62, .62, .8), PED(), .02); t.location = (0, 0, GZ + .8)
    for f, r_ in ((1, -.5), (N, .7)): key(t, f, rotation_euler=(0, 0, r_))
    linear(t); title('?', GT(), 2.6, (0, 1.6, GZ + 2.35), at('p03', 6.55), 4); a = foot('ron'); place(a, 1.15, 1.5, yaw=R(150)); walk(a, N, .95, .6, .55, yaw=R(165), post=bow(a)); cam([(1, (-.7, -4.0, 1.1), (.05, 0, 1.35), 38), (N, (.15, -4.9, 1.0), (.05, 0, 1.75), 38)])
def p04(N):   # Madeira
    madeira(N); a = kid(); d = R(-24); P = runner(a, N, 1.5, .4, '09_01', 0, .66, yaw=d); a.arm.location.z = GM; P = runner(a, N, 1.5, .4, '09_01', 0, .66, yaw=d); face(a, 1, smile=.9, open=.3)
    dr = V((math.sin(d), -math.cos(d), 0)); lift = GM - GZ
    for q in P: [q[k].__setattr__('z', q[k].z + 0) for k in ('head',)]
    a.arm.location.z = GM; pts = [p + V((0, 0, lift)) for p in dribble(P, d=dr, ahead=.5, r=.10)]; b = ball(r=.10); follow(b, pts, spin=ballspin(pts, .10)); G_ = GT(); title('MADEIRA', G_, .80, (-.9, .9, GM + 3.95), at('p04', 8.45), 4); title('BORN 1985', WW(), .50, (-.9, .9, GM + 3.4), at('p04', 9.45), 4)
    cam([(1, (6.5, -21, 8.5), (0, 1, 1.9), 38), (62, (yy(P, 62).x + 1.5, yy(P, 62).y - 7.0, 2.4), (yy(P, 62).x + .3, yy(P, 62).y + .3, 2.1), 38), (N, (yy(P, N).x + .7, yy(P, N).y - 5.4, 1.8), (yy(P, N).x + .3, yy(P, N).y, 2.1), 38)])
def family(N):
    m = civil('mum', 'female_casualsuit01', skin='ycf', gender=0., age=.55, hair='bob01', weight=.55); f = civil('dad', 'male_casualsuit01', age=.62, hair='short04', hk=(.14, .11, .09)); return m, f
def p05(N):   # cook and gardener
    madeira(N); m, f = family(N); K = mat('steelpot', (.45, .46, .48), .25, 1.); W_ = mat('wd', (.30, .16, .07), .6, bump=(14, .3))
    box('tbl', (-.78, -2.05, GM + .74), (.95, .55, .05), W_, .01); [box('l', (-.78 + x, -2.05 + y, GM + .36), (.05, .05, .74), W_, .005) for x in (-.42, .42) for y in (-.22, .22)]; o = lathe('pot', [(0, 0), (.15, 0), (.165, .02), (.165, .17), (.175, .175), (.155, .175), (.15, .03), (0, .03)], K, 40); o.location = (-.78, -2.05, GM + .77); s_ = lathe('soup', [(0, 0), (.152, 0)], mat('soup', (.45, .12, .02), .3), 30); s_.location = (-.78, -2.05, GM + .90)
    sp = lathe('ladle', [(0, 0), (.011, 0), (.009, .42), (0, .425)], W_, 12); sp.rotation_mode = 'QUATERNION'; steam = mat('steam', (.9, .9, .9), .9)
    def stir(fr, p, fl):
        W2, P = m.fk(*p); g = fr * .28; p = m.reach(*p, 'R', V((-.02 + .05 * math.cos(g), -.44 + .05 * math.sin(g), 1.20 - fl)), elbow=V((-1, .3, -.5)), hand=(V((.1, -.6, -.7)).normalized(), V((.6, 0, -.3)))); return m.reach(*p, 'L', V((.17, -.36, .97 - fl)), elbow=V((1, .3, -.4)), hand=(V((-.2, -1, 0)).normalized(), V((0, 0, -1))))
    place(m, -.78, -1.55, z=GM); P = act(m, N, '113_21', 3., speed=.6, post=stir, nod=lambda f_: .28); face(m, 1, smile=.7); blink(m, 18)
    for i in range(1, N + 1):
        g = P[i - 1]['finger3-1.R']; bt = V((-.78 + .06 * math.cos(i * .28), -2.05 + .05 * math.sin(i * .28), GM + .84)); u = (g - bt).normalized(); sp.location = bt; sp.rotation_quaternion = V((0, 0, 1)).rotation_difference(u); sp.keyframe_insert('location', frame=i); sp.keyframe_insert('rotation_quaternion', frame=i)
    can = link(bpy.data.objects.new('can', None)); C = mat('can', (.05, .30, .16), .3, .3, coat=.4); L_ = [lathe('cb', [(0, -.24), (.10, -.24), (.10, -.03), (.06, 0), (0, 0)], C, 30), lathe('sp', [(.018, 0), (.012, .30), (.035, .32), (0, .325)], C, 14), lathe('hd', [(.006, 0), (.006, .16)], C, 8)]; L_[1].location = (0, -.09, -.20); L_[1].rotation_euler.x = .85; L_[2].location = (0, .10, -.10); [setattr(o, 'parent', can) for o in L_]
    def water(fr, p, fl): return f.reach(*p, 'R', V((-.20, -.46, 1.02 - fl + .02 * math.sin(fr * .2))), elbow=V((-1, .4, -.6)), hand=(V((0, -1, -.3)).normalized(), V((1, 0, 0))))
    place(f, .82, -1.35, z=GM, yaw=R(-12)); Q_ = act(f, N, '113_21', 6., speed=.6, post=water, nod=lambda f_: .30); face(f, 1, smile=.5); blink(f, 34); follow(can, [q['finger3-1.R'] for q in Q_], (0, -.04, -.01)); can.rotation_euler = (.45, 0, R(-12)); g0 = Q_[0]['finger3-1.R']
    r = random.Random(3); wm = mat('wat', (.55, .75, .95), .05, coat=1); st = mat('stem', (.04, .20, .02), .6); pt = [mat(f'pt{i}', c, .5) for i, c in enumerate(((.8, .02, .10), (.9, .45, .01), (.75, .10, .50)))]
    for i in range(16):
        x, y = g0.x + r.uniform(-.38, .38), g0.y - .62 + r.uniform(-.22, .25); h = r.uniform(.18, .34); q = lathe('st', [(.006, 0), (.005, h)], st, 6); q.location = (x, y, GM); fl_ = lathe('fl', [(0, 0), (.05, .022), (.058, .034), (.02, .018), (0, .03)], pt[i % 3], 10); fl_.location = (x, y, GM + h); fl_.rotation_euler = (r.uniform(-.4, .2), r.uniform(-.3, .3), 0)
    for i in range(34):
        o = lathe('dr', [(0, -.012), (.006, 0), (0, .02)], wm, 8); x0 = g0 + V((-.09 + r.uniform(-.03, .03), -.40 + r.uniform(-.02, .02), -.02)); ph = r.random() * 11
        for i_ in range(1, N + 1): u = ((i_ + ph) % 11) / 11; o.location = x0 + V((0, -.16 * u, -.10 * u - .72 * u * u)); o.keyframe_insert('location', frame=i_)
        linear(o, 'CONSTANT')
    cam([(1, (.75, -6.6, 1.95), (.02, -1.6, 1.42), 42), (N, (-.35, -5.9, 1.9), (.02, -1.6, 1.42), 42)])
def p06(N):   # twelve, leaving home
    madeira(N, near=(0, -2, 3)); m, f = family(N)
    for a, x, t0, s in ((m, -.66, .05, .75), (f, .16, .25, .7)): place(a, x - .35, -.45, z=GM, yaw=R(6)); act(a, N, '141_16', t0, speed=s); sad(a, 1, .15, browup=.8)
    b = kid(); 
    def hold(fr, p, fl): W_, P = b.fk(*p); return b.reach(*p, 'L', P['upperarm01.L'] + V((.10, -.02 + .02 * math.sin(fr * .4), -.47)), elbow=V((1, .5, 0)), hand=(V((0, 0, -1)), V((-1, 0, 0))))
    P = walk(b, N, .62, -1.5, .80, post=hold); b.arm.location.z = GM; P = walk(b, N, .62, -1.5, .80, post=hold); b.arm.location.z = GM; up = V((0, 0, GM - GZ)); sad(b, 1, .45, browup=.9); sad(b, N, .6, browup=1, blink=.3); c = suitcase(); c.scale = (.86,) * 3; follow(c, [q['finger3-1.L'] + up for q in P], (0, 0, -.02)); tears(b, [{**q, 'head': q['head'] + up} for q in P], N, 2, 34, 18)
    title('12', GT(), 1.05, (.0, .2, GM + 2.75), at('p06', 15.0), 4); a_, b_ = yy(P, 1).y, yy(P, N).y; cam([(1, (.9, a_ - 4.6, 1.5), (.05, a_, 1.72), 38), (N, (.55, b_ - 3.5, 1.45), (.05, b_, 1.62), 38)])
def p07(N):   # he cried almost every night
    room(); bed(0, .55); a = kid(); place(a, .05, .10); P = act(a, N, '113_21', 2., speed=.4, post=sitting(a, .52, legs=((-84, 2), (-80, 6)), lean=(6, 30, 44), hands='face', sob=.06)); sad(a, 1, .6, browup=1, blink=.7); c = suitcase(); c.location = (.92, -.25, GZ + .42); c.rotation_euler.z = 1.2; b = ball(r=.10); b.location = (-.62, -.35, GZ + .10)
    cam([(1, (.55, -3.5, 1.25), (.12, .2, 1.05), 40), (N, (.25, -2.65, 1.15), (.10, .2, .98), 40)])
def day(N, near=(0, 0, 4), warm=0, **k): return pitch(warm=warm, N=N, near=near, stand=k.pop('stand', False), **k)
def p08(N):   # fifteen: the chest tightens in the middle of a run
    day(N); tree((-5.6, 9.8, GZ), 4.2, 3, 1.6); tree((4.6, 10.4, GZ), 4.6, 8, 1.7); a = foot('teen', 'green', 28, None, stage='teen'); k = at('p08', 21.05)
    place(a, 0, 2.6); c = cycle('09_01'); ts, t, w = [], 0, 0
    for f in range(1, N + 1): t += (.95 * (1 - smooth((f - k + 8) / 14))) / 24; ts.append(t)
    P1 = [a.play('09_01', 0, t, travel=1.1, loop=(.12, .82)) for t in ts]; P2 = [a.play('105_16', 3., 3. + f / 24 * .7) for f in range(N)]; lo1 = min(a.sole(p) for p in P1[:k - 6]); lo2 = min(a.sole(p) for p in P2); h1 = P1[-1][1]; ps = []; ch = chest(a, (k - 2, k + 8), .34, both=True)
    for f, (p, q) in enumerate(zip(P1, P2), 1):
        g = smooth((f - k + 6) / 12); q = (q[0], q[1] * .0 + V((p[1].x, p[1].y + (q[1].y - P2[k - 6][1].y) * (f > k - 6), q[1].z))); r_ = Actor.mix((p[0], p[1] - V((0, 0, lo1))), (q[0], q[1] - V((0, 0, lo2))), g); r_ = ch(f, (dict(r_[0]), r_[1].copy()), 0); w_, J = a.key(f, r_); M_ = M.Translation(a.arm.location); ps.append({n: M_ @ J[n] for n in ('spine02', 'head')} | {'headq': w_['head'] @ a.rest['head'].inverted()})
    face(a, 1, open=.2); face(a, k - 3, open=.2); sad(a, k + 5, .7, browup=.4, browdn=.7, open=.7, blink=.5); pts = [V((.08, p['spine02'].y - .68 - .15 * math.sin(f * .5) - max(0, f - k + 4) * .055, GZ + .11)) for f, p in enumerate(ps)]; rollball(pts)
    title('15', RT(), .95, (0, 2.9, GZ + 3.05), at('p08', 20.35), 4); a_, b_ = ps[0]['spine02'].y, ps[-1]['spine02'].y; cam([(1, (-1.1, a_ - 4.4, .7), (0, a_, 1.55), 38), (k, (-.4, ps[k - 1]['spine02'].y - 4.1, .8), (0, ps[k - 1]['spine02'].y, 1.55), 38), (N, (.3, b_ - 2.9, 1.0), (0, b_, 1.42), 38)])
def p09(N):   # the heart races
    world(0, strength=.10, sun=0); gloomy(.6, .25); grid_floor(); [setattr(n.inputs['A'], 'default_value', (.010, .002, .006, 1)) or setattr(n.inputs['B'], 'default_value', (.10, .012, .02, 1)) for n in bpy.data.materials['grid'].node_tree.nodes if n.type == 'MIX']; light('k', (2.2, -3.0, 3.6), (0, 0, 1.4), 330, 1.2, (1, .92, .88)); light('r', (-2.6, 1.6, 2.8), (0, 0, 1.4), 300, 1.0, (.45, .6, 1)); light('f', (0, -3.5, .2), (0, 0, 1.2), 60, 2., (1, .4, .4))
    h = heart(.78); h.location = (0, 0, GZ + 1.45); beat = 7
    for f in range(1, N + 1): u = (f % beat) / beat; k = 1 + .16 * math.exp(-((u - .12) / .10) ** 2) + .08 * math.exp(-((u - .42) / .10) ** 2); h.scale = (.78 * k,) * 3; h.rotation_euler = (0, 0, .30 * math.sin(f * .045 - .8)); h.keyframe_insert('scale', frame=f); h.keyframe_insert('rotation_euler', frame=f)
    linear(h); wave = lambda s: (lambda q: .10 * math.exp(-((q - .20) / .05) ** 2) - .12 * math.exp(-((q - .36) / .02) ** 2) + .95 * math.exp(-((q - .42) / .025) ** 2) - .30 * math.exp(-((q - .50) / .025) ** 2) + .16 * math.exp(-((q - .70) / .06) ** 2))(s % 1)
    x0, x1 = -1.75, 1.75; n = 700; cu = bpy.data.curves.new('ecg', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .015; cu.bevel_resolution = 2; sp = cu.splines.new('POLY'); sp.points.add(n); [setattr(p, 'co', (x0 + (x1 - x0) * i / n, 0, .62 * wave(i / n * 4.4), 1)) for i, p in enumerate(sp.points)]; cu.materials.append(mat('ecg', (.10, 1, .30), .4, emit=1.1)); o = link(bpy.data.objects.new('ecg', cu)); o.location = (0, -.85, GZ + .72); cu.bevel_factor_mapping_end = 'SPLINE'
    L_ = [0]; [L_.append(L_[-1] + (b.co - a.co).length) for a, b in zip(sp.points, sp.points[1:])]
    for f in range(1, N + 1): u = min(1, f / (N * .92)); cu.bevel_factor_end = max(.001, L_[int(u * n)] / L_[-1]); cu.keyframe_insert('bevel_factor_end', frame=f)
    cam([(1, (.5, -4.8, 1.3), (0, 0, 1.55), 40), (N, (-.3, -3.8, 1.4), (0, 0, 1.52), 40)])
def p10(N):   # football could be gone for ever
    day(N, warm=.55, sky=3.5); tree((-5.0, 9.8, GZ), 4.2, 3, 1.6); a = foot('teen', 'green', 28, None, stage='teen'); K = mat('bench', (.28, .14, .06), .6, bump=(12, .3)); box('b', (0, 1.75, GZ + .43), (1.9, .36, .05), K, .01); [box('l', (x, 1.75, GZ + .2), (.07, .32, .42), K, .01) for x in (-.75, .75)]
    place(a, -.1, 1.72); P = act(a, N, '113_21', 2., speed=.4, post=sitting(a, .53, legs=((-84, -6), (-82, 10)), lean=(8, 24, 26), hands='lap')); sad(a, 1, .55, browup=1); sad(a, N, .75, browup=1, blink=.35); blink(a, 20); tears(a, P, N, 2, 20, 18)
    pts = [V((-.15 + .012 * f, .75 - .034 * f, GZ + .11)) for f in range(N)]; rollball(pts); cam([(1, (.55, -3.0, .75), (0, 1.2, 1.0), 38), (N, (.75, -3.4, .62), (.12, 1.1, 1.0), 38)])
def p11(N):   # the operation
    world(0, strength=.35, sun=0); gloomy(.3, .8); fl = mat('tile', (.55, .68, .70), .25, coat=.3); box('floor', (0, 0, GZ - .05), (9, 9, .1), fl, 0); box('back', (0, 2.6, GZ + 1.7), (9, .1, 3.5), mat('wallh', (.30, .50, .52), .7), 0); G_ = (.05, .42, .34); S_ = mat('stl', (.6, .62, .64), .25, 1.)
    box('col', (0, 0, GZ + .38), (.35, .5, .75), S_, .02); box('bed', (0, 0, GZ + .82), (2.1, .66, .12), S_, .03); box('mat', (0, 0, GZ + .90), (2.06, .62, .08), mat('mt', (.75, .78, .78), .8), .03)
    a = foot('teen', 'green', 28, None, stage='teen')
    def lie(fr, p, fl):
        for b in p[0]:
            if 'arm' not in b and 'wrist' not in b: p[0][b] = Q()
        W2, P = a.fk(*p)
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * .10, -.02, -.52)), elbow=V((s, 0, 0)), hand=(V((0, -.05, -1)).normalized(), V((-s, 0, 0))))
        return p
    act(a, N, '113_21', 2., speed=.1, post=lie); a.arm.rotation_mode = 'XYZ'; a.arm.location = (.98, 0, GZ + 1.055); a.arm.rotation_euler = (-math.pi / 2, 0, math.pi / 2); face(a, 1, blink=1); 
    W_ = mat('sheet', (.10, .42, .38), .9, bump=(6, .5)); sh = box('cover', (.32, 0, GZ + 1.10), (1.30, .74, .30), W_, .12); sh.modifiers[0].segments = 6
    for i, (x, y, yw) in enumerate(((-.12, .72, 4), (.62, .80, -8))):
        d = civil(f'doc{i}', 'male_casualsuit04', skin=('mcm', 'ycm', 'mcm')[i], tint=G_, k=2.2, capc=(.04, .34, .28), age=(.62, .5, .55)[i]); place(d, x, y, yaw=R(yw)); act(d, N, '113_21', 1. + 2 * i, speed=.7, nod=lambda f: .50, post=carry(d, dy=-.40, dz=-.26, w=.10)); face(d, 1, browdn=.3); blink(d, 9 + 6 * i); c, rx, ry, h = headbox(d); 
        mk = from_body(d.body, f'mask{i}', lambda q, c=c: q.y < c.y - .02 and c.z - .115 < q.z < c.z - .028 and abs(q.x) < .066, .010); mk.data.materials.append(mat('mask', (.35, .70, .72), .9))
    lm_ = lathe('lamp', [(0, .10), (.12, .10), (.44, .04), (.46, 0), (.40, 0)], S_, 48); lm_.location = (0, .05, GZ + 2.52); em = mat('lampe', (1, .98, .92), .4, emit=9); [lathe('le', [(0, 0), (.085, 0), (.085, -.01), (0, -.012)], em, 24).__setattr__('location', (.25 * math.cos(q * 1.047), .05 + .25 * math.sin(q * 1.047), GZ + 2.54)) for q in range(6)]; box('arm', (0, .05, GZ + 3.1), (.06, .06, 1.1), S_, .01); light('op', (0, .05, 2.45), (0, 0, .9), 70, .7, (1, .97, .92)); light('fl', (1.5, -3, 2.6), (0, 0, 1.1), 90, 1.5, (.85, .95, 1))
    cam([(1, (-1.5, -3.2, 2.1), (-.05, .1, 1.45), 40), (N, (-.7, -2.9, 1.95), (-.05, .1, 1.42), 40)])
def p12(N):   # back on the pitch
    day(N, near=(0, 0, 4.5), stand=True, rows=5); a = foot('teen', 'green', 28, None, stage='teen'); P = runner(a, N, 0, 4.4, speed=1.); face(a, 1, smile=.7, open=.3); face(a, 30, smile=1, open=.5); rollball(dribble(P, ahead=.55))
    for i, (x, y) in enumerate(((1.25, 5.4), (-1.3, 5.9))): d = mate(i, 4 + i, 'white', stage='teen', face_=False); runner(d, N, x, y, ('35_17', '16_35')[i], .3, .92, travel=1.2, loop=(.2, .9))
    a_, b_ = yy(P, 1).y, yy(P, N).y; cam([(1, (1.4, a_ - 3.9, .5), (0, a_, 1.15), 38), (N, (-1.0, b_ - 3.1, .5), (0, b_, 1.15), 38)])
def p13(N):   # eighteen, Manchester
    night(N, near=(0, 0, 4.5)); a = foot('young', 'red', stage='young'); P = runner(a, N, 0, 3.9, speed=1.); face(a, 1, open=.25, smile=.3); rollball(dribble(P, ahead=.52, sway=.15, wob=.7)); a_, b_ = yy(P, 1).y, yy(P, N).y
    for i, (x, y, c) in enumerate(((-1.1, 3.0, '35_17'), (1.2, 4.6, '16_35'))): d = mate(i, (5, 3)[i], 'blue', face_=False); runner(d, N, x, y, c, .3, (.55, .95)[i], travel=1.2, loop=(.2, .9))
    title('18', RT(), 1.4, (0, 6.4, GZ + 4.2), at('p13', 31.7), 4); cam([(1, (1.0, a_ - 4.4, .5), (0, a_, 1.45), 38), (N, (-.5, b_ - 4.0, .5), (0, b_, 1.5), 38)])
def p14(N):   # Madrid, eighty million pounds
    night(N, near=(0, 0, 3), goal_=False); a = foot('man', 'white', stage='man', age=.48); P, k, tp, d, pts = shoot(a, N, 0, .8, 0, 1.55, .72, bs=.42, lift=.18); face(a, 1, browdn=.7, open=.2); face(a, min(N, k + 12), smile=.9, open=.6, browdn=0); X = lambda f: yy(P, f).x; Y_ = lambda f: yy(P, f).y
    title('£80M', GT(), 1.15, (.0, 5.0, GZ + 4.05), at('p14', 34.85), 4); cam([(1, (X(1) - 1.2, Y_(1) - 4.6, .5), (X(1), Y_(1), 1.5), 36), (k, (X(k) - .6, Y_(k) - 4.6, .45), (X(k), Y_(k), 1.75), 36), (N, (X(N), Y_(N) - 5.2, .5), (X(N) - .05, Y_(N), 2.05), 36)])
def p15(N):   # five and five
    night(N, near=(0, -1.2, 3)); a = foot('man', 'white', stage='man'); K0 = PED(); box('step', (0, .1, GZ + .2), (.9, .6, .4), K0, .02); P = idle(a, N, 0, .1, post=crossed(a)); a.arm.location.z += .4; face(a, 1, smile=.3); face(a, 40, smile=1, open=.1); blink(a, 16); blink(a, 44); g = gball(1.7); s = silver_cup(1.15); K = PED(); box('ped', (0, -1.25, GZ + .13), (2.3, .5, .26), K, .02); box('ped2', (0, -.80, GZ + .42), (2.3, .45, .84), K, .02)
    for i in range(5): q = clone(g); drop(q, at('p15', 36.75 + i * .16), ((i - 2) * .43, -1.28, GZ + .26), 5.5, 7)
    for i in range(5): q = clone(s); q.scale = s.scale; drop(q, at('p15', 38.05 + i * .16), ((i - 2) * .43, -.80, GZ + .84), 5.5, 7)
    g.location = s.location = (0, 0, -9); title('5 + 5', GT(), 1.05, (0, 1.8, GZ + 3.1), at('p15', 38.6), 4); cam([(1, (.5, -5.6, 1.35), (0, -.4, 1.45), 38), (N, (-.3, -5.7, 1.5), (0, -.4, 1.85), 38)])
def p16(N):   # nothing for his country
    night(N, near=(0, 0, 3), rows=8, fill=.6); a = foot('ron'); K = PED(); box('ped', (-.42, -.7, GZ + .5), (.66, .66, 1.0), K, .02); P = walk(a, N, .72, 1.3, .55, post=bow(a)); sad(a, 1, .35, browup=.8); sad(a, N, .55, browup=1, blink=.3); blink(a, 24); light('spot', (-.42, -1.5, 5), (-.42, -.7, 1), 260, .5, (1, .95, .8))
    title('0', RT(), 1.15, (-.42, -.7, GZ + 1.06), at('p16', 40.95), 4); cam([(1, (-.9, -5.2, 1.3), (.12, 0, 1.45), 40), (N, (-.35, -4.6, 1.35), (.12, -.2, 1.5), 40)])
def p17(N):   # the final goes on
    night(N, near=(0, 0, 5), rows=9); flash(N, 30, 21); a = foot('fr', 'blue', 10, None, face_=False, stage='man', **MATES[0]); P = runner(a, N, .1, 4.6, speed=.95); rollball(dribble(P, ahead=.52))
    for i, (x, y, k, n) in enumerate(((-1.0, 3.7, 'por', 14), (1.15, 5.2, 'por', 4), (-1.9, 5.9, 'blue', 7))): d = mate(i + 1, n, k, face_=False); runner(d, N, x, y, ('16_35', '35_17', '16_35')[i], .3, .95, travel=1.2, loop=(.2, .9))
    title('0 – 0', WW(), 1.25, (0, 7.0, GZ + 4.3), at('p17', 43.2), 4); a_, b_ = yy(P, 1).y, yy(P, N).y; cam([(1, (-1.4, a_ - 5.6, 1.3), (0, a_, 1.5), 38), (N, (.6, b_ - 4.8, 1.0), (0, b_, 1.6), 38)])
def p18(N):   # limping back to lift the team
    night(N, near=(0, 0, 4), rows=9); flash(N, 16, 22); a = foot('ron', bandage=True); place(a, 0, 1.6); g = at('p18', 46.3); P = act(a, N, '105_16', 2., speed=1.05, travel=6., post=urge(a, g, .55)); sad(a, 1, .3, browdn=.6, browup=.3); face(a, g, smile=0, browdn=.8, open=.3)
    for i in range(6): face(a, min(N, g + 4 + i * 7), open=(1.1, .3)[i % 2], browdn=.8)
    for i, (x, dy) in enumerate(((-1.05, 1.1), (1.1, 1.3), (.45, 2.2))): m = mate(i, (3, 14, 8)[i]); walk(m, N, x, 1.6 + dy, .45, 1.6 + .2 * i); face(m, 1, browdn=.4); face(m, 60, smile=.3); blink(m, 20 + 9 * i)
    a_, b_ = yy(P, 1), yy(P, N); cam([(1, (a_.x + 1.0, a_.y - 4.7, .8), (a_.x, a_.y, 1.25), 38), (g, (yy(P, g).x + .3, yy(P, g).y - 3.9, 1.1), (yy(P, g).x, yy(P, g).y, 1.4), 38), (N, (b_.x - .4, b_.y - 2.9, 1.5), (b_.x, b_.y, 1.58), 38)])
def p19(N):   # the 109th minute
    night(N, near=(0, 0, 3), goal_=False); flash(N, 10, 3); a = foot('eder', 'por', 9, None, **MATES[1]); P, k, tp, d, pts = shoot(a, N, 0, .6, 0, 2.05, .78, bs=.42, lift=.15); face(a, 1, browdn=.7, open=.3); d_ = mate(2, 5, 'blue', face_=False); runner(d_, N, 1.9, 3.4, '35_17', .3, .4, travel=1.2, loop=(.2, .9)); X = lambda f: yy(P, f).x; Y_ = lambda f: yy(P, f).y
    title("109'", GT(), 1.2, (.1, 5.0, GZ + 3.95), at('p19', 49.0), 4); cam([(1, (X(1) + 1.2, Y_(1) - 4.6, .5), (X(1), Y_(1), 1.5), 36), (k, (X(k) + .7, Y_(k) - 4.5, .42), (X(k), Y_(k), 1.7), 36), (N, (X(N) - .1, Y_(N) - 5.0, .5), (X(N) - .1, Y_(N), 1.95), 36)])
def p20(N):   # goal
    netshot(N, 9, V((-1.55, 10.05, GZ + .62)), V((.5, 2.4, GZ + .4)), bend=.35, near=(0, 6, 4), ends=(-1,)); a = foot('eder', 'por', 9, None, face_=False, **MATES[1]); place(a, .5, 1.6, yaw=math.pi); act(a, N, '22_16', 2.0, ref=0, speed=1.)
    title('GOAL', GT(), 1.0, (-.7, 7.2, GZ + 3.25), 12, 3, rot=math.pi); cam([(1, (.3, 14.8, 1.5), (-.35, 8.6, 1.55), 38), (N, (-1.0, 14.4, 1.4), (-.95, 8.6, 1.75), 38)])
def p21(N):   # champions
    night(N, near=(0, 0, 3)); flash(N, 22, 8); a = foot('ron', bandage=True); place(a, 0, 0); P = act(a, N, '113_21', 2., speed=.6, post=lambda f, p, fl: leap(a, f, p, 17)); face(a, 1, open=.8, smile=.6); face(a, 17, open=1.1, smile=1)
    for f in range(1, N + 1): u = max(0, min(1, (f - 5) / 12)); key(a.arm, f, location=(0, 0, GZ + 4 * .42 * u * (1 - u)))
    linear(a.arm)
    for i, x in enumerate((-1.15, 1.15)): m = mate(i, (11, 14)[i]); place(m, x, .8, yaw=-x * .15); act(m, N, '22_16', .1 + .3 * i, ref=0, speed=1.); face(m, 1, smile=1, open=.6)
    title('1 – 0', GT(), 1.15, (0, 2.2, GZ + 3.1), 8, 3); confet(N, (0, .2), 90, 4); cam([(1, (.6, -4.8, .5), (0, 0, 1.55), 36), (N, (.1, -4.9, .6), (0, 0, 1.75), 36)])
def p22(N):   # he lifts the trophy
    night(N, near=(0, -1, 4)); flash(N, 26, 9); a = foot('ron', bandage=True); place(a, 0, -1.4); r0 = at('p22', 54.5); P = act(a, N, '113_21', 1., speed=.6, post=lift(a, ramp=(r0 - 6, r0 + 14))); t = silver_cup(1.05); follow(t, [q + V((0, -.01, 0)) for q in mid(P)]); sad(a, 1, .1, browup=.7, open=.2); face(a, r0, smile=.7, browup=.6); face(a, r0 + 14, smile=1, open=.8, browup=.6); tears(a, P, N, 3, 1, 18); confet(N, (0, -1.2), 200, 14)
    for i, (x, y, c, t0) in enumerate(((-1.0, -.55, '22_16', .1), (1.0, -.6, '79_69', 1.6), (-1.75, .4, '79_69', 2.4), (1.8, .35, '22_16', .5))): m = mate(i, (3, 14, 8, 4)[i]); place(m, x, y, yaw=-x * .12); act(m, N, c, t0, ref=0, speed=.8); face(m, 1, smile=1, open=.5)
    title('2016', GT(), 1.1, (0, 1.6, GZ + 4.0), at('p22', 55.45), 4); h = P[0]['head']; cam([(1, (.35, h.y - 2.3, h.z - .1), (0, h.y, h.z - .12), 40), (r0, (.45, h.y - 3.4, 1.2), (0, h.y, 1.6), 40), (N, (-.3, h.y - 5.9, 1.0), (0, h.y, 2.0), 38)])
def p23(N):   # 992, eight from a thousand
    night(N, near=(0, 0, 4.5)); flash(N, 14, 31); a = foot('ron'); P = runner(a, N, 0, 4.6, speed=.62); face(a, 1, browdn=.4, open=.2); face(a, 60, smile=.5, browdn=.2); rollball(dribble(P, ahead=.52)); a_, b_ = yy(P, 1).y, yy(P, N).y; f1, f2 = at('p23', 57.2), at('p23', 59.5)
    title('992', RT(), 1.45, (0, b_ + 3.4, GZ + 3.85), f1, 4); title('+8 = 1000', GT(), .66, (0, b_ + 3.3, GZ + 3.1), f2, 4); cam([(1, (1.2, a_ - 4.4, .55), (0, a_, 1.35), 38), (N // 2, (.6, yy(P, N // 2).y - 4.6, .55), (0, yy(P, N // 2).y, 1.7), 38), (N, (-.2, b_ - 4.9, .6), (0, b_, 1.95), 38)])
def p24(N):   # when will number 1000 come?
    night(N, near=(0, -1, 3)); a = foot('ron'); P = idle(a, N, 0, 0, post=crossed(a)); face(a, 1, smile=.2, browdn=.3); face(a, 26, smile=.7, browup=.5, browdn=0); blink(a, 14); b = ball(); b.location = (0, -.62, GZ + .11); title('1000?', GT(), 1.15, (0, 1.5, GZ + 2.55), 6, 3); cam([(1, (.4, -4.5, 1.1), (0, 0, 1.55), 40), (N, (0, -4.1, 1.15), (0, 0, 1.6), 40)])
def p25(N):   # next story
    night(N, near=(0, 0, 4), rows=9); flash(N, 26, 33); a = star('lm', face_=False); P = walk(a, N, 0, -.6, .75, yaw=math.pi); b = ball(); b.location = (.42, 3.4, GZ + .11); a_, b_ = yy(P, 1).y, yy(P, N).y
    title('NEXT', WW(), .62, (0, 6.0, GZ + 4.15), 3, 3); title('MESSI', BT(), 1.15, (0, 6.0, GZ + 3.15), at('p25', 63.35), 4); cam([(1, (.5, a_ - 3.3, 1.2), (0, a_, 1.55), 38), (N, (0, b_ - 4.4, 1.2), (0, b_, 1.75), 38)])
def cv(N):
    night(N, near=(0, 0, 3), rows=9); flash(N, 1); a = foot('ron'); idle(a, N, .30, .25, R(-14), post=crossed(a)); sad(a, 1, .1, browdn=.6); b = kid(); P = idle(b, N, -.42, -.25, R(16), t0=4., post=hug(b, (0, -.22, -.10))); sad(b, 1, .5, browup=1); o = ball(r=.10); follow(o, mid(P), (0, -.015, .015)); tears(b, P * 1, N, 2, -10, 12)
    title('RONALDO', RT(), .74, (0, 2.0, GZ + 3.30)); title('WHY DID HE CRY?', GT(), .325, (0, 1.9, GZ + 2.86)); cam([(1, (0, -4.2, 1.0), (0, 0, 1.68), 40)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()

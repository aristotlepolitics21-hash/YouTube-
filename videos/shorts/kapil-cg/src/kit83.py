"""World Cup 1983: whites, the tree-lined Tunbridge Wells ground, wooden scoreboard, batting strokes; on top of the Akram short's toolkit."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../akram-cg/src'))
from kit92 import *
import kit92 as K92
WH = (.80, .78, .71)
CAST83 = dict(kapil=('ycm', PK, 'short04', (.022, .016, .012), .47, TONE, None), kirmani=('mcm', PK, 'short02', (.03,) * 3, .52, (.66, .50, .38), 'NVY'), in1=('ycm', PK, 'short01', (.03,) * 3, .5, (.62, .47, .36), None), in2=('mcm', PK, 'short02', (.03,) * 3, .55, (.76, .6, .48), 'NVY'), in3=('ycm', PK, 'short02', (.03,) * 3, .42, TONE, None),
              z1=('mcm', CA, 'short04', (.42, .3, .18), .5, None, 'GRN'), z2=('ycm', CA, 'short02', (.3, .2, .12), .45, None, 'GRN'), z3=('mcm', CA, 'short01', (.5, .38, .22), .55, None, None))
def man83(who, bat_=False, face_=True):
    sk, race, hair, hk, age, tone, cp = CAST83[who]; arm, body, parts, add = human(who, {**BASE, 'race': dict(race), 'age': age, 'muscle': .62, **({'height': .62} if who == 'kapil' else {})}, SK[sk], hair=hair)
    sh = add('clothes/namuhekam_male_polo_shirt/namuhekam_male_polo_shirt.mhclo', 'Clothes', 0); densify(sh, 1); paint(sh, lambda p: WH); setmat(sh, fabric(sh.name, WH)); tr = trousers(arm, add, WH, None, shorts=False); boots(arm, add, (.8, .8, .78), (.5, .5, .48), sock=WH); unhide(body); bake_keys(body)
    if who == 'kapil':      # moustache, grown from the skin above the lip
        e = [parts['eyes'].matrix_world @ v.co for v in parts['eyes'].data.vertices]; ze = sum(p.z for p in e) / len(e); yf = min(p.y for p in e); m = from_body(body, 'tash', lambda q: abs(q.z - (ze - .0590 - .26 * abs(q.x))) < .0068 * (1 - abs(q.x) / .062) and abs(q.x) < .035 and q.y < yf + .03, .0030); m.data.materials.clear(); m.data.materials.append(mat('tash', (.012, .009, .007), .85, bump=(400, .9)))
    if bat_:
        kn, an = bone(arm, 'lowerleg01.L'), bone(arm, 'foot.L'); W = mat('pad', (.86, .86, .84), .6); p = from_body(body, 'pads', lambda q: an.z + .03 < q.z < kn.z + .15 and q.y < kn.y + .03, .052); p.data.materials.append(W); s = p.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02
        for sd in 'LR':
            w = bone(arm, f'wrist.{sd}'); f = bone(arm, f'finger3-1.{sd}'); g = from_body(body, 'glove' + sd, lambda q, w=w, d=(f - w).normalized(): (q - w).dot(d) > -.045 and (q - w).length < .26 and q.x * w.x > 0, .010); g.data.materials.append(W)
    tuck_low(arm, body, [sh, tr]); fin(parts, hk); expr(body, race) if face_ else None
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.add = add; a.headup = .16
    if tone: skin_tone(a, tone)
    if cp: cap(a, {'NVY': (.012, .03, .16), 'GRN': (.01, .12, .05)}[cp])
    return a
# ---------------------------------------------------------------- ground
def copy_tree(e, loc, s=1., rz=0):
    n = link(bpy.data.objects.new('t', None)); n.location = loc; n.scale = (s,) * 3; n.rotation_euler.z = rz
    for c in e.children: q = link(c.copy()); q.parent = n
def crown_mesh(seed=4):
    r = random.Random(seed); vs, fs, mi = [], [], []; C = [(V((0, 0, 2.6)), 1.5)] + [(V((1.35 * math.cos(k * 1.26), 1.35 * math.sin(k * 1.26), 2.0 + .5 * (k % 2))), 1.05) for k in range(5)]
    for i in range(9000):
        c0, R_ = C[r.randrange(6)]; d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .9))).normalized(); c = c0 + d * R_ * (1 - .25 * r.random() ** 2 + r.gauss(0, .04)); u = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); v = u.orthogonal().normalized(); s = r.uniform(.09, .17); j = len(vs); vs += [c - u * s, c + v * s * .55, c + u * s, c - v * s * .55]; fs.append((j, j + 1, j + 2, j + 3)); mi.append(i % 3 // 2)
    o = mesh('crown', vs, fs, mat('tleaf', (.045, .15, .022), .55)); o.data.materials.append(mat('tleaf2', (.09, .22, .03), .55)); [setattr(p, 'material_index', m) for p, m in zip(o.data.polygons, mi)]; return o
def bush_mesh(seed=1):
    """rhododendron: leafy mound with purple blooms"""
    r = random.Random(seed); vs, fs, mi = [], [], []; C = [V((0, 0, .55)), V((.75, .1, .45)), V((-.7, .15, .5)), V((.2, .45, .75))]; R_ = [.75, .55, .6, .6]
    for i in range(5200):
        k = r.randrange(4); d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .9))).normalized(); c = C[k] + d * R_[k] * (1 + r.gauss(0, .05))
        if c.z < 0: continue
        fl = i % 4 == 0 and d.z > -.3; u = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); v = u.cross(d).normalized() if fl else u.orthogonal().normalized(); u = v.cross(d).normalized() if fl else u; s = r.uniform(.045, .08); c = c + d * .05 if fl else c; w = 1. if fl else .45; j = len(vs); vs += [c - u * s, c + v * s * w, c + u * s, c - v * s * w]; fs.append((j, j + 1, j + 2, j + 3)); mi.append(1 + i % 8 // 4 if fl else 0)
    o = mesh('bush', vs, fs, mat('bleaf', (.03, .11, .02), .5)); o.data.materials.append(mat('bloom', (.42, .06, .40), .6)); o.data.materials.append(mat('bloom2', (.62, .16, .42), .6)); [setattr(p, 'material_index', m) for p, m in zip(o.data.polygons, mi)]; return o
def kent(N=60, near=(0, -8, 4), grass=7000, ends=(1,), sky=.6, wk=True, key=(.85, .1, -.6), sides=(-1, 1), rows=3, cols=30, warm=0):
    """June afternoon at a small tree-lined ground; strip along y as in kit92"""
    world(sky, warm=warm, sun_rot=key); grid_floor(); isl = island('field', 10.5, 15.2, GZ, grass_mat(), soil(), rough=.02, sq=3.4, seed=2, n=160); z = GZ + .006
    st = texmat('strip', 'Ground054', .35, tint=(1.0, .92, .72), bump=.35, val=1.5, sat=.7); box('strip', (0, 0, z), (2.6, 18.6, .012), st, 0)
    for y, sg in ((-8, 1), (8, -1)): line((-1.1, y), (1.1, y), z + .010, .045); line((-1.3, y + sg * 1.05), (1.3, y + sg * 1.05), z + .010, .045); [line((x, y - .8), (x, y + 1.05), z + .010, .045) for x in (-1.1, 1.1)]
    if grass: tufts(10, 14.4, GZ, grass, near=near, ymin=-14.4, skip=lambda x, y: abs(x) < 1.34 and abs(y) < 9.4)
    for e in ends: stand(e, rows=rows, cols=cols, N=N)
    r = random.Random(3); T0 = link(bpy.data.objects.new('T0', None)); cr = crown_mesh(); cr.parent = T0; tk = lathe('trunk', [(0, 0), (.17, 0), (.12, 1.4), (.08, 2.4), (0, 2.4)], mat('bark', (.13, .075, .04), .9, bump=(25, .7)), 12); tk.parent = T0; T0.location.y = -300; B0 = bush_mesh(); B0.location.y = -300; g = mat('bank', (.035, .12, .015), .9, bump=(6, .6))
    def bush(x, y, s): q = link(B0.copy()); q.location = (x, y, 0); q.scale = (s, s, s * r.uniform(.85, 1.15)); q.rotation_euler.z = r.uniform(0, 6)
    for e in ends:
        for i in range(9): copy_tree(T0, ((i - 4) * 3.6 + r.uniform(-.6, .6), e * (21.5 + r.uniform(0, 2.5)), 0), r.uniform(1.25, 1.75), r.uniform(0, 6))
        for x in range(-16, 17, 2):
            if abs(x) > 9.5: bush(x, e * 16.2, r.uniform(1.2, 1.7))
        box('bank', (0, e * 24, 1.0), (60, 1, 5), g, .1)
    for sx in sides:
        for i in range(27): bush(sx * r.uniform(12.2, 12.9), -30 + i * 2.2, r.uniform(1.1, 1.6))
        for i in range(16): copy_tree(T0, (sx * (15.6 + r.uniform(0, 2)), -32 + i * 4, 0), r.uniform(1.15, 1.6), r.uniform(0, 6))
        box('bank', (sx * 18.5, 0, 1.0), (1, 80, 5), g, .1)
    if wk: stumps(0, 8, GZ + .012)
def unhide_at(o, f):
    for g, k in ((0, True), (f - 1, True), (f, False)): o.hide_render = k; o.keyframe_insert('hide_render', frame=g)
def title(s, f, loc, size, m, h=1.6, d=5, depth=None):
    t = text(s, (0, 0, 0), size, m, depth or size * .12); drop(t, f, loc, h, d); unhide_at(t, f - d + 1) if f > 1 else None; return t
YT, WT, RT, OT = (lambda: mat('ty', (1, .62, .03), .35, emit=.35)), (lambda: mat('tw_', (.95, .95, .95), .35, emit=.25)), (lambda: mat('tr', (.9, .02, .02), .35, emit=.35)), (lambda: mat('to', (1, .30, .03), .35, emit=.35))
def board83(states, y=-.6, z0=.9, name='INDIA', extra=None):
    """painted wooden scoreboard with hanging number plates; states: (frame, runs, wickets)"""
    K = mat('sb', (.006, .010, .008), .55, bump=(9, .3)); F_ = mat('sbw', (.72, .70, .64), .6, bump=(12, .3)); P_ = mat('plate', (.012, .014, .014), .4); W_ = mat('sbt', (.88, .87, .82), .5, emit=.12); R_ = mat('sbr', (1, .10, .05), .4, emit=.9); W, H = 3.0, 2.6; zc = GZ + z0 + H / 2; box('bd', (0, y, zc), (W, .16, H), K, .01)
    for s_, c in (((W + .24, .26, .12), (0, zc + H / 2)), ((W + .24, .26, .12), (0, zc - H / 2)), ((.12, .26, H), (W / 2 + .06, zc)), ((.12, .26, H), (-W / 2 - .06, zc))): box('f', (c[0], y, c[1]), s_, F_, .015)
    for x in (-1.2, 1.2): box('leg', (x, y + .02, GZ + z0 / 2), (.16, .16, z0 + .1), F_, .01)
    yy = y - .1; tx = lambda s, x, z, k, m=W_: text(s, (x, yy, z), k, m, .004); tx(name, 0, zc + .72, .46); tx('RUNS', -.62, zc + .36, .19); tx('WICKETS', .72, zc + .36, .19)
    for x, w in ((-.62, 1.35), (.72, .85)): box('pl', (x, yy + .01, zc - .32), (w, .03, 1.02), P_, .02)
    if extra: tx(extra, 0, zc - 1.14, .22)
    for i, (f, a, b) in enumerate(states):
        e = states[i + 1][0] if i + 1 < len(states) else None
        for s, x, m in ((a, -.62, W_), (b, .72, R_)):
            o = text(s, (x, yy - .012, zc - .62), .86, m, .006); K_ = [(1, f > 1), *(((f - 1, True), (f, False)) if f > 1 else ()), *(((e - 1, False), (e, True)) if e else ())]
            for g, h in K_: o.hide_render = h; o.keyframe_insert('hide_render', frame=g)
            if f > 1: [(setattr(o, 'scale', (1, k, 1)), o.keyframe_insert('scale', frame=g)) for g, k in ((f, .15), (f + 2, 1.12), (f + 4, 1))]
    return zc
# ---------------------------------------------------------------- strokes
K92.BATK.update(high=((-.24, -.20, 1.24), (-.50, .35, .80)), block=((.34, -.40, .96), (-.32, -.12, -1)), cdrive=((.34, -.46, .98), (.12, -.16, -1)), ext=((.52, -.42, 1.20), (.80, -.35, .10)), over=((.10, -.10, 1.52), (-.62, .50, .30)), low=((.34, -.44, .92), (.30, -.20, -.95)), aloft=((.26, -.12, 1.92), (.05, -.05, 1)))
def stroke(a, N, hit, kind='six', k=1., x=-.45, y=YS + 1.0, look=1.0):
    """k stretches time (k>1 = slow motion)"""
    q = lambda d: max(2, hit + round(d * k)); end = {'six': ('ext', 'over'), 'four': ('ext', 'over'), 'block': ('block', 'block')}[kind]; con = {'six': 'low', 'four': 'cdrive', 'block': 'block'}[kind]
    keys = [(1, 'stance'), (q(-14), 'stance'), (q(-6), 'high' if kind != 'block' else 'lift'), (q(-4), 'high' if kind != 'block' else 'lift'), (q(0), con), (q(4), end[0]), (q(11), end[1])]; ks = [keys[0]]
    for g in keys[1:]: ks.append(g) if g[0] > ks[-1][0] else ks.__setitem__(-1, (ks[-1][0], g[1]))
    b = ((1, 7.1), (q(-12), 7.4), (q(-4), 8.05), (q(0), 8.45), (q(8), 8.75)) if kind != 'block' else ((1, 7.1), (q(-8), 7.4), (q(0), 8.25), (q(6), 8.3)); b = [b[0]] + [g for g in b[1:] if g[0] > 2]
    return batter(a, N, ks, x=x, y=y, base=b, look=look)
def contact(P, hit): return P[hit - 1]['bat'] + V((.02, .03, -.10))
def rball(s=1.35): o = cball(); o.scale = (s,) * 3; return o

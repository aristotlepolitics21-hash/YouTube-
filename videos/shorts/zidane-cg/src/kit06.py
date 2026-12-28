"""World Cup final 2006: kits, players, evening stadium, walking / turning, the headbutt; on top of the earlier shorts' toolkits."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../kapil-cg/src'))
from kit83 import *
import shots as S
import kit92 as K92
PI = math.pi; X3 = V((1, 0, 0)); ME = dict(african=.1, asian=.05, caucasian=.85)
CAST06 = dict(zz=('fra', 10, 'mcm', ME, 'short01', (.10, .08, .06), dict(age=.55, height=.60, muscle=.64)), mm=('ita', 23, 'ycm', CA, 'short04', (.12, .08, .05), dict(age=.54, height=.66, muscle=.64)), i1=('ita', 5, 'mcm', CA, 'short02', (.10, .07, .05), dict(age=.52)), i2=('ita', 3, 'ycm', CA, 'short02', (.18, .12, .08), dict(age=.48)), i3=('ita', 21, 'ycm', MX, 'short04', (.10, .07, .05), dict(age=.45)),
              f1=('fra', 7, 'yaf', AF, 'short01', (.12,) * 3, dict(age=.48)), f2=('fra', 5, 'maf', AF, 'short01', (.12,) * 3, dict(age=.5)), ref=('ref', None, 'mcm', CA, 'short02', (.10, .08, .06), dict(age=.62)), four=('ref', None, 'mcm', CA, 'short04', (.10, .08, .06), dict(age=.64)), gk=('keeper', 1, 'ycm', CA, 'short04', (.10, .07, .05), dict(age=.48, height=.62)), ar=('arg', 10, 'ycm', MX, 'culturalibre_hair_02', (.05,) * 3, dict(age=.46, height=.36)), en=('keeper', 1, 'mcm', CA, 'short04', (.18, .13, .09), dict(age=.55, height=.62)))
def man06(who, face_=True, name=None):
    kit, num, sk, race, hair, hk, mac = CAST06[who]; a = player(name or who, kit, num, sk, race, hair, hk, face=False, **mac)
    if face_: expr(a.body, race)
    a.headup = .16; return a
_w = S.world
def field(N, near=(0, 0, 4), goal_=False, key=(.95, .1, -.55), warm=.22, sky=2.2, grass=8000, rows=9, cols=34, towers_=True):
    """evening kick-off: pitch as in the Pele short, taller stand behind, flood lights"""
    S.world = lambda *a, **k: _w(sky, warm=warm, sun_rot=key); ob = S.pitch(N=N, near=near, goal_=goal_, grass=grass, rows=rows, cols=cols); S.world = _w
    W_ = mat('wall', (.03, .07, .20), .5); box('hoard', (0, 11.6, GZ + .1), (24, .12, .9), W_, .01); box('roof', (0, 19.5, 7.3), (34, 7, .22), mat('roof', (.42, .43, .46), .4, .4), .02); box('back', (0, 22.2, 3.2), (34, .3, 8), mat('conc', (.16, .165, .18), .8), .02)
    if towers_:
        L = mat('lamp', (1, .97, .88), .3, emit=9)
        for x in range(-14, 15, 4): box('l', (x, 16.1, 7.1), (1.5, .12, .22), L, .02)
    return ob
_ff = K92.flag_png
def flag_png(k, w=900):
    if k not in ('fra', 'ita'): return _ff(k, w)
    from PIL import Image, ImageDraw
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im); a, b = dict(fra=((0, 40, 150), (230, 30, 45)), ita=((0, 135, 65), (205, 35, 45)))[k]; d.rectangle((0, 0, w // 3, h), fill=a); d.rectangle((2 * w // 3, 0, w, h), fill=b); im.save(f); return f
K92.flag_png = flag_png
def pole06(x, y, h=4.2): p = lathe('pole', [(0, 0), (.028, 0), (.022, h), (0, h)], mat('pole', (.7, .7, .72), .3, .9), 16); p.location = (x, y, GZ)
def flagpole(k, w, N, x, y, h): waving(k, w, N, (x + .02, y, GZ + h), 0, .09, .30); pole06(x, y, h + w * .36)
# ---------------------------------------------------------------- movement
LOW = ('root', 'upperleg', 'lowerleg', 'foot')
def lean(p, a, arms=.25, head=.35):
    """bend the torso forward by a (world), hips stay; arms trail"""
    k = dict(spine05=.35, spine04=.6, spine03=.85)
    for b in p[0]:
        if b.startswith(LOW): continue
        w = k.get(b, arms if b.startswith(('upperarm', 'lowerarm', 'wrist')) else 1); w = w + head * {'neck02': .4, 'neck03': .7, 'head': 1}.get(b, 0); p[0][b] = Q(X3, a * w) @ p[0][b]
    return p
def lunge(p, k, front='L'):
    bk = 'R' if front == 'L' else 'L'
    for b, w in (('upperleg01.' + front, -.50), ('upperleg02.' + front, -.50), ('lowerleg01.' + front, .12), ('lowerleg02.' + front, .12), ('upperleg01.' + bk, .42), ('upperleg02.' + bk, .42), ('lowerleg01.' + bk, .72), ('lowerleg02.' + bk, .72), ('foot.' + bk, .50)): p[0][b] = Q().slerp(Q(X3, w), k) @ p[0][b].slerp(Q(), .7 * k)
    return p
def nod(p, a):
    for b, w in (('neck02', .4), ('neck03', .7), ('head', 1)): p[0][b] = Q(X3, a * w) @ p[0][b]
    return p
def turnhead(p, a):
    for b, w in (('spine01', .15), ('neck01', .3), ('neck02', .5), ('neck03', .75), ('head', 1)): p[0][b] = Q((0, 0, 1), a * w) @ p[0][b]
    return p
def idle(a, f, sp=.5):
    p = a.play('113_21', 1., 1. + f / 24 * sp); return C.level(a, '113_21')(f, (dict(p[0]), p[1].copy()), 0)
KEEP = ('head', 'root', 'spine02', 'wrist.L', 'wrist.R', 'finger3-1.L', 'finger3-1.R', 'foot.L', 'foot.R')
def go(a, N, x, y, phase=None, yaw=lambda f: 0, w=lambda f: 1, post=None, extra=None, clip='82_11', c0=2.3, tr=5.3):
    """walk clip driven by phase(f) [s]; position integrates along yaw; w blends towards standing; extra(f) = (forward, up) offset; returns world joints"""
    pos = V((x, y, 0)); prev = None; out = []
    for f in range(1, N + 1):
        t = c0 + (phase(f) if phase else 0); p = a.play(clip, c0, t, travel=tr); d = -p[1].y; st_ = d - prev if prev is not None else 0; prev = d; yw = yaw(f); dr = V((math.sin(yw), -math.cos(yw), 0)); pos = pos + dr * st_; k = w(f) if phase else 0
        i = idle(a, f); i = (i[0], V((0, 0, i[1].z))); p = a.mix(i, (dict(p[0]), V((p[1].x * .5, 0, p[1].z))), k); p = (dict(p[0]), p[1].copy()); p = (post(f, p) or p) if post else p; e = extra(f) if extra else (0, 0); p[1].z += -a.sole(p) + e[1]
        L_ = pos + dr * e[0]; a.arm.location = (L_.x, L_.y, GZ); a.arm.rotation_euler = (0, 0, yw); a.arm.keyframe_insert('location', frame=f); a.arm.keyframe_insert('rotation_euler', frame=f)
        W, P = a.key(f, p); Mw = M.Translation(a.arm.location) @ M.Rotation(yw, 4, 'Z'); out.append({k_: Mw @ P[k_] for k_ in KEEP} | {'headq': Mw.to_quaternion() @ W['head'] @ a.rest['head'].inverted()})
    linear(a.arm); return out
def headbutt(N, hit, z, m, x0=0., slow=1., fall=True, y=0., ph=1.2):
    """z charges along +x and hits m in the chest on frame hit; m falls backwards"""
    s = lambda f, a, b: smooth((f - hit - a * slow) / ((b - a) * slow)); A_ = lambda f: 1.02 * s(f, -9, 0) - .72 * s(f, 5, 22)
    def zp(f, p): lunge(p, s(f, -7, 0) * (1 - .8 * s(f, 6, 22))); return lean(p, A_(f), arms=-.15)
    k_ = lambda f: max(0., min(ph, ph * (f - (hit - 24 * ph / 1.15 * slow)) / (24 * ph / 1.15 * slow)))
    p = go(z, hit, 0, y, k_, lambda f: PI / 2, lambda f: min(1, .15 + f / 6) * (1 - s(f, -7, 0)), zp); top = p[-1]['head'] + p[-1]['headq'] @ V((0, -.03, .15)); chest = x0 - .135
    P = go(z, N, chest - top.x, y, k_, lambda f: PI / 2, lambda f: min(1, .15 + f / 6) * (1 - s(f, -7, 0)), zp); c = V((chest, y, P[hit - 1]['head'].z))
    def mp(f, p):
        k = s(f, 0, 5); lean(p, .10 * s(f, -10, -1) + (.34 * k - .34 * s(f, 6, 16)), arms=.2)
        if f > hit:
            for sd, sg in (('L', 1), ('R', -1)): W, Q_ = m.fk(*p); p = m.reach(*p, sd, Q_[f'upperarm01.{sd}'] + V((sg * .30, -.34 + .30 * s(f, 6, 18), .06)), elbow=V((sg, .2, -.5)), w=k)
            for sd, q in (('L', -.5), ('R', -.25)): [p[0].__setitem__(f'{b}.{sd}', Q(X3, (q if 'upper' in b else -q * .9) * s(f, 4, 14)) @ p[0][f'{b}.{sd}']) for b in ('upperleg01', 'upperleg02', 'lowerleg01', 'lowerleg02')]
        return p
    Pm = go(m, N, x0, y, None, lambda f: -PI / 2, post=mp)
    if fall:
        for f in range(hit, N + 1):
            t = max(0, min(1, (f - hit - 2 * slow) / (15 * slow))); th = 1.50 * t ** 1.8; b = max(0, 1 - abs(f - hit - 20 * slow) / (3 * slow)) * .05; m.arm.rotation_euler = (-th, 0, -PI / 2); m.arm.location = (x0 + .22 * smooth(t * 1.4), y, GZ + .13 * smooth(t) + b); m.arm.keyframe_insert('location', frame=f); m.arm.keyframe_insert('rotation_euler', frame=f)
        linear(m.arm)
    return P, Pm, c
def talk(a, f0, f1, step=4, seed=1, amp=.7):
    r = random.Random(seed); face(a, max(1, f0 - 1), open=0)
    for f in range(f0, f1, step): face(a, f, open=r.uniform(.12, amp) if (f - f0) // step % 2 == 0 else r.uniform(0, .15))
    face(a, f1, open=0)
def board06(N, clock, y=-.4, z0=.8):
    """stadium screen: FRANCE 1 - 1 ITALY with a running clock; clock: (frame, text)"""
    K_ = mat('sc', (.004, .006, .016), .4); F_ = mat('scf', (.12, .125, .14), .35, .7); W, H = 3.3, 2.5; zc = GZ + z0 + H / 2; box('bd', (0, y, zc), (W, .16, H), K_, .02)
    for s_, c in (((W + .16, .24, .09), (0, zc + H / 2)), ((W + .16, .24, .09), (0, zc - H / 2)), ((.09, .24, H), (W / 2 + .04, zc)), ((.09, .24, H), (-W / 2 - .04, zc))): box('f', (c[0], y, c[1]), s_, F_, .01)
    for x in (-1.25, 1.25): box('leg', (x, y + .02, GZ + z0 / 2), (.14, .14, z0 + .1), F_, .01)
    G = lambda n, c, e: mat(n, c, .4, emit=e); W_, Y_ = G('dw', (.85, .9, 1), 1.5), G('dy', (1, .62, .04), 2.2); yy = y - .095; tx = lambda s, x, z, k, m: text(s, (x, yy, z), k, m, .004)
    for k, n, sg in (('fra', 'FRANCE', -1), ('ita', 'ITALY', 1)): waving(k, .66, 2, (sg * .95 - .33, yy - .02, zc + .72), 0, .015); tx(n, sg * .95, zc + .18, .27, W_)
    tx('1 - 1', 0, zc - .48, .70, W_)
    for i, (f, s) in enumerate(clock):
        e = clock[i + 1][0] if i + 1 < len(clock) else None; o = tx(s, 0, zc - 1.08, .44, Y_)
        for g, h in [(1, f > 1)] + ([(f - 1, True), (f, False)] if f > 1 else []) + ([(e - 1, False), (e, True)] if e else []): o.hide_render = h; o.keyframe_insert('hide_render', frame=g)
    return zc

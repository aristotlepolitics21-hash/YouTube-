"""Quarter-final 1986, Mexico City at noon: kits, players, flags, the leap, the run; on top of the Zidane short's toolkit."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../zidane-cg/src'))
from kit06 import *
import kit06 as K6
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../akram-cg/src'))
import importlib; A = importlib.import_module('ashots'); spark = A.spark
CR = 'culturalibre_hair_02'
K6.CAST06.update(dm=('arg86', 10, 'ycm', MX, CR, (.05,) * 3, dict(age=.46, height=.33, muscle=.68)), a1=('arg86', 11, 'ycm', CA, 'short04', (.16, .11, .07), dict(age=.5, height=.60)), a2=('arg86', 7, 'ycm', CA, 'short02', (.10, .07, .05), dict(age=.48)), a3=('arg86', 2, 'mcm', CA, 'short04', (.08, .06, .05), dict(age=.5)),
    sh=('gk86', 1, 'mcm', CA, 'short04', (.13, .10, .07), dict(age=.60, height=.62)), e1=('eng', 18, 'ycm', CA, 'short04', (.16, .11, .07), dict(age=.47)), e2=('eng', 6, 'mcm', CA, 'short02', (.34, .25, .14), dict(age=.5, height=.62)), e3=('eng', 14, 'ycm', CA, 'short02', (.18, .13, .08), dict(age=.5)), e4=('eng', 16, 'mcm', CA, 'short04', (.10, .07, .05), dict(age=.52)), e5=('eng', 20, 'ycm', CA, 'short02', (.24, .17, .10), dict(age=.47)),
    r8=('ref', None, 'mcm', MX, 'short02', (.05,) * 3, dict(age=.6)), l8=('ref', None, 'mcm', CA, 'short04', (.12, .10, .08), dict(age=.62)))
def noon(N, **k): return field(N, **{**dict(towers_=False, warm=0, sky=.55, key=(.62, .12, -.5)), **k})
_f6 = K92.flag_png
def flag_png(k, w=900):
    if k not in ('arg', 'eng'): return _f6(k, w)
    from PIL import Image, ImageDraw
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255,) * 3); d = ImageDraw.Draw(im)
    if k == 'eng': d.rectangle((0, h * .4, w, h * .6), fill=(206, 17, 38)); d.rectangle((w / 2 - h * .1, 0, w / 2 + h * .1, h), fill=(206, 17, 38))
    else:
        for y in (0, 2 * h / 3): d.rectangle((0, y, w, y + h / 3), fill=(110, 175, 225))
        c = (w / 2, h / 2)
        for i in range(32): t = i * PI / 16; r = h * (.135 if i % 2 else .115); d.line((*c, c[0] + r * math.cos(t), c[1] + r * math.sin(t)), fill=(240, 175, 20), width=6)
        r = h * .065; d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(246, 180, 14), outline=(150, 95, 20), width=3)
    im.save(f); return f
K92.flag_png = flag_png
def path_ball(o, pts, spin=.4):
    for f, p in enumerate(pts, 1): o.location = p; o.rotation_euler = (-f * spin, .3, f * .1); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o)
def arc(a, b, n, h): return [a.lerp(b, i / n) + V((0, 0, h * math.sin(PI * i / n))) for i in range(1, n + 1)]
def hop(f, c, h, d): u = (f - c) / d; return h * max(0, 1 - u * u)
def legs(p, k, s=1):
    for b, w in (('upperleg01.L', -.10), ('upperleg02.L', -.10), ('lowerleg01.L', .40), ('lowerleg02.L', .40), ('upperleg01.R', -.28), ('upperleg02.R', -.28), ('lowerleg01.R', .30), ('lowerleg02.R', .30), ('foot.L', .35), ('foot.R', .35)): p[0][b] = Q().slerp(Q(X3, w), k) @ p[0][b]
    return p
def leap(N, hit, d, x, y, yaw, ph=0., gap=.62, up=.60, face_=True):
    """Maradona (left fist) and the goalkeeper (right hand) go up for the ball; contact on frame hit. -> players, contact point"""
    a, k = man06('dm', face_), man06('sh', face_); u = lambda f, w=.8: smooth((f - hit + d * 1.05) / (d * w)) * (1 - smooth((f - hit - d * .55) / (d * .6)))
    def fist(f, p): q = u(f); legs(p, u(f, .6)); lean(p, -.12 * q); W, P = a.fk(*p); p = a.reach(*p, 'L', P['upperarm01.L'] + V((-.08, -.17, .47)), elbow=V((1, -.2, 0)), hand=(V((0, -.25, 1)).normalized(), V((0, -1, 0))), w=q); W, P = a.fk(*p); return nod(a.reach(*p, 'R', P['upperarm01.R'] + V((-.36, -.05, -.20)), elbow=V((-1, .3, -.6)), w=q * .8), -.18 * q)
    n0 = hit - int(d * 1.05); Pa = go(a, N, x, y, (lambda f: min(f, n0) / 24 * ph) if ph else None, lambda f: yaw, lambda f: 1 - smooth((f - n0 + 5) / 5), fist, lambda f: (0, hop(f, hit, up, d))); a.curl(1.15, 'L')
    c = Pa[hit - 1]['finger3-1.L'] + V((0, 0, .13)) + V((math.sin(yaw), -math.cos(yaw), 0)) * .09; dr = V((math.sin(yaw), -math.cos(yaw), 0)); L_ = Pa[hit - 1]['root'] + dr * gap
    def punch(f, p): q = u(f); legs(p, u(f, .6) * .6); lean(p, .06 * q); W, P = k.fk(*p); return nod(k.reach(*p, 'R', P['upperarm01.R'] + V((-.12, -.22, .40)), elbow=V((-1, -.2, 0)), hand=(V((0, -.3, 1)).normalized(), V((0, -1, 0))), w=q), -.15 * q)
    Pk = go(k, N, L_.x, L_.y, None, lambda f: yaw + PI, post=punch, extra=lambda f: (0, hop(f, hit + 1, up * .22, d * .9))); k.curl(.9, 'R'); return a, k, Pa, Pk, c, dr
def dash(a, N, x, y, speed=1., yaw=lambda f: 0, post=None, w=lambda f: 1):
    """run cycle along a path; yaw(f) steers"""
    from kit92 import cycle
    R_ = A.RUN; c = cycle(); T_ = c[1] - c[0]; lo = min(a.sole(a.play(R_, c[0], c[0] + T_ * i / 12, loop=c, travel=1.1)) for i in range(12)); pos = V((x, y, 0)); prev = None; out = []; ph = 0
    for f in range(1, N + 1):
        p = a.play(R_, c[0], c[0] + ph, loop=c, travel=1.1); yw = yaw(f); dr = V((math.sin(yw), -math.cos(yw), 0)); d = -p[1].y; st_ = d - prev if prev is not None else 0; prev = d; pos = pos + dr * st_; ph += speed * w(f) / 24
        p = (dict(p[0]), V((p[1].x * .4, 0, p[1].z - lo))); i = idle(a, f); p = a.mix((i[0], V((0, 0, i[1].z))), p, min(1, w(f) * 1.6)); p = (dict(p[0]), p[1].copy()); p = (post(f, p) or p) if post else p
        a.arm.location = (pos.x, pos.y, GZ); a.arm.rotation_euler = (0, 0, yw); a.arm.keyframe_insert('location', frame=f); a.arm.keyframe_insert('rotation_euler', frame=f)
        W, P = a.key(f, p); Mw = M.Translation(a.arm.location) @ M.Rotation(yw, 4, 'Z'); out.append({k_: Mw @ P[k_] for k_ in KEEP} | {'pos': pos.copy(), 'dir': dr})
    linear(a.arm); return out
def dribble(P, N, reach_=.75, T_=11):
    """ball pushed ahead of the feet, a touch every T_ frames"""
    q = []
    for f, p in enumerate(P): u = (f % T_) / T_; q.append(p['pos'] + p['dir'] * (.38 + reach_ * math.sin(PI * u) * .55) + V((.10 * math.sin(f / T_ * PI), 0, GZ + .11)))
    return q
def lying(a, N, x, y, yaw, th=1.5, z=.14): 
    for f in (1, N): a.arm.location = (x, y, GZ + z); a.arm.rotation_euler = (th, 0, yaw)
def fall(a, f0, n, x, y, side=-1, dz=.16, dx=.9, N=0, h=.35):
    """sideways dive of a standing actor (already keyed) from frame f0"""
    for f in range(1, N + 1): u = smooth((f - f0) / n); a.arm.location = (x + side * dx * u, y, GZ + dz * u + h * math.sin(PI * u)); a.arm.rotation_euler = (a.arm.rotation_euler[0], side * 1.45 * u, a.arm.rotation_euler[2]); a.arm.keyframe_insert('location', frame=f); a.arm.keyframe_insert('rotation_euler', frame=f)
def board86(rows, clock, y=-.4, z0=.8):
    """stadium screen: ARGENTINA - ENGLAND; rows [(frame, score)], clock [(frame, text)]"""
    K_ = mat('sc', (.004, .006, .016), .4); F_ = mat('scf', (.12, .125, .14), .35, .7); W, H = 3.3, 2.5; zc = GZ + z0 + H / 2; box('bd', (0, y, zc), (W, .16, H), K_, .02)
    for s_, c in (((W + .16, .24, .09), (0, zc + H / 2)), ((W + .16, .24, .09), (0, zc - H / 2)), ((.09, .24, H), (W / 2 + .04, zc)), ((.09, .24, H), (-W / 2 - .04, zc))): box('f', (c[0], y, c[1]), s_, F_, .01)
    for x in (-1.25, 1.25): box('leg', (x, y + .02, GZ + z0 / 2), (.14, .14, z0 + .1), F_, .01)
    G = lambda n, c, e: mat(n, c, .4, emit=e); W_, Y_ = G('dw', (.85, .9, 1), 1.5), G('dy', (1, .62, .04), 2.2); yy = y - .095; tx = lambda s, x, z, k, m: text(s, (x, yy, z), k, m, .004)
    for k, n, sg in (('arg', 'ARGENTINA', -1), ('eng', 'ENGLAND', 1)): waving(k, .66, 2, (sg * .85 - .33, yy - .02, zc + .72), 0, .015); tx(n, sg * .85, zc + .18, .25, W_)
    for L_, z, k, m in ((rows, zc - .48, .70, W_), (clock, zc - 1.08, .44, Y_)):
        for i, (f, s) in enumerate(L_):
            e = L_[i + 1][0] if i + 1 < len(L_) else None; o = tx(s, 0, z, k, m)
            for g, h in [(1, f > 1)] + ([(f - 1, True), (f, False)] if f > 1 else []) + ([(e - 1, False), (e, True)] if e else []): o.hide_render = h; o.keyframe_insert('hide_render', frame=g)
    return zc
def top(a):
    """height of the crown above the head joint"""
    return max((a.body.matrix_world @ v.co).z for v in a.body.data.vertices) - bone(a.arm, 'head').z
def wave_arms(a, k, wide=.40, high=.46, both=True):
    """both arms up in a V"""
    def g(f, p):
        q = k(f)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * wide, -.10, high + .03 * math.sin(f * .5 + s))), elbow=V((s, .4, 0)), w=q)
        return p
    return g

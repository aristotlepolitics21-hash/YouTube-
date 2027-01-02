"""Saint-Etienne 1998, Sapporo 2002, Pasadena 1994, on the football kit of the Roberto Carlos short. Made-up people, seen from behind.   python becshots.py <b01..b32|cv>"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../carlos-cg/src'))
import lyon97 as L9
from lyon97 import *
from bectable import SHOTS as T
def era(k, adv, ind='arg', eng='eng'): D7.BOARDS = (k, adv); D7.waving = lambda q, *a, **w: L9._wv({'ind': ind, 'eng': eng}.get(q, q), *a, **w)
era('ads98', ('FRANCE 98', 'SAINT-ETIENNE', 'ENGLAND v ARGENTINA', '30 JUNE 1998', 'LAST SIXTEEN', 'FRANCE 98'))
def y02(): era('ads02', ('SAPPORO 2002', 'ENGLAND v ARGENTINA', '7 JUNE 2002', 'KOREA JAPAN', 'SAPPORO 2002', 'WORLD CUP'))
NAV = lin(16, 24, 62); W_ = (.78, .78, .76); R02 = lin(190, 16, 32); AZ = lin(14, 62, 168); BLU = (.06, .05, .04)
CAST['ref'] = (*CAST['ref'][:-1], dict(age=.55, weight=.38, muscle=.6))
KIT.update(eng=(W_, NAV, NAV, W_, NAV, NAV), arg=(lin(22, 32, 78), (.8,) * 3, (.014,) * 3, (.014,) * 3, None, (.85,) * 3), e02=(R02, W_, W_, R02, None, W_), gk2=(lin(70, 78, 88), (.012,) * 3, (.014,) * 3, (.014,) * 3, None, W_), ita=(AZ, W_, W_, AZ, None, W_))
CAST.update(bk=('eng', 7, 'BECKHAM', 'ycm', CAU, 'short04', (1.9, 1.35, .75), dict(age=.43, height=.54)), b2k=('e02', 7, 'BECKHAM', 'ycm', CAU, 'short02', (2.6, 1.9, 1.0), dict(age=.46, height=.54)),
    e2=('eng', 9, None, 'ycm', CAU, 'short02', (.3, .2, .12), dict(age=.48)), e3=('eng', 4, None, 'mcm', CAU, 'short01', (.15, .1, .07), dict(age=.5)), e8=('eng', 8, None, 'mcm', CAU, 'short02', (.5, .33, .2), dict(age=.48)), r2=('e02', 10, None, 'ycm', CAU, 'short02', (.2, .14, .09), dict(age=.45)), r3=('e02', 8, None, 'mcm', CAU, 'short01', (.5, .3, .16), dict(age=.48)),
    si=('arg', 8, 'SIMEONE', 'mcm', CAU, 'short02', BLU, dict(age=.5)), a2=('arg', 11, None, 'ycm', CAU, 'short04', BLU, dict(age=.48)), a3=('arg', 4, None, 'mcm', CAU, 'short02', BLU, dict(age=.48)), gka=('gk2', 1, None, 'mcm', CAU, 'short04', BLU, dict(age=.5, height=.6)), ba=('ita', 10, 'BAGGIO', 'ycm', CAU, 'short04', (.10, .07, .05), dict(age=.47, height=.5)))
H_ = lambda a, b: (lambda f: smooth((f - a) / max(1, b - a)))
def pt(a, side, to, w, hand=(0, -1, .1), el=None, n=(0, 0, 1)):
    def g(f, p): W, P = a.fk(*p); s = 1 if side == 'L' else -1; return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to), elbow=V(el or (s * .8, .3, -.6)), hand=(V(hand).normalized(), V(n)), w=w(f))
    return g
def both(a, to, w, hand=(0, -.2, 1)):
    """both hands to a mirrored point relative to the shoulders"""
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * to[0], to[1], to[2])), elbow=V((s * .8, .3, -.5)), hand=(V((s * hand[0], hand[1], hand[2])).normalized(), V((0, -1, 0))), w=w(f))
        return p
    return g
def hips(a, w=lambda f: 1):
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['root'] + V((s * .20, -.04, .10)), elbow=V((s, .55, 0)), hand=(V((-s, -.35, -.3)).normalized(), V((0, -.4, 1))), w=w(f))
        return p
    return g
def others(N, *w):
    for i, (k, x, y, yw) in enumerate(w): a = man97(k); place(a, x, y, yaw=yw); act(a, N, '113_21', 1 + 1.4 * i, speed=.5)
def setarm(a, f, loc, rot):
    a.arm.location = loc; a.arm.rotation_euler = rot; a.arm.keyframe_insert('location', frame=f); a.arm.keyframe_insert('rotation_euler', frame=f)
def tip(a, N, x, y, yaw, f0, f1, end=PI / 2 - .03, lift=.13, back=0.):
    """the stiff fall: forwards (end > 0) or on to his back (end < 0) between two frames"""
    for f in range(1, N + 1): u = min(1, max(0, (f - f0) / (f1 - f0))) ** 1.9; setarm(a, f, (x, y, GZ + lift * u), (end * u, 0, yaw))
def prone(a, N, k, x=.95, y=.25, yaw=.10):
    """face down, heads towards +x; k(f) bends the right knee, then lets the heel go"""
    def flick(f, p):
        for b, w in (('lowerleg01.R', .75), ('lowerleg02.R', .75)): p[0][b] = Q((1, 0, 0), w * k(f)) @ p[0][b]
        return nod(p, -.35)
    go(a, N, 0, 0, None, lambda f: 0, post=flick)
    for f in range(1, N + 1): setarm(a, f, (x, y, GZ + .13), (PI / 2 - .03, 0, PI / 2 + yaw))
def kickR(a, N, hit, spot, yaw=PI, slow=1., post=None):
    """captured kick as recorded: the right toe meets the ball on frame hit"""
    n = len(A.clip(KC)['q']) / 60; P_ = lambda t, ref: a.play(KC, .05, t, travel=ref); sp = []
    for i in range(6, int(n * 30)): sp.append(((a.fk(*P_(i / 30, n * .6))[1]['toe1-1.R'] - a.fk(*P_((i - 1) / 30, n * .6))[1]['toe1-1.R']).length, i / 30))
    tc = max(sp)[1]; out = []; rot = Q((0, 0, 1), yaw)
    def pose(t): p = P_(max(.02, min(n - .05, t)), tc); return dict(p[0]), p[1].copy()
    p = pose(tc); p[1].z += -a.sole(p); toe = a.fk(*p)[1]['toe1-1.R']; off = V(spot) - rot @ V((toe.x, toe.y, 0)) - rot @ V((0, -.13, 0)); a.arm.location = (off.x, off.y, GZ); a.arm.rotation_euler = (0, 0, yaw)
    for f in range(1, N + 1):
        p = pose(tc + (f - hit) / 24 * slow); p[1].z += -a.sole(p); p = (post(f, p) or p) if post else p; W, P = a.key(f, p); Mw = M.Translation(a.arm.location) @ M.Rotation(yaw, 4, 'Z'); out.append({k: Mw @ P[k] for k in (*KEEP, 'toe1-1.R')})
    return out
PS = V((0, GY - 11, GZ + BR))      # the penalty spot
def dive(g, N, f0, f1, x1, sg=1, z=.55):
    """the goalkeeper goes sideways from the middle of his goal; sg = +1 to +x"""
    go(g, N, 0, GY - .6, None, post=both(g, (.18, -.30, .42), H_(f0 - 2, f0 + 7)))
    for f in range(1, N + 1): u = min(1, max(0, (f - f0) / (f1 - f0))); e = 1 - (1 - u) ** 2; setarm(g, f, (sg * x1 * e, GY - .6, GZ + z * math.sin(PI * min(1, u * 1.05)) * .6 + .12 * u), (0, sg * 1.35 * e, 0))
def ready(a): return lambda f, p: both(a, (.22, -.32, -.18), lambda f: 1, hand=(0, -1, .3))(f, legs(p, .25) or p)
def redcard(r, N, P, u):
    r.curl(.9, 'R'); c = box('card', (0, 0, 0), (.085, .004, .120), em('redc', (.85, .008, .012), .55), .002)
    for f, p in enumerate(P, 1): c.location = p['finger3-1.R'] + V((0, -.02, .085 * u(f) - .03)); c.keyframe_insert('location', frame=f)
    linear(c); return c
UP = lambda r, u: pt(r, 'R', (-.05, -.16, .58), u, hand=(0, -.15, 1), el=(-1, -.1, .2), n=(0, -1, 0))
# ------------------------------------------------------------------ shots
K1 = lambda a, b: (lambda f: H_(1, a)(f) * (1 - .88 * H_(a, b)(f)))
def b01(N):   # TEASE: one small kick
    gerland(N, 90, 78, near=(.3, .2, 2.5), grass=16000); a = man97('bk'); prone(a, N, K1(8, 17)); s = man97('si'); go(s, N, .70, .30, None, lambda f: PI - .25, post=lambda f, p: lean(p, -.14 * H_(17, 24)(f))); cam([(1, (1.0, -2.7, .62), (1.02, .25, .50), 40), (N, (.98, -2.15, .55), (1.0, .25, .46), 41)], dof=2.8)
def b02(N):   # ... and straight the red card
    gerland(N, 90, 78, near=(0, 0, 3), grass=0); r = man97('ref'); u = H_(2, 10); P = go(r, N, 0, .3, None, lambda f: .1, post=UP(r, u)); redcard(r, N, P, u); cam([(1, (.35, -2.6, 1.15), (-.10, .3, 1.62), 42), (N, (.10, -1.9, 1.25), (-.16, .3, 1.86), 46)], dof=2.4)
def b03(N):   # a whole country against him
    gerland(N, 90, 80, near=(0, 0, 4), key=.85, cheer_=1.8, flags=10); a = man97('bk'); go(a, N, .05, 0, None, lambda f: PI, post=lambda f, p: nod(p, .10 + .28 * H_(18, 50)(f))); cam([(1, (.30, -2.2, 1.35), (.05, 0, 1.45), 42), (N, (.55, -4.6, .75), (.05, 2, 1.85), 36)], dof=3.4)
def b04(N):   # Simeone, number 8
    gerland(N, 90, 78, near=(0, 0, 4)); a = man97('si'); P = go(a, N, .05, 0, lambda f: f / 24 * .7, lambda f: PI, post=hips(a, lambda f: 0)); y = [q['root'].y for q in P]; others(N, ('e3', -2.6, 7, .4)); cam([(1, (-.5, y[0] - 2.8, 1.25), (.05, y[0], 1.34), 42), (N, (-.15, y[-1] - 2.2, 1.35), (.04, y[-1], 1.42), 44)], dof=2.6)
def b05(N):   # down he went
    gerland(N, 90, 78, near=(0, 0, 3)); s = man97('si'); go(s, N, 0, 0, None, post=lambda f, p: both(s, (.05, -.16, .30), lambda f: 1)(f, legs(p, .45 + .12 * math.sin(f * .3)) or p)); [setarm(s, f, (.95, .2, GZ + .085), (-PI / 2 + .015, 0, PI / 2 + .1 + .05 * math.sin(f * .2))) for f in range(1, N + 1)]; r = man97('ref'); go(r, N, .55, 4.2, lambda f: f / 24 * 1.5, lambda f: -.1); cam([(1, (.6, -3.9, .9), (.05, .4, .72), 36), (N, (.2, -3.4, .8), (.02, .4, .74), 36)], dof=3.)
def b06(N):   # the ground from the air
    gerland(N, 90, 170, near=(0, 0, 4), grass=0, flags=14)
    for i, (w, x, y, yw) in enumerate((('bk', -3, 6, 0), ('e2', 2, 15, 1), ('e3', -9, -3, .5), ('si', -1, 8, 2), ('a2', 7, 3, 3), ('a3', 5, -9, 2.4), ('ref', 1.5, 2, .5), ('gka', 0, GY - 1, 0))): a = man97(w); place(a, x, y, yaw=yw); act(a, N, '113_21', 1 + .9 * i, speed=.5)
    cam([(1, (-12, -42, 22), (0, 4, 3.0), 28), (N, (-2, -36, 13), (0, 8, 4.5), 30)], dof=16)
def b07(N):   # England and Argentina
    gerland(N, 90, 70, near=(0, 0, 3), grass=0); L9._wv('eng', 2.3, N, (-1.62, 4.2, GZ + 3.75), 0, .11, .30); L9._wv('arg', 2.3, N, (-.62, 5.4, GZ + 1.75), 0, .11, .27); [setattr(lathe('pole', [(0, 0), (.035, 0), (.03, z), (0, z)], mat('pole', (.7, .7, .72), .3, .9), 16), 'location', (x, y, GZ)) for x, y, z in ((-1.65, 4.2, 4.7), (-.65, 5.4, 2.7))]
    cam([(1, (.4, -1.6, 1.3), (-.15, 5, 3.05), 44), (N, (-.35, -.9, 1.5), (-.05, 5, 3.10), 44)], dof=1.8)
def board(N, rows):
    """big screen behind the goal; rows (text, x, z, size, colour, frame it appears)"""
    K_ = mat('sc', (.003, .005, .014), .35); F_ = mat('scf', (.05, .052, .06), .4, .6); C_ = dict(w=em('dw', (.85, .92, 1), 2.2), y=em('dy', (1, .62, .06), 3.2), b=em('db', (.45, .72, 1), 2.4)); y = 27.; box('bd', (0, y, 8.2), (12.4, .4, 9.6), K_, .02); [box('f', (x, y, 8.2), (.35, .7, 10.0), F_, .02) for x in (-6.3, 6.3)]; [box('f', (0, y, z), (12.9, .7, .35), F_, .02) for z in (3.35, 13.05)]; [box('leg', (x, y + .1, 1.8), (.5, .5, 3.6), F_, .02) for x in (-4, 4)]
    for s, x, z, k, c, f0 in rows:
        o = text(s, (x, y - .22, z), k, C_[c], .01)
        if f0 > 1: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=g)) for g, h in ((f0 - 1, True), (f0, False))]
def b08(N):   # two each
    gerland(N, 90, 70, near=(0, 0, 3), grass=0); board(N, (('ENGLAND', 0, 11.0, 1.5, 'w', 1), ('2 - 2', 0, 7.9, 3.4, 'y', 9), ('ARGENTINA', 0, 5.1, 1.5, 'b', 1))); cam([(1, (-3.2, -3.5, 2.2), (-.4, 27, 7.8), 40), (N, (-.8, -1.2, 2.0), (-.1, 27, 8.0), 41)], dof=8)
def b09(N):   # from behind, Simeone goes through him
    gerland(N, 90, 80, near=(0, 1, 4)); hit = 21; a, s = man97('bk'), man97('si'); arms = both(a, (.12, -.42, .30), H_(hit, hit + 8), hand=(0, -1, .2)); go(a, N, 0, 1.0, None, lambda f: PI, post=lambda f, p: lean(arms(f, p), .0)); tip(a, N, 0, 1.0, PI, hit, hit + 13)
    dash(s, N, .22, -3.1, .95, lambda f: PI + .05, w=lambda f: 1 - H_(hit + 3, hit + 12)(f)) ; o = ball(); ballkeys(o, [V((.12 - .004 * f, 1.55 + .012 * f + max(0, f - hit) * .05, GZ + BR)) for f in range(1, N + 1)], .1); others(N, ('ref', 3.2, 9, -.3), ('e2', -3.6, 8, .4))
    cam([(1, (1.9, -4.6, 1.15), (.05, .2, 1.05), 36), (hit, (1.6, -4.0, 1.05), (.05, .9, .95), 37), (N, (1.35, -3.3, .90), (.0, 1.6, .65), 38)], dof=3.4)
def b10(N):   # face down in the grass
    gerland(N, 60, 80, near=(.5, .2, 3), grass=14000); a = man97('bk'); prone(a, N, lambda f: .10 * H_(8, 30)(f)); s = man97('si'); go(s, N, .45, .95, None, lambda f: PI - .7, post=lambda f, p: nod(p, .25)); cam([(1, (.2, -3.5, .85), (1.35, .45, .62), 36), (N, (.6, -3.2, .72), (1.45, .45, .60), 37)], dof=3.)
def b11(N):   # the kick
    gerland(N, 90, 78, near=(0, 0, 3)); a = man97('bk'); prone(a, N, K1(12, 18)); s = man97('si'); go(s, N, .70, .30, None, lambda f: PI - .25, post=lambda f, p: lean(p, -.18 * H_(18, 26)(f))); others(N, ('ref', 2.6, 5.4, .5), ('a2', -2.5, 7, .3)); cam([(1, (1.5, -4.0, 1.05), (1.35, .25, .70), 37), (N, (1.2, -3.3, .85), (1.25, .25, .68), 38)], dof=3.)
def b12(N):   # and Simeone goes down
    gerland(N, 90, 80, near=(0, 0, 4)); s = man97('si'); h = 9; go(s, N, 0, 0, None, lambda f: PI - .3, post=both(s, (.30, -.10, .38), H_(h, h + 9))); tip(s, N, -.1, .7, PI - .3, h, h + 17, -PI / 2 - .005, .075); a = man97('bk'); prone(a, N, lambda f: .15, x=.55, y=1.25); r = man97('ref'); go(r, N, 2.0, 6.0, lambda f: f / 24 * 1.3, lambda f: -.3); cam([(1, (1.5, -4.2, 1.0), (.1, .5, 1.0), 36), (N, (.9, -3.9, .8), (-.35, .3, .60), 36)], dof=3.2)
def b14(N):   # ten men
    gerland(N, 90, 85, near=(0, 0, 5)); a, b, c = man97('e2'), man97('a2'), man97('e3'); P = dash(a, N, -.2, 0, 1.0, lambda f: PI); dash(b, N, .72, -.5, .97, lambda f: PI + .02); dash(c, N, -2.6, 3.0, .9, lambda f: PI); Y = [p['root'].y for p in P]; o = ball(); ballkeys(o, [V((-.05, y + 1.0 + .35 * abs(math.sin(i * .19)), GZ + BR)) for i, y in enumerate(Y)], .5); cam([(f, (1.5 - .5 * f / N, Y[f - 1] - 4.1, 1.0), (.1, Y[f - 1] + .4, 1.05), 38) for f in sorted({*range(1, N, 6), N})], dof=3.4)
def b15(N):   # the shoot-out
    gerland(N, 90, 80, near=(0, PS.y, 4)); hit = 24; a = man97('e8'); kickR(a, N, hit, PS, slow=.9); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); e = V((1.9, GY - .6, GZ + .9)); ballkeys(ball(), [PS if f <= hit else PS.lerp(e, min(1, (f - hit) / 13)) for f in range(1, N + 1)], .4); cam([(1, (1.6, PS.y - 6.2, 1.15), (-.15, PS.y + 2, 1.10), 40), (N, (1.0, PS.y - 5.2, 1.1), (-.2, PS.y + 3, 1.10), 40)], dof=4.5)
def b16(N):   # saved
    gerland(N, 90, 80, near=(1, GY - 2, 4)); g = man97('gka'); h = 11; dive(g, N, 1, 13, 1.35); c = V((2.25, GY - .85, GZ + .62)); s = PS + V((.5, 3.4, .25)); q = [s.lerp(c, f / h) if f <= h else c + V((1.6, -2.9, 1.1)) * ((f - h) / 24) - V((0, 0, 4.9 * ((f - h) / 24) ** 2)) for f in range(1, N + 1)]; ballkeys(ball(), q, .5); cam([(1, (.7, GY - 7.0, 1.0), (1.1, GY - .5, .95), 35), (12, (1.1, GY - 6.6, .95), (1.75, GY - .5, .85), 35), (N, (1.3, GY - 6.2, .95), (1.95, GY - .5, .80), 35)], dof=4.)
# --- the morning after: a table by the window
def press_png():
    from PIL import Image, ImageDraw, ImageFont
    f = '/root/work/bec_paper.png'
    if os.path.exists(f): return f
    W, H = 1500, 2000; im = Image.new('RGB', (W, H), (226, 221, 208)); d = ImageDraw.Draw(im); F = lambda k: ImageFont.truetype(K92.FB, k)
    d.text((70, 60), '1 JULY 1998', (30, 28, 26), F(54)); d.text((W - 70, 60), 'SPORT', (160, 20, 20), F(54), anchor='ra'); d.rectangle((60, 145, W - 60, 155), fill=(30, 28, 26))
    for i, (s, c) in enumerate((('10 HEROIC', (18, 16, 15)), ('LIONS,', (18, 16, 15)), ('ONE STUPID', (165, 16, 18)), ('BOY', (165, 16, 18)))):
        k = 300
        while F(k).getlength(s) > W - 130: k -= 4
        d.text((W / 2, 290 + i * 262), s, c, F(min(k, 250)), anchor='mm')
    r = random.Random(3)
    for c in range(3):
        x = 70 + c * 460
        for j in range(20): w = 430 if j % 7 != 6 else r.randint(120, 330); d.rectangle((x, 1330 + j * 31, x + w, 1330 + j * 31 + 13), fill=(120, 115, 106))
    im.save(f); return f
def room(N):
    """a dark kitchen table in low morning light"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('room'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.045, .055, .08, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    m = texmat('wood', 'Ground054', .5, tint=(.50, .30, .17), bump=.2, val=.7, rough=.45); box('table', (0, 0, -.05), (6, 6, .1), m, .01); s = link(bpy.data.objects.new('win', bpy.data.lights.new('win', 'AREA'))); s.data.energy = 160; s.data.size = 1.6; s.data.color = (1, .86, .68); s.location = (-3.0, 2.2, 2.4); s.rotation_euler = (s.location - V((0, 0, 0))).to_track_quat('Z', 'Y').to_euler()
    b = link(bpy.data.objects.new('fl', bpy.data.lights.new('fl', 'AREA'))); b.data.energy = 30; b.data.size = 3; b.data.color = (.7, .82, 1); b.location = (2.5, -2.5, 2.5); b.rotation_euler = (b.location).to_track_quat('Z', 'Y').to_euler()
def sheet_(name, w, h, img, bend=.02, n=14):
    vs = [(w * (i / n - .5), h * (j / n - .5), bend * math.sin(i / n * 5 + j / n * 2) ** 2) for j in range(n + 1) for i in range(n + 1)]; o = mesh(name, vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], None); uv = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for l in p.loop_indices: v = vs[o.data.loops[l].vertex_index]; uv.data[l].uv = (v[0] / w + .5, v[1] / h + .5)
    m = mat(name, (.8, .78, .72), .8); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); setmat(o, m); o.modifiers.new('s', 'SOLIDIFY').thickness = .012; return o
def paper(N, drop=0):
    room(N); o = sheet_('news', 1.05, 1.40, press_png())
    for f in range(1, N + 1): u = min(1, f / drop) if drop else 1; z = .03 + 1.1 * (1 - u) ** 1.6; o.location = (.25 * (1 - u), -.5 * (1 - u), z); o.rotation_euler = (.5 * (1 - u), -.25 * (1 - u), -.10 + .6 * (1 - u)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o); return o
def b17(N):   # next morning, the newspaper lands
    paper(N, 11); cam([(1, (.35, -1.9, 1.9), (0, .05, .05), 40), (N, (.18, -1.55, 1.75), (0, .10, .03), 42)], dof=4., shake=.006)
def b18(N):   # the headline
    paper(N); cam([(1, (-.12, -.85, 1.55), (.03, .22, .03), 38), (N, (.08, -.74, 1.50), (.03, .24, .03), 37)], dof=3.2, shake=.005)
def b19(N):   # anger: he alone in front of fire-lit stands
    gerland(N, 90, 80, near=(0, 0, 4), key=.16, cheer_=2., flags=0); a = man97('bk'); go(a, N, .02, 0, None, lambda f: PI, post=lambda f, p: nod(p, .30)); E_ = em('ember', (1, .30, .04), 30.); r = random.Random(5)
    for x, y, e in ((-3.5, 7, 900), (3.2, 8, 1100), (0, 10, 900)):
        l = link(bpy.data.objects.new('fire', bpy.data.lights.new('fire', 'POINT'))); l.location = (x, y, .9); l.data.color = (1, .38, .08); l.data.shadow_soft_size = .5
        for f in range(1, N + 1): l.data.energy = e * (.75 + .5 * NZ.noise(V((f * .35, x, 0)))); l.data.keyframe_insert('energy', frame=f)
    for i in range(70):
        s = lathe('em', [(0, -.012), (.010, 0), (0, .012)], E_, 6); x, y, z0, v = r.uniform(-2.6, 2.6), r.uniform(-.8, 5), r.uniform(-1.5, 3.2), r.uniform(.5, 1.3); s.visible_shadow = False
        for f in (1, N // 2, N): s.location = (x + .25 * math.sin(f * .08 + i), y, max(.02, z0 + v * f / 24)); s.keyframe_insert('location', frame=f)
    cam([(1, (.25, -3.0, 1.15), (.02, 0, 1.38), 42), (N, (.12, -2.55, 1.2), (.02, 0, 1.45), 42)], dof=2.8)
def b20(N):   # threats by post
    room(N); r = random.Random(8); P_ = mat('envl', (.74, .70, .60), .75); R_ = mat('envd', (.60, .56, .47), .8); S_ = mat('stamp', (.55, .05, .05), .6)
    for i in range(26):
        e = link(bpy.data.objects.new('env', None)); q = [box('e', (0, 0, 0), (.34, .22, .008), P_, .003), box('st', (.125, .07, .005), (.05, .06, .002), S_, 0), box('ad', (-.03, -.01, .005), (.14, .010, .001), R_, 0), box('ad', (-.04, -.04, .005), (.12, .010, .001), R_, 0)]; [setattr(o, 'parent', e) for o in q]
        k = -4 if i < 9 else 1 + (i - 9) * 1.7; d = 7; x, y, w = r.gauss(0, .30), r.gauss(.05, .26), r.uniform(-1.4, 1.4); z = .012 + i * .0065
        for f in range(1, N + 1): u = min(1, max(0, (f - k) / d)); e.location = (x, y + .25 * (1 - u), z + 1.6 * (1 - u) ** 1.4); e.rotation_euler = (1.1 * (1 - u), .7 * (1 - u), w + 1.2 * (1 - u)); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
        linear(e)
    cam([(1, (.45, -1.6, 1.15), (0, .03, .10), 40), (N, (.15, -1.25, 1.05), (0, .05, .10), 42)], dof=3.2, shake=.006)
def b21(N):   # ANSWER: look again, slowly
    gerland(N, 118, 80, near=(.6, .2, 2.5), grass=16000); a = man97('bk'); prone(a, N, K1(28, 50)); s = man97('si'); go(s, N, .70, .30, None, lambda f: PI - .25); cam([(1, (2.1, -2.6, .58), (1.02, .25, .50), 39), (N, (1.8, -2.1, .50), (.98, .25, .44), 40)], dof=2.6)
def b22(N):   # Simeone himself
    gerland(N, 90, 80, near=(0, 0, 4)); a = man97('si'); go(a, N, .02, 0, None, lambda f: PI, post=lambda f, p: turnhead(both(a, (.34, -.16, -.12), H_(8, 18), hand=(.8, -.5, .25))(f, p), .25 * math.sin(f * .14))); cam([(1, (.5, -3.3, 1.25), (.02, 0, 1.34), 41), (N, (.20, -2.95, 1.3), (.02, 0, 1.36), 41)], dof=2.8)
def b23(N):   # hardly any force
    gerland(N, 62, 80, near=(.6, .2, 2.2), grass=18000); a = man97('bk'); prone(a, N, lambda f: H_(1, 16)(f) * (1 - .88 * H_(16, 40)(f))); s = man97('si'); go(s, N, .70, .30, None, lambda f: PI - .25); cam([(1, (.45, -2.0, .62), (.95, .25, .42), 41), (N, (.50, -1.65, .52), (.92, .25, .40), 42)], dof=2.6)
def b24(N):   # "I went down"
    gerland(N, 100, 80, near=(0, 0, 4)); s = man97('si'); go(s, N, 0, 0, None, post=both(s, (.34, -.08, .40), H_(3, 11))); tip(s, N, -.55, .4, -PI / 2 - .25, 5, 24, -PI / 2 - .005, .075); cam([(1, (.5, -3.6, .7), (-.15, .4, .95), 36), (N, (.35, -3.7, .65), (.25, .4, .62), 36)], dof=3.)
def b25(N):   # "and the referee ..."
    gerland(N, 90, 78, near=(0, 0, 4)); r = man97('ref'); u = H_(3, 11); go(r, N, -.25, -.6, None, lambda f: PI, post=UP(r, u)); P = [dict(q) for q in go(r, N, -.25, -.6, None, lambda f: PI, post=UP(r, u))]; c = redcard(r, N, P, u); b = man97('bk'); go(b, N, .55, 1.7, None, lambda f: PI - .2, post=lambda f, p: nod(p, .25)); cam([(1, (.55, -3.4, 1.25), (-.02, .2, 1.5), 40), (N, (.35, -3.1, 1.25), (.0, .2, 1.62), 41)], dof=2.8)
def b26(N):   # four years later: the captain walks to the spot
    y02(); gerland(N, 90, 80, near=(0, PS.y - 3, 4), cheer_=1.5); a = man97('b2k'); hold = pt(a, 'R', (-.16, -.12, -.40), lambda f: 1, hand=(.3, -.6, -.8), el=(-.6, .6, -.3), n=(1, 0, 0)); P = go(a, N, .05, PS.y - 5, lambda f: f / 24 * .95, lambda f: PI, post=hold); a.curl(.5, 'R'); ballkeys(ball(), [p['finger3-1.R'] + V((-.02, 0, -.11)) for p in P], 0); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); Y = [p['root'].y for p in P]; cam([(f, (.7 - .45 * f / N, Y[f - 1] - 3.2, 1.10), (.08, Y[f - 1] + .2, 1.28), 41) for f in sorted({*range(1, N, 8), N})], dof=3.2)
def b27(N):   # the penalty
    y02(); gerland(N, 90, 80, near=(0, PS.y, 4), cheer_=.6); hit = 42; a = man97('b2k'); kickR(a, N, hit, PS, slow=.85); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); e = V((.05, GY, GZ + .75)); ballkeys(ball(), [PS if f <= hit else PS.lerp(e, min(1, (f - hit) / 11)) for f in range(1, N + 1)], .5); cam([(1, (-1.5, PS.y - 6.6, .95), (.0, PS.y + 1.0, 1.05), 40), (N, (-.9, PS.y - 4.6, .9), (.0, PS.y + 2.0, 1.1), 41)], dof=4.)
def ripple(ob, hit, f0, N):
    for o in ob[:1]:
        o.shape_key_add(name='b'); s = o.shape_key_add(name='hit')
        for i, v in enumerate(o.data.vertices): d = (v.co - hit).length; s.data[i].co = v.co + V((.02, .45, .03)) * math.exp(-(d / .60) ** 2)
        for f, x in ((f0, 0), (f0 + 5, 1), (f0 + 12, .45), (f0 + 20, .75), (N, .55)): s.value = x; s.keyframe_insert('value', frame=f)
def b28(N):   # goal
    y02(); ob = gerland(N, 90, 90, near=(0, GY - 2, 4), net=False, cheer_=2.); q = []; n_ = V((.55, GY + 1.55, GZ + .80))
    for f in range(1, N + 1): t = max(0, f - 9); q.append(V((.20, GY - 3.2, GZ + .55)).lerp(n_, f / 9) if f <= 9 else V((.55 - .004 * t, n_.y + .18 * math.sin(min(1, t / 8) * PI) - .006 * t, max(GZ + BR, n_.z - .0042 * t ** 2))))
    ballkeys(ball(), q, .4); ripple(ob, n_ + V((0, .2, 0)), 8, N); net_solid(ob); g = man97('gka'); go(g, N, -.35, GY - .5, None, post=lambda f, p: turnhead(legs(p, .2) or p, .8 * H_(6, 18)(f))); cam([(1, (1.3, GY - 5.0, .9), (.25, GY, .95), 36), (N, (1.0, GY - 4.0, .9), (.30, GY + .6, .85), 38)], dof=4.)
def b29(N):   # the villain is a hero
    y02(); gerland(N, 90, 85, near=(0, 0, 5), cheer_=2.4, flags=12); a = man97('b2k'); P = dash(a, N, .05, 0, .85, lambda f: PI, post=both(a, (.52, -.06, .30), lambda f: 1, hand=(.9, -.1, .5))); Y = [p['root'].y for p in P]
    for w, x, y, k in (('r2', -1.5, -.9, .9), ('r3', 1.7, -1.4, .9)): b = man97(w); dash(b, N, x, y, k, lambda f, x=x: PI + .12 * x, post=both(b, (.20, -.10, .48), lambda f: 1))
    cam([(f, (.5 - .4 * f / N, Y[f - 1] - 4.5, .95), (.05, Y[f - 1], 1.38), 38) for f in sorted({*range(1, N, 6), N})], dof=4.2)
def y94(): era('ads94', ('USA 94', 'PASADENA', 'BRAZIL v ITALY', '17 JULY 1994', 'THE FINAL', 'USA 94'), 'ita', 'bra')
def day():
    """Californian afternoon instead of floodlights"""
    for o in list(bpy.data.objects):
        if o.get('halo') or o.name.split('.')[0] in ('mast', 'rk', 'rack', 'lm', 'flood'): bpy.data.objects.remove(o)
    w = bpy.context.scene.world; g = next(n for n in w.node_tree.nodes if n.type == 'VALTORGB'); g.color_ramp.elements[0].color = (.50, .66, .88, 1); g.color_ramp.elements[1].color = (.10, .26, .66, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85
    s = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))); s.data.energy = 4.6; s.data.angle = .01; s.data.color = (1, .94, .82); s.rotation_euler = V((-.55, -.45, .9)).to_track_quat('Z', 'Y').to_euler()
def baggio():
    a = man97('ba'); c_ = CS.headbox(a) if hasattr(CS, 'headbox') else None; return a
def b30(N):   # PUSH: 1994, Baggio
    y94(); gerland(N, 90, 80, near=(0, PS.y - 3, 4)); day(); a = baggio(); P = go(a, N, .03, PS.y - 3.6, lambda f: f / 24 * .35, lambda f: PI, post=hips(a)); Y = [p['root'].y for p in P]; ballkeys(ball(), [PS] * N, 0); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); cam([(1, (.65, Y[0] - 3.0, 1.10), (.05, Y[0], 1.28), 42), (N, (.30, Y[-1] - 2.7, 1.2), (.05, Y[-1], 1.34), 43)], dof=3.)
OVER = lambda u: PS.lerp(V((-.9, GY, GZ + 3.7)), u) + V((0, 0, .25 * math.sin(PI * min(1, u)) + 7.5 * max(0, u - .8) ** 1.5))
def b31(N):   # one penalty
    y94(); gerland(N, 90, 80, near=(0, PS.y, 4)); day(); hit = 24; a = baggio(); kickR(a, N, hit, PS, slow=.9); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); ballkeys(ball(), [PS if f <= hit else OVER((f - hit) / 13) for f in range(1, N + 1)], .4); cam([(1, (1.4, PS.y - 5.6, .95), (.0, PS.y + .6, 1.05), 40), (N, (1.1, PS.y - 4.8, .9), (.0, PS.y + 1.2, 1.2), 40)], dof=4.)
def b32(N):   # over the bar, into the sky
    y94(); gerland(N, 90, 95, near=(0, PS.y + 2, 4)); day(); q = [OVER(.12 + f / 36) for f in range(1, N + 1)]; o = ball(); ballkeys(o, q, .3); [(setattr(o, 'scale', (1.5 + 2.5 * H_(25, 72)(f),) * 3), o.keyframe_insert('scale', frame=f)) for f in range(1, N + 1, 6)]; g = man97('gka'); dive(g, N, 8, 26, 1.5, 1); K_ = [(f, (.55, PS.y - 1.6 - .5 * f / N, .85), tuple(V((0, GY, 1.4)).lerp(q[f - 1], .25 + .72 * H_(6, 30)(f))), 36 + 6 * f / N) for f in sorted({*range(1, N, 4), N})]; cam(K_, dof=8.)
def cv(N):   # the cover
    gerland(N, 90, 80, near=(0, 0, 4)); b = man97('bk'); go(b, N, .22, -.3, None, lambda f: PI + .05); r = man97('ref'); u = lambda f: 1; P = go(r, N, -.42, 1.0, None, lambda f: .25, post=UP(r, u)); redcard(r, N, P, u); cam([(1, (.15, -3.3, 1.05), (-.02, .2, 1.50), 42), (N, (.15, -3.3, 1.05), (-.02, .2, 1.50), 42)], dof=3.4)
if __name__ == '__main__': main(T, globals())

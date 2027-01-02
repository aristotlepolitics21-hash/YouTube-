"""Pasadena 1994, Bordeaux 1998, Johannesburg 2010, on the kit of the Beckham short. Made-up people, seen from behind.   python bagshots.py <g01..g30|cv>"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../beckham-cg/src'))
import becshots as BK
from becshots import *
from bagtable import SHOTS as T
def y98(): era('ads98b', ('BORDEAUX 1998', 'ITALY v CHILE', '11 JUNE 1998', 'FRANCE 98', 'BORDEAUX 1998', 'WORLD CUP'), 'ita', 'fra')
def ysf(): era('ads94s', ('USA 94', 'SEMI-FINAL', 'ITALY v BULGARIA', '13 JULY 1994', 'NEW JERSEY', 'USA 94'), 'ita', 'ita')
def y10(): era('ads10', ('SOUTH AFRICA 2010', 'URUGUAY v GHANA', '2 JULY 2010', 'JOHANNESBURG', 'QUARTER-FINAL', 'WORLD CUP'), 'arg', 'arg')
UR = lin(96, 168, 222); BLK = (.014,) * 3
KIT.update(gkt=(lin(24, 84, 66), lin(230, 190, 30), BLK, BLK, None, W_), uru=(UR, W_, BLK, BLK, None, BLK), gha=(W_, lin(200, 30, 40), W_, W_, None, BLK))
CAST.update(ta=('gkt', 1, 'TAFFAREL', 'ycm', CAU, 'short02', (.5, .33, .2), dict(age=.48, height=.56)), ba8=('ita', 18, 'BAGGIO', 'ycm', CAU, 'short02', (.16, .11, .08), dict(age=.52, height=.5)), i6=('ita', 6, None, 'mcm', CAU, 'short02', (.3, .2, .12), dict(age=.56)), i2=('ita', 17, None, 'ycm', CAU, 'short04', BLU, dict(age=.5)), i3=('ita', 11, None, 'mcm', CAU, 'short02', BLU, dict(age=.5)),
    z1=('bra', 11, None, 'yaf', MIX, 'short01', (.05,) * 3, dict(age=.46, height=.42)), z2=('bra', 7, None, 'ycm', MIX, 'short04', (.06,) * 3, dict(age=.48)), z3=('bra', 8, None, 'ycm', CAU, 'short01', (.10, .07, .05), dict(age=.5)), z4=('bra', 5, None, 'maf', AFR, 'short01', (.05,) * 3, dict(age=.5)),
    u9=('uru', 9, None, 'ycm', CAU, 'short02', BLU, dict(age=.45)), u2=('uru', 10, None, 'ycm', CAU, 'short04', (1.6, 1.1, .6), dict(age=.48)), u3=('uru', 7, None, 'mcm', CAU, 'short01', BLU, dict(age=.5)), h1=('gha', 3, None, 'maf', AFR, 'short01', (.05,) * 3, dict(age=.46)))
def baggio():
    """number 10 with the short tied tail of 1994"""
    a = man97('ba'); c, rx, ry, h = CS.headbox(a) if hasattr(CS, 'headbox') else headbox(a); H_m = mat('tail', (.022, .014, .009), .55, bump=(260, .5)); n, k = 14, 16; vs, fs = [], []
    for j in range(k + 1):
        u = j / k; r = .019 * (1 - .15 * u) * (1 + .35 * math.sin(min(1, u * 1.6) * PI)) * (1 - max(0, u - .7) / .3 * .85); y = c.y + ry - .004 + .034 * math.sin(min(1, u * 2.2) * PI / 2) - .012 * u; z = c.z - .022 - .185 * u
        for i in range(n): w = 2 * PI * i / n; q = 1 + .12 * math.sin(w * 5 + u * 3); vs.append((c.x + r * q * math.cos(w) + .004 * math.sin(u * 5), y + r * q * .8 * math.sin(w), z))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]; attach(mesh('tail', vs, fs, H_m, True), a, 'head')
    b = lathe('tie', [(0, -.006), (.022, -.006), (.022, .006), (0, .006)], mat('tie', (.02, .03, .10), .6), 16); b.location = (c.x, c.y + ry + .010, c.z - .030); bpy.context.view_layer.update(); attach(b, a, 'head'); return a
def taf(N, x=0, post=None): g = man97('ta'); go(g, N, x, GY - .6, None, post=post or ready(g)); return g
def sad(a, k=.55): return lambda f, p: nod(hips(a)(f, p), k)
def tube(pts, r, m, name='arrow'):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(pts)]; c.materials.append(m); o = link(bpy.data.objects.new(name, c)); o.visible_shadow = False; return o
def grow(o, f0, f1):
    c = o.data
    for f, v in ((f0, 0.), (f1, 1.)): c.bevel_factor_end = v; c.keyframe_insert('bevel_factor_end', frame=f)
def ring(p, r, m, f0=1):
    o = tube([(p[0] + r * math.cos(2 * PI * i / 40), p[1], p[2] + r * math.sin(2 * PI * i / 40)) for i in range(41)], .028, m, 'ring')
    if f0 > 1: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=f)) for f, h in ((f0 - 1, True), (f0, False))]
    return o
GOLD = lambda: em('gold', (1, .50, .03), 3.2); MID = V((0, GY, GZ + 1.15))
def slowdive(g, N, f0, f1, x1, sg=1): dive(g, N, f0, f1, x1, sg)
def fin_(near, span=80, **k): gerland(N_[0], 90, span, near=near, **k); day()
N_ = [0]
def park(N, near=(0, 0, 4), look=90, span=80, y=y94, lit=False, **k): y(); ob = gerland(N, look, span, near=near, **k); day() if not lit else None; return ob
# ------------------------------------------------------------------ shots
def g01(N):   # TEASE: the last kick of the final
    park(N, (0, PS.y, 4)); hit = 40; a = baggio(); kickR(a, N, hit, PS, slow=.9); taf(N); ballkeys(ball(), [PS if f <= hit else OVER((f - hit) / 13) for f in range(1, N + 1)], .4); cam([(1, (1.1, PS.y - 7.4, 1.25), (-.25, PS.y - 1.0, 1.15), 40), (N, (.8, PS.y - 5.6, 1.0), (-.1, PS.y + 1, 1.15), 40)], dof=5.)
def g03(N):   # he stands there, head down
    park(N, (0, PS.y, 4)); a = baggio(); go(a, N, .03, PS.y - .8, None, lambda f: PI, post=sad(a)); cam([(1, (.75, PS.y - 4.3, .85), (.04, PS.y - .5, 1.22), 41), (N, (.15, PS.y - 3.6, 1.15), (.04, PS.y - .5, 1.28), 43)], dof=3.)
def g05(N):   # the Rose Bowl from the air
    park(N, (0, 0, 4), span=170, grass=0, flags=14)
    for i, (w, x, y, yw) in enumerate((('i6', -3, 6, 0), ('z1', 2, 15, 1), ('z3', -9, -3, .5), ('i2', -1, 8, 2), ('z2', 7, 3, 3), ('i3', 5, -9, 2.4), ('ref', 1.5, 2, .5), ('ta', 0, GY - 1, 0))): a = man97(w); place(a, x, y, yaw=yw); act(a, N, '113_21', 1 + .9 * i, speed=.5)
    cam([(1, (12, -42, 22), (0, 4, 3.0), 28), (N, (2, -35, 13), (0, 8, 4.5), 30)], dof=16)
def g06(N):   # Brazil and Italy
    park(N, (0, 0, 3), span=70, grass=0); L9._wv('bra', 2.3, N, (-1.62, 4.2, GZ + 3.75), 0, .11, .30); L9._wv('ita', 2.3, N, (-.62, 5.4, GZ + 1.75), 0, .11, .27); [setattr(lathe('pole', [(0, 0), (.035, 0), (.03, z), (0, z)], mat('pole', (.7, .7, .72), .3, .9), 16), 'location', (x, y, GZ)) for x, y, z in ((-1.65, 4.2, 4.7), (-.65, 5.4, 2.7))]
    cam([(1, (.4, -1.6, 1.3), (-.15, 5, 3.05), 44), (N, (-.35, -.9, 1.5), (-.05, 5, 3.10), 44)], dof=1.8)
def g07(N):   # he carried Italy here
    park(N, (0, 0, 5), span=85, cheer_=2., flags=12); a = baggio(); P = dash(a, N, .05, 0, .85, lambda f: PI, post=both(a, (.50, -.06, .32), lambda f: 1, hand=(.9, -.1, .5))); Y = [p['root'].y for p in P]
    for w, x, y, k in (('i2', -1.5, -.3, .88), ('i3', 1.55, -.7, .88)): b = man97(w); dash(b, N, x, y, k, lambda f, x=x: PI + .10 * x, post=both(b, (.20, -.10, .48), lambda f: 1))
    cam([(f, (.5 - .4 * f / N, Y[f - 1] - 4.4, 1.0), (.05, Y[f - 1], 1.34), 38) for f in sorted({*range(1, N, 6), N})], dof=4.2)
def g08(N):   # five goals in three knock-out matches
    park(N, (0, 0, 3), span=70, grass=0); board(N, (('NIGERIA', -1.6, 11.0, 1.25, 'w', 1), ('2', 4.3, 11.0, 1.6, 'y', 6), ('SPAIN', -1.6, 8.2, 1.25, 'w', 1), ('1', 4.3, 8.2, 1.6, 'y', 14), ('BULGARIA', -1.6, 5.4, 1.25, 'w', 1), ('2', 4.3, 5.4, 1.6, 'y', 22))); cam([(1, (3.0, -3.5, 2.2), (.4, 27, 7.8), 40), (N, (.8, -1.2, 2.0), (.1, 27, 8.0), 41)], dof=8)
def g09(N):   # the thigh, in the semi-final
    park(N, (0, 0, 4), y=ysf); a = baggio(); hold = pt(a, 'R', (.03, -.06, -.60), H_(2, 12), hand=(.1, -.35, -1), el=(-.7, .8, 0), n=(1, 0, 0))
    def post(f, p): u = H_(2, 14)(f); return nod(hold(f, lean(legs(p, .45 * u) or p, -.02 + .55 * u)), .20 * u)
    P = go(a, N, .05, 0, lambda f: f / 24 * .45, lambda f: 2.1, w=lambda f: 1 - .9 * H_(4, 20)(f), post=post); others(N, ('i2', -2.6, 7, .4)); cam([(1, (.1, -3.8, 1.05), (.15, 0, 1.10), 40), (N, (.65, -3.1, .95), (.72, .1, 1.05), 41)], dof=3.)
def g10(N):   # nil-nil
    park(N, (0, 0, 3), span=70, grass=0); board(N, (('BRAZIL', 0, 11.0, 1.6, 'w', 1), ('0 - 0', 0, 7.9, 3.4, 'y', 8), ('ITALY', 0, 5.1, 1.6, 'b', 1))); cam([(1, (-3.0, -3.5, 2.2), (-.4, 27, 7.8), 40), (N, (-.8, -1.2, 2.0), (-.1, 27, 8.0), 41)], dof=8)
def g11(N):   # two Italians miss
    park(N, (0, PS.y, 4)); hit = 12; a = man97('i6'); kickR(a, N, hit, PS, slow=.9, post=lambda f, p: nod(both(a, (.06, -.10, .30), H_(28, 38), hand=(-.2, .1, 1))(f, p), .3 * H_(26, 36)(f))); g = man97('ta'); dive(g, N, hit + 2, hit + 16, 1.5, -1); e = lambda u: PS.lerp(V((1.5, GY, GZ + 3.5)), u) + V((0, 0, .3 * math.sin(PI * min(1, u)) + 4 * max(0, u - .9) ** 1.4)); ballkeys(ball(), [PS if f <= hit else e((f - hit) / 13) for f in range(1, N + 1)], .4)
    cam([(1, (-1.5, PS.y - 5.6, 1.1), (.15, PS.y + 1.2, 1.25), 38), (N, (-1.1, PS.y - 5.0, 1.0), (.25, PS.y + 2.2, 1.45), 37)], dof=5.)
def g12(N):   # Baggio walks up
    park(N, (0, PS.y - 3, 4)); a = baggio(); P = go(a, N, .03, PS.y - 4.6, lambda f: f / 24 * .8, lambda f: PI); Y = [p['root'].y for p in P]; ballkeys(ball(), [PS + V((.28, 0, 0))] * N, 0); taf(N); cam([(f, (.75 - .5 * f / N, Y[f - 1] - 3.1, 1.08), (.07, Y[f - 1] + .2, 1.27), 41) for f in sorted({*range(1, N, 8), N})], dof=3.2)
def g13(N):   # the shot
    park(N, (0, PS.y, 3), grass=16000); hit = 15; a = baggio(); kickR(a, N, hit, PS, slow=.75); g = man97('ta'); dive(g, N, hit - 1, hit + 15, 1.5, 1); ballkeys(ball(), [PS if f <= hit else OVER((f - hit) / 17) for f in range(1, N + 1)], .35); cam([(1, (-1.5, PS.y - 3.6, .50), (-.1, PS.y + .6, .95), 36), (N, (-1.3, PS.y - 3.4, .45), (-.15, PS.y + 1.8, 1.55), 35)], dof=3.4)
def g14(N):   # over the bar, from behind the goal
    park(N, (0, GY - 3, 4), look=270); a = baggio(); go(a, N, .1, PS.y - .6, None); g = man97('ta'); dive(g, N, 1, 14, 1.5, 1); q = [OVER(.40 + f / 40) for f in range(1, N + 1)]; o = ball(); o.scale = (1.5,) * 3; ballkeys(o, q, .35); cam([(1, (.9, GY + 5.4, .9), (-.1, GY, 1.7), 33), (N, (.8, GY + 5.2, .9), (-.35, GY, 3.3), 31)], dof=7.)
def g15(N):   # Brazil, champions
    park(N, (0, 0, 5), span=85, cheer_=2.4, flags=14); Y = None
    for i, (w, x, y, k) in enumerate((('z1', -.15, 0, .95), ('z3', -1.35, -.7, .92), ('z2', 1.05, -.4, .97), ('z4', .5, 1.6, .93))):
        b = man97(w); P = dash(b, N, x, y, k, lambda f, x=x: PI + .05 * x, post=both(b, ((.20, -.10, .48), (.48, -.06, .36))[i % 2], lambda f: 1, hand=((0, -.2, 1), (.8, -.1, .6))[i % 2])); Y = Y or [p['root'].y for p in P]
    cam([(f, (.5 - .6 * f / N, Y[f - 1] - 4.9, .95), (.0, Y[f - 1], 1.34), 37) for f in sorted({*range(1, N, 6), N})], dof=4.6)
def g16(N):   # RE-HOOK: what was the plan?
    park(N, (0, PS.y, 4)); a = baggio(); go(a, N, .03, PS.y - .8, None, lambda f: PI - .5, post=sad(a, .45)); cam([(1, (.25, PS.y - 3.0, 1.25), (.05, PS.y - .7, 1.42), 44), (N, (-.25, PS.y - 2.3, 1.35), (.05, PS.y - .75, 1.50), 46)], dof=2.6)
def g17(N):   # ANSWER: this keeper always dives
    park(N, (0, GY - 2, 4)); g = man97('ta'); m = N // 2; go(g, N, 0, GY - .6, None, post=lambda f, p: both(g, (.18, -.30, .42), lambda f: max(H_(8, 16)(f) * (1 - H_(m - 4, m - 1)(f)), H_(m + 7, m + 15)(f)))(f, both(g, (.22, -.32, -.18), lambda f: 1, hand=(0, -1, .3))(f, legs(p, .25) or p)))
    for f in range(1, N + 1):
        s, h = (-1, f - 9) if f < m else (1, f - m - 8); u = min(1, max(0, h / 15)); e = 1 - (1 - u) ** 2; setarm(g, f, (s * .55 * e, GY - .6, GZ + .33 * math.sin(PI * min(1, u * 1.05)) + .12 * u), (0, s * 1.35 * e, 0))
    cam([(1, (.5, GY - 10.6, 1.15), (0, GY, 1.25), 36), (N, (-.3, GY - 9.6, 1.05), (.05, GY, 1.2), 36)], dof=6.)
def plan(f0, f1):
    o = tube([PS.lerp(MID, u) + V((0, 0, .35 * math.sin(PI * u))) for u in [i / 30 for i in range(31)]], .045, GOLD()); grow(o, f0, f1); ring(MID, .42, GOLD(), f1 - 1); ring(MID, .16, GOLD(), f1)
def g18(N):   # so: straight down the middle
    park(N, (0, PS.y + 2, 4)); a = baggio(); go(a, N, -.75, PS.y - 2.2, None, lambda f: PI - .2); ballkeys(ball(), [PS] * N, 0); taf(N); plan(3, 15); cam([(1, (.55, PS.y - 5.4, 1.75), (-.05, PS.y + 3, 1.15), 37), (N, (.35, PS.y - 4.9, 1.7), (-.02, PS.y + 3, 1.15), 38)], dof=6.)
def g19(N):   # and he did dive
    park(N, (.5, GY - 2, 4)); g = man97('ta'); dive(g, N, 7, 30, .7, 1, .62); cam([(1, (-.3, GY - 7.4, .95), (.35, GY, 1.1), 36), (N, (.3, GY - 7.0, .85), (1.25, GY, .95), 36)], dof=4.6)
def g20(N):   # the middle was empty
    park(N, (0, GY - 2, 4)); g = man97('ta'); dive(g, N, -30, -10, .95, 1); ring(MID, .55, GOLD(), 4); ring(MID, .20, GOLD(), 8); cam([(1, (0, GY - 10.4, 1.3), (.95, GY, 1.2), 36), (N, (0, GY - 9.2, 1.2), (.85, GY, 1.15), 36)], dof=6.)
def g21(N):   # but the ball went three metres up
    park(N, (0, PS.y + 2, 4)); E3 = MID + V((0, 0, 3.)); up_ = lambda u: PS.lerp(E3, u) + V((0, 0, .45 * math.sin(PI * min(1, u)))); q = [up_(min(1.25, f / 24)) for f in range(1, N + 1)]; o = ball(); o.scale = (1.7,) * 3; ballkeys(o, q, .3); RD = em('tr', (1, .06, .02), 2.8); t_ = tube([up_(i / 40) for i in range(41)], .035, RD, 'path'); grow(t_, 1, 24); ring(MID, .42, GOLD()); v_ = tube([MID + V((0, 0, .5 + 2.5 * i / 10)) for i in range(11)], .05, GOLD()); grow(v_, 22, 32); g = man97('ta'); dive(g, N, -5, 12, .9, 1)
    cam([(1, (.75, PS.y - 4.6, 1.5), (-.05, PS.y + 3, 1.3), 36), (26, (.6, PS.y - 4.2, 1.4), (.05, GY, 2.5), 34), (N, (.45, PS.y - 3.8, 1.4), (.05, GY, 2.6), 35)], dof=7.)
def g22(N):   # "I don't know how"
    park(N, (0, PS.y, 4)); a = baggio(); go(a, N, .03, PS.y - .8, None, lambda f: PI, post=lambda f, p: turnhead(nod(both(a, (.34, -.14, -.16), H_(20, 32), hand=(.8, -.5, .25))(f, p), .35 - .25 * H_(20, 34)(f)), .22 * math.sin(max(0, f - 26) * .30))); cam([(1, (-.55, PS.y - 3.7, 1.15), (.04, PS.y - .6, 1.28), 41), (N, (-.15, PS.y - 3.2, 1.2), (.04, PS.y - .6, 1.33), 41)], dof=2.9)
def g23(N):   # even if it had gone in
    ob = park(N, (0, PS.y + 3, 4), net=False, cheer_=1.6); hit = 9; a = baggio(); kickR(a, N, hit, PS, slow=.9); g = man97('ta'); dive(g, N, hit, hit + 14, 1.5, 1); e = V((0, GY + 1.5, GZ + 1.05)); q = [PS if f <= hit else PS.lerp(e, (f - hit) / 14) if f <= hit + 14 else V((0, e.y - .01 * (f - hit - 14), max(GZ + BR, e.z - .0045 * (f - hit - 14) ** 2))) for f in range(1, N + 1)]; ballkeys(ball(), q, .4); ripple(ob, e + V((0, .2, 0)), hit + 13, N); net_solid(ob); cam([(1, (1.6, PS.y - 5.2, 1.5), (.0, PS.y + 2, 1.15), 38), (10, (1.5, PS.y - 4.9, 1.45), (.0, PS.y + 2.3, 1.15), 38), (30, (.7, PS.y + 2.2, 1.25), (.05, GY, 1.1), 37), (N, (.6, PS.y + 2.8, 1.2), (.05, GY, 1.05), 37)], dof=6.)
def g24(N):   # Brazil still had one kick left
    park(N, (0, PS.y, 4)); a = man97('z2'); go(a, N, .55, PS.y - 1.7, lambda f: f / 24 * .18, lambda f: PI - .15, post=hips(a)); ballkeys(ball(), [PS + V((-.25, 0, 0))] * N, 0); g = man97('gka'); go(g, N, -.3, GY - .6, None, post=ready(g)); cam([(1, (-.7, PS.y - 5.6, .60), (.20, PS.y, 1.08), 38), (N, (-.3, PS.y - 5.0, .55), (.26, PS.y, 1.06), 38)], dof=4.)
def g25(N):   # four years later
    park(N, (0, PS.y - 3, 4), y=y98); a = man97('ba8'); P = go(a, N, .05, PS.y - 4.4, lambda f: f / 24 * .8, lambda f: PI, post=hips(a, lambda f: 0)); Y = [p['root'].y for p in P]; ballkeys(ball(), [PS + V((-.25, 0, 0))] * N, 0); g = man97('gka'); go(g, N, 0, GY - .6, None, post=ready(g)); cam([(f, (-.7 + .4 * f / N, Y[f - 1] - 3.1, 1.10), (.03, Y[f - 1] + .2, 1.28), 41) for f in sorted({*range(1, N, 8), N})], dof=3.2)
def g26(N):   # a penalty again
    park(N, (0, PS.y, 4), y=y98); hit = 34; a = man97('ba8'); kickR(a, N, hit, PS, slow=.9); g = man97('gka'); dive(g, N, hit + 1, hit + 14, 1.4, -1); e = V((1.9, GY + .6, GZ + .5)); ballkeys(ball(), [PS if f <= hit else PS.lerp(e, min(1, (f - hit) / 13)) for f in range(1, N + 1)], .45); cam([(1, (-1.5, PS.y - 6.4, 1.0), (.0, PS.y + .8, 1.08), 39), (N, (-1.0, PS.y - 4.8, .95), (.15, PS.y + 2, 1.1), 40)], dof=4.5)
def g27(N):   # goal
    ob = park(N, (1, GY - 2, 4), y=y98, span=90, net=False, cheer_=2.2); q = []; n_ = V((1.75, GY + 1.5, GZ + .62))
    for f in range(1, N + 1): t = max(0, f - 7); q.append(V((1.0, GY - 3.6, GZ + .4)).lerp(n_, f / 7) if f <= 7 else V((1.75 - .004 * t, n_.y + .18 * math.sin(min(1, t / 8) * PI) - .006 * t, max(GZ + BR, n_.z - .0042 * t ** 2))))
    ballkeys(ball(), q, .4); ripple(ob, n_ + V((0, .2, 0)), 6, N); net_solid(ob); g = man97('gka'); dive(g, N, -14, 3, .5, -1); cam([(1, (.0, GY - 9.0, 1.0), (.25, GY, 1.05), 36), (N, (.3, GY - 7.8, .95), (.45, GY + .6, 1.0), 36)], dof=5.)
LINE10 = GY - .25
def g28(N):   # PUSH: 2010, a hand on the line (seen from behind the goal)
    park(N, (0, GY - 2, 4), look=270, y=y10, lit=True); a = man97('u9'); h = 15; up = both(a, (.13, -.24, .50), lambda f: H_(h - 8, h - 1)(f) * (1 - .6 * H_(h + 7, h + 16)(f)), hand=(0, .1, 1)); P = go(a, N, .1, LINE10, None, post=lambda f, p: up(f, legs(p, .2) or p)); c = (P[h - 1]['finger3-1.L'] + P[h - 1]['finger3-1.R']) / 2 + V((0, -.16, .03)); s = V((-.8, PS.y + 4.6, GZ + 1.1)); ballkeys(ball(), [s.lerp(c, f / h) if f <= h else c + V((-.9, -3.4, 1.2)) * ((f - h) / 24) - V((0, 0, 4.9 * ((f - h) / 24) ** 2)) for f in range(1, N + 1)], .5)
    for w, x, y, yw in (('h1', -1.5, GY - 4.2, PI), ('u3', 1.7, GY - 2.2, 0)): b = man97(w); go(b, N, x, y, None, lambda f, yw=yw: yw)
    cam([(1, (.75, GY + 4.6, 1.15), (.08, GY - .5, 1.35), 38), (N, (.45, GY + 3.9, 1.2), (.08, GY - .5, 1.42), 38)], dof=5.)
def g29(N):   # and a hero
    park(N, (0, 0, 5), span=85, y=y10, lit=True, cheer_=2.4, flags=0); Y = None
    for i, (w, x, y, k) in enumerate((('u9', .05, 0, .9), ('u2', -1.35, -.5, .9), ('u3', 1.35, -.7, .9))): b = man97(w); P = dash(b, N, x, y, k, lambda f, x=x: PI + .08 * x, post=both(b, (.20, -.10, .48), lambda f: 1)); Y = Y or [p['root'].y for p in P]
    cam([(f, (.45 - .4 * f / N, Y[f - 1] - 4.5, .95), (.05, Y[f - 1], 1.36), 38) for f in sorted({*range(1, N, 6), N})], dof=4.2)
def g30(N):   # how? next video
    park(N, (0, 0, 4), y=y10, lit=True, cheer_=1.6, flags=0); a = man97('u9'); go(a, N, .03, 0, None, lambda f: PI, post=both(a, (.30, -.08, .50), H_(3, 14), hand=(.3, 0, 1))); cam([(1, (-.5, -3.9, .75), (.03, 0, 1.38), 40), (N, (.15, -3.1, .95), (.03, 0, 1.52), 40)], dof=3.)
def cv(N):   # the cover
    park(N, (0, PS.y, 4)); a = baggio(); go(a, N, .25, PS.y - .9, None, lambda f: PI, post=sad(a, .35)); g = man97('ta'); dive(g, N, -30, -10, 1.6, 1); o = ball(); o.scale = (2.2,) * 3; ballkeys(o, [V((-.95, GY - 3, GZ + 3.45))] * N, 0); cam([(1, (.05, PS.y - 4.6, 1.0), (-.03, PS.y, 1.60), 38), (N, (.05, PS.y - 4.6, 1.0), (-.03, PS.y, 1.60), 38)], dof=8.)
if __name__ == '__main__': main(T, globals())

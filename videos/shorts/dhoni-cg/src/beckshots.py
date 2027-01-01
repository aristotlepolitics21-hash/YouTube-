"""The closing push: Saint-Etienne, 30 June 1998, on the football kit of the Roberto Carlos short.   python beckshots.py <f28..f31>"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../carlos-cg/src'))
import lyon97 as L9
from lyon97 import *
from fintable import SHOTS as T
D7.BOARDS = ('ads98', ('FRANCE 98', 'SAINT-ETIENNE', 'ENGLAND v ARGENTINA', '30 JUNE 1998', 'LAST SIXTEEN', 'FRANCE 98')); NAV = lin(16, 24, 62); D7.waving = lambda k, *a, **q: L9._wv({'ind': 'arg'}.get(k, k), *a, **q)
KIT.update(eng=((.78, .78, .76), NAV, NAV, (.78, .78, .76), NAV, NAV), arg=(lin(22, 32, 78), (.8,) * 3, (.014,) * 3, (.014,) * 3, None, (.85,) * 3))
CAST.update(bk=('eng', 7, 'BECKHAM', 'ycm', CAU, 'short04', (1.9, 1.35, .75), dict(age=.43, height=.54)), e2=('eng', 9, None, 'ycm', CAU, 'short02', (.3, .2, .12), dict(age=.48)), e3=('eng', 4, None, 'mcm', CAU, 'short01', (.15, .1, .07), dict(age=.5)), si=('arg', 8, None, 'mcm', CAU, 'short02', (.06, .05, .04), dict(age=.5)), a2=('arg', 11, None, 'ycm', CAU, 'short04', (.06, .05, .04), dict(age=.48)))
H_ = lambda a, b: (lambda f: smooth((f - a) / max(1, b - a)))
def pt(a, side, to, w, hand=(0, -1, .1), el=None, n=(0, 0, 1)):
    def g(f, p): W, P = a.fk(*p); s = 1 if side == 'L' else -1; return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to), elbow=V(el or (s * .8, .3, -.6)), hand=(V(hand).normalized(), V(n)), w=w(f))
    return g
def others(N, *w):
    for i, (k, x, y, yw) in enumerate(w): a = man97(k); place(a, x, y, yaw=yw); act(a, N, '113_21', 1 + 1.4 * i, speed=.5)
def f28(N):   # Saint-Etienne, 1998: Beckham, number 7
    gerland(N, 90, 78, near=(0, 0, 4)); a = man97('bk'); P = dash(a, N, .1, 0, .62, lambda f: PI); Y = [p['root'].y for p in P]; others(N, ('a2', -3.5, 9, .3), ('e2', 4, 11, -.3)); cam([(f, (.6 - .5 * f / N, Y[f - 1] - 3.3 + .5 * f / N, 1.15), (.08, Y[f - 1], 1.28), 40) for f in sorted({*range(1, N, 7), N})], dof=3.)
def f29(N):   # lying on the grass, he flicks out a leg
    gerland(N, 90, 78, near=(0, 0, 3)); a = man97('bk'); k = lambda f: H_(3, 11)(f) * (1 - .88 * H_(13, 17)(f))      # the knee bends, then the heel whips out
    def flick(f, p):
        for b, w in (('lowerleg01.R', .75), ('lowerleg02.R', .75)): p[0][b] = Q((1, 0, 0), w * k(f)) @ p[0][b]
        return nod(p, -.35)
    go(a, N, 0, 0, None, lambda f: 0, post=flick); 
    for f in range(1, N + 1): a.arm.location = (.95, .25, GZ + .13); a.arm.rotation_euler = (PI / 2 - .03, 0, PI / 2 + .10); a.arm.keyframe_insert('location', frame=f); a.arm.keyframe_insert('rotation_euler', frame=f)
    s = man97('si'); go(s, N, .70, .30, None, lambda f: PI - .25, post=lambda f, p: lean(p, -.16 * H_(17, 23)(f) * (1 - .5 * H_(28, 38)(f)))); r = man97('ref'); go(r, N, 2.6, 5.4, lambda f: f / 24 * .5, lambda f: .5)
    cam([(1, (1.5, -4.0, 1.05), (1.25, .25, .72), 37), (N, (1.15, -3.5, .90), (1.15, .25, .74), 38)], dof=3.)
def f30(N):   # red card
    gerland(N, 90, 78, near=(0, 0, 4)); a = man97('bk'); go(a, N, .42, -.6, None, lambda f: PI + .25, post=lambda f, p: nod(p, .22 * H_(20, 36)(f))); r = man97('ref'); u = H_(6, 17); P = go(r, N, -.42, 1.1, None, lambda f: .28, post=pt(r, 'R', (-.05, -.16, .58), u, hand=(0, -.15, 1), el=(-1, -.1, .2), n=(0, -1, 0))); r.curl(.9, 'R')
    c = box('card', (0, 0, 0), (.085, .004, .120), em('redc', (.85, .008, .012), .55), .002)
    for f, p in enumerate(P, 1): c.location = p['finger3-1.R'] + V((0, -.02, .085 * u(f) - .03)); c.keyframe_insert('location', frame=f)
    linear(c); others(N, ('a2', 2.6, 5.5, -.3), ('e3', -2.8, 4.4, .5)); cam([(1, (.85, -3.5, 1.35), (.0, .4, 1.55), 40), (N, (.62, -2.9, 1.30), (-.05, .4, 1.68), 42)], dof=2.8)
def f31(N):   # he walks off alone
    gerland(N, 90, 85, near=(0, 0, 4), key=.85); a = man97('bk'); P = go(a, N, .05, 0, lambda f: f / 24 * .85, lambda f: PI, post=lambda f, p: nod(p, .34)); Y = [sum(P[max(0, min(N - 1, i + j))]['root'].y for j in range(-5, 6)) / 11 for i in range(N)]; cam([(f, (.35 - .3 * f / N, Y[0] - 3.0 + .35 * (Y[f - 1] - Y[0]), 1.0 - .1 * f / N), (.05, Y[f - 1], 1.35 + .15 * f / N), 40) for f in sorted({*range(1, N, 10), N})], dof=3.4)
if __name__ == '__main__': main(T, globals())

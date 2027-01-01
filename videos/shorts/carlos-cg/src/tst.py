from lyon97 import *
T = dict(t1=(0, 60), t2=(0, 40), t3=(0, 40), t4=(0, 30))
def t1(N): gerland(N, 90, 80, near=(KX, KY, 3)); a = man97('rc'); P = kickL(a, N, 30, (KX, KY, 0)); print('KICK', a.tc, a.n); ballat(N, 30); cam([(1, (1.9, KY - 4.2, 1.1), (KX, KY + .5, 1.2), 38), (N, (1.9, KY - 4.2, 1.1), (KX, KY + .5, 1.2), 38)], dof=3.)
def t2(N): gerland(N, 90, 80, near=(0, 0, 4)); wall(N); ballat(N, 1); g = man97('gk'); go(g, N, -.3, GY - .6, None, lambda f: 0); cam([(1, (-1.0, KY - 5, 2.4), (1.2, 10, 1.8), 34), (N, (-1.0, KY - 5, 2.4), (1.2, 10, 1.8), 34)], dof=8)
def t3(N): gerland(N, -90, 80, near=(0, GY - 2, 4)); g = man97('gk'); go(g, N, -.3, GY - .6, None, lambda f: 0); ballat(N, 20 - 30); wall(N); cam([(1, (2.0, GY + 4.0, 1.9), (1.2, 10, 1.3), 30), (N, (2., GY + 4.0, 1.9), (1.2, 10, 1.3), 30)], dof=6)
def t4(N): gerland(N, 90, 80, near=(0, -2, 3)); [place(man97(w), x, -2, yaw=y) or 0 for w, x, y in (('rc', -1.1, PI), ('f1', -.35, 0), ('gk', .35, PI), ('bb', 1.1, 0))]; cam([(1, (0, -6.3, 1.4), (0, -2, 1.2), 42), (N, (0, -6.3, 1.4), (0, -2, 1.2), 42)], dof=6)
if __name__ == '__main__': main(T, globals())

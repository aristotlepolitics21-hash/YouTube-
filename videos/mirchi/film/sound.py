"""Everything heard in MIRCHI, synthesised here (no samples). python sound.py out.wav"""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; rng = np.random.default_rng(5); T = 60.6; N = int(T * SR); FX = np.zeros((N, 2)); MU = np.zeros((N, 2)); pi = np.pi
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)
def nz(d): return rng.normal(0, 1, int(d * SR))
def norm(x): return x / (np.abs(x).max() + 1e-9)
def ad(d, a, k): t = tt(d); return np.minimum(1, t / a) * np.exp(-t * k)
def add(B, t, x, g=1., pan=0.):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: B[i:i + n, 0] += x[:n] * g * np.cos((pan + 1) * pi / 4) * 1.41; B[i:i + n, 1] += x[:n] * g * np.sin((pan + 1) * pi / 4) * 1.41
def fade(x, a=.02, b=.05): n = len(x); e = np.ones(n); i, j = int(a * SR), int(b * SR); e[:i] = np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j); return x * e
# --- effects
def thud(f=80, d=.16, g=.5): t = tt(d); return norm(np.sin(2 * pi * (f * .5 * t + f * .035 * (1 - np.exp(-t * 28)))) * np.exp(-t * 26) + g * bp(nz(d), 200, 1400) * np.exp(-t * 45) * .5)
def clack(f=700, d=.07): t = tt(d); return norm(sum(np.sin(2 * pi * f * k * t + k) * np.exp(-t * (60 + 25 * k)) / k for k in (1, 1.62, 2.41)) + bp(nz(d), 900, 5000) * np.exp(-t * 120) * .3)
def gallop(t0, t1, hz, beats, f, g, pan=0.):
    c = np.floor(t0 * hz) / hz
    while c < t1:
        for b, a in beats:
            q = c + b / hz + rng.normal(0, .004)
            if t0 <= q < t1: add(FX, q, thud(f * rng.uniform(.9, 1.12)), g * a * rng.uniform(.8, 1.1), pan)
        c += 1 / hz
CAMEL = [(0, 1), (.16, .7), (.42, .9), (.58, .6)]; BUCK = [(0, .9), (.13, .6), (.40, 1), (.53, .7)]
def cart(t0, t1, g=1.):
    d = t1 - t0; t = tt(d); r = bp(nz(d), 60, 420) * (1 + .5 * np.sin(2 * pi * 3.8 * t)); r = fade(norm(r), .03, .06); add(FX, t0, r, .17 * g)
    for q in np.arange(t0, t1, .085): 
        if rng.random() < .62: add(FX, q + rng.uniform(0, .04), clack(rng.uniform(260, 780)), rng.uniform(.03, .11) * g, rng.uniform(-.5, .5))
def growl(d, f=52, a=1.):
    t = tt(d); ph = 2 * pi * np.cumsum(f * (1 + .12 * np.sin(2 * pi * 2.3 * t) + .10 * bp(nz(d), None, 18) / .02 * .02) * (1 + .25 * np.sin(pi * t / d))) / SR; s = np.sign(np.sin(ph)) * .4 + np.sin(ph * .5) + (ph / pi % 2 - 1); s *= .6 + .4 * np.sin(2 * pi * 27 * t + 3 * np.sin(t * 9)); s = bp(s, 70, 700) + .7 * bp(s, 350, 900) + .35 * bp(nz(d), 250, 1300) * np.abs(np.sin(ph * .5)); return fade(norm(np.tanh(s * 1.6)), .08 * d, .3 * d) * a
def whoosh(d=.5, lo=300, hi=2500, pk=.5): t = tt(d) / d; e = np.where(t < pk, (t / pk) ** 2, ((1 - t) / (1 - pk)) ** 1.6); x = nz(d); return norm((bp(x, lo, lo * 2.5) * (1 - e) + bp(x, hi * .4, hi) * e) * e)
def boom(d=2.2): t = tt(d); return norm(np.sin(2 * pi * (38 * t + 5.5 * (1 - np.exp(-t * 16)))) * np.exp(-t * 2.6) + .55 * bp(nz(d), 60, 900) * np.exp(-t * 5) / .35 * .3 + .25 * bp(nz(d), 1500, 7000) * np.exp(-t * 2.4) * .4)
def slam(): d = .5; t = tt(d); return norm(np.sin(2 * pi * (75 * t + 2 * (1 - np.exp(-t * 40)))) * np.exp(-t * 14) + .8 * np.pad(clack(310, .2), (0, len(t) - int(.2 * SR))) + .5 * bp(nz(d), 500, 4000) * np.exp(-t * 50))
def crack(): d = .7; x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + len(c)), x[i:i + len(c)] + c * a) for q, a in ((0, 1), (.025, .7), (.06, .9), (.11, .4), (.17, .3)) for i, c in ((int(q * SR), clack(rng.uniform(500, 1500), .12)),)]; return norm(x + bp(nz(d), 800, 6000) * np.exp(-tt(d) * 22) * .4)
def creak(d=.9, f=210): t = tt(d); fr = f * (1 + .35 * np.sin(2 * pi * .7 * t) + .1 * t); ph = np.cumsum(fr) / SR; p = (ph * .22 % 1 < .12) * 1.; return fade(norm(bp(p - p.mean(), 300, 2600) + .4 * bp(np.sin(2 * pi * ph * 2), 200, 3000)), .1, .3)
def tiny_sneeze(): a = tt(.20); inh = bp(nz(.20), 1800, 5200) * (a / .2) ** 2 * .10; d = .22; t = tt(d); f = 1500 * np.exp(-t * 5) + 700; v = np.sin(2 * pi * np.cumsum(f) / SR) * np.exp(-t * 26); return norm(np.concatenate([inh, np.zeros(int(.05 * SR)), v * .8 + bp(nz(d), 2500, 9000) * np.minimum(1, t / .006) * np.exp(-t * 20) * .5]))
def big_inhale(d): t = tt(d); return norm(bp(nz(d), 350, 1500) * (t / d) ** 1.6 * (1 + .5 * np.sin(2 * pi * (9 + 7 * t) * t)) + .3 * np.sin(2 * pi * np.cumsum(85 + 70 * t / d) / SR) * (t / d) ** 2 * (1 + .6 * np.sin(2 * pi * 22 * t)))
def big_sneeze(): d = 1.5; t = tt(d); f = 150 * np.exp(-t * 3.4) + 48; ph = 2 * pi * np.cumsum(f) / SR; s = np.tanh(3 * (np.sin(ph) + .6 * np.sin(2.01 * ph) + .4 * np.sin(3.02 * ph))); return norm(s * np.exp(-t * 3.6) + 1.1 * bp(nz(d), 300, 5000) * np.minimum(1, t / .01) * np.exp(-t * 4.2) + .8 * np.pad(boom(1.5), (0, 0))[:len(t)])
def chirp(f=3300): d = .11; t = tt(d); return np.sin(2 * pi * np.cumsum(f + 1500 * np.sin(pi * t / d)) / SR + .6 * np.sin(2 * pi * f * 2 * t) * .2) * np.sin(pi * t / d) ** 1.4
def bell(f, d=2.2): t = tt(d); return sum(np.sin(2 * pi * f * k * t) * np.exp(-t * (1.6 + k * .9)) / k ** 1.3 for k in (1, 2.01, 3.03, 4.2)) * np.minimum(1, t / .004) * .5
def grunt(f=240, d=.16): t = tt(d); ph = 2 * pi * np.cumsum(f * (1 + .5 * np.sin(pi * t / d))) / SR; return norm(bp(np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph), 300, 2600) * np.sin(pi * t / d))
def bray(): d = 1.1; t = tt(d); ph = 2 * pi * np.cumsum(120 + 90 * np.sin(pi * t / d) + 9 * np.sin(2 * pi * 13 * t)) / SR; return fade(norm(np.tanh(2 * bp((ph / pi % 2) - 1, 250, 1500))), .05, .4)
# --- cue sheet
S = dict(a1=0, a2=3, a3=6, a4=9, a5=12, b1=15, b2=19, b3=22, b4=27, c1=30, c2=33, c3a=37, c3b=38.7, c4=41, d1=45, d2=47, d3=52, d4=55, ti=59)
w = bp(nz(T), 150, 700) * (1 + .5 * np.sin(2 * pi * .13 * tt(T)) + .3 * np.sin(2 * pi * .31 * tt(T))); w = norm(w); add(FX, 0, w * np.where(tt(T) > 46, 1.5, .7) * np.where(tt(T) > 59, 0, 1), .10)
cart(0, 9, 1); cart(15, 19, .9); cart(22, 45.9, .8); gallop(0, 9, 1.75, CAMEL, 72, .26); gallop(15, 19, 1.75, CAMEL, 72, .24); gallop(22, 41.8, 1.75, CAMEL, 72, .15); gallop(3, 6, 2.5, BUCK, 105, .24, .3); gallop(12, 19, 2.5, BUCK, 105, .27, -.1)
add(FX, .15, bell(1174.7, 2.4), .07); add(FX, .15, bell(1760, 2.4), .05, .3); add(FX, 1.75, whoosh(.5, 200, 1600, .9), .22); add(FX, 2.22, slam(), .85)
add(FX, 4.1, growl(1.3), .40); add(FX, 6.25, growl(1.2, 47), .42); add(FX, 7.4, growl(.8, 60), .30); add(FX, 8.05, whoosh(.55, 250, 1800, .5), .55); add(FX, 9.0, whoosh(.43, 400, 3000, .9), .35); add(FX, 9.42, boom(2.6), .95); add(FX, 9.45, bp(nz(2.2), 1500, 8000) * ad(2.2, .05, 1.8), .07)
add(FX, 10.05, whoosh(1.3, 250, 2200, .25), .45); add(FX, 11.85, thud(70, .3), .5); add(FX, 13.16, tiny_sneeze(), .55); add(FX, 14.05, whoosh(.4, 300, 1500), .18)
add(FX, 16.8, grunt(330, .14), .16); add(FX, 17.4, grunt(390, .12), .13, .2); add(FX, 19.0, whoosh(2.9, 90, 700, .55), .40); add(FX, 19.05, grunt(420, .35), .16)
add(FX, 22.42, thud(62, .4), .8); add(FX, 22.42, bp(nz(.7), 700, 5000) * ad(.7, .01, 7), .13); add(FX, 23.6, bp(nz(.45), 700, 5000) * ad(.45, .02, 9), .10)
for i in range(9): add(FX, 23.86 + i * .055, bp(nz(.05), 900, 4000) * ad(.05, .01, 60), .07)
for i in range(6): add(FX, 25.05 + i * .33, thud(190, .06), .10)
for q in (28.15, 28.42): add(FX, q, slam(), .62)
add(FX, 28.2, grunt(520, .1), .10); add(FX, 30.1, growl(2.8, 43), .62); add(FX, 30.1, creak(1.4, 120), .12)
add(FX, 33.6, growl(1.0, 58), .5); add(FX, 34.05, whoosh(.55, 200, 2200, .7), .65); add(FX, 34.52, crack(), .8); add(FX, 34.52, slam(), .5); [add(FX, 34.4 + i * .1, thud(210, .05), .10) for i in range(10)]
add(FX, 37.65, whoosh(.4, 500, 3500), .4); add(FX, 37.9, bp(nz(.8), 900, 6000) * ad(.8, .03, 5), .13); add(FX, 37.6, grunt(450, .18), .2)
add(FX, 39.5, big_inhale(1.55), .50); add(FX, 41.05, big_inhale(.76), .55); add(FX, 41.85, big_sneeze(), 1.0); add(FX, 42.0, crack(), .5); add(FX, 42.35, bray(), .20, -.4); add(FX, 42.4, whoosh(2.3, 200, 1500, .8), .35)
add(FX, 45.0, norm(bp(nz(1.0), 300, 3000) * np.interp(tt(1.0), [0, .75, 1], [1, .6, 0])), .42); add(FX, 45.95, creak(1.0, 150), .24); add(FX, 46.3, thud(300, .05), .08); add(FX, 46.55, thud(340, .05), .05)
add(FX, 47.4, creak(.9, 260), .26); [add(FX, 47 + q, clack(1500, .08), .20) for q in (1.75, 2.2, 2.6)]; add(FX, 50.05, clack(2300, .1), .4); add(FX, 50.05, bell(1174.7, 2.8), .16); add(FX, 50.13, bell(1480, 2.6), .11, .3); add(FX, 50.21, bell(1760, 2.8), .11, -.3)
for q in (51.27, 51.5, 52.95, 53.18, 53.4, 53.62, 55.35, 55.6): add(FX, q, chirp(rng.uniform(3000, 3500)), .15, .1)
for q in (55.55, 56.35, 57.15): add(FX, q, whoosh(.8, 50, 420, .45), .75)
add(FX, 55.6, norm(bp(nz(2.6), 30, 110)) * np.sin(pi * tt(2.6) / 2.6), .55); add(FX, 57.6, whoosh(1.4, 500, 2600, .5), .10)
# --- score, 118 bpm, D with flat second
B = 60 / 118.; D = 73.42; sc_ = [0, 1, 4, 5, 7, 8, 10, 12]
def hz(st, o=0): return D * 2 ** (st / 12 + o)
def ge(g=1): d = .38; t = tt(d); return norm(np.sin(2 * pi * np.cumsum(62 + 42 * np.exp(-t * 11) + 14 * np.minimum(1, t / .2)) / SR) * np.exp(-t * 9) + .15 * bp(nz(d), 300, 1500) * np.exp(-t * 80)) * g
def na(g=1): d = .16; t = tt(d); return norm(sum(np.sin(2 * pi * 395 * k * t) * np.exp(-t * (24 + 10 * k)) / k for k in (1, 1.52, 2.03, 2.9)) + .35 * bp(nz(d), 1500, 7000) * np.exp(-t * 95)) * g
def string(f, d, br=1100): t = tt(d); x = sum(((f * dt * t + p) % 1) * 2 - 1 for dt, p in ((1, 0), (1.004, .3), (.996, .7), (2.002, .1))); return fade(bp(x, 60, br), .008, min(.06, d * .4)) * .25 * np.exp(-t * 2.2)
def pluck(f, d=2.5):
    n = int(SR / f); y = np.zeros(int(d * SR)); b = rng.uniform(-1, 1, n); m = len(y)
    for i in range(0, m, n): k = min(n, m - i); y[i:i + k] = b[:k]; b = .5 * (b + np.roll(b, 1)) * .996
    return bp(y, 80, 4500)
def sarangi(notes):
    d = sum(q[1] for q in notes); t = tt(d); f = np.zeros(len(t)); a = np.zeros(len(t)); p = 0
    for h, l in notes: i, j = int(p * SR), int((p + l) * SR); f[i:j] = h; a[i:j] = 1; p += l
    k = int(.07 * SR); f = np.convolve(np.pad(f, k, "edge"), np.ones(k) / k, "same")[k:-k][:len(t)]; f = f * (1 + .011 * np.sin(2 * pi * 5.6 * t) * np.minimum(1, t * 1.5)); ph = np.cumsum(f) / SR; x = ((ph % 1) * 2 - 1) + .5 * (((ph * 1.003) % 1) * 2 - 1); x = bp(x, 500, 1100) + .6 * bp(x, 1500, 2600) + .5 * bp(x, 200, 600); return fade(norm(x + .03 * bp(nz(d)[:len(t)], 2000, 6000)), .06, .35)
PAT = "G.n.nGn.G.nnn.n."; PAT2 = "G.nnGnn.G.nnGnnn"
def drums(t0, t1, pat, g):
    q = t0; i = 0
    while q < t1 - .02:
        c = pat[i % 16]; ac = 1 if i % 4 == 0 else .72
        if c == "G": add(MU, q, ge(), .42 * g * ac, -.1); add(MU, q, na(), .10 * g, .2)
        elif c == "n": add(MU, q, na(), .20 * g * ac * rng.uniform(.8, 1.1), .25)
        q += B / 4; i += 1
def ost(t0, t1, g, seq=(0, 0, 12, 0, 1, 0, 8, 7), o=0):
    q = t0; i = 0
    while q < t1 - .02: add(MU, q, string(hz(seq[i % len(seq)], o), B / 2 * .95), .34 * g, -.25); add(MU, q, string(hz(seq[i % len(seq)], o - 1), B / 2 * .95, 500), .30 * g, .2); q += B / 2; i += 1
def drone(t0, t1, g):
    for i, q in enumerate(np.arange(t0, t1, B)): add(MU, q, pluck(hz((7, 12, 12, 0)[i % 4], 1)), .10 * g, (-.4, .1, .3, -.1)[i % 4])
drone(0, 45, .8); ost(2.22, 9.4, .8); drums(3, 9.4, PAT, .85); ost(10.1, 13.0, .7); drums(12, 13.05, PAT, .5); ost(13.9, 19, .95); drums(13.9, 19, PAT2, 1); [add(MU, q, string(hz(0, -1), 2.8, 300), .5) for q in (19., 20.4)]; add(MU, 19.1, sarangi([(hz(7, 2), .9), (hz(8, 2), .5), (hz(12, 2), 1.3)]), .15)
ost(23.9, 27, .5, (0, 0, 1, 0)); drums(24.2, 27, "n...n...n...n.n.", .7); add(MU, 28.5, string(hz(1, -1), 1.6, 260), .6); add(MU, 30, sarangi([(hz(0, 1), 1.2), (hz(1, 1), 1.7)]), .16); [add(MU, 30 + i * B, ge(), .3 + .06 * i) for i in range(6)]; ost(33, 38.7, 1.05, (0, 12, 1, 12, 0, 8, 7, 5)); drums(33, 38.7, PAT2, 1.15); ost(38.7, 41.6, .5, (0, 1), 1); [add(MU, 38.7 + i * B / 4, na(), .05 + .012 * i, .2) for i in range(int(2.8 / (B / 4)))]
ost(41.9, 45.85, 1.2, (0, 12, 1, 12, 4, 12, 8, 7)); drums(41.9, 45.85, PAT2, 1.25); add(MU, 42.4, sarangi([(hz(12, 1), .5), (hz(13, 1), .5), (hz(16, 1), 1.), (hz(13, 1), .4), (hz(12, 1), .9)]), .22)
for q, s in ((47.2, 0), (48.3, 7), (49.2, 12), (50.1, 16), (51, 12), (52, 7), (52.9, 16), (53.8, 19)): add(MU, q, pluck(hz(s, 1), 3), .16, .1)
add(MU, 50.15, sarangi([(hz(7, 2), .8), (hz(12, 2), 1.2), (hz(16, 2), 2.0)]), .085); t = tt(3.6); add(MU, 55.6, norm(bp(sum((((hz(s, -1) * k * t) % 1) * 2 - 1) for s in (0, 1, 7) for k in (1, 1.005)), 40, 420)) * np.minimum(1, t / 2.6) ** 1.6, .36); add(MU, 56.4, sarangi([(hz(12, 1), 1.1), (hz(13, 1), 1.45)]), .20)
add(FX, 59.0, boom(1.6), .9); add(MU, 59.0, ge(), .7); add(MU, 59.0, pluck(hz(0, 0), 1.6), .5)
# --- room and master
def verb(B_, d, wet, lp): ir = np.stack([bp(nz(d), 200, lp) * np.exp(-tt(d) * 6 / d) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); return B_ + wet * np.stack([fftconvolve(B_[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
out = verb(FX, .9, .16, 4500) + verb(MU, 1.6, .24, 5000) * .80; out = np.tanh(out * 1.05); e = np.ones(N); k = int(.25 * SR); e[-k:] = np.linspace(1, 0, k); out *= e[:, None]
wavfile.write(sys.argv[1], SR, (out / np.abs(out).max() * .95 * 32767).astype(np.int16)); print("sound ok", out.shape, float(np.sqrt((out ** 2).mean())))

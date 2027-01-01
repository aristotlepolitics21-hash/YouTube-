"""Soundtrack: gear whine, lever clicks, grinding teeth, rubbing ring and score are synthesised here and placed from the shot list; the voice is the recorded narration."""
import numpy as np, subprocess, json; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve; from scipy.io import wavfile
from timeline import SHOTS, SENT, TOTAL
SR = 48000; N = int(TOTAL * SR); rng = np.random.default_rng(11); st = lambda s: SHOTS[s]["start"]; du = lambda s: SHOTS[s]["dur"]; wt = lambda i, k: SENT[i][k][1]
def filt(x, lo=None, hi=None, o=2): s = butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"); return sosfilt(s, x)
noise = lambda s: rng.standard_normal(int(s * SR)); T = lambda s: np.arange(int(s * SR)) / SR; n1 = lambda x: x / (np.abs(x).max() + 1e-9)
def env(n, a, r): e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2); e[:a] = np.sin(np.linspace(0, np.pi / 2, a))**2; e[n - r:] = np.cos(np.linspace(0, np.pi / 2, r))**2; return e
fx, mus, bed = (np.zeros((N + SR * 8, 2)) for _ in "abc")
def put(b, x, t, g=1, pan=0): i = max(0, int(t * SR)); x = x[:len(b) - i]; b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.2; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def mesh(s, f0=180, whine=.5, rum=.5):
    """Turning gears: the tooth-meshing note with its multiples, slightly uneven once per turn, over a low bearing rumble. f0 may be a list (speeding up or slowing down)."""
    t = T(s); p = np.interp(t, np.linspace(0, s, len(np.atleast_1d(f0))), np.atleast_1d(f0)) * (1 + .003 * np.sin(2 * np.pi * 1.1 * t)); ph = 2 * np.pi * np.cumsum(p) / SR; am = 1 + .22 * np.sin(ph / 22) + .12 * np.sin(ph / 34 + 1)
    w = (np.sin(ph) + .6 * np.sin(2 * ph + 1) + .35 * np.sin(3 * ph) + .25 * np.sin(1.545 * ph) + .18 * np.sin(5 * ph)) * am; r = n1(filt(noise(s), 45, 260)) + .35 * n1(filt(noise(s), 600, 2600)) * (.6 + .4 * np.sin(ph / 11)); return n1(whine * w / 2 + rum * r * 1.5) * env(len(t), .07, .12)
def air(s, lo=500, hi=5000, a=.25, r=.6): return n1(filt(noise(s), lo, hi)) * env(int(s * SR), a, r)
def tone(s=1.6, f0=523): q = T(s); return n1(sum(np.sin(2 * np.pi * f0 * k * q + k) * np.exp(-q * 2.4) for k in (1, 1.5, 2.25, 3)) * np.minimum(1, q * 14))
def thud(f=50, s=.9): t = T(s); return n1(np.sin(2 * np.pi * (f * t + 20 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 6) + .4 * filt(noise(s), None, 600) * np.exp(-t * 20))
def clank(s=.9): t = T(s); return n1(sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) for f, a, d, p in ((233, 1, 7, 0), (371, .8, 9, 1), (618, .6, 11, 2), (1043, .45, 15, 3), (1720, .25, 22, 1), (2810, .15, 30, 2))) + .6 * filt(noise(s), 700, 6000) * np.exp(-t * 55))
def whoosh(s=.7): t = T(s); x = noise(s); e = np.sin(np.pi * t / s); return n1(filt(x, 250, 1600) * e**3 + .5 * filt(x, 1600, 6000) * e**6)
def click(s=.35, f=1500): t = T(s); return n1(.7 * n1(filt(noise(s), 900, 7000)) * np.exp(-t * 130) + .5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .8 * np.sin(2 * np.pi * 145 * t) * np.exp(-t * 32))
def grind(s):
    """Tooth tips skipping past each other: a fast, uneven train of metal hits."""
    o = np.zeros(int((s + .3) * SR)); t = 0.
    while t < s: h = clank(.25); i = int(t * SR); h = h[:len(o) - i]; o[i:i + len(h)] += h * rng.uniform(.4, 1); t += rng.uniform(.014, .030)
    return n1(n1(o) + .7 * n1(filt(noise(s + .3), 1400, 7500)[:len(o)] * np.abs(o) / np.abs(o).max())) * env(len(o), .01, .25)
def rub(s): t = T(s); f = np.linspace(1, .35, len(t)); return n1(n1(filt(noise(s), 900, 3800)) * (.7 + .3 * np.sin(2 * np.pi * np.cumsum(16 * f) / SR)) * f + .25 * np.sin(2 * np.pi * np.cumsum(620 * f) / SR) * f) * env(len(t), .08, .15)
# ---------- gear bed: full in the open, lower where the gears turn slowly
for k, g, p, wh, ru in (("s01a", .30, [110, 125], .2, 1), ("s01b", .60, 210, .55, .5), ("s02", .62, [190, 200], .6, .45), ("s03", .24, 200, .3, .6), ("s05a", .46, [150, 200], .5, .6), ("s05b", .50, 205, .5, .6), ("s06", .46, [120, 110], .6, .5), ("s07", .55, [205, 180], .5, .7), ("s08", .30, 205, .4, .5), ("s09", .46, 235, .5, .4), ("s10", .34, 130, .5, .4), ("s11", .24, [120, 110], .4, .5), ("s12", .42, [70, 90, 190], .45, .6), ("s13", .50, [250, 250, 235], .6, .5), ("s14a", .28, 120, .4, .5), ("s14b", .46, [230, 120, 70], .6, .5), ("s15", .44, [110, 140], .5, .5), ("s16", .46, [170, 200], .4, .7)):
    put(bed, mesh(du(k) + .12, p, wh, ru), st(k) - .04, g, rng.uniform(-.2, .2))
# ---------- action
shift = lambda t, g=.5: (put(fx, whoosh(.28), t - .17, g * .25), put(fx, click(), t - .06, g * .55, -.1), put(fx, click(.4, 980), t + .07, g, .1), put(fx, thud(70, .35), t + .07, g * .6))
a = st("s01a"); put(fx, air(1.5, 200, 1800, .5, .4), 0, .22); shift(a + .62, .95); put(fx, whoosh(.7), st("s01b") - .38, .34); put(fx, thud(42, 1.2), st("s01b"), .6)
put(fx, whoosh(.8), st("s02") - .4, .26); put(fx, tone(), st("s03") + .35, .12)
e = st("s04"); put(fx, clank(.9), e + .08, .30, -.4); put(fx, whoosh(1.0), e + .05, .42, -.3); put(fx, thud(48, 1.0), e + .1, .4)
for i, o in enumerate((.72, .86, 1.0, 1.14, 1.28)): put(fx, clank(.5), e + o, .09, rng.uniform(-.7, .7))
for k in ("s05a", "s05b", "s06", "s07", "s08", "s09", "s10", "s11", "s12", "s13", "s14a", "s14b", "s15", "s16"): put(fx, whoosh(.6), st(k) - .32, .16, rng.uniform(-.4, .4))
put(fx, tone(1.6, 392), st("s05a") + .55, .07); put(fx, thud(46, 1.1), st("s05b"), .45); put(fx, thud(38, 1.6), st("s06") + 3.0, .55); put(fx, tone(1.7, 440), st("s07") + 1.25, .08); put(fx, thud(38, 1.4), st("s07") + 1.25, .5)
put(fx, whoosh(1.4), st("s08") + .1, .24); put(fx, tone(1.6, 523), wt(9, 5) - .05, .08); shift(st("s11") + 1.35, .7)
v = st("s12"); put(fx, air(1.0, 1500, 6000, .3, .2), v + .2, .10); put(fx, click(.4, 1100), v + .98, .5); put(fx, clank(.7), v + 1.75, .34); put(fx, thud(52, 1.1), v + 1.8, .65); put(fx, air(.9, 150, 1200, .3, .4), v + 2.2, .25)
c = st("s13"); put(fx, grind(1.35), c + 1.48, .85); put(fx, thud(60, .7), c + 1.48, .4)
r = st("s14a"); put(fx, click(.3, 1900), r + 2.1, .22); put(fx, rub(1.1), r + 1.9, .15); q = st("s14b"); put(fx, rub(1.35), q + .1, .48); put(fx, clank(.7), q + 2.12, .30); put(fx, thud(54, 1.0), q + 2.14, .55); put(fx, tone(1.6, 587), q + 1.42, .07)
for t in (1.05, 2.15, 3.10): shift(st("s15") + t, .55)                                      # the moments the sleeve goes in
z = st("s16"); put(fx, whoosh(1.2), z + .1, .34, -.3); put(fx, clank(1.), z + 1.35, .34); put(fx, thud(42, 1.5), z + 1.35, .6); shift(z + 1.95, .35); put(fx, thud(36, 2.4), wt(16, 2) + .1, .45)
# ---------- score: low pulse in D minor at 104 bpm, grows to the answer, opens to F at the end
B = 60 / 104; nt = lambda m: 440 * 2**((m - 69) / 12); inten = lambda t: np.interp(t, [0, 1.6, 8.3, 10.0, 10.3, 12, 17, 22.2, 24.9, 25.3, 31.6, 37.1, 39.2, 42, 44.8, 47.6, 49.4, 50.3, 54, TOTAL], [.6, .85, .6, .5, .9, .7, .7, .95, .8, .55, .7, .7, .95, .9, .7, .8, 1, 1, .9, .7])
CH = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)]; i = 0
while i * B < TOTAL:
    t = i * B; ch = CH[(i // 8) % 4] if t < 49.0 else [(41, 57, 60, 65), (36, 55, 60, 64), (34, 58, 62, 65), (41, 60, 65, 69)][int((t - 49.0) / (4 * B)) % 4]; I = float(inten(t)); u = T(.45)
    if 8.3 < t < 10.0: i += 1; continue                                                         # the music holds its breath for the question
    put(mus, np.sin(2 * np.pi * (46 * u + 30 * (1 - np.exp(-u * 30)) / 30)) * np.exp(-u * 9), t, .55 * I)
    for q in range(4): w = T(.22); f = nt(ch[0] + (12 if q % 2 else 0)); put(mus, filt(np.sign(np.sin(2 * np.pi * f * w)) * np.exp(-w * 16), None, 420 + 500 * I), t + q * B / 4, .20 * I * (1 if q else .5)); h_ = T(.05); put(mus, filt(rng.standard_normal(len(h_)), 7000) * np.exp(-h_ * 110), t + q * B / 4, .05 * I * (1 if q == 2 else .45), .3)
    if i % 2 == 1: c_ = T(.2); put(mus, filt(rng.standard_normal(len(c_)), 900, 5000) * np.exp(-c_ * 26), t, .14 * I)
    if i % 4 == 0:
        for m in ch[1:]: s = 4 * B + .9; w = T(s); put(mus, sum(np.sin(2 * np.pi * nt(m) * k_ * w * (1 + d_)) / k_**1.8 for k_ in (1, 2, 3, 4) for d_ in (-.0014, .0016)) * env(len(w), .5, .9), t, .055 * I, rng.uniform(-.6, .6))
    if i % 2 == 0 and t > 11: m = ch[1 + (i // 2) % 3] + 12; w = T(1.3); put(mus, (np.sin(2 * np.pi * nt(m) * w) + .3 * np.sin(4 * np.pi * nt(m) * w)) * np.exp(-w * 4) * np.minimum(1, w * 300), t + B / 2, .07 * I, .5 * np.sin(i))
    i += 1
ir = np.stack([noise(1.8) * np.exp(-T(1.8) * 3.4) for _ in "lr"], 1); ir = np.stack([filt(ir[:, k], 180, 6000) for k in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1); mus = mus * .85 + wet(mus) * .28; fx = fx + wet(fx) * .16
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "build/voice.wav", "-af", "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3600:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=1.6", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(raw, np.float32).astype(float); vo = np.zeros(len(mus)); vo[:len(x)] = x[:len(vo)]
act = np.minimum(1, sosfiltfilt(butter(1, 3, fs=SR, output="sos"), (np.abs(vo) > .012).astype(float)).clip(0, 1) * 1.35); rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4]**2).mean()); vo *= .14 / rms(vo); mus *= .060 / rms(mus); bed *= .050 / rms(bed); fx *= .30
mix = mus * (1 - .55 * act[:, None]) + bed * (1 - .60 * act[:, None]) + fx * (1 - .45 * act[:, None]); v2 = np.stack([vo, vo], 1); out = (mix + v2)[:N]; e = np.ones(N); e[:480] = np.linspace(0, 1, 480); k = int(.35 * SR); e[-k:] = np.linspace(1, 0, k); out *= e[:, None]
print("voice above backing, dB:", [round(float(20 * np.log10(rms(v2[int(s[0][1] * SR):int(s[-1][2] * SR)]) / rms(mix[int(s[0][1] * SR):int(s[-1][2] * SR)]))), 1) for s in SENT]); pk = np.abs(out).max(); wavfile.write("build/mix_raw.wav", SR, (out / max(1, pk / .97)).astype(np.float32))
L_ = "loudnorm=I=-14:TP=-1.2:LRA=9"; m = subprocess.run(f"ffmpeg -hide_banner -i build/mix_raw.wav -af {L_}:print_format=json -f null -", shell=True, capture_output=True, text=True).stderr; j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
subprocess.run(f"ffmpeg -v error -y -i build/mix_raw.wav -af {L_}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 build/mix.wav", shell=True, check=True); print(subprocess.run("ffmpeg -hide_banner -i build/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|Peak:|LRA:'", shell=True, capture_output=True, text=True).stdout)

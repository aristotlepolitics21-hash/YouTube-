"""Soundtrack: diesel, hydraulics, digging, falling earth and score are synthesised here and placed from the shot list; the voice is the recorded narration."""
import numpy as np, subprocess, json; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve; from scipy.io import wavfile
from timeline import SHOTS, SENT, TOTAL
SR = 48000; N = int(TOTAL * SR); rng = np.random.default_rng(11); st = lambda s: SHOTS[s]["start"]; du = lambda s: SHOTS[s]["dur"]; wt = lambda i, k: SENT[i][k][1]
def filt(x, lo=None, hi=None, o=2): s = butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"); return sosfilt(s, x)
noise = lambda s: rng.standard_normal(int(s * SR)); T = lambda s: np.arange(int(s * SR)) / SR; n1 = lambda x: x / (np.abs(x).max() + 1e-9)
def env(n, a, r): e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2); e[:a] = np.sin(np.linspace(0, np.pi / 2, a))**2; e[n - r:] = np.cos(np.linspace(0, np.pi / 2, r))**2; return e
fx, mus, bed = (np.zeros((N + SR * 8, 2)) for _ in "abc")
def put(b, x, t, g=1, pan=0): i = max(0, int(t * SR)); x = x[:len(b) - i]; b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.2; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def diesel(s, load=.5, rpm=1700):
    """Four-cylinder four-stroke: two firings per turn, uneven strength, block ring and turbo whistle. load may be an array."""
    t = T(s); load = np.interp(t, np.linspace(0, s, len(np.atleast_1d(load))), np.atleast_1d(load)) if np.ndim(load) else np.full(len(t), load); r = rpm / 60 * (1 - .05 * load + .004 * np.sin(2 * np.pi * .8 * t)); ph = np.cumsum(r * 2) / SR; k = ph.astype(int); u = (ph - k) / np.maximum(r * 2, 1); amp = (1 + .16 * np.sin(k * np.pi / 2) + .10 * rng.standard_normal(k.max() + 2)[k]); x = amp * (np.sin(2 * np.pi * 82 * u) * np.exp(-u * 75) + .5 * np.sin(2 * np.pi * 176 * u) * np.exp(-u * 120) + .22 * filt(noise(s), 900, 4200)[:len(t)] * np.exp(-u * 210))
    hum = .12 * np.sin(2 * np.pi * np.cumsum(r * 9) / SR) + .05 * np.sin(2 * np.pi * np.cumsum(r * 18) / SR); return n1(x * (.6 + .6 * load) + hum * (.4 + load) + .07 * filt(noise(s), 60, 500)[:len(t)] * (.5 + load)) * env(len(t), .06, .10)
def hyd(s, a=170, b=230, o=.5): t = T(s); f = a + (b - a) * t / s; p = 2 * np.pi * np.cumsum(f) / SR; return n1((np.sin(p) * .5 + .32 * np.sin(2 * p) + .2 * np.sin(3.02 * p) + .12 * np.sin(9 * p) + o * filt(noise(s), 1800, 7000) * .5) * env(len(t), .12, .18))
def thud(f=50, s=.9): t = T(s); return n1(np.sin(2 * np.pi * (f * t + 20 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 6) + .4 * filt(noise(s), None, 600) * np.exp(-t * 20))
def clank(s=.9): t = T(s); return n1(sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) for f, a, d, p in ((233, 1, 7, 0), (371, .8, 9, 1), (618, .6, 11, 2), (1043, .45, 15, 3), (1720, .25, 22, 1), (2810, .15, 30, 2))) + .6 * filt(noise(s), 700, 6000) * np.exp(-t * 55))
def scrape(s): t = T(s); m = filt(noise(s), None, 14); m = .35 + np.abs(m) / m.std() * .45; return n1((filt(noise(s), 250, 1500) + .55 * filt(noise(s), 2000, 6500)) * m * env(len(t), .05, .35))
def grains(s, n, big=.3, k=1.0):
    """Hundreds of separate stone and earth hits."""
    b = np.zeros(int((s + .5) * SR))
    for p in np.sort(rng.beta(1.5, 2.2, n)) * s: q = T(rng.uniform(.03, .16)); f = rng.uniform(140, 900) if rng.random() < big else rng.uniform(900, 4500); i = int(p * SR); x = (np.sin(2 * np.pi * f * q) * .5 + .5 * filt(rng.standard_normal(len(q)), f * .6, min(f * 2.2, 20000), 1)) * np.exp(-q * rng.uniform(25, 90)) * rng.uniform(.15, 1)**2 * (1.6 if f < 900 else .7); b[i:i + len(x)] += x[:len(b) - i]
    return n1(b + .35 * np.abs(b).max() * .25 * filt(noise(len(b) / SR), 300, 2600)[:len(b)] * np.interp(np.arange(len(b)) / SR, [0, s * .3, s, s + .5], [0, 1, .3, 0]))
def whoosh(s=.7): t = T(s); x = noise(s); e = np.sin(np.pi * t / s); return n1(filt(x, 250, 1600) * e**3 + .5 * filt(x, 1600, 6000) * e**6)
# ---------- engine bed: full outdoors, muffled in the cab, close on the test bench
for k, g, load in (("s01a", .62, [.3, .9, 1, .9]), ("s01b", .46, [.9, 1, .7]), ("s02", .40, .6), ("s03", .42, .4), ("s11a", .44, [.5, 1, .7]), ("s11b", .42, [.5, .9, .7]), ("s11c", .42, [.5, .9, .6]), ("s12", .40, [.7, .5, .4]), ("s13", .34, .5), ("s14", .34, [.5, .3, .25])): put(bed, diesel(du(k) + .12, load), st(k) - .04, g, rng.uniform(-.2, .2))
put(bed, diesel(du("s05") + .1, [.3, .5, .8], 1750), st("s05"), .72); put(bed, filt(diesel(du("s08a"), .35), None, 380), st("s08a"), .55)
q = T(du("s06")); put(bed, n1((np.sin(2 * np.pi * 262 * q) + .6 * np.sin(2 * np.pi * 524 * q) + .3 * np.sin(2 * np.pi * 1310 * q) + .5 * filt(noise(du("s06")), 300, 2500)[:len(q)]) * (.75 + .25 * np.sin(2 * np.pi * 2.95 * q)) * env(len(q), .1, .15)), st("s06"), .20)
# ---------- action
a = st("s01a"); put(fx, hyd(.62, 260, 170), a, .18); put(fx, thud(42, 1.3), a + .47, 1.0); put(fx, clank(), a + .49, .42, .1); put(fx, scrape(2.0), a + .5, .62); put(fx, grains(1.7, 240, .5), a + .5, .62, -.15)
b = st("s01b"); put(fx, scrape(1.2), b - .02, .36); put(fx, hyd(1.9, 170, 250), b, .20); put(fx, grains(2.0, 150), b + .1, .36, .2)
put(fx, hyd(du("s02"), 180, 230), st("s02"), .15); put(fx, whoosh(1.1), st("s03") + .1, .26); q = T(1.6); put(fx, n1(sum(np.sin(2 * np.pi * f * q + f) * np.exp(-q * 2.4) for f in (523, 784, 1175, 1568)) * np.minimum(1, q * 14)), st("s03") + .55, .12)
e = st("s04"); put(fx, whoosh(.9), e - .30, .34)
for i, o in enumerate((.08, .16, .25, .33, .42, .52, .62)): put(fx, clank(.5), e + o, .10 + .03 * (i == 0), rng.uniform(-.7, .7))
for k in ("s05", "s06", "s07", "s08a", "s08b", "s09", "s11a", "s12", "s13"): put(fx, whoosh(.6), st(k) - .32, .15, rng.uniform(-.4, .4))
put(fx, n1(filt(noise(1.4), 400, 3800) * env(int(1.4 * SR), .08, .9)), st("s05") + 2.95, .20)
g = st("s07"); put(fx, hyd(1.6, 120, 420, .3), g + .2, .20); q = T(1.2); put(fx, n1(np.sin(2 * np.pi * 1480 * q) * np.exp(-q * 7) + .4 * np.sin(2 * np.pi * 2960 * q) * np.exp(-q * 11)), g + 1.72, .10); put(fx, thud(58, .6), g + 1.72, .35); put(fx, thud(48, .8), g + 3.75, .45)
j = st("s08a") + 1.97; put(fx, clank(.25), j, .10); put(fx, thud(120, .2), j, .22)
v = st("s08b") + .32; put(fx, n1(filt(noise(.5), 1500, 6000) * env(int(.5 * SR), .03, .3)), v, .12); put(fx, clank(.4), v + .55, .20); put(fx, n1(filt(noise(2.6), 350, 3000) * env(int(2.6 * SR), .1, .8)), v + .45, .20)
c = st("s09"); put(fx, hyd(1.7, 140, 160), c + .1, .10); put(fx, hyd(2.1, 150, 240), c + 1.95, .24); put(fx, thud(44, 1), c + 2.0, .40); d = st("s10"); put(fx, hyd(2.9, 160, 330), d + .05, .26); put(fx, thud(38, 1.4), d + .95, .75)
for k, lo, hi in (("s11a", 170, 270), ("s11b", 250, 180), ("s11c", 190, 290)): put(fx, hyd(du(k) * .95, lo, hi), st(k) + .03, .26); put(fx, clank(.5), st(k) + du(k) - .12, .12)
h = st("s12"); put(fx, hyd(.9, 260, 180), h, .15); put(fx, hyd(1.3, 180, 240), h + .4, .18); put(fx, grains(1.9, 620, .5), h + 1.0, 1.0, -.25); put(fx, n1(filt(noise(2.2), 40, 260) * env(int(2.2 * SR), .3, 1.1)), h + 1.1, .42, -.2); put(fx, clank(), h + 1.72, .24, -.2)
put(fx, hyd(3, 150, 200), st("s13") + .2, .12); put(fx, hyd(4.2, 200, 150), st("s14") + .2, .11); put(fx, thud(36, 2.4), wt(14, 4) - .05, .5)
# ---------- score: low pulse in D minor at 112 bpm, grows to the answer, opens to F at the end
B = 60 / 112; nt = lambda m: 440 * 2**((m - 69) / 12); inten = lambda t: np.interp(t, [0, 7.6, 10, 12, 21.8, 27, 30, 33.5, 37.9, 40.9, 46.5, 49.5, 53, 56, TOTAL], [.75, .55, .5, .8, .7, .95, .6, .75, 1, .95, 1, .9, 1, .9, .7])
CH = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)]; i = 0
while i * B < TOTAL:
    t = i * B; ch = CH[(i // 8) % 4] if t < 49.5 else [(41, 57, 60, 65), (36, 55, 60, 64), (34, 58, 62, 65), (41, 60, 65, 69)][int((t - 49.5) / (4 * B)) % 4]; I = float(inten(t)); u = T(.45)
    if 7.6 < t < 9.9: i += 1; continue                                                         # the music holds its breath for the question
    put(mus, np.sin(2 * np.pi * (46 * u + 30 * (1 - np.exp(-u * 30)) / 30)) * np.exp(-u * 9), t, .55 * I)
    for q in range(4): w = T(.22); f = nt(ch[0] + (12 if q % 2 else 0)); put(mus, filt(np.sign(np.sin(2 * np.pi * f * w)) * np.exp(-w * 16), None, 420 + 500 * I), t + q * B / 4, .20 * I * (1 if q else .5)); h_ = T(.05); put(mus, filt(rng.standard_normal(len(h_)), 7000) * np.exp(-h_ * 110), t + q * B / 4, .05 * I * (1 if q == 2 else .45), .3)
    if i % 2 == 1: c_ = T(.2); put(mus, filt(rng.standard_normal(len(c_)), 900, 5000) * np.exp(-c_ * 26), t, .14 * I)
    if i % 4 == 0:
        for m in ch[1:]: s = 4 * B + .9; w = T(s); put(mus, sum(np.sin(2 * np.pi * nt(m) * k_ * w * (1 + d_)) / k_**1.8 for k_ in (1, 2, 3, 4) for d_ in (-.0014, .0016)) * env(len(w), .5, .9), t, .055 * I, rng.uniform(-.6, .6))
    if i % 2 == 0 and t > 12: m = ch[1 + (i // 2) % 3] + 12; w = T(1.3); put(mus, (np.sin(2 * np.pi * nt(m) * w) + .3 * np.sin(4 * np.pi * nt(m) * w)) * np.exp(-w * 4) * np.minimum(1, w * 300), t + B / 2, .07 * I, .5 * np.sin(i))
    i += 1
ir = np.stack([noise(1.8) * np.exp(-T(1.8) * 3.4) for _ in "lr"], 1); ir = np.stack([filt(ir[:, k], 180, 6000) for k in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1); mus = mus * .85 + wet(mus) * .28; fx = fx + wet(fx) * .16
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "build/voice.wav", "-af", "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3600:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=1.6", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(raw, np.float32).astype(float); vo = np.zeros(len(mus)); vo[:len(x)] = x[:len(vo)]
act = np.minimum(1, sosfiltfilt(butter(1, 3, fs=SR, output="sos"), (np.abs(vo) > .012).astype(float)).clip(0, 1) * 1.35); rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4]**2).mean()); vo *= .14 / rms(vo); mus *= .060 / rms(mus); bed *= .050 / rms(bed); fx *= .30
mix = mus * (1 - .55 * act[:, None]) + bed * (1 - .60 * act[:, None]) + fx * (1 - .45 * act[:, None]); v2 = np.stack([vo, vo], 1); out = (mix + v2)[:N]; e = np.ones(N); e[:480] = np.linspace(0, 1, 480); k = int(.35 * SR); e[-k:] = np.linspace(1, 0, k); out *= e[:, None]
print("voice above backing, dB:", [round(float(20 * np.log10(rms(v2[int(s[0][1] * SR):int(s[-1][2] * SR)]) / rms(mix[int(s[0][1] * SR):int(s[-1][2] * SR)]))), 1) for s in SENT]); pk = np.abs(out).max(); wavfile.write("build/mix_raw.wav", SR, (out / max(1, pk / .97)).astype(np.float32))
L_ = "loudnorm=I=-14:TP=-1.2:LRA=9"; m = subprocess.run(f"ffmpeg -hide_banner -i build/mix_raw.wav -af {L_}:print_format=json -f null -", shell=True, capture_output=True, text=True).stderr; j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
subprocess.run(f"ffmpeg -v error -y -i build/mix_raw.wav -af {L_}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 build/mix.wav", shell=True, check=True); print(subprocess.run("ffmpeg -hide_banner -i build/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|Peak:|LRA:'", shell=True, capture_output=True, text=True).stdout)

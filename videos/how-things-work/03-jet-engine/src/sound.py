"""Soundtrack: fan whine, jet roar, burner, air rushes and score are synthesised here and placed from the shot list; the voice is the recorded narration."""
import numpy as np, subprocess, json; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve; from scipy.io import wavfile
from timeline import SHOTS, SENT, TOTAL
SR = 48000; N = int(TOTAL * SR); rng = np.random.default_rng(11); st = lambda s: SHOTS[s]["start"]; du = lambda s: SHOTS[s]["dur"]; wt = lambda i, k: SENT[i][k][1]
def filt(x, lo=None, hi=None, o=2): s = butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"); return sosfilt(s, x)
noise = lambda s: rng.standard_normal(int(s * SR)); T = lambda s: np.arange(int(s * SR)) / SR; n1 = lambda x: x / (np.abs(x).max() + 1e-9)
def env(n, a, r): e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2); e[:a] = np.sin(np.linspace(0, np.pi / 2, a))**2; e[n - r:] = np.cos(np.linspace(0, np.pi / 2, r))**2; return e
fx, mus, bed = (np.zeros((N + SR * 8, 2)) for _ in "abc")
def put(b, x, t, g=1, pan=0): i = max(0, int(t * SR)); x = x[:len(b) - i]; b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.2; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def fan(s, pitch=1., whine=.5, roar=.6):
    """Turbofan: blade-passing whine with its multiples, a thin high-spool note, and the broadband rush of the air. pitch may be a list (spool up or down)."""
    t = T(s); p = np.interp(t, np.linspace(0, s, len(np.atleast_1d(pitch))), np.atleast_1d(pitch)) * (1 + .0025 * np.sin(2 * np.pi * .7 * t)); ph = 2 * np.pi * np.cumsum(620 * p) / SR; am = 1 + .18 * filt(noise(s), None, 9)[:len(t)] / .01 * .0 + .12 * np.sin(2 * np.pi * 5.3 * t)
    w = (np.sin(ph) + .45 * np.sin(2 * ph + 1) + .22 * np.sin(3 * ph) + .30 * np.sin(4.37 * ph) + .25 * np.sin(.5 * ph)) * am; r = n1(filt(noise(s), 70, 900)) + .55 * n1(filt(noise(s), 900, 5000)); return n1(whine * w / 2 + roar * r[:len(t)] * 1.6) * env(len(t), .07, .12)
def burn(s): t = T(s); m = np.abs(filt(noise(s), None, 11)); m = .5 + .5 * m / m.max(); return n1(n1(filt(noise(s), 35, 320)) * m + .35 * n1(filt(noise(s), 320, 1800)) * m**2) * env(len(t), .10, .25)
def air(s, lo=500, hi=5000, a=.25, r=.6): return n1(filt(noise(s), lo, hi)) * env(int(s * SR), a, r)
def tone(s=1.6, f0=523): q = T(s); return n1(sum(np.sin(2 * np.pi * f0 * k * q + k) * np.exp(-q * 2.4) for k in (1, 1.5, 2.25, 3)) * np.minimum(1, q * 14))
def thud(f=50, s=.9): t = T(s); return n1(np.sin(2 * np.pi * (f * t + 20 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 6) + .4 * filt(noise(s), None, 600) * np.exp(-t * 20))
def clank(s=.9): t = T(s); return n1(sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) for f, a, d, p in ((233, 1, 7, 0), (371, .8, 9, 1), (618, .6, 11, 2), (1043, .45, 15, 3), (1720, .25, 22, 1), (2810, .15, 30, 2))) + .6 * filt(noise(s), 700, 6000) * np.exp(-t * 55))
def whoosh(s=.7): t = T(s); x = noise(s); e = np.sin(np.pi * t / s); return n1(filt(x, 250, 1600) * e**3 + .5 * filt(x, 1600, 6000) * e**6)
# ---------- engine bed: loud outside, softer and lower inside the cutaways
for k, g, p, wh, ro in (("s01a", .80, [.72, 1, 1.08], .5, .8), ("s01b", .62, 1.08, .35, .8), ("s02a", .40, .9, .25, .6), ("s02b", .66, .8, .15, 1), ("s03", .40, .8, .2, .8), ("s05", .42, [.8, .95], .45, .6), ("s06a", .42, [1, 1.3], .5, .5), ("s06b", .46, [1.35, 1.9], .6, .45), ("s07", .30, 1.1, .2, .6), ("s08", .42, [1.1, 1.3], .25, .8), ("s09", .26, .7, .1, .9), ("s10a", .44, 1.1, .35, .7), ("s10b", .40, [.9, .75], .5, .5), ("s11", .46, .9, .3, .9), ("s12", .52, .85, .15, 1), ("s13", .60, .8, .2, 1), ("s14", .50, [1.1, .8], .25, .9), ("s15", .42, [.8, .6], .15, .9)):
    put(bed, fan(du(k) + .12, p, wh, ro), st(k) - .04, g, rng.uniform(-.2, .2))
# ---------- action
put(fx, air(2.3, 300, 3500, 1.6, .3), 0, .42); put(fx, thud(40, 1.4), st("s01b") - .02, .75); put(fx, whoosh(.9), st("s01b") - .5, .30)
for k, g in (("s02a", .55), ("s07", 0), ("s08", .34), ("s10a", .28), ("s14", .40)): put(fx, burn(min(du(k), 2.2)), st(k), g) if g else None
put(fx, air(du("s02b"), 150, 2200), st("s02b"), .30, .2); put(fx, whoosh(1.1), st("s03") + .05, .26); put(fx, tone(), st("s03") + .35, .12)
e = st("s04"); put(fx, whoosh(.9), e - .25, .36)
for i, o in enumerate((.10, .20, .32, .44, .56, .70, .84)): put(fx, clank(.5), e + o, .10 + .03 * (i == 0), rng.uniform(-.7, .7))
for k in ("s05", "s06a", "s06b", "s07", "s08", "s09", "s10a", "s11", "s12", "s13", "s15"): put(fx, whoosh(.6), st(k) - .32, .16, rng.uniform(-.4, .4))
put(fx, air(2.6, 700, 6000), st("s05") + .1, .16, -.3); put(fx, air(1.8, 300, 2500), st("s05") + 1.5, .18, .3); q = T(2.0); put(fx, n1(np.sin(2 * np.pi * np.cumsum(300 * 2**(q * .8)) / SR) * env(len(q), .5, .1)), st("s06b") + .1, .06); put(fx, thud(50, 1.0), st("s06b") + 1.35, .55)
g = st("s07") + .55; put(fx, air(.5, 1800, 7000, .05, .2), g - .2, .16); put(fx, thud(46, 1.3), g + .12, .65); put(fx, burn(du("s07") - .6), g, .62)
v = st("s08"); put(fx, thud(36, 1.8), v, .70); put(fx, tone(1.8, 392), v + 1.95, .07); c = st("s09"); put(fx, air(3.2, 2200, 9000, .5, 1.2), c + 1.5, .17, -.2); put(fx, tone(1.5, 784), c + 2.0, .06)
d = st("s10b"); put(fx, thud(44, 1.1), d, .45); put(fx, whoosh(1.4), d + 1.1, .24); h = st("s11"); put(fx, air(du("s11"), 400, 4200, .8, .8), h, .30); put(fx, thud(42, 1.2), st("s12") + .15, .6); put(fx, air(1.9, 250, 3000, .2, .5), st("s12"), .34, .3)
p_ = st("s13"); put(fx, air(3.2, 120, 1800, .4, 1.2), p_, .44); put(fx, thud(34, 2.2), p_ + 1.0, .85); put(fx, whoosh(1.8), st("s14") + .8, .28); put(fx, thud(36, 2.4), wt(14, 6) - .05, .6); put(fx, air(4.5, 100, 1200, .6, 2.5), st("s15"), .26)
# ---------- score: low pulse in D minor at 112 bpm, grows to the answer, opens to F at the end
B = 60 / 112; nt = lambda m: 440 * 2**((m - 69) / 12); inten = lambda t: np.interp(t, [0, 9.0, 11.3, 11.7, 13.4, 22, 25.6, 26.2, 31, 36, 41.5, 45.4, 47.3, 50.7, 54.5, TOTAL], [.75, .6, .5, .85, .7, .85, .9, .65, .85, .7, .85, .9, 1, .95, .9, .7])
CH = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)]; i = 0
while i * B < TOTAL:
    t = i * B; ch = CH[(i // 8) % 4] if t < 47.3 else [(41, 57, 60, 65), (36, 55, 60, 64), (34, 58, 62, 65), (41, 60, 65, 69)][int((t - 47.3) / (4 * B)) % 4]; I = float(inten(t)); u = T(.45)
    if 9.1 < t < 11.4: i += 1; continue                                                         # the music holds its breath for the question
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

"""All sound except the voice is synthesised here: score, machine beds and effects, placed from the shot list."""
import numpy as np, subprocess, sys, os; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve; from scipy.io import wavfile
from timeline import SHOTS, OFF, DUR, TOTAL
SR = 48000; N = int(TOTAL * SR); rng = np.random.default_rng(7)
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    else: s = butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos")
    return sosfilt(s, x)
def noise(s): return rng.standard_normal(int(s * SR))
def T(s): return np.arange(int(s * SR)) / SR
def env(n, a, r): e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2); e[:a] = np.sin(np.linspace(0, np.pi / 2, a))**2; e[n - r:] = np.cos(np.linspace(0, np.pi / 2, r))**2; return e
fx = np.zeros((N + SR * 8, 2)); mus = np.zeros((N + SR * 8, 2)); bed = np.zeros((N + SR * 8, 2))
def put(b, x, t, g=1, pan=0): i = max(0, int(t * SR)); x = x[:len(b) - i]; b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.2; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.2
n1 = lambda x: x / (np.abs(x).max() + 1e-9)
def L(sid, t): s = SHOTS[sid]; return OFF[s["n"]] + t
st = lambda sid: SHOTS[sid]["start"]
# ---------- effects
def whoosh(s=.9): t = T(s); x = noise(s); return n1((filt(x, 250, 1400) * np.sin(np.pi * t / s)**3 + .5 * filt(x, 1400, 5000) * np.sin(np.pi * t / s)**6))
def thud(f=52, s=.9): t = T(s); return n1(np.sin(2 * np.pi * (f * t + 18 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * 5.5) + .35 * filt(noise(s), None, 500) * np.exp(-t * 22))
def clank(s=.7): t = T(s); return n1(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((412, 1, 9), (693, .7, 12), (1130, .5, 16), (1874, .35, 22), (2960, .2, 30))) + .5 * filt(noise(s), 800, None) * np.exp(-t * 60))
def rock(): s = rng.uniform(.12, .35); t = T(s); return n1(filt(noise(s), 120, rng.uniform(700, 2200)) * np.exp(-t * rng.uniform(18, 40)))
def hyd(s): t = T(s); x = filt(noise(s), 1500, 6500) * .25 + np.sin(2 * np.pi * np.cumsum(150 + 30 * t / s) / SR) * .35 + .22 * np.sin(2 * np.pi * np.cumsum(302 + 60 * t / s) / SR); return n1(x * env(len(t), .15, .25))
def servo(s, f=210): t = T(s); w = f * (1 + .25 * np.sin(np.pi * t / s)); p = 2 * np.pi * np.cumsum(w) / SR; return n1((np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3.01 * p) + .2 * filt(noise(s), 600, 2500)) * env(len(t), .3, .35))
def machine(s, sp=1.0):
    """Deep rumble, gear whine and slow grinding of a turning cutterhead."""
    t = T(s); r = filt(noise(s), 22, 110); g = filt(noise(s), 180, 900) * (.55 + .45 * np.sin(2 * np.pi * .9 * sp * t + rng.uniform(0, 6)))**2; wh = np.sin(2 * np.pi * 98 * t + .8 * np.sin(2 * np.pi * 3.1 * t)) * .35 + np.sin(2 * np.pi * 147.3 * t) * .15
    return n1(r / r.std() * .55 + g / g.std() * .16 + wh * .25) * env(len(t), .35, .45)
M = dict(s01a=.55, s01b=.30, s02a=.34, s02c=.42, s04a=.55, s04b=.6, s04c=.55, s04d=.45, s04e=.42, s05a=.36, s05b=.33, s06a=.34, s07a=.42, s07b=.34, s07c=.36, s09b=.26, s10a=.46, s10b=.3, s10c=.45, s13a=.42, s13c=.2)
for k, g in M.items(): d = SHOTS[k]["dur"]; a, b = machine(d + .5), machine(d + .5); put(bed, a, st(k) - .2, g * .5, -.55); put(bed, b, st(k) - .2, g * .5, .55)
i = int(L("s07c", 15.4) * SR); j = int((st("s08a") + .3) * SR); bed[i:j] *= np.linspace(1, .05, j - i)[:, None]**1.5
sc = [k for k in SHOTS if k[-1] == "a" and k != "s01a"]
for k in SHOTS:
    if k == "s01a": continue
    put(fx, whoosh(1.1 if k in sc else .7), st(k) - (.6 if k in sc else .38), .24 if k in sc else .10, rng.uniform(-.3, .3))
for k, n, g in (("s01c", 75, .5), ("s04c", 34, .34), ("s05a", 30, .16), ("s04a", 30, .16), ("s01a", 26, .18)):
    for _ in range(n): put(fx, rock(), st(k) + rng.uniform(.3, SHOTS[k]["dur"] * .96), g * rng.uniform(.25, 1), rng.uniform(-.7, .7))
d = SHOTS["s01b"]["dur"]; c = filt(noise(5.5), 200, 900) * env(int(5.5 * SR), .6, 2.5); put(bed, n1(c), st("s01b"), .06); put(fx, thud(38, 2.2), L("s01c", 17.3), .55)
put(fx, thud(40, 2.5), st("s02a") + .3, .8); put(fx, n1(sum(np.sin(2 * np.pi * f * T(4)) * np.exp(-T(4) * 1.1) for f in (146.8, 220, 293.7, 440))), st("s02a") + .35, .16)
for t in (14.1, 15.25, 16.9): put(fx, thud(60, .6), L("s02c", t), .35)
for t in (2.84, 3.58, 4.56, 5.4): put(fx, thud(60, .6), L("s10a", t), .35)
s0 = st("s03a")
for o in (0, .25, .35, .6, .8, 1.0, 1.1): put(fx, clank(), s0 + .5 + o, .16, rng.uniform(-.6, .6)); put(fx, servo(2.2, 130 + 60 * o), s0 + .6 + o, .05, rng.uniform(-.6, .6))
t = T(5.6); put(fx, n1(filt(noise(5.6), 2500, 9000) * env(len(t), .3, .8)), L("s05a", 4.9), .055); b = np.zeros(int(5.6 * SR))
for _ in range(150): p = rng.integers(0, len(b) - 3000); q = np.arange(2400) / SR; b[p:p + 2400] += np.sin(2 * np.pi * (rng.uniform(300, 900) * q + 2500 * q * q)) * np.exp(-q * 90) * rng.uniform(.2, 1)
put(fx, n1(b), L("s05a", 4.9), .10); put(fx, n1(sum(np.sin(2 * np.pi * f * T(3)) * np.exp(-T(3) * 1.4) for f in (293.7, 440, 587.3))), L("s05b", 16.2), .13)
# screw: pitch follows the speed seen on screen
ds = SHOTS["s06a"]["dur"]; t = T(ds); z = st("s06a"); sp = np.interp(t, [0, L("s06a", 2.3) - z, L("s06a", 3.2) - z, L("s06a", 7.2) - z, L("s06a", 8.2) - z, ds], [.55, .55, 1.9, 1.9, .14, .14]); ph = 2 * np.pi * np.cumsum(55 + 75 * sp) / SR
put(fx, n1((np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(5 * ph) + filt(noise(ds), 150, 800) * 1.2 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(sp * 1.6) / SR))) * (.35 + .4 * sp) * env(len(t), .3, .3)), z, .15)
for i in range(3): q = T(.25); put(fx, np.sin(2 * np.pi * 1320 * q) * np.exp(-q * 16), L("s06b", 10.5 + i * .8), .06)
put(fx, hyd(5.3), st("s07b") + .1, .16); put(fx, hyd(2.0), st("s07c"), .12); put(fx, clank(1.2), L("s07c", 15.9), .22)
put(fx, servo(2.2, 160), st("s08a") + .2, .09); put(fx, n1(filt(noise(1.0), 900, 5000) * env(SR, .05, .6)), L("s08a", 3.9), .12); put(fx, servo(5.0, 190), L("s08a", 4.5), .13); put(fx, thud(46, 1.2), L("s08a", 10.8), .7); put(fx, clank(), L("s08a", 10.85), .2); put(fx, hyd(.7), L("s08a", 10.95), .12)
put(fx, hyd(1.7), st("s08b") + .2, .15); put(fx, servo(2.6, 190), st("s08b") + 1.6, .1); put(fx, thud(46, 1.2), st("s08c") - 1.05, .65); put(fx, hyd(.6), st("s08c") - .95, .12); put(fx, servo(3.0, 230), L("s08c", 18.5), .10); put(fx, thud(58, 1), L("s08c", 21.5), .7); put(fx, clank(), L("s08c", 21.52), .28)
put(fx, n1(filt(noise(7.5), 90, 600) * env(int(7.5 * SR), .8, 1.2)), L("s09b", 5.6), .11)
ds = SHOTS["s10b"]["dur"]; t = T(ds); put(fx, n1(filt(noise(ds), 300, 1800) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 7 * t))) * env(len(t), .3, .3)), st("s10b"), .08)
ds = SHOTS["s11a"]["dur"]; put(bed, n1(filt(noise(ds), 60, 260)) * env(int(ds * SR), .6, .6), st("s11a"), .12)
for i in range(20): q = T(.03); put(fx, np.sin(2 * np.pi * 2100 * q) * np.exp(-q * 160), L("s11a", 5.5 + 3.6 * (i / 20)), .05)
for _ in range(34): q = T(.3); put(fx, n1(np.sin(2 * np.pi * rng.uniform(900, 1500) * q) * np.exp(-q * 45) + .5 * filt(noise(.3), 300, 2500) * np.exp(-q * 30)), st("s12a") + rng.uniform(.4, 10.8), rng.uniform(.03, .12), rng.uniform(-.8, .8))
for _ in range(7): q = T(.5); put(fx, np.sin(2 * np.pi * (900 * q + 500 * q * q)) * np.exp(-q * 14), st("s12a") + rng.uniform(.5, 10.5), .05, rng.uniform(-.8, .8))
ds = SHOTS["s12b"]["dur"]; t = T(ds); put(fx, n1(filt(noise(ds), 500, 2600) * np.abs(np.sin(1.6 * t))**3 * env(len(t), .3, .4)), st("s12b"), .10)
ds = SHOTS["s13b"]["dur"] + .7; t = T(ds); dist = np.abs(t - 5.0) + .18; x = filt(noise(ds), 50, 420) + .6 * filt(noise(ds), 500, 3000) * (.6 + .4 * np.sin(2 * np.pi * 11 * t)); put(fx, n1(x / dist**1.15) * env(len(t), .6, .5), st("s13b"), .55)
for i in range(18): put(fx, thud(75, .35), st("s13c") + .5 + i * .16, .12, -.3)
put(fx, thud(36, 3), L("s13c", 18.5), .6)
# ---------- score: D minor, warm pads, soft pulse, sparse bells; lifts to F major at the end
nt = lambda m: 440 * 2**((m - 69) / 12)
CH = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)]; CH2 = [(38, 57, 62, 64), (31, 58, 62, 67), (34, 57, 62, 65), (33, 57, 61, 64)]; BAR = 5.0
inten = lambda t: np.interp(t, [0, 18, 24.5, 26, 45, 60, 93, 104, 115, 146, 170, 184, 200, 219, 238, 248, 258, TOTAL], [.5, .8, 1, .7, .55, .6, .55, .8, .6, .65, .55, .9, .75, .55, .8, .9, 1, .9])
def pad(f, s):
    t = T(s); x = np.zeros((len(t), 2))
    for d, p in ((-.11, 0), (.10, 1), (.02, 0), (-.03, 1)):
        w = 2 * np.pi * f * 2**(d / 12) * t + rng.uniform(0, 6); x[:, p] += sum(np.sin(k * w) / k**1.9 for k in range(1, 6))
    return x * env(len(t), 1.8, 2.4)[:, None]
b = 0; tt = 0.
while tt < TOTAL:
    ch = (CH if (b // 4) % 2 == 0 else CH2)[b % 4]
    if tt > 248: ch = [(41, 57, 60, 65), (36, 55, 60, 64), (34, 58, 62, 65), (41, 57, 60, 65)][b % 4]
    I = float(inten(tt)); s = BAR + 2.2; i = int(tt * SR)
    for k, m in enumerate(ch): x = pad(nt(m), s) * (.11 if k else .20); e = min(len(mus), i + len(x)); mus[i:e] += x[:e - i] * I
    for q in range(8):                                          # heartbeat pulse
        if tt > 24 and tt < 250: u = T(.5); put(mus, np.sin(2 * np.pi * nt(ch[0]) * u) * np.exp(-u * 9), tt + q * BAR / 8, .20 * I * (1 if q % 2 == 0 else .55))
        if tt > 25 and (q * 5 + b * 3) % 8 in (0, 3, 5): m = ch[1 + (q + b) % 3] + 12; u = T(2.4); put(mus, (np.sin(2 * np.pi * nt(m) * u) + .3 * np.sin(4 * np.pi * nt(m) * u) * np.exp(-u * 3)) * np.exp(-u * 2.4) * np.minimum(1, u * 200), tt + q * BAR / 8, .055 * I, .5 * np.sin(q * 2.4 + b))
    b += 1; tt += BAR
ir = np.stack([noise(2.8) * np.exp(-T(2.8) * 2.3) for _ in "lr"], 1); ir = np.stack([filt(ir[:, k], 180, 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0))
wet = lambda x: np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1)
mus = mus * .75 + wet(mus) * .45; fx = fx + wet(fx) * .22
vo = np.zeros(len(mus))
HI = os.environ.get("FILM_LANG") == "hi"; B = "build/hi" if HI else "build"                       # Hindi voice is one file, already placed on the film's timing
for n in ([0] if HI else DUR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "build/hi/vo.wav" if HI else f"audio/n{n:02d}.flac", "-af", "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3600:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.5", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float); i = 0 if HI else int(OFF[n] * SR); x = x[:len(vo) - i]; vo[i:i + len(x)] += x
k = np.abs(vo); act = sosfiltfilt(butter(1, 2.2, fs=SR, output="sos"), (k > .012).astype(float)).clip(0, 1); act = np.minimum(1, act * 1.35)
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4]**2).mean()); vo *= .13 / rms(vo); mus *= .050 / rms(mus); bed *= .9; fx *= .55
mix = mus * (1 - .62 * act[:, None]) + bed * .24 * (1 - .60 * act[:, None]) + fx * (1 - .52 * act[:, None]); v2 = np.stack([vo, vo], 1); out = (mix + v2)[:N]
e = np.ones(N); e[:int(.8 * SR)] = np.linspace(0, 1, int(.8 * SR)); e[-int(1.6 * SR):] = np.linspace(1, 0, int(1.6 * SR)); out *= e[:, None]
vr = [20 * np.log10(rms(v2[int(OFF[n] * SR):int((OFF[n] + DUR[n]) * SR)][:, 0]) / rms((mix[int(OFF[n] * SR):int((OFF[n] + DUR[n]) * SR)][:, 0]))) for n in DUR]; print("voice above backing, dB:", [round(x, 1) for x in vr])
pk = np.abs(out).max(); print("peak", pk); wavfile.write(f"{B}/mix_raw.wav", SR, (out / max(1, pk / .97)).astype(np.float32))
m = subprocess.run(f"ffmpeg -hide_banner -i {B}/mix_raw.wav -af loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json -f null -", shell=True, capture_output=True, text=True).stderr; import json; j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
subprocess.run(f"ffmpeg -v error -y -i {B}/mix_raw.wav -af loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 {B}/mix.wav", shell=True, check=True)
print(subprocess.run(f"ffmpeg -hide_banner -i {B}/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12", shell=True, capture_output=True, text=True).stdout)

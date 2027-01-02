"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from bagtable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/bagframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
L = [[*x, ''] for x in json.load(open(HERE + '/../audio/captions.json'))]      # Hindi in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'bagcap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
with open(W + 'bagcap.ass', 'a') as h:      # cover title, labels, force meter
    for y, k, c, t_ in ((290, 108, 'FFFFFF', 'PLAN SAHI THA'), (425, 104, '1478F0', 'GEND UPAR'), (550, 104, '1478F0', 'KYUN GAYI?')):
        h.write(f'Dialogue: 3,{ts(-COVER / 24)},{ts(0)},C,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{k}\\bord9\\1c&H{c}&}}{t_}\n')
    lab = lambda a, b, y_, k, t_, c='FFFFFF': h.write(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos(540,{y_})\\fs{k}\\bord4\\1c&H{c}&\\fad(120,120)}}{t_}\n")
    S_ = lambda k: SHOTS[k][0] / 24; E_ = lambda k: SHOTS[k][1] / 24
    lab(S_('g05'), E_('g05'), 250, 36, '3D reconstruction'); lab(S_('g08'), E_('g08'), 250, 60, 'BAGGIO KE GOAL'); lab(S_('g09'), E_('g09'), 250, 60, 'SEMI-FINAL'); lab(S_('g12'), E_('g12'), 250, 60, 'BRAZIL 3-2 AAGE'); lab(S_('g17'), E_('g17'), 250, 60, 'BRAZIL KA KEEPER'); lab(S_('g18'), E_('g18'), 250, 70, 'PLAN: BEECH MEIN', '1478F0'); lab(S_('g21') + .9, E_('g21'), 250, 84, '3 METRE', '1478F0'); lab(S_('g23'), E_('g23'), 250, 60, 'AGAR GOAL HOTA...'); lab(S_('g24'), E_('g24'), 250, 60, 'BRAZIL: 1 KICK BAAKI'); lab(S_('g25'), E_('g25'), 250, 60, 'BORDEAUX 1998'); lab(S_('g28'), E_('g28'), 250, 60, 'JOHANNESBURG 2010')
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'g05', C(38, 45, 50, 53)), ('g05', 'g07', C(41, 48, 53, 57)), ('g07', 'g09', C(43, 50, 55, 59)), ('g09', 'g10', C(38, 45, 50, 53)), ('g10', 'g12', C(41, 48, 53, 56)), ('g12', 'g14', C(36, 43, 48, 51)), ('g14', 'g16', C(43, 50, 55, 58)), ('g16', 'g19', C(41, 48, 53, 57)), ('g19', 'g21', C(43, 50, 55, 59)), ('g21', 'g23', C(36, 43, 48, 51)), ('g23', 'g25', C(41, 48, 53, 56)), ('g25', 'g27', C(45, 52, 57, 60)), ('g27', 'g28', C(48, 55, 60, 64)), ('g28', None, C(38, 45, 50, 53))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
def hit(f=55, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
def crowd(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = bp(rng.normal(size=m), 350, 1900) * (1 + .35 * lp(rng.normal(size=m), 3) / .01 * .02); put(fx, t0, x * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
imp = lambda s, f: st(s) + f / 24
def thud(f=70, d=.35): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .5 * lp(rng.normal(size=len(t)), 900) * np.exp(-t * 40)
def crack():      # ball off the middle of the bat
    x = np.zeros(int(.4 * SR)); t = np.arange(len(x)) / SR; return (np.sin(2 * np.pi * 620 * t) + .7 * np.sin(2 * np.pi * 1340 * t) + .4 * np.sin(2 * np.pi * 2650 * t) + .7 * bp(rng.normal(size=len(t)), 700, 7000)) * np.exp(-t * 38)
def beat(t0, t1, dt, g0, g1):      # heartbeat that builds through the run-up
    q = np.arange(t0, t1, dt)
    for i, t in enumerate(q): put(fx, t, hit(48, .4), g0 + (g1 - g0) * i / max(1, len(q) - 1)); put(fx, t + .17, hit(44, .3), .6 * (g0 + (g1 - g0) * i / max(1, len(q) - 1)))
def kick(): t = np.arange(int(.3 * SR)) / SR; return np.sin(2 * np.pi * (95 * t + 40 * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * 20) + .5 * bp(rng.normal(size=len(t)), 300, 2500) * np.exp(-t * 55)
def clang(): t = np.arange(int(1.1 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((410, 1, 5), (1130, .6, 7), (2210, .35, 10), (3480, .2, 14)))
def whistle(d=.6): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * 2900 * t + 5 * np.sin(2 * np.pi * 38 * t)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .05, 0, 1)
def slap(): t = np.arange(int(.2 * SR)) / SR; return bp(rng.normal(size=len(t)), 500, 4000) * np.exp(-t * 60) + .7 * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 35)
crowd(0, st('g03'), .045); crowd(st('g03'), st('g05'), .018); crowd(st('g05'), st('g16'), .045); crowd(st('g16'), st('g19'), .018); crowd(st('g19'), DUR, .042)
def bat_(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), hit(52, .5), g * .5); put(fx, max(0, imp(s, f) - .22), whoosh(.4), .12)
def wicket(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), clang(), .02); put(fx, imp(s, f), hit(48, .8), g * .9)
def roll_(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; put(fx, t0, lp(rng.normal(size=m), 260) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * np.clip(t / .15, 0, 1) * np.clip((t[-1] - t) / .25, 0, 1), g)
def feet(s, f0, f1, step=8, g=.10): [put(fx, imp(s, f), thud(60, .25), g) for f in range(f0, f1, step)]
def roar(s, f, g=.24, d=2.2): crowd(imp(s, f), min(DUR, imp(s, f) + d), g); crowd(imp(s, f + 4), min(DUR, imp(s, f) + d * .6), g * .7)
def rustle(d=.25): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 1500, 9000) * np.exp(-t * 16) * np.clip(t / .01, 0, 1)
def boo(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = sum(np.sin(2 * np.pi * (f * t + .6 * np.sin(2 * np.pi * (.7 + i * .13) * t + i)) + i) for i, f in enumerate((148, 155, 163, 171, 182, 196))); put(fx, t0, lp(x + .5 * np.sin(2 * np.pi * 310 * t), 700) * np.clip(t / .5, 0, 1) * np.clip((t1 - t0 - t) / .5, 0, 1), g)
def thump(s, f, g=.34): put(fx, imp(s, f), thud(90, .3), g); put(fx, imp(s, f), slap(), g * .4)
def boot(s, f, g=.36): put(fx, imp(s, f), kick(), g); put(fx, max(0, imp(s, f) - .2), whoosh(.35), .10)
beat(0, imp('g01', 36), .45, .18, .40); feet('g01', 20, 38, 6, .08); boot('g01', 40, .42); put(fx, imp('g02', 1), whoosh(.5), .14); roar('g02', 4, .18, 1.8)
beat(st('g03') + .3, st('g04'), .6, .12, .22); put(fx, st('g04') - .1, whoosh(.5), .16); roar('g05', 1, .14, 2.4); roar('g07', 1, .22, 1.8); feet('g07', 1, 48, 7, .08); [put(fx, imp('g08', f), hit(56, .4), .28) for f in (6, 14, 22)]
put(fx, imp('g09', 3), hit(44, .8), .30); beat(st('g09') + .5, st('g10'), .5, .14, .26); [put(fx, imp('g10', f), hit(56, .4), .26) for f in (1, 8)]; boot('g11', 12, .36); roar('g11', 22, .18, 1.4)
feet('g12', 5, 60, 14, .10); beat(st('g12'), imp('g13', 10), .46, .18, .44); boot('g13', 15, .46); put(fx, imp('g14', 2), whoosh(.6), .20); roar('g14', 8, .30, 3.); roar('g15', 1, .26, 2.2); feet('g15', 1, 48, 6, .07)
put(fx, st('g16'), hit(44, 1.), .28); m_ = (SHOTS['g17'][1] - SHOTS['g17'][0]) // 2; [(put(fx, imp('g17', f), whoosh(.5), .16), put(fx, imp('g17', f + 14), thud(55, .45), .30)) for f in (9, m_ + 8)]; put(fx, imp('g18', 3), whoosh(.5), .18); [put(fx, imp('g18', f), hit(60, .4), .26) for f in (14, 15)]
put(fx, imp('g19', 8), whoosh(.6), .18); put(fx, imp('g19', 29), thud(55, .45), .34); roar('g19', 10, .12, 1.4); [put(fx, imp('g20', f), hit(60, .4), .24) for f in (4, 8)]
put(fx, st('g21'), whoosh(.9), .24); roar('g21', 14, .16, 1.6); beat(st('g22'), st('g23') - .1, .6, .12, .24); boot('g23', 9, .38); put(fx, imp('g23', 23), slap(), .22); roar('g23', 24, .16, 1.); beat(st('g24'), st('g25') - .2, .5, .16, .34)
put(fx, st('g25') - .2, whoosh(.6), .20); feet('g25', 5, 46, 14, .10); beat(st('g25'), imp('g26', 30), .5, .16, .40); boot('g26', 34, .42); put(fx, imp('g27', 7), slap(), .26); roar('g27', 3, .34, 2.4)
put(fx, st('g28') - .2, whoosh(.6), .20); put(fx, imp('g28', 15), slap(), .44); put(fx, imp('g28', 15), hit(50, .6), .34); roar('g28', 16, .22, 1.6); roar('g29', 1, .24, 1.6); beat(st('g30') + .1, DUR - .4, .5, .14, .30)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'bagmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'bagmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'bagmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'baglist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'baglist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'bagmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,eq=gamma=1.10:saturation=1.06,vignette=PI/9,noise=alls=2:allf=t,ass={W}bagcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

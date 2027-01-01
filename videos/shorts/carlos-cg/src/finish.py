"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from lyontable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/carframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
L = [[*x, ''] for x in json.load(open(HERE + '/../audio/captions.json'))]      # Hindi in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'carcap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
with open(W + 'carcap.ass', 'a') as h:
    for y, k, c, t_ in ((300, 128, 'FFFFFF', 'GEND BAHAR JA RAHI THI'), (430, 128, '20D2FA', 'PHIR GOL KAISE HUA?')):      # cover title
        h.write(f'Dialogue: 3,{ts(-COVER / 24)},{ts(0)},C,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{min(k, 84)}\\bord8\\1c&H{c}&}}{t_}\n')
    a0 = SHOTS['c06'][0] + 30
    for k in range(0, 36): h.write(f"Dialogue: 1,{ts((a0 + k * .9) / 24)},{ts((a0 + (k + 1) * .9) / 24) if k < 35 else ts(SHOTS['c07'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,330)\\fs150\\bord8\\1c&H20D2FA&}}{k} m\n")
    h.write(f"Dialogue: 1,{ts(SHOTS['c19'][0] / 24 + .3)},{ts(SHOTS['c20'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,330)\\fs150\\bord8\\1c&H20D2FA&\\fad(80,0)}}35 m\n")
    h.write(f"Dialogue: 1,{ts(SHOTS['c22'][0] / 24 + .25)},{ts(SHOTS['c23'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,330)\\fs110\\bord8\\1c&H2A48F5&\\fad(80,0)}}SIRF 17 m\n")
    h.write(f"Dialogue: 1,{ts(SHOTS['c04'][0] / 24)},{ts(SHOTS['c05'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,250)\\fs36\\bord3\\fad(150,150)}}3D reconstruction\n")
    for a, b, t_ in (('c18', 'c19', 'WIND + SPIN'),): h.write(f"Dialogue: 1,{ts((SHOTS[a][0] + 60) / 24)},{ts(SHOTS[b][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,330)\\fs84\\bord7\\1c&H20D2FA&\\fad(100,0)}}MAGNUS EFFECT\n")
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'c04', C(38, 45, 50, 53)), ('c04', 'c06', C(41, 48, 53, 57)), ('c06', 'c08', C(43, 50, 55, 58)), ('c08', 'c11', C(38, 45, 50, 53)), ('c11', 'c13', C(41, 48, 53, 57)), ('c13', 'c15', C(45, 52, 57, 60)), ('c15', 'c17', C(48, 55, 60, 64)), ('c17', 'c18', C(38, 45, 50, 53)), ('c18', 'c20', C(41, 48, 53, 57)), ('c20', 'c22', C(43, 50, 55, 58)), ('c22', 'c23', C(41, 48, 53, 57)), ('c23', 'c24', C(45, 52, 57, 60)), ('c24', 0, C(38, 45, 50, 53))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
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
crowd(0, DUR, .045)
def bat_(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), hit(52, .5), g * .5); put(fx, max(0, imp(s, f) - .22), whoosh(.4), .12)
def wicket(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), clang(), .02); put(fx, imp(s, f), hit(48, .8), g * .9)
def roll_(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; put(fx, t0, lp(rng.normal(size=m), 260) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * np.clip(t / .15, 0, 1) * np.clip((t[-1] - t) / .25, 0, 1), g)
def feet(s, f0, f1, step=8, g=.10): [put(fx, imp(s, f), thud(60, .25), g) for f in range(f0, f1, step)]
def roar(s, f, g=.24, d=2.2): crowd(imp(s, f), min(DUR, imp(s, f) + d), g); crowd(imp(s, f + 4), min(DUR, imp(s, f) + d * .6), g * .7)
def shoot(s, f, g=.5): put(fx, max(0, imp(s, f) - .25), whoosh(.4), .12); put(fx, imp(s, f), kick(), g); put(fx, imp(s, f), slap(), g * .5); put(fx, imp(s, f), hit(48, .7), g * .7)
put(fx, 0, whoosh(.9), .30); put(fx, .1, kick(), .25); roar('c01', 1, .10, 2.); put(fx, imp('c02', 16), whoosh(.55), .30); put(fx, imp('c02', 20), hit(48, .6), .26); beat(st('c03') + .2, st('c04') - .1, .58, .14, .30)
roar('c04', 1, .14, 2.6); put(fx, imp('c06', 2), whistle(.45), .05); put(fx, imp('c06', 30), whoosh(1.3), .12)
for i in range(36): put(fx, imp('c06', 30 + .9 * i), hit(90, .12), .07)
put(fx, imp('c06', 62), hit(50, .7), .32); beat(st('c07'), st('c08'), .5, .16, .24); put(fx, imp('c08', 20), hit(50, .8), .34); roar('c08', 20, .12, 1.8); feet('c08', 4, 46, 14, .08)
for s_ in ('c09', 'c10'): put(fx, st(s_) - .05, whoosh(.4), .14); put(fx, imp(s_, 12), hit(50, .5), .22)
feet('c11', 2, 42, 7, .18); beat(st('c11'), st('c12'), .34, .16, .34); shoot('c12', 11, .62); put(fx, imp('c13', 5), whoosh(1.4), .20); beat(st('c13') + .4, st('c14'), .42, .12, .24); roll_(st('c13') + .6, imp('c15', 11), .22)
put(fx, imp('c14', 8), whoosh(.9), .34); put(fx, imp('c15', 11), clang(), .17); put(fx, imp('c15', 11), hit(46, .9), .42); put(fx, imp('c15', 24), slap(), .2); roar('c15', 18, .30, 3.6); roar('c16', 1, .14, 2.4); put(fx, imp('c15', 30), whistle(.7), .04)
put(fx, st('c17') - .1, whoosh(.45), .18); put(fx, imp('c17', 6), hit(44, .9), .3); put(fx, st('c18'), .6 * whoosh(2.2), .16); put(fx, st('c18') + 2.1, .6 * whoosh(2.2), .14); put(fx, imp('c18', 32), hit(56, .5), .26); put(fx, imp('c18', 80), hit(50, .5), .22)
beat(st('c19'), st('c20') - .2, .5, .14, .24); put(fx, imp('c19', 32), hit(44, .9), .34); put(fx, st('c20') - .1, whoosh(.5), .16); put(fx, st('c20') + .5, .5 * whoosh(3.2), .12); put(fx, imp('c20', 60), hit(48, .6), .2)
put(fx, st('c21'), whoosh(1.7), .2); put(fx, imp('c21', 42), hit(50, .7), .32); put(fx, st('c22') - .1, whoosh(.5), .16); put(fx, imp('c22', 8), kick(), .28); put(fx, imp('c22', 42), hit(44, .8), .28)
put(fx, st('c23') - .1, whoosh(.5), .16); feet('c23', 3, 32, 13, .08); put(fx, imp('c23', 48), hit(48, .7), .24); beat(st('c23') + 2.2, st('c24'), .56, .12, .24); put(fx, st('c24') - .15, whoosh(.55), .2); feet('c24', 4, 70, 13, .10); beat(st('c24') + .3, DUR - .6, .5, .16, .34); put(fx, imp('c25', 27), slap(), .30)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'carmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'carmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'carmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'carlist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'carlist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'carmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,eq=gamma=1.10:saturation=1.06,vignette=PI/9,noise=alls=2:allf=t,ass={W}carcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

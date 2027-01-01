"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from fintable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/dhoframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
L = [[*x, ''] for x in json.load(open(HERE + '/../audio/captions.json'))]      # Hindi in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'dhocap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
with open(W + 'dhocap.ass', 'a') as h:      # cover title, last-over tracker, six counter
    for y, k, c, t_ in ((300, 104, 'FFFFFF', '6 GEND, 13 RUN'), (430, 112, '1478F0', 'JOGINDER HI'), (555, 112, '1478F0', 'KYUN?')):
        h.write(f'Dialogue: 3,{ts(-COVER / 24)},{ts(0)},C,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{k}\\bord9\\1c&H{c}&}}{t_}\n')
    box = 'm 0 14 b 0 5 5 0 14 0 l 136 0 b 145 0 150 5 150 14 l 150 96 b 150 105 145 110 136 110 l 14 110 b 5 110 0 105 0 96 l 0 14'
    def cell(x, y, a, b, t, on, big=84):
        h.write(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an7\\pos({x},{y})\\bord3\\shad0\\1c&H{'1478F0' if on else '2A1A10'}&\\1a&H{'00' if on else '50'}&\\3c&HFFFFFF&\\p1}}{box}\n")
        if on: h.write(f'Dialogue: 2,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos({x + 75},{y + 55})\\fs{big}\\bord2\\fscx190\\fscy190\\t(0,140,\\fscx100\\fscy100)}}{t}\n')
    A, E_ = SHOTS['f10'][0] / 24, SHOTS['f17'][0] / 24; at = [(SHOTS[s_][0] + f) / 24 for s_, f in (('f10', 17), ('f11', 30), ('f12', 15))]
    for i, (t, lab) in enumerate(zip(at, ('WD', '0', '6'))): cell(291 + i * 174, 275, A, t, '', 0); cell(291 + i * 174, 275, t, E_, lab, 1, 72 if lab == 'WD' else 92)
    need = [(A, '13 RUN, 6 GEND'), (at[0], '12 RUN, 6 GEND'), (at[1], '12 RUN, 5 GEND'), (at[2], '6 RUN, 4 GEND'), (E_, '')]
    for (a, t), (b, _) in zip(need, need[1:]): h.write(f'Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos(540,222)\\fs50\\bord4}}CHAHIYE: {t}\n')
    b = SHOTS['f21'][1] / 24; a = SHOTS['f20'][0] / 24; six = [imp_ / 24 for imp_ in (SHOTS['f20'][0] + 17, SHOTS['f21'][0] + 9, SHOTS['f21'][0] + 20)]
    h.write(f'Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos(540,222)\\fs50\\bord4}}HARBHAJAN KA OVER\n')
    for i, t in enumerate(six): cell(291 + i * 174, 275, a, t, '', 0); cell(291 + i * 174, 275, t, b, '6', 1, 92)
    h.write(f"Dialogue: 1,{ts(SHOTS['f05'][0] / 24)},{ts(SHOTS['f06'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,250)\\fs36\\bord3\\fad(150,150)}}3D reconstruction\n")
    h.write(f"Dialogue: 1,{ts(SHOTS['f24'][0] / 24)},{ts(SHOTS['f25'][1] / 24)},C,,0,0,0,,{{\\an5\\pos(540,250)\\fs50\\bord4}}SEMI-FINAL vs AUSTRALIA\n")
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'f05', C(38, 45, 50, 53)), ('f05', 'f07', C(41, 48, 53, 57)), ('f07', 'f08', C(43, 50, 55, 58)), ('f08', 'f10', C(38, 45, 50, 53)), ('f10', 'f12', C(41, 48, 53, 56)), ('f12', 'f14', C(43, 50, 55, 58)), ('f14', 'f17', C(45, 52, 57, 60)), ('f17', 'f19', C(48, 55, 60, 64)), ('f19', 'f20', C(38, 45, 50, 53)), ('f20', 'f22', C(41, 48, 53, 57)), ('f22', 'f24', C(43, 50, 55, 59)), ('f24', 'f26', C(45, 52, 57, 60)), ('f26', 'f28', C(48, 55, 60, 64)), ('f28', 'f30', C(41, 48, 53, 56)), ('f30', None, C(38, 45, 50, 53))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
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
beat(0, st('f03'), .5, .16, .30); feet('f01', 3, 46, 7, .10); put(fx, imp('f02', 23), slap(), .30); put(fx, st('f02') - .15, whoosh(.4), .14)
beat(st('f03'), st('f05') - .1, .55, .14, .28); feet('f04', 5, 52, 13, .10)
roar('f05', 1, .14, 2.4); [put(fx, imp('f07', f), hit(56, .4), .26) for f in (1, 14)]; roar('f08', 1, .20, 1.7); beat(st('f09'), st('f10') - .1, .46, .16, .32)
put(fx, imp('f10', 17), thud(), .26); put(fx, imp('f10', 22), whoosh(.3), .16); roar('f10', 20, .12, 1.0)
put(fx, imp('f11', 19), whoosh(.35), .30); put(fx, imp('f11', 30), slap(), .30); roar('f11', 30, .14, 1.2); beat(st('f11'), imp('f11', 20), .36, .18, .30)
bat_('f12', 15, .36); roar('f12', 16, .24, 1.9); beat(st('f13'), st('f14') + .4, .42, .18, .38); feet('f13', 4, 46, 12, .10)
bat_('f14', 21, .30); beat(st('f15') - .3, imp('f17', 4), .30, .22, .44); roll_(st('f14') + 1.1, imp('f17', 5), .24)
put(fx, imp('f17', 6), slap(), .42); put(fx, imp('f17', 6), hit(46, .9), .36); roar('f17', 7, .30, 3.6); roar('f18', 1, .20, 2.2)
beat(st('f19'), st('f20') - .1, .5, .16, .28); put(fx, imp('f19', 2), hit(44, .9), .30)
bat_('f20', 17, .32); roar('f20', 18, .16, 1.6); bat_('f21', 9, .32); bat_('f21', 20, .28); roar('f21', 10, .18, 1.3)
feet('f22', 5, 52, 13, .10); beat(st('f22'), st('f23'), .6, .12, .22); wicket('f23', 13, .34); roar('f23', 14, .12, 1.0)
feet('f24', 3, 46, 7, .12); beat(st('f24'), st('f25'), .36, .16, .32); roar('f25', 1, .24, 1.6)
beat(st('f26'), st('f28') - .1, .62, .14, .26); put(fx, imp('f27', 12), hit(50, .7), .28)
put(fx, st('f28') - .2, whoosh(.6), .22); feet('f28', 4, 42, 8, .10); put(fx, imp('f29', 17), thud(90, .3), .34); roar('f29', 18, .16, 1.6); put(fx, imp('f30', 3), whistle(.55), .05); put(fx, imp('f30', 17), hit(46, .9), .34); roar('f30', 18, .14, 2.); feet('f31', 5, 60, 14, .10); beat(st('f31'), DUR - .5, .56, .14, .30)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'dhomix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'dhomix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'dhomix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'dholist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'dholist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'dhomix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,eq=gamma=1.10:saturation=1.06,vignette=PI/9,noise=alls=2:allf=t,ass={W}dhocap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

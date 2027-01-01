"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from yuvtable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/yuvframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
L = [[*x, ''] for x in json.load(open(HERE + '/../audio/captions.json'))]      # Hindi in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'yuvcap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
HIT = {'d08': 22, 'd09': 16, 'd10': 14, 'd11': 33, 'd12': 18, 'd14': 19}; FROM, TO = SHOTS['d08'][0] / 24, SHOTS['d15'][0] / 24      # frame of each six
with open(W + 'yuvcap.ass', 'a') as h:      # TV-style over tracker, top of the picture
    for y, k, c, t_ in ((330, 150, 'FFFFFF', '6 GEND, 6 CHHAKKE'), (500, 104, '1478F0', 'FLINTOFF NE'), (620, 104, '1478F0', 'KYA KAHA THA?')):      # cover title
        h.write(f'Dialogue: 3,{ts(-COVER / 24)},{ts(0)},C,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{min(k, 112)}\\bord9\\1c&H{c}&}}{t_}\n')
    at = [(SHOTS[s][0] + f) / 24 for s, f in HIT.items()]; box = 'm 0 14 b 0 5 5 0 14 0 l 96 0 b 105 0 110 5 110 14 l 110 96 b 110 105 105 110 96 110 l 14 110 b 5 110 0 105 0 96 l 0 14'
    h.write(f'Dialogue: 1,{ts(FROM)},{ts(TO)},C,,0,0,0,,{{\\an5\\pos(540,232)\\fs44\\bord3\\fad(150,100)}}OVER 19  •  BROAD\n')
    for i, t in enumerate(at):
        x = 165 + i * 128; 
        h.write(f'Dialogue: 1,{ts(FROM)},{ts(t)},C,,0,0,0,,{{\\an7\\pos({x},275)\\bord3\\shad0\\1c&H2A1A10&\\1a&H50&\\3c&HFFFFFF&\\3a&H60&\\p1}}{box}\n'); h.write(f'Dialogue: 1,{ts(t)},{ts(TO)},C,,0,0,0,,{{\\an7\\pos({x},275)\\bord3\\shad0\\1c&H1478F0&\\3c&HFFFFFF&\\p1}}{box}\n'); h.write(f'Dialogue: 2,{ts(t)},{ts(TO)},C,,0,0,0,,{{\\an5\\pos({x + 55},330)\\fs96\\bord2\\fscx190\\fscy190\\t(0,140,\\fscx100\\fscy100)}}6\n')
    h.write(f"Dialogue: 1,{ts(SHOTS['d04'][0] / 24)},{ts(SHOTS['d05'][0] / 24)},C,,0,0,0,,{{\\an5\\pos(540,250)\\fs36\\bord3\\fad(150,150)}}3D reconstruction\n")
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'd04', C(38, 45, 50, 53)), ('d04', 'd06', C(41, 48, 53, 57)), ('d06', 'd07', C(43, 50, 55, 58)), ('d07', 'd08', C(38, 45, 50, 53)), ('d08', 'd10', C(41, 48, 53, 57)), ('d10', 'd12', C(43, 50, 55, 59)), ('d12', 'd13', C(45, 52, 57, 60)), ('d13', 'd14', C(38, 45, 50, 53)), ('d14', 'd18', C(48, 55, 60, 64)), ('d18', 'd20', C(38, 45, 50, 53)), ('d20', 'd21', C(41, 48, 53, 57)), ('d21', 'd23', C(43, 50, 55, 58)), ('d23', 'd25', C(45, 52, 57, 60)), ('d25', 'd26', C(41, 48, 53, 57)), ('d26', None, C(38, 45, 50, 53))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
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
bat_('d01', 17, .36); roar('d01', 18, .26, 1.8); beat(st('d02'), st('d04') - .1, .55, .14, .28)
roar('d04', 1, .14, 2.4); feet('d06', 4, 34, 9, .12); beat(st('d06'), st('d07'), .46, .14, .30); feet('d07', 4, 66, 12, .10); beat(st('d07') + .4, st('d08') - .1, .5, .14, .28)
for q, (s_, f) in enumerate(HIT.items()):
    if s_ != 'd12': bat_(s_, f, .30 + .02 * q)
    else: put(fx, imp(s_, f), thud(), .3); bat_(s_, 2, .26)
    roar(s_, f + 1, .15 + .025 * q, 1.5 if s_ != 'd14' else 3.4)
feet('d13', 3, 46, 7, .14); beat(st('d13'), st('d14') + .5, .34, .18, .40); roll_(st('d13') + .5, imp('d14', 18), .26)
for i in range(6): put(fx, imp('d15', 2 + 3 * i), hit(60 + 4 * i, .3), .20)
put(fx, imp('d15', 18), hit(50, .8), .34); roar('d16', 1, .22, 2.); roar('d17', 1, .24, 2.4)
beat(st('d18'), st('d21'), .62, .16, .30); put(fx, imp('d19', 16), hit(44, .9), .34); put(fx, imp('d20', 24), whoosh(.4), .16); put(fx, imp('d20', 30), hit(50, .7), .26)
for s_ in ('d21', 'd22'): put(fx, st(s_) - .05, whoosh(.45), .16); put(fx, imp(s_, 14), hit(50, .5), .22)
put(fx, st('d23') - .2, whoosh(.6), .22); bat_('d23', 20, .30); roar('d23', 21, .16, 2.6)
for i in range(5): put(fx, imp('d24', 2 + 7 * i), .7 * crack(), .16)
put(fx, st('d25') - .2, whoosh(.6), .22); feet('d25', 5, 80, 13, .10); beat(st('d25'), DUR - .6, .56, .14, .34); put(fx, imp('d26', 34), slap(), .30); roll_(imp('d26', 36), DUR - .2, .24)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'yuvmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'yuvmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'yuvmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'yuvlist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
SEP = f"'between(t,{(SHOTS['d23'][0] + COVER) / 24:.3f},{(SHOTS['d25'][0] + COVER) / 24 - .001:.3f})'"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'yuvlist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'yuvmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,eq=saturation=.42:contrast=1.04:enable={SEP},colorbalance=rm=.10:bm=-.10:enable={SEP},eq=gamma=1.10:saturation=1.06,vignette=PI/9,noise=alls=2:allf=t,ass={W}yuvcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

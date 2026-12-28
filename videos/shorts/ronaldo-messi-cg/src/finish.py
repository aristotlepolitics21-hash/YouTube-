"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir] [--hi for the Hindi voice and captions]"""
import subprocess, sys, os, json, numpy as np
HI = '--hi' in sys.argv; sys.argv = [x for x in sys.argv if x != '--hi']
from rtable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else '/root/work/rframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + ('/../audio/narration.hi.mp3' if HI else '/../audio/narration.mp3'); W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
# captions follow the narration word by word: (number of spoken words, caption)
CAP = [(1, 'Ronaldo...'), (2, 'or Messi?'), (2, 'six rounds'), (2, 'ONE WINNER'), (2, 'round one'), (2, 'career goals'), (1, 'Ronaldo'), (1, '992'), (1, 'Messi'), (1, '937'), (3, '1–0 Ronaldo!'),
       (2, 'round two'), (3, "the Ballon d'Or"), (3, 'Ronaldo has 5'), (3, 'Messi has 8!'), (2, '1–1'), (3, 'Champions League titles'), (1, 'Messi'), (1, '4'), (1, 'Ronaldo'), (1, '5!'), (3, '2–1 Ronaldo'),
       (3, 'the World Cup'), (3, 'Messi lifted it'), (2, 'in 2022'), (3, 'Ronaldo never has'), (2, '2–2!'), (4, 'goals for their country'), (1, 'Messi'), (1, '126'), (1, 'Ronaldo'), (1, '146!'), (2, '3–2'),
       (2, 'last round'), (4, 'goals at World Cups'), (1, 'Ronaldo'), (1, '11'), (1, 'Messi...'), (1, '21!'), (2, '3–3'), (3, 'after twenty years'), (2, 'still level'), (3, 'so YOU decide'), (1, 'Ronaldo...'), (2, 'or Messi?')]
# scoreboard: (time, red, blue) and round names
SCORE = [(3.6, 0, 0), (9.36, 1, 0), (16.54, 1, 1), (21.9, 2, 1), (28.7, 2, 2), (34.47, 3, 2), (40.15, 3, 3)]
ROUND = [(3.6, 11.3, 'ROUND 1  •  CAREER GOALS'), (11.33, 17.38, "ROUND 2  •  BALLON D'OR"), (17.41, 23.5, 'ROUND 3  •  CHAMPIONS LEAGUES'), (23.54, 29.5, 'ROUND 4  •  WORLD CUP'), (29.54, 35.3, 'ROUND 5  •  INTERNATIONAL GOALS'), (35.33, 40.9, 'ROUND 6  •  WORLD CUP GOALS')]
if HI: ROUND = [(a, b, t) for (a, b, _), t in zip(ROUND, ('राउंड 1  •  करियर गोल', 'राउंड 2  •  बैलन डी’ओर', 'राउंड 3  •  चैंपियंस लीग', 'राउंड 4  •  वर्ल्ड कप', 'राउंड 5  •  देश के लिए गोल', 'राउंड 6  •  वर्ल्ड कप के गोल'))]
BIG = '\\fs112' if HI else ''; FN = '\\fnMukta ExtraBold' if HI else ''; NOTE = 'आधिकारिक गोल, 26 दिसंबर 2026 तक' if HI else 'official goals, as of 26 December 2026'
END = 44.3
w = json.load(open(HERE + '/../audio/narration.words.json')); i = 0; L = []
for n, t in CAP: L.append([w[i][2], w[i + n - 1][3], t, ' '.join(x[1] for x in w[i:i + n])]); i += n
assert i == len(w), (i, len(w))
if HI: L = [c + [''] for c in json.load(open(HERE + '/../audio/captions.hi.json'))]
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'rcap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: H,Open Sans ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{{BIG}\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100){FN}}}{t}\n')
    box = lambda a, b, x0, x1, y0, y1, c, al='10': h.write(f"Dialogue: 1,{ts(a)},{ts(b)},H,,0,0,0,,{{\\an7\\pos(0,0)\\1c&H{c}&\\1a&H{al}&\\p1}}m {x0} {y0} l {x1} {y0} {x1} {y1} {x0} {y1}{{\\p0}}\n")
    txt = lambda a, b, x, y_, t, fs, c='FFFFFF', fx='': h.write(f"Dialogue: 2,{ts(a)},{ts(b)},H,,0,0,0,,{{\\pos({x},{y_})\\fs{fs}\\1c&H{c}&{fx}}}{t}\n")
    a0 = SCORE[0][0]; Y0, Y1 = 120, 208; ym_ = (Y0 + Y1) // 2
    box(a0, END, 110, 420, Y0, Y1, '1C10B8'); box(a0, END, 660, 970, Y0, Y1, 'D88A2A'); box(a0, END, 420, 660, Y0, Y1, '181210'); txt(a0, END, 265, ym_, 'RONALDO', 52); txt(a0, END, 815, ym_, 'MESSI', 52); txt(a0, END, 540, ym_, '–', 60)
    for i, (t, r, b) in enumerate(SCORE):
        e = SCORE[i + 1][0] if i + 1 < len(SCORE) else END; p = SCORE[i - 1] if i else (0, r, b); pop = '\\fscx190\\fscy190\\t(0,220,\\fscx100\\fscy100)'
        for x, v, o in ((480, r, p[1]), (600, b, p[2])): txt(t, e, x, ym_, v, 72, '30D8FF' if v != o else 'FFFFFF', pop if v != o else '')
    for a, b, t in ROUND: box(a, b, 180, 900, Y1 + 8, Y1 + 70, 'F4F4F4'); txt(a, b, 540, Y1 + 39, t, 56 if HI else 38, '201410', FN)
    txt(a0, 11.3, 540, Y1 + 96, NOTE, 40 if HI else 28, 'E8E8E8', FN)
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'r03', C(45, 52, 57, 60)), ('r03', 'r07', C(41, 48, 53, 57)), ('r07', 'r09', C(43, 50, 55, 59)), ('r09', 'r12', C(45, 52, 57, 60)), ('r12', 'r14', C(41, 48, 53, 57)), ('r14', 'r17', C(43, 50, 55, 58)), ('r17', 'r20', C(40, 47, 52, 55)), ('r20', None, C(45, 52, 57, 64))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
def hit(f=55, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
def crowd(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = bp(rng.normal(size=m), 350, 1900) * (1 + .35 * lp(rng.normal(size=m), 3) / .01 * .02); put(fx, t0, x * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
imp = lambda s, f: st(s) + f / 24
def thud(f=70, d=.35): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .5 * lp(rng.normal(size=len(t)), 900) * np.exp(-t * 40)
def beat(t0, t1, dt, g0, g1):      # heartbeat that builds through the run-up
    q = np.arange(t0, t1, dt)
    for i, t in enumerate(q): put(fx, t, hit(48, .4), g0 + (g1 - g0) * i / max(1, len(q) - 1)); put(fx, t + .17, hit(44, .3), .6 * (g0 + (g1 - g0) * i / max(1, len(q) - 1)))
crowd(0, DUR, .035); beat(.0, 3.5, .5, .12, .24)
bpm = 60 / 104      # driving kick and hat under the rounds
for q in np.arange(st('r03'), st('r20'), bpm): put(fx, q, hit(52, .35), .15); put(fx, q + bpm / 2, bp(rng.normal(size=int(.05 * SR)), 5000, 12000) * np.exp(-np.arange(int(.05 * SR)) / SR * 90), .05)
KICKS = (('r04', 25), ('r05', 23), ('r16', 39))
for s, f in KICKS: put(fx, imp(s, f), thud(85, .3), .55); put(fx, imp(s, f), whoosh(.4), .14)
for t, g in ((imp('r05', 45), .16), (st('r06'), .13), (imp('r08', 51), .11), (imp('r11', 21), .16), (imp('r12', 20), .17), (imp('r16', 45), .14), (imp('r19', 25), .19), (imp('r20', 12), .13), (imp('r21', 57), .10)): crowd(t, min(DUR, t + 2.4), g)
put(fx, imp('r11', 21), hit(48, .7), .34)
DROP = [('r04', 18), ('r05', 16), ('r08', 16), ('r08', 51), ('r10', 14), ('r10', 50), ('r12', 57), ('r15', 11), ('r16', 24), ('r18', 16), ('r19', 25), ('r20', 8), ('r20', 16), ('r21', 9), ('r21', 28), ('r21', 57)]
for s, f in DROP: put(fx, imp(s, f), hit(58, .5), .20); put(fx, max(0, imp(s, f) - .32), whoosh(.38), .09)
def clink(f0): t = np.arange(int(.35 * SR)) / SR; return sum(np.sin(2 * np.pi * f0 * k * t) * g for k, g in ((1, 1), (2.76, .5), (5.4, .25))) * np.exp(-t * 16)
for s, f0, n_, dt, c in (('r08', 6, 5, 3, 1500), ('r08', 34, 8, 2.6, 1500), ('r10', 3, 4, 3, 1100), ('r10', 32, 5, 4, 1100)):
    for i in range(n_): put(fx, imp(s, int(f0 + i * dt)), clink(c * 1.06 ** i), .07)
def ding(): t = np.arange(int(.9 * SR)) / SR; return (np.sin(2 * np.pi * 880 * t) + .6 * np.sin(2 * np.pi * 1318 * t)) * np.exp(-t * 5)
for t, *_ in SCORE[1:]: put(fx, t, ding(), .07)
def whistle(): t = np.arange(int(.45 * SR)) / SR; return np.sin(2 * np.pi * 2900 * t + 6 * np.sin(2 * np.pi * 38 * t)) * np.clip(t / .02, 0, 1) * np.clip((.45 - t) / .06, 0, 1)
for a, _, _ in ROUND: put(fx, max(0, a - .22), whistle(), .035)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'rmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'rmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'rmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'rlist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'rlist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'rmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}rcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

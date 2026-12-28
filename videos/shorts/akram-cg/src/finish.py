"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from atable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/aframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
# captions follow the narration word by word: (number of spoken words, caption)
CAP = [(1, 'Melbourne'), (1, '1992'), (4, 'the World Cup final'), (1, 'Pakistan'), (2, 'against England'), (3, 'and the ball'), (4, 'is in the hand'), (3, 'of Wasim Akram...'), (4, 'the Sultan of Swing'),
       (2, 'England need'), (4, '250'), (5, 'they are 141-4'), (3, 'and fighting back'), (2, 'Allan Lamb'), (3, 'is on strike'), (2, 'Akram comes'), (4, 'from round the wicket'),
       (4, 'the ball angles in...'), (2, 'and then'), (3, 'it swings away'), (1, 'LATE!'), (4, 'it beats the bat...'), (3, 'and hits the'), (2, 'OFF STUMP!'), (2, 'next ball'), (2, 'new batsman'), (2, 'Chris Lewis'),
       (4, 'this one starts wide...'), (4, 'and swings back in!'), (2, 'inside edge...'), (2, "and he's"), (1, 'BOWLED!'), (2, 'FIRST BALL!'), (3, 'two dream deliveries'), (2, 'two wickets'), (1, 'England'), (3, '141-6'),
       (3, 'they never recovered'), (2, 'Pakistan won'), (3, 'by 22 runs'), (4, 'champions of the world'), (4, 'for the first time!'), (3, 'and the player'), (3, 'of the match?'), (2, 'Wasim Akram...'), (4, 'the Sultan of Swing')]
w = json.load(open(HERE + '/../audio/narration.words.json')); i = 0; L = []
for n, t in CAP: L.append([w[i][2], w[i + n - 1][3], t, ' '.join(x[1] for x in w[i:i + n])]); i += n
assert i == len(w), (i, len(w))
if '--hi' in sys.argv: NAR = HERE + '/../audio/narration.hi.mp3'; L = [[*x, ''] for x in json.load(open(HERE + '/../audio/narration.hi.caps.json'))]      # Hindi voice, captions in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'acap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t, _ in L: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{y(a)})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
# ------------------------------------------------ sound design, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = int(t * SR); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24
def pad(t0, t1, notes, g):
    m = int((t1 - t0 + 1.2) * SR); t = np.arange(m) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); x = sum(np.sin(2 * np.pi * f * d * t + p) / h ** 1.4 for f in notes for d, p in ((.997, 0), (1.003, 1)) for h in (1, 2, 3) for f in (f * h,)); put(mus, t0, lp(x, 1100) * e, g)
hz = lambda k: 440 * 2 ** ((k - 69) / 12); C = lambda *k: [hz(q) for q in k]
for a, b, ch in ((0, 'a03', C(45, 52, 57, 60)), ('a03', 'a05', C(41, 48, 53, 57)), ('a05', 'a07', C(43, 50, 55, 59)), ('a07', 'a08', C(40, 47, 52, 55)), ('a08', 'a10', C(45, 52, 57, 60)), ('a10', 'a12', C(41, 48, 53, 56)), ('a12', 'a14', C(43, 50, 55, 58)), ('a14', 'a16', C(41, 48, 53, 57)), ('a16', 'a18', C(48, 55, 60, 64)), ('a18', None, C(45, 52, 57, 64))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
def hit(f=55, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
def crowd(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = bp(rng.normal(size=m), 350, 1900) * (1 + .35 * lp(rng.normal(size=m), 3) / .01 * .02); put(fx, t0, x * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
imp = lambda s, f: st(s) + f / 24
def thud(f=70, d=.35): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .5 * lp(rng.normal(size=len(t)), 900) * np.exp(-t * 40)
def rattle():      # ball into timber: a crack, then stumps and bails clattering
    x = np.zeros(int(1.1 * SR))
    for t0, f, g in ((0, 720, 1.), (.012, 1150, .8), (.07, 930, .5), (.13, 1420, .4), (.24, 810, .35), (.33, 1250, .25), (.52, 690, .22), (.63, 1040, .15)): t = np.arange(int(.3 * SR)) / SR; i = int(t0 * SR); y_ = g * (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.7 * t) + .5 * bp(rng.normal(size=len(t)), 900, 7000)) * np.exp(-t * 32); x[i:i + len(y_)] += y_
    return x
def beat(t0, t1, dt, g0, g1):      # heartbeat that builds through the run-up
    q = np.arange(t0, t1, dt)
    for i, t in enumerate(q): put(fx, t, hit(48, .4), g0 + (g1 - g0) * i / max(1, len(q) - 1)); put(fx, t + .17, hit(44, .3), .6 * (g0 + (g1 - g0) * i / max(1, len(q) - 1)))
crowd(0, DUR, .030); crowd(0, st('a03'), .05); crowd(st('a07'), imp('a07', 56), .03)
for s, f in (('a09', 43), ('a13', 44)): crowd(imp(s, f - 1), imp(s, f) + 3.2, .17); put(fx, imp(s, f), rattle(), .30); put(fx, imp(s, f), hit(46, .9), .28)
crowd(st('a14'), st('a15'), .09); crowd(st('a16'), st('a18'), .12); crowd(imp('a18', 40), DUR, .07)
beat(st('a07'), imp('a07', 50), .62, .10, .24); beat(st('a11'), imp('a11', 30), .5, .14, .24)
for s, f in (('a07', 54), ('a11', 32)): put(fx, imp(s, f), whoosh(.5), .22)
for s, a, b in (('a08', 0, 100), ('a12', 0, 48)): m = int((b - a) / 24 * SR); t = np.arange(m) / SR; put(fx, imp(s, a), bp(rng.normal(size=m), 300, 1400) * (.35 + .65 * np.sin(np.pi * t / t[-1]) ** 2) * (1 + .5 * np.sin(2 * np.pi * 7 * t)), .055)      # the ball humming through slow air
put(fx, imp('a08', 78), thud(), .30); put(fx, imp('a12', 45), thud(), .26); t = np.arange(int(.15 * SR)) / SR; put(fx, imp('a13', 12), (np.sin(2 * np.pi * 1500 * t) + bp(rng.normal(size=len(t)), 1500, 8000)) * np.exp(-t * 60), .22)      # inside edge
for s, f in (('a01', 14), ('a01', 25), ('a01', 63), ('a02', 11), ('a02', 32), ('a04', 13), ('a04', 24), ('a05', 17), ('a05', 63), ('a14', 16), ('a14', 40), ('a15', 41), ('a16', 40), ('a16', 66), ('a17', 12), ('a17', 28), ('a18', 45), ('a18', 84)): put(fx, imp(s, f), hit(58, .5), .16); put(fx, max(0, imp(s, f) - .32), whoosh(.38), .09)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'amix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'amix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'amix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'alist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'alist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'amix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}acap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

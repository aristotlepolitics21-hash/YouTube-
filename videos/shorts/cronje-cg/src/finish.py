"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from ctable import SHOTS
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else '/root/work/cframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
# captions follow the narration word by word: (number of spoken words, caption)
CAP = [(2, 'this was'), (3, 'the golden boy'), (3, 'of South African'), (1, 'sport'), (2, 'Hansie Cronje'), (2, 'a captain'), (2, 'so admired'), (3, 'even Nelson Mandela'), (2, 'praised him'), (3, 'but he had'), (2, 'one weakness...'), (1, 'money'),
       (2, 'bookmakers came'), (2, 'with cash'), (3, 'and Cronje listened'), (1, 'once'), (3, 'he even took'), (2, 'an offer'), (4, 'to lose a match'), (2, 'to his'), (2, 'whole team!'),
       (2, 'January 2000'), (1, 'Centurion'), (2, 'the Test'), (2, 'against England'), (3, 'had been almost'), (1, 'completely'), (2, 'washed out'), (2, 'by rain'), (3, 'so Cronje made'), (2, "England's captain"), (2, 'an offer'), (2, "let's each"), (4, 'give up an innings'), (3, 'and play for'), (2, 'a result'),
       (2, 'England won'), (3, 'and the world'), (2, "applauded Cronje's"), (2, 'sporting spirit'), (3, 'but the truth?'), (2, 'a bookmaker'), (3, 'had given him'), (4, 'around £5,000'), (2, 'and a'), (2, 'leather jacket'),
       (1, 'then'), (3, 'police in Delhi'), (3, 'were listening to'), (3, "a bookmaker's phone"), (3, 'and the voice'), (4, 'on the other end...'), (2, "was Cronje's"), (4, 'first, he denied it'), (3, 'then, he confessed'), (4, 'and he was banned'), (2, 'from cricket'), (2, 'for life'),
       (3, 'two years later'), (2, 'he died'), (4, 'in a plane crash'), (3, 'he was just'), (1, '32'), (4, 'it took him years'), (2, 'to become'), (2, 'a hero'), (4, 'and one phone call'), (2, 'to lose'), (2, 'it all')]
w = json.load(open(HERE + '/../audio/narration.words.json')); i = 0; L = []
for n, t in CAP: L.append([w[i][2], w[i + n - 1][3], t, ' '.join(x[1] for x in w[i:i + n])]); i += n
assert i == len(w), (i, len(w))
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1650 if s == 'c13' else 1480
with open(W + 'ccap.ass', 'w') as h:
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
K_ = [st(f'c{k:02d}') for k in range(1, 19)] + [DUR - 1.0]
for a, b, ch in [(K_[a], K_[b], c) for a, b, c in ((0, 1, C(48, 55, 60, 64)), (1, 2, C(53, 57, 60, 65)), (2, 4, C(45, 52, 57, 60)), (4, 5, C(41, 48, 53, 56)), (5, 7, C(43, 50, 55, 58)), (7, 9, C(48, 55, 60, 63)), (9, 10, C(48, 55, 60, 64)), (10, 12, C(41, 48, 53, 56)), (12, 14, C(38, 45, 50, 53)), (14, 16, C(43, 50, 55, 58)), (16, 17, C(45, 52, 57, 60)), (17, 18, C(41, 48, 53, 60)))]: pad(a, b, ch, .012)
def hit(f=55, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
def crowd(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = bp(rng.normal(size=m), 350, 1900) * (1 + .35 * lp(rng.normal(size=m), 3) / .01 * .02); put(fx, t0, x * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
crowd(0, st('c03'), .085); crowd(st('c10'), st('c11'), .12)
for s, f in (('c01', 26), ('c03', 42), ('c05', 60), ('c06', 10), ('c06', 30), ('c09', 30), ('c09', 48), ('c10', 12), ('c12', 5), ('c12', 48), ('c16', 38), ('c17', 76), ('c18', 60)): put(fx, st(s) + f / 24, hit(48 if s == 'c16' else 60, .9 if s == 'c16' else .5), .30 if s == 'c16' else .17); put(fx, max(0, st(s) + f / 24 - .32), whoosh(.38), .10)
m = int((st('c08') - st('c06')) * SR); t = np.arange(m) / SR; put(fx, st('c06'), (bp(rng.normal(size=m), 900, 9000) * .8 + lp(rng.normal(size=m), 250) * .8) * np.clip(t / .25, 0, 1) * np.clip((t[-1] - t) / .3, 0, 1), .05)
m = int((st('c15') - st('c13')) * SR); t = np.arange(m) / SR; put(fx, st('c13'), bp(rng.normal(size=m), 1500, 4500) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 5 * t))), .015)      # tape hiss
for f in (4, 9, 13, 24, 31, 36, 47): t = np.arange(int(.06 * SR)) / SR; put(fx, st('c15') + f / 24, bp(rng.normal(size=len(t)), 1800, 9000) * np.exp(-t * 90), .28)      # shutters
for k in range(3): 
    for j in range(2): t = np.arange(int(.22 * SR)) / SR; put(fx, st('c18') + 64 / 24 + k * 1.0 - .0 + j * .30, sum(np.sin(2 * np.pi * q * t) for q in (1050, 1400)) * (np.sin(2 * np.pi * 22 * t) > 0) * np.clip(t / .005, 0, 1) * np.clip((.22 - t) / .01, 0, 1), .045)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'cmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'cmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'cmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0
with open(W + 'clist.txt', 'w') as h:
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'clist.txt', '-i', W + 'cmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}ccap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

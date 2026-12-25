"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from ctable import SHOTS
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else '/root/work/cframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
# captions follow the narration word by word: (number of spoken words, caption)
CAP = [(2, 'yeh tha'), (3, 'South Africa ka'), (2, 'golden boy'), (2, 'Hansie Cronje'), (2, 'kaptaan aisa'), (2, 'ki khud'), (3, 'Nelson Mandela ne'), (2, 'tareef ki'), (2, 'lekin ek'), (2, 'kamzori thi...'), (1, 'paisa'),
       (2, 'sattebaaz paise'), (2, 'lekar aate'), (2, 'aur Cronje'), (3, 'sunte bhi the'), (3, 'ek baar toh'), (2, 'match haarne'), (2, 'ka offer'), (2, 'poori team'), (2, 'ke saamne'), (2, 'rakh diya!'),
       (3, 'January 2000'), (1, 'Centurion'), (3, 'England ke khilaaf'), (2, 'Test match'), (2, 'baarish ne'), (2, 'lagbhag khatm'), (3, 'kar diya tha'), (2, 'Cronje ne'), (4, 'England ke kaptaan se'), (1, 'kaha'), (1, 'chalo'), (2, 'dono teamein'), (2, 'ek-ek innings'), (3, 'chhod deti hain'),
       (3, 'England jeet gaya'), (3, 'aur duniya ne'), (2, 'Cronje ki'), (3, 'khel bhavna ko'), (2, 'salaam kiya'), (2, 'lekin sach?'), (2, 'ek sattebaaz'), (2, 'se mile'), (3, 'kareeb 5,000'), (1, 'pound'), (2, 'aur ek'), (2, 'leather jacket'),
       (1, 'phir'), (2, 'Delhi Police'), (3, 'ek sattebaaz ka'), (4, 'phone sun rahi thi'), (3, 'aur doosri taraf'), (2, 'awaaz thi...'), (2, 'Cronje ki'), (2, 'pehle inkaar'), (2, 'phir kaboolnama'), (3, 'aur cricket se'), (3, 'umar bhar ka'), (1, 'ban'),
       (3, 'do saal baad'), (3, 'ek vimaan haadse'), (2, 'mein unki'), (3, 'maut ho gayi'), (2, 'umar, sirf'), (2, '32 saal'), (3, 'hero banne mein'), (2, 'saalon lage'), (2, 'girne mein'), (2, 'bas ek'), (2, 'phone call')]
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
for a, b, ch in ((0, 3.6, C(48, 55, 60, 64)), (3.6, 7.1, C(53, 57, 60, 65)), (7.1, 9.7, C(45, 52, 57, 60)), (9.7, 13.4, C(45, 52, 57, 60)), (13.4, 17.7, C(41, 48, 53, 56)), (17.7, 24.2, C(43, 50, 55, 58)), (24.2, 29.6, C(48, 55, 60, 63)), (29.6, 33.7, C(48, 55, 60, 64)), (33.7, 39.2, C(41, 48, 53, 56)), (39.2, 45.2, C(38, 45, 50, 53)), (45.2, 49.8, C(43, 50, 55, 58)), (49.8, 55.0, C(45, 52, 57, 60)), (55.0, DUR - 1.0, C(41, 48, 53, 60))): pad(a, b, ch, .012)
def hit(f=55, d=.5): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = np.arange(int(d * SR)) / SR; return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
def crowd(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; x = bp(rng.normal(size=m), 350, 1900) * (1 + .35 * lp(rng.normal(size=m), 3) / .01 * .02); put(fx, t0, x * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
crowd(0, st('c03'), .085); crowd(st('c10'), st('c11'), .12)
for s, f in (('c01', 26), ('c03', 42), ('c05', 60), ('c06', 10), ('c06', 30), ('c09', 14), ('c09', 32), ('c10', 12), ('c12', 5), ('c12', 48), ('c16', 38), ('c17', 76), ('c18', 50)): put(fx, st(s) + f / 24, hit(48 if s == 'c16' else 60, .9 if s == 'c16' else .5), .30 if s == 'c16' else .17); put(fx, max(0, st(s) + f / 24 - .32), whoosh(.38), .10)
m = int((st('c08') - st('c06')) * SR); t = np.arange(m) / SR; put(fx, st('c06'), (bp(rng.normal(size=m), 900, 9000) * .8 + lp(rng.normal(size=m), 250) * .8) * np.clip(t / .25, 0, 1) * np.clip((t[-1] - t) / .3, 0, 1), .05)
m = int((st('c15') - st('c13')) * SR); t = np.arange(m) / SR; put(fx, st('c13'), bp(rng.normal(size=m), 1500, 4500) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 5 * t))), .015)      # tape hiss
for f in (4, 9, 13, 24, 31, 36, 47): t = np.arange(int(.06 * SR)) / SR; put(fx, st('c15') + f / 24, bp(rng.normal(size=len(t)), 1800, 9000) * np.exp(-t * 90), .28)      # shutters
for k in range(3): 
    for j in range(2): t = np.arange(int(.22 * SR)) / SR; put(fx, st('c18') + 54 / 24 + k * 1.0 - .0 + j * .30, sum(np.sin(2 * np.pi * q * t) for q in (1050, 1400)) * (np.sin(2 * np.pi * 22 * t) > 0) * np.clip(t / .005, 0, 1) * np.clip((.22 - t) / .01, 0, 1), .045)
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

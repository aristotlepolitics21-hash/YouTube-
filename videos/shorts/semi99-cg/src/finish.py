"""frames + narration + sound design + captions -> final mp4.   python finish.py <out.mp4> [frames dir]"""
import subprocess, sys, os, json, numpy as np
from semitable import SHOTS
SHOTS = {k: v for k, v in SHOTS.items() if k != "cv"}; COVER = 10   # the film opens on the cover for 0.4 s
OUT = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][0] != '-' else '/root/work/semiframes'; HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
L = [[*x, ''] for x in json.load(open(HERE + '/../audio/captions.json'))]      # Hindi in English letters
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .15
if '--list' in sys.argv: [print(x) for x in L]; sys.exit()
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
def y(t):   # clear of desk lettering and stamps
    f = t * 24; s = next((k for k, (a, b) in SHOTS.items() if a <= f < b), ''); return 1560
with open(W + 'semicap.ass', 'w') as h:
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
for a, b, ch in ((0, 'd03', C(45, 52, 57, 60)), ('d03', 'd05', C(41, 48, 53, 57)), ('d05', 'd08', C(48, 55, 60, 64)), ('d08', 'd10', C(43, 50, 55, 58)), ('d10', 'd13', C(38, 45, 50, 53)), ('d13', 'd15', C(41, 48, 53, 56)), ('d15', 'd17', C(43, 50, 55, 59)), ('d17', 'd19', C(38, 45, 50, 53)), ('d19', 'd21', C(48, 55, 60, 64)), ('d21', 'd24', C(41, 48, 53, 57)), ('d24', 'd26', C(43, 50, 55, 58)), ('d26', 'd27', C(45, 52, 57, 60)), ('d27', None, C(38, 45, 50, 53))): pad(st(a) if a else 0, st(b) if b else DUR - 1, ch, .011)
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
crowd(0, DUR, .035); crowd(st('d05'), st('d06') + .3, .07)
def bat_(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), hit(52, .5), g * .5); put(fx, max(0, imp(s, f) - .22), whoosh(.4), .12)
def wicket(s, f, g=.32): put(fx, imp(s, f), crack(), g); put(fx, imp(s, f), clang(), .02); put(fx, imp(s, f), hit(48, .8), g * .9)
def roll_(t0, t1, g): m = int((t1 - t0) * SR); t = np.arange(m) / SR; put(fx, t0, lp(rng.normal(size=m), 260) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * np.clip(t / .15, 0, 1) * np.clip((t[-1] - t) / .25, 0, 1), g)
def feet(s, f0, f1, step=8, g=.10): [put(fx, imp(s, f), thud(60, .25), g) for f in range(f0, f1, step)]
beat(.1, st('d03'), .55, .16, .30); beat(st('d04'), st('d05') - .1, .5, .10, .18); beat(st('d10'), st('d11') - .1, .42, .14, .30); beat(st('d13'), st('d14') - .1, .5, .14, .26); beat(st('d16'), st('d17'), .40, .18, .36); beat(st('d21'), st('d22') - .1, .5, .12, .20); beat(imp('d27', 40), DUR - .5, .55, .12, .26)
feet('d02', 6, 64, 8); feet('d10', 4, 42, 8); feet('d15', 2, 18, 6, .14); feet('d22', 3, 44, 8); feet('d23', 3, 30, 7); feet('d25', 3, 42, 9)
roll_(st('d03'), imp('d03', 20), .30); wicket('d03', 24); crowd(imp('d03', 24), st('d04') + .4, .15)
wicket('d06', 12, .28); crowd(imp('d06', 12), st('d07') + .2, .12); wicket('d08', 17, .28); crowd(imp('d08', 17), st('d09') + .3, .14)
bat_('d11', 9); crowd(imp('d11', 10), st('d12') + .2, .16); bat_('d12', 8, .36); crowd(imp('d12', 9), st('d13') + .8, .22); bat_('d14', 8, .16)
for s, f in (('d07', 24), ('d13', 8), ('d13', 28), ('d13', 42), ('d18', 1), ('d18', 4), ('d20', 3), ('d20', 10)): put(fx, imp(s, f), thud(), .30); put(fx, imp(s, f), .3 * crack(), .26)
m = int((imp('d17', 12) - st('d15')) * SR); put(fx, st('d15'), bp(rng.normal(size=m), 350, 1900) * np.linspace(0, 1, m) ** 2, .17)      # the noise swells until the wicket goes
put(fx, imp('d16', 38), slap(), .40); put(fx, imp('d16', 38), thud(180, .2), .30); roll_(st('d17'), imp('d17', 9), .28); wicket('d17', 12, .40); crowd(imp('d17', 12), st('d18') + .3, .26); crowd(st('d19') - .2, st('d20') + .3, .20)
put(fx, imp('d23', 21) - .25, whoosh(.5), .30); crowd(imp('d23', 21), st('d24') + .3, .15); roll_(st('d24'), st('d25'), .22); crowd(st('d25') - .3, st('d26') + .3, .34); roll_(imp('d27', 38), DUR - .3, .30)
for s, f in (('d01', 4), ('d01', 32), ('d03', 32), ('d04', 16), ('d05', 5), ('d05', 36), ('d05', 56), ('d06', 18), ('d06', 34), ('d08', 3), ('d08', 28), ('d09', 6), ('d10', 3), ('d10', 21), ('d10', 38), ('d17', 15), ('d19', 7), ('d21', 6), ('d22', 6), ('d22', 14), ('d23', 25), ('d24', 8), ('d24', 20), ('d25', 5), ('d25', 20), ('d26', 8), ('d26', 30), ('d27', 66), ('d27', 80)): put(fx, imp(s, f), hit(58, .5), .16); put(fx, max(0, imp(s, f) - .32), whoosh(.38), .08)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .45 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus * 1.0 + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
open(W + 'semimix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'semimix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'semimix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'; assert os.path.getsize(cv) > 1000
with open(W + 'semilist.txt', 'w') as h:
    for _ in range(COVER): h.write(f"file '{cv}'\nduration {1 / 24:.8f}\n"); k += 1
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1): p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'semilist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'semimix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}semicap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{k / 24:.4f}', '-movflags', '+faststart', OUT], check=True)

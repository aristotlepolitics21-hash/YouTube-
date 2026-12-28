"""frames + narration + synthesised sound + Hindi captions -> the Instagram mp4.   python finish.py <out.mp4> [frames dir] [--audio]"""
import subprocess, sys, os, numpy as np
from ptable import SHOTS, K, at
SHOTS = {k: v for k, v in SHOTS.items() if k != 'cv'}; COVER = 10   # opens on the cover for 0.4 s
HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
A = [x for x in sys.argv[1:] if not x.startswith('--')]; OUT = A[0]; F = A[1] if len(A) > 1 else '/root/work/pframes'
# caption, start and end in seconds of the raw narration; {word} is coloured
CAP = [(0, .72, 'यूरो {फ़ाइनल}'), (1.07, 1.92, '{25वाँ} मिनट'), (2.33, 3.2, 'रोनाल्डो'), (3.2, 4.4, '{रोते हुए}'), (4.4, 5.05, 'मैदान से बाहर'), (5.24, 6.1, 'क्या उनका सपना'), (6.1, 7.2, 'यहीं {टूट गया?}'),
       (7.5, 8.4, 'कहानी शुरू होती है'), (8.4, 9.1, '{मदेरा} से'), (9.25, 10.5, 'एक छोटा सा द्वीप'), (10.8, 11.8, 'एक {ग़रीब} परिवार'), (12.15, 13.2, 'माँ खाना बनाती थीं'), (13.55, 14.35, 'पिता {माली} थे'),
       (14.75, 15.95, '{12 साल} की उम्र में'), (16.0, 16.7, 'घर छोड़कर'), (16.7, 17.55, '{लिस्बन} चला गया'), (17.75, 18.6, 'और लगभग'), (18.6, 19.35, 'हर रोज़ {रोता था}'),
       (19.75, 21.0, 'फिर {15 साल} में'), (21.0, 22.05, 'सबसे {बड़ा झटका!}'), (22.35, 23.0, 'उसका {दिल}'), (23.13, 24.45, '{बहुत तेज़} धड़क रहा था'), (24.5, 25.1, 'फ़ुटबॉल'), (25.4, 27.0, 'हमेशा के लिए {छूट सकता था}'),
       (27.3, 28.5, 'दिल का {ऑपरेशन}'), (28.6, 29.75, 'और कुछ ही दिनों में'), (29.95, 31.1, 'वो फिर {मैदान पर!}'), (31.4, 32.3, '{18 साल} में'), (32.3, 33.35, 'मैनचेस्टर यूनाइटेड'), (33.55, 34.45, 'फिर रियल मैड्रिड'), (34.65, 36.2, '{80 मिलियन} पाउंड में!'),
       (36.65, 37.65, '{5} बैलन डी’ओर'), (37.8, 39.0, '{5} चैंपियंस लीग'), (39.55, 40.4, 'पर देश के लिए?'), (40.85, 42.0, 'एक भी बड़ी ट्रॉफ़ी {नहीं}'), (42.5, 43.5, 'अब वापस'), (43.5, 44.35, 'उसी {फ़ाइनल} में'), (44.6, 45.45, 'रोनाल्डो {लौटे}'), (45.7, 46.6, 'लंगड़ाते हुए'), (46.7, 48.05, 'टीम का {हौसला} बढ़ाने'),
       (48.7, 49.6, '{109वाँ} मिनट'), (49.6, 50.55, 'एडेर का शॉट...'), (50.55, 51.2, '{गोल!}'), (51.45, 52.0, 'पुर्तगाल'), (52.0, 53.15, 'पहली बार {चैंपियन!}'), (53.25, 54.7, 'जो रोते हुए बाहर गया था'), (54.7, 56.0, 'उसी ने {ट्रॉफ़ी उठाई}'),
       (56.4, 58.15, 'आज, {992} गोल'), (58.2, 60.05, 'हज़ार से बस {8 दूर}'), (60.25, 61.55, '{1000वाँ} गोल कब?'), (61.6, 62.2, '{कमेंट} करो!'), (62.3, 63.15, 'अगली कहानी...'), (63.15, 64.1, '{मेस्सी} की')]
L = [[a / K, b / K, t] for a, b, t in CAP]
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .12
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
with open(W + 'pcap.ass', 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
            'Style: C,Mukta ExtraBold,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,9,4,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a, b, t in L: t = t.replace('{', '\x01').replace('}', '\x02'); t = t.replace('\x01', '{\\1c&H30D8FF&}').replace('\x02', '{\\1c&HFFFFFF&}'); h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,1540)\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
# ------------------------------------------------ sound, all synthesised here
n = int(DUR * SR); T = np.arange(n) / SR; mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def bp(x, a, b): return lp(x, b) - lp(x, a)
def put(buf, t, x, g=1.): i = max(0, int(t * SR)); x = x[:max(0, n - i)]; buf[i:i + len(x)] += g * x
st = lambda s: SHOTS[s][0] / 24 if s != 'end' else DUR
sec = lambda d: np.arange(int(d * SR)) / SR
hz = lambda k: 440 * 2 ** ((k - 69) / 12)
def pad(t0, t1, notes, g): t = sec(t1 - t0 + 1.2); e = np.clip(t, 0, 1) * np.clip((t1 - t0 + 1.2 - t) / 1.2, 0, 1); put(mus, t0, lp(sum(np.sin(2 * np.pi * hz(k) * h * d * t) / h ** 1.4 for k in notes for d in (.997, 1.003) for h in (1, 2, 3)), 1100) * e, g)
def piano(t0, k, g): t = sec(1.9); f = hz(k); put(mus, t0, sum(np.sin(2 * np.pi * f * h * t) / h ** 1.6 * np.exp(-t * (1.8 + h * .9)) for h in range(1, 6)) * np.clip(t / .006, 0, 1), g)
# (from, to, chord, mood): sad scenes get a slow piano, football scenes a kick
PART = [('p01', 'p03', (45, 52, 57, 60), 's'), ('p03', 'p04', (41, 48, 53, 57), 's'), ('p04', 'p06', (48, 55, 60, 64), 'w'), ('p06', 'p08', (45, 52, 57, 60), 's'), ('p08', 'p09', (43, 50, 55, 59), 'w'), ('p09', 'p12', (40, 47, 52, 55), 'h'), ('p12', 'p14', (45, 52, 57, 60), 'd'), ('p14', 'p15', (41, 48, 53, 57), 'd'), ('p15', 'p16', (43, 50, 55, 59), 'd'),
        ('p16', 'p17', (45, 52, 57, 60), 's'), ('p17', 'p19', (41, 48, 53, 57), 'd'), ('p19', 'p20', (43, 50, 55, 59), 'd'), ('p20', 'p23', (48, 55, 60, 64), 'd'), ('p23', 'p25', (45, 52, 57, 60), 'd'), ('p25', 'end', (41, 48, 53, 57), 'd')]
def hit(f=55, d=.5): t = sec(d); return np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) + .25 * lp(rng.normal(size=len(t)), 1500) * np.exp(-t * 45)
def whoosh(d=.45): t = sec(d); return bp(rng.normal(size=len(t)), 400, 3500) * np.sin(np.pi * t / d) ** 2
beat = 60 / 108
for a, b, ch, m in PART:
    t0, t1 = st(a), st(b); pad(t0, t1, ch, .020 if m in 'sh' else .024); q = np.arange(t0, t1 - .05, beat)
    if m in 'sw':
        for i, t in enumerate(q): piano(t, ch[(0, 2, 3, 2)[i % 4]] + 12, .055)
    if m == 'd':
        for i, t in enumerate(q): put(fx, t, hit(52, .35), .15); put(fx, t + beat / 2, bp(rng.normal(size=2205), 5000, 12000) * np.exp(-np.arange(2205) / SR * 90), .05); piano(t, ch[(3, 2, 1, 2)[i % 4]] + 12, .03)
def crowd(t0, t1, g): x = bp(rng.normal(size=int((t1 - t0) * SR)), 350, 1900); t = np.arange(len(x)) / SR; put(fx, t0, x * (1 + .2 * np.sin(2 * np.pi * .7 * t)) * np.clip(t / .3, 0, 1) * np.clip((t1 - t0 - t) / .6, 0, 1), g)
def waves(t0, t1, g): x = lp(rng.normal(size=int((t1 - t0) * SR)), 900); t = np.arange(len(x)) / SR; put(fx, t0, x * (.55 + .45 * np.sin(2 * np.pi * .4 * t)) * np.clip(t / .4, 0, 1) * np.clip((t1 - t0 - t) / .5, 0, 1), g)
def birds(t0, t1): [put(fx, t, np.sin(2 * np.pi * (3200 + 900 * np.sin(2 * np.pi * 17 * sec(.14))) * sec(.14)) * np.sin(np.pi * sec(.14) / .14), .012) for t in np.arange(t0 + .3, t1 - .3, .77)]
imp = lambda s, f: st(s) + f / 24
for a, b, g in (('p01', 'p04', .05), ('p13', 'p16', .06), ('p16', 'p17', .02), ('p17', 'p20', .055), ('p20', 'p23', .10), ('p23', 'end', .05)): crowd(st(a), min(DUR, st(b) + .3), g)
waves(st('p04'), st('p07'), .10); birds(st('p04'), st('p07')); birds(st('p10'), st('p11'))
for t in np.arange(st('p09'), st('p10') - .1, 7 / 24): put(fx, t + .03, hit(50, .3), .42); put(fx, t + .13, hit(44, .22), .22)      # racing heart, on the picture's beat
for i, t in enumerate(np.arange(imp('p08', 34), st('p09'), .42)): put(fx, t, hit(50, .3), .18 + .05 * i)
def beep(): t = sec(.10); return np.sin(2 * np.pi * 980 * t) * np.clip(t / .004, 0, 1) * np.clip((.1 - t) / .01, 0, 1)
for t in np.arange(st('p09') + .5, st('p10'), 14 / 24): put(fx, t, beep(), .05)
for t in np.arange(st('p11') + .15, st('p12') - .1, .62): put(fx, t, beep(), .05)
def thud(f=85, d=.3): t = sec(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .5 * lp(rng.normal(size=len(t)), 900) * np.exp(-t * 40)
for s, f in (('p14', 46), ('p19', 24)): put(fx, imp(s, f), thud(), .55); put(fx, imp(s, f), whoosh(.4), .14)
put(fx, imp('p20', 9), hit(48, .7), .36); crowd(imp('p20', 8), imp('p20', 8) + 3.4, .20); crowd(imp('p22', 22), min(DUR, imp('p22', 22) + 2.6), .16); crowd(imp('p14', 52), imp('p14', 52) + 2, .10)
for s, t in (('p03', 6.55), ('p04', 8.45), ('p04', 9.45), ('p06', 15.0), ('p08', 20.35), ('p13', 31.7), ('p14', 34.85), ('p15', 38.6), ('p16', 40.95), ('p17', 43.2), ('p19', 49.0), ('p22', 55.45), ('p23', 57.2), ('p23', 59.5), ('p25', 63.35)): u = imp(s, at(s, t)); put(fx, u, hit(58, .5), .20); put(fx, max(0, u - .32), whoosh(.38), .09)
for s, f in (('p20', 12), ('p21', 8), ('p24', 6), ('p25', 3)): put(fx, imp(s, f), hit(58, .5), .16)
def clink(f0): t = sec(.35); return sum(np.sin(2 * np.pi * f0 * k * t) * g for k, g in ((1, 1), (2.76, .5), (5.4, .25))) * np.exp(-t * 16)
for t0, f0 in ((36.75, 1500), (38.05, 1100)): [put(fx, imp('p15', at('p15', t0 + i * .16)), clink(f0 * 1.06 ** i), .08) for i in range(5)]
def whistle(d=.45): t = sec(d); return np.sin(2 * np.pi * 2900 * t + 6 * np.sin(2 * np.pi * 38 * t)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .06, 0, 1)
put(fx, st('p17') + .1, whistle(), .04); put(fx, st('p21') + .1, whistle(.3), .035); put(fx, st('p21') + .5, whistle(.7), .035)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]; voice *= .11 / np.sqrt((v[np.abs(v) > .01] ** 2).mean())
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .62 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
print('voice rms', np.sqrt((voice[voice != 0] ** 2).mean()), 'bed rms', np.sqrt((((mus + fx) * duck) ** 2).mean()))
open(W + 'pmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'pmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'pmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'
with open(W + 'plist.txt', 'w') as h:
    for p in [cv] * COVER + [f'{F}/{s}/{f:04d}.png' for s, (a, b) in SHOTS.items() for f in range(1, b - a + 1)]: assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'plist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'pmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}pcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)

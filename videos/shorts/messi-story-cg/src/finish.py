"""frames + narration + synthesised sound + Hindi captions -> the Instagram mp4.   python finish.py <out.mp4> [frames dir] [--audio]"""
import subprocess, sys, os, numpy as np
from mtable import SHOTS, K, at
SHOTS = {k: v for k, v in SHOTS.items() if k != 'cv'}; COVER = 10   # opens on the cover for 0.4 s
HERE = os.path.dirname(os.path.abspath(__file__)); NAR = HERE + '/../audio/narration.mp3'; W = '/root/work/'; SR = 44100; DUR = max(b for a, b in SHOTS.values()) / 24
A = [x for x in sys.argv[1:] if not x.startswith('--')]; OUT = A[0]; F = A[1] if len(A) > 1 else '/root/work/mframes'
# caption, start and end in seconds of the raw narration; {word} is coloured
CAP = [(0, .62, '{2016} फ़ाइनल'), (.7, 1.4, '{पेनल्टी}'), (1.5, 2.25, 'और गेंद'), (2.25, 3.75, 'गोल के {ऊपर से बाहर!}'), (4.25, 5.15, 'मेस्सी {रो पड़े}'), (5.3, 5.85, 'बोले...'), (5.85, 7.3, 'अब देश के लिए {नहीं खेलूँगा}'), (7.65, 9.15, 'क्या कहानी यहीं {ख़त्म?}'),
       (9.65, 10.6, 'कहानी शुरू होती है'), (10.6, 11.4, '{रोसारियो} से'), (11.55, 12.35, 'अर्जेंटीना का'), (12.35, 13.35, 'एक {छोटा सा} लड़का'), (13.4, 14.2, 'और एक {गेंद}'), (14.4, 15.95, 'फिर सबसे {बड़ा झटका!}'), (16.25, 16.9, 'क़द बढ़ना'), (16.9, 17.95, 'लगभग {रुक गया}'),
       (18.2, 19.0, 'शरीर में'), (19.0, 19.9, '{ग्रोथ हार्मोन} की कमी'), (20.05, 20.8, '{हर रात}'), (20.8, 21.75, 'पैरों में {इंजेक्शन}'), (22.0, 22.45, 'ख़र्च?'), (22.55, 23.3, 'हर महीने'), (23.3, 24.75, 'क़रीब {1000 डॉलर!}'), (24.9, 25.85, 'फिर बार्सिलोना ने'), (25.85, 26.95, 'एक {नैपकिन} पर'), (26.95, 27.6, '{वादा} लिखा'),
       (27.82, 28.85, 'और {13 साल} का लड़का'), (28.95, 30.2, '{समंदर पार} चला गया'), (30.35, 31.25, 'एक साल में'), (31.25, 32.25, '{91 गोल!}'), (32.4, 33.6, '{8} बैलन डी’ओर'), (33.85, 34.6, 'पर देश के लिए?'), (34.97, 35.8, '{4} बड़े फ़ाइनल'), (36.24, 37.15, 'चारों में {हार}'), (37.65, 39.15, 'अब वापस {उसी रात} पर'), (39.53, 40.3, 'मेस्सी {टूटे}'), (40.4, 41.0, 'पर {लौटे}'),
       (41.3, 42.3, '{2021}'), (42.45, 43.3, 'कोपा अमेरिका'), (43.55, 44.75, 'पहली बड़ी {ट्रॉफ़ी!}'), (45.16, 45.6, 'फिर'), (45.65, 46.75, '{वर्ल्ड कप} फ़ाइनल'), (46.9, 47.8, 'मेस्सी के'), (47.86, 48.8, '{2 गोल!}'), (49.16, 50.35, 'फिर {पेनल्टी शूटआउट}'), (50.4, 51.35, 'और अर्जेंटीना'), (51.35, 52.15, '{चैंपियन!}'),
       (52.4, 53.15, 'जिसने कहा था'), (53.15, 53.9, 'अब {नहीं खेलूँगा}'), (53.9, 55.15, 'उसी ने {वर्ल्ड कप} उठाया'), (55.3, 55.85, 'आज'), (55.85, 57.25, '{937} गोल'), (57.47, 58.7, 'तो सबसे {महान} कौन?'), (58.85, 59.4, '{मेस्सी}'), (59.4, 60.1, 'या {रोनाल्डो?}'), (60.21, 60.85, '{कमेंट} करो!'), (60.92, 61.75, 'और अगली कहानी...'), (61.8, 62.7, '{नेमार} की')]
L = [[a / K, b / K, t] for a, b, t in CAP]
for a, b in zip(L, L[1:]): a[1] = b[0] if b[0] - a[1] < .3 else a[1] + .12
ts = lambda t: (lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}')(t + COVER / 24)
with open(W + 'mcap.ass', 'w') as h:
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
PART = [('m01', 'm02', (45, 52, 57, 60), 'h'), ('m02', 'm04', (45, 52, 57, 60), 's'), ('m04', 'm06', (48, 55, 60, 64), 'w'), ('m06', 'm08', (43, 50, 55, 58), 's'), ('m08', 'm10', (40, 47, 52, 55), 's'), ('m10', 'm12', (48, 55, 60, 64), 'w'), ('m12', 'm14', (45, 52, 57, 60), 'd'), ('m14', 'm16', (41, 48, 53, 56), 's'), ('m16', 'm17', (45, 52, 57, 60), 's'),
        ('m17', 'm18', (43, 50, 55, 59), 'd'), ('m18', 'm19', (48, 55, 60, 64), 'd'), ('m19', 'm21', (41, 48, 53, 57), 'd'), ('m21', 'm22', (43, 50, 55, 59), 'h'), ('m22', 'm24', (48, 55, 60, 64), 'd'), ('m24', 'm26', (45, 52, 57, 60), 'd'), ('m26', 'end', (41, 48, 53, 57), 'd')]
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
KICK = dict(m01=46, m12=29, m21=19)
for a, b, g in (('m01', 'm04', .05), ('m12', 'm14', .06), ('m14', 'm16', .02), ('m16', 'm17', .035), ('m17', 'm18', .05), ('m18', 'm19', .09), ('m19', 'm22', .06), ('m22', 'm24', .10), ('m24', 'end', .05)): crowd(st(a), min(DUR, st(b) + .3), g)
birds(st('m04'), st('m07')); waves(st('m11'), st('m12'), .16)      # engine rush for the plane
def thud(f=85, d=.3): t = sec(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .5 * lp(rng.normal(size=len(t)), 900) * np.exp(-t * 40)
for s, f in KICK.items(): put(fx, imp(s, f), thud(), .55); put(fx, imp(s, f), whoosh(.4), .14)
for t in np.arange(st('m01') + .1, imp('m01', KICK['m01']) - .1, .42): put(fx, t, hit(50, .3), .26)      # heartbeat before the kick
crowd(imp('m01', KICK['m01'] + 17), imp('m01', KICK['m01'] + 17) + 1.6, .10); put(fx, imp('m01', KICK['m01'] + 24), hit(42, .8), .30)
for i in range(6): put(fx, imp('m05', 4 + i * 9), thud(110, .16), .14)
def scratch(d): t = sec(d); return bp(rng.normal(size=len(t)), 2500, 7000) * np.abs(np.sin(2 * np.pi * 5.5 * t)) ** .7
put(fx, imp('m10', 3), scratch((SHOTS['m10'][1] - SHOTS['m10'][0] - 12) / 24), .05)
for i in range(12): put(fx, imp('m09', 3 + i * 3), thud(130, .12), .12)
for i in range(3): put(fx, imp('m07', 8 + i * 8), np.sin(2 * np.pi * (700 - 130 * i) * sec(.12)) * np.clip((.12 - sec(.12)) / .03, 0, 1), .04)
put(fx, imp('m08', 17), lp(rng.normal(size=int(.6 * SR)), 5000) * np.sin(np.pi * sec(.6) / .6), .015)
def rise(d): t = sec(d); return np.sin(2 * np.pi * (220 * t + 160 * t * t / d)) * np.sin(np.pi * t / d)
put(fx, imp('m06', at('m06', 16.2)), rise(1.3), .05)
put(fx, imp('m20', 12), hit(48, .7), .36); crowd(imp('m20', 11), imp('m20', 11) + 2.6, .20); crowd(imp('m21', KICK['m21'] + 7), imp('m21', KICK['m21'] + 7) + 3.2, .22); crowd(imp('m23', 40), imp('m23', 40) + 2.2, .16); crowd(imp('m12', 26), imp('m12', 26) + 1.6, .10)
for s, t in (('m03', 8.4), ('m04', 10.6), ('m04', 11.0), ('m09', 23.65), ('m11', 28.0), ('m12', 31.3), ('m14', 35.0), ('m18', 41.9), ('m19', 45.7), ('m19', 46.3), ('m22', 51.4), ('m23', 54.7), ('m24', 55.9), ('m25', 58.9), ('m25', 59.7), ('m26', 61.75)): u = imp(s, at(s, t)); put(fx, u, hit(58, .5), .20); put(fx, max(0, u - .32), whoosh(.38), .09)
for s, f in (('m13', 10), ('m20', 14), ('m25', 6), ('m26', 3)): put(fx, imp(s, f), hit(58, .5), .16)
for i in range(4): put(fx, imp('m15', 1 + i * 4), hit(60, .3), .10); put(fx, imp('m15', at('m15', 36.4) + i * 4), hit(40, .5), .26)
def clink(f0): t = sec(.35); return sum(np.sin(2 * np.pi * f0 * k * t) * g for k, g in ((1, 1), (2.76, .5), (5.4, .25))) * np.exp(-t * 16)
for i in range(8): put(fx, imp('m13', 3 + i * 2), clink(1300 * 1.06 ** i), .07)
def whistle(d=.45): t = sec(d); return np.sin(2 * np.pi * 2900 * t + 6 * np.sin(2 * np.pi * 38 * t)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .06, 0, 1)
put(fx, st('m19') + .1, whistle(), .04); put(fx, st('m22') + .1, whistle(.3), .035); put(fx, st('m22') + .5, whistle(.7), .035)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', NAR, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype(float); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]; voice *= .11 / np.sqrt((v[np.abs(v) > .01] ** 2).mean())
env = np.sqrt(lp(voice ** 2, 4).clip(0)); duck = 1 - .62 * np.clip(env / .05, 0, 1); x = voice * 1.5 + (mus + fx) * duck; x *= np.clip((DUR - T) / .5, 0, 1); x = np.tanh(x * 1.05) / 1.05
print('voice rms', np.sqrt((voice[voice != 0] ** 2).mean()), 'bed rms', np.sqrt((((mus + fx) * duck) ** 2).mean()))
open(W + 'mmix.f32', 'wb').write(np.column_stack([x, x]).astype('f4').tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', W + 'mmix.f32', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', W + 'mmix.wav'], check=True)
if '--audio' in sys.argv: sys.exit()
k = 0; cv = F + '/cv/0001.png'
with open(W + 'mlist.txt', 'w') as h:
    for p in [cv] * COVER + [f'{F}/{s}/{f:04d}.png' for s, (a, b) in SHOTS.items() for f in range(1, b - a + 1)]: assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); k += 1
print('frames', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', W + 'mlist.txt', '-itsoffset', f'{COVER / 24:.5f}', '-i', W + 'mmix.wav', '-map', '0:v', '-map', '1:a', '-vf', f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={W}mcap.ass:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-maxrate', '10M', '-bufsize', '14M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)

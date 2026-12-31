"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [('चार गेंद... और चाहिए, सिर्फ एक रन!', [(2, '4 gend...'), (2, 'aur chahiye'), (3, 'sirf 1 RUN!')]),                          # T
     ('एक बल्लेबाज़ दौड़ पड़ा... पर दूसरा, हिला ही नहीं!', [(2, 'ek ballebaaz'), (2, 'DAUD pada...'), (2, 'par doosra'), (3, 'HILA hi nahi!')]),
     ('वर्ल्ड कप का, सबसे दर्दनाक रन आउट!', [(3, 'World Cup ka'), (2, 'sabse DARDNAAK'), (2, 'RUN OUT!')]),
     ('तो एलन डोनाल्ड, भागे क्यों नहीं?', [(3, 'to Allan Donald'), (3, 'BHAAGE kyun nahi?')]),
     ('सत्रह जून, उन्नीस सौ निन्यानवे। एजबैस्टन। वर्ल्ड कप सेमीफाइनल।', [(2, '17 June'), (3, '1999'), (1, 'EDGBASTON'), (3, 'World Cup SEMIFINAL')]),
     ('ऑस्ट्रेलिया, दो सौ तेरह पर ऑल आउट।', [(1, 'Australia'), (4, '213 par'), (2, 'ALL OUT')]),
     ('साउथ अफ्रीका को चाहिए, दो सौ चौदह।', [(4, 'South Africa ko chahiye'), (3, '214')]),
     ('पर शेन वॉर्न की फिरकी... चार विकेट!', [(4, 'par Shane Warne ki'), (1, 'FIRKI...'), (2, '4 WICKET!')]),
     ('फिर आए, लांस क्लूज़नर!', [(2, 'phir aaye'), (2, 'LANCE KLUSENER!')]),                                   # R
     ('आखिरी ओवर... नौ रन चाहिए... आखिरी विकेट!', [(2, 'AAKHRI over...'), (3, '9 RUN chahiye...'), (2, 'aakhri WICKET!')]),
     ('पहली गेंद, चौका! दूसरी गेंद, चौका!', [(2, 'pehli gend'), (1, 'CHAUKA!'), (2, 'doosri gend'), (1, 'CHAUKA!')]),
     ('स्कोर बराबर! चार गेंद में, बस एक रन!', [(2, 'score BARABAR!'), (3, '4 gend mein'), (3, 'bas 1 RUN!')]),
     ('चौथी गेंद... क्लूज़नर दौड़े... डोनाल्ड वहीं खड़े रहे... बल्ला भी छूट गया!', [(2, 'chauthi gend...'), (2, 'Klusener DAUDE...'), (4, 'Donald WAHIN khade rahe...'), (4, 'balla bhi CHHOOT gaya!')]),
     ('और, रन आउट! मैच टाई!', [(1, 'aur...'), (2, 'RUN OUT!'), (2, 'match TIE!')]),
     ('फाइनल में ऑस्ट्रेलिया! क्योंकि सुपर सिक्स में, वो ऊपर थे।', [(3, 'FINAL mein Australia!'), (4, 'kyunki Super Six mein'), (3, 'wo UPAR the')]),
     ('तो डोनाल्ड, भागे क्यों नहीं?', [(2, 'to Donald'), (3, 'BHAAGE kyun nahi?')]),                                   # A
     ('क्योंकि बस, एक गेंद पहले, वो जल्दी भागे थे... और रन आउट होते होते बचे!', [(2, 'kyunki bas'), (3, 'EK gend pehle'), (4, 'wo JALDI bhaage the...'), (6, 'aur RUN OUT hote hote bache!')]),
     ('इस बार नज़र, गेंद पर थी... और शोर में, आवाज़ सुनाई नहीं दी!', [(3, 'is baar nazar'), (3, 'GEND par thi...'), (3, 'aur SHOR mein'), (4, 'awaaz sunai NAHI di!')]),
     ('एक गेंद का डर... और सपना खत्म!', [(4, '1 gend ka DARR...'), (3, 'aur SAPNA khatam!')]),
     ('पर एक मैच में, आखिरी गेंद ही, ज़मीन पर लुढ़का दी गई! वो, अगले वीडियो में।', [(4, 'par ek match mein'), (3, 'AAKHRI gend hi'), (5, 'ZAMEEN par ludhka di gayi!'), (4, 'wo, agle video mein!')])]   # P
if '--text' in sys.argv: print(' '.join(x[0] for x in L)); sys.exit()
SR = 24000; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); h = SR // 100
e = np.sqrt(np.convolve(x ** 2, np.ones(h * 3) / h / 3, 'same')[::h]); q = e < .006; keep = np.ones(len(x), bool); i = 0; g = int(GAP * 100 * TEMPO)
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i > g: a = i + g // 2 if i else 0; keep[a * h:(j - (g - g // 2 if i else 3)) * h] = False
        i = j
    else: i += 1
y = x[keep]; y.astype('f4').tofile(W + 'semi.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'semi.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', OUT + 'narration.mp3', '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); print('seconds', len(z) / 16000)
from faster_whisper import WhisperModel
WM = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
def hear(a, b): return [(w.start + a, w.end + a, w.word) for s in WM.transcribe(z[int(a * 16000):int(b * 16000)], language='hi', word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
# in pieces cut at pauses, so that a line the model skips in a long window is still heard
E_ = np.sqrt(np.convolve(z ** 2, np.ones(1600) / 1600, 'same')[::160]); cuts = [0.]
while len(z) / 16000 - cuts[-1] > 9: a = int(cuts[-1] * 100) + 500; cuts.append((a + int(np.argmin(E_[a:a + 350]))) / 100)
cuts.append(len(z) / 16000); H = [w for a, b in zip(cuts, cuts[1:]) for w in hear(a, b)]; print(' '.join(f'{w}[{a:.2f}]' for a, b, w in H))
cl = lambda s: re.sub(r'[^\u0900-\u097f]|[\u093c\u0902\u0901\u094d]', '', s); S = [(k, w) for k, (t, _) in enumerate(L) for w in t.split()]
A = ''.join(cl(w) for _, w in S); B = ''.join(cl(w) for *_, w in H); tb = [t for a, b, w in H for n in [len(cl(w))] for t in [a + (b - a) * u / n for u in range(n)]]; te = [t for a, b, w in H for n in [len(cl(w))] for t in [a + (b - a) * (u + 1) / n for u in range(n)]]
an = [(m.a + u, m.b + u) for m in difflib.SequenceMatcher(None, A, B, False).get_matching_blocks() for u in range(m.size)]; ka, kb = zip(*an); print('matched', round(len(an) / len(A), 2))
pos = 0; tm = []
for k, w in S: n = len(cl(w)); tm.append((float(np.interp(pos, ka, [tb[b] for b in kb])), float(np.interp(pos + n - 1, ka, [te[b] for b in kb])))); pos += n
caps = []; i = 0
for k, (t, cap) in enumerate(L):
    assert sum(c[0] for c in cap) == len(t.split()), t; R = []
    for n, c in cap: R.append([round(tm[i][0], 2), round(tm[i + n - 1][1], 2), c]); i += n
    caps += R; print(k, ' | '.join(f'{c}@{a}-{b}' for a, b, c in R))
json.dump(caps, open(OUT + 'captions.json', 'w'))

"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [('पूरा हिंदुस्तान, इस एक गेंद के नीचे खड़ा था!', [(2, 'poora Hindustan'), (4, 'is EK GEND ke'), (3, 'neeche khada tha!')]),                          # T
     ('गेंद हवा में... और कप्तान, उल्टा भाग रहा था!', [(3, 'gend hawa mein...'), (2, 'aur KAPTAAN'), (4, 'ulta bhaag raha tha!')]),
     ('पर ये ओवर तो, होना ही नहीं था!', [(4, 'par ye over to'), (4, 'hona hi NAHI tha!')]),
     ('तो बॉलर ने कप्तान से क्या कहा था?', [(3, 'to bowler ne'), (2, 'kaptaan se'), (3, 'KYA kaha tha?')]),
     ('पच्चीस जून, उन्नीस सौ तिरासी। लॉर्ड्स। वर्ल्ड कप फाइनल।', [(2, '25 June'), (3, '1983'), (1, "LORD'S"), (3, 'World Cup FINAL')]),
     ('सामने, दो बार का चैंपियन, वेस्ट इंडीज़।', [(1, 'saamne'), (4, '2 baar ka CHAMPION'), (2, 'West Indies')]),
     ('और भारत? सिर्फ एक सौ तिरासी पर ऑल आउट!', [(2, 'aur Bharat?'), (5, 'sirf 183 par'), (2, 'ALL OUT!')]),
     ('संधू ने ग्रीनिज को बोल्ड किया।', [(2, 'Sandhu ne'), (4, 'Greenidge ko BOWLED kiya')]),
     ('पर फिर आए, विव रिचर्ड्स!', [(3, 'par phir aaye'), (2, 'VIV RICHARDS!')]),                                                                    # R
     ('चौका! चौका! सत्ताईस गेंद में, तैंतीस रन!', [(1, 'CHAUKA!'), (1, 'CHAUKA!'), (3, '27 gend mein'), (2, '33 RUN!')]),
     ('मदन लाल की भी पिटाई हुई। कपिल उन्हें, हटाने ही वाले थे।', [(3, 'Madan Lal ki'), (3, 'bhi pitai hui'), (2, 'Kapil unhe'), (4, 'HATANE hi wale the')]),
     ('पर उनके अगले ओवर में, रिचर्ड्स ने गेंद हवा में मार दी!', [(5, 'par unke agle over mein'), (2, 'Richards ne'), (5, 'gend HAWA mein maar di!')]),
     ('कपिल पीछे भागे... पंद्रह, बीस गज... नज़र सिर्फ गेंद पर... और, कैच!', [(3, 'Kapil peeche bhaage...'), (3, '15-20 gaj...'), (4, 'nazar sirf gend par...'), (1, 'aur...'), (1, 'CATCH!')]),
     ('भीड़ मैदान में कूद पड़ी!', [(3, 'bheed maidan mein'), (2, 'kood padi!')]),
     ('वेस्ट इंडीज़, एक सौ चालीस पर ऑल आउट। भारत, वर्ल्ड चैंपियन!', [(2, 'West Indies'), (4, '140 par'), (2, 'ALL OUT'), (1, 'BHARAT'), (2, 'WORLD CHAMPION!')]),
     ('तो मदन लाल ने, कपिल से कहा क्या था?', [(4, 'to Madan Lal ne'), (2, 'Kapil se'), (3, 'kaha KYA tha?')]),                                   # A
     ('बस एक ओवर और दे दो! मैंने विव को पहले भी आउट किया है, फिर करूंगा!', [(6, '"bas EK OVER aur de do!'), (5, 'maine Viv ko pehle bhi'), (3, 'out kiya hai'), (2, 'PHIR karunga!"')]),
     ('कपिल ने भरोसा किया। और उसी ओवर ने, इतिहास बदल दिया।', [(4, 'Kapil ne BHAROSA kiya'), (4, 'aur usi over ne'), (3, 'ITIHAAS badal diya')]),
     ('पर एक कप्तान ने तो, आखिरी गेंद ज़मीन पर लुढ़कवा दी! वो, अगले वीडियो में।', [(5, 'par EK kaptaan ne to'), (2, 'aakhri gend'), (4, 'ZAMEEN par ludhakwa di!'), (4, 'wo, agle video mein!')])]   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'cat.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'cat.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

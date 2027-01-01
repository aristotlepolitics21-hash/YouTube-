"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [
 ('छह गेंद... तेरह रन... आखिरी विकेट!', [(2,'6 gend...'),(2,'13 RUN...'),(2,'AAKHRI WICKET!')]),                       # T
 ('और धोनी ने गेंद दी... जोगिंदर शर्मा को!', [(5,'aur DHONI ne gend di...'),(3,'JOGINDER ko!')]),
 ('जबकि हरभजन का, एक ओवर बाकी था!', [(3,'jabki HARBHAJAN ka'),(4,'1 over BAAKI tha!')]),
 ('तो धोनी ने, ये जुआ क्यों खेला?', [(3,'to Dhoni ne'),(2,'ye JUA'),(2,'KYUN khela?')]),
 ('चौबीस सितंबर, दो हज़ार सात। जोहान्सबर्ग। टी ट्वेंटी वर्ल्ड कप का फाइनल। भारत और पाकिस्तान।', [(2,'24 September'),(3,'2007'),(1,'JOHANNESBURG'),(4,'T20 World Cup'),(2,'ka FINAL'),(3,'India aur Pakistan')]),
 ('भारत ने बनाए... एक सौ सत्तावन।', [(3,'Bharat ne banaye...'),(3,'157')]),
 ('पाकिस्तान के नौ विकेट गिर चुके थे... पर मिस्बाह, अब भी खड़े थे!', [(4,'Pakistan ke 9 wicket'),(3,'gir chuke the...'),(2,'par MISBAH'),(4,'ab bhi KHADE the!')]),   # R
 ('पहली गेंद... वाइड!', [(2,'pehli gend...'),(1,'WIDE!')]),
 ('अगली गेंद... मिस्बाह चूक गए!', [(2,'agli gend...'),(3,'Misbah CHOOK gaye!')]),
 ('फिर फुल टॉस... और छक्का!', [(3,'phir full toss...'),(2,'aur CHHAKKA!')]),
 ('अब चार गेंद में, चाहिए थे सिर्फ छह रन!', [(4,'ab 4 gend mein'),(2,'chahiye the'),(3,'sirf 6 RUN!')]),
 ('मिस्बाह ने, स्कूप खेला... गेंद, हवा में!', [(2,'Misbah ne'),(2,'SCOOP khela...'),(3,'gend HAWA mein!')]),
 ('और नीचे... श्रीसंत!', [(2,'aur neeche...'),(1,'SREESANTH!')]),
 ('कैच! भारत, वर्ल्ड चैंपियन! पांच रन से।', [(1,'CATCH!'),(3,'Bharat WORLD CHAMPION!'),(3,'5 run se')]),
 ('तो जोगिंदर ही, क्यों?', [(3,'to Joginder hi'),(1,'KYUN?')]),                                                         # A
 ('हरभजन को मिस्बाह, एक ही ओवर में, तीन छक्के मार चुके थे।', [(3,'Harbhajan ko Misbah'),(4,'ek hi over mein'),(2,'3 CHHAKKE'),(3,'maar chuke the')]),
 ('और टीम मैनेजर के मुताबिक... धोनी को भरोसा था, जोगिंदर की यॉर्कर पर।', [(5,'team manager ke mutabik...'),(4,'Dhoni ko BHAROSA tha'),(4,'Joginder ki YORKER par')]),
 ('सेमीफाइनल का आखिरी ओवर भी, जोगिंदर ने ही डाला था!', [(3,'SEMI-FINAL ka aakhri'),(2,'over bhi'),(5,'Joginder ne hi daala tha!')]),
 ('और जोगिंदर बताते हैं, धोनी ने कहा था... हारे, तो ज़िम्मेदारी मेरी!', [(4,'aur Joginder batate hain'),(4,'Dhoni ne kaha tha...'),(1,'"HAARE'),(3,'to zimmedari MERI!"')]),
 ('पर उन्नीस सौ अट्ठानवे में... बेकहम की एक लात ने, उन्हें पूरे इंग्लैंड का, विलेन क्यों बना दिया? वो, अगले वीडियो में।', [(5,'par 1998 mein...'),(5,'BECKHAM ki 1 LAAT ne'),(4,'unhe poore England ka'),(2,'VILLAIN kyun'),(2,'bana diya?'),(4,'wo, agle video mein')]),   # P
]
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
y = x[keep]; y.astype('f4').tofile(W + 'dho.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'dho.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

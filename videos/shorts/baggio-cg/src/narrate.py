"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.13; GAP = .26; W = '/root/work/'
L = [
 ('फाइनल की आखिरी पेनल्टी... और गेंद, सीधी आसमान में!', [(4,'FINAL ki aakhri penalty...'),(2,'aur gend'),(3,'seedhi AASMAAN mein!')]),      # T
 ('बैजियो ने लिखा... प्लान तो, बिल्कुल सही था!', [(3,'BAGGIO ne likha...'),(2,'PLAN to'),(3,'bilkul SAHI tha!')]),
 ('तो गेंद, ऊपर क्यों गई?', [(2,'to gend'),(3,'UPAR kyun gayi?')]),
 ('सत्रह जुलाई, उन्नीस सौ चौरानवे। अमेरिका। वर्ल्ड कप फाइनल। ब्राज़ील और इटली।', [(2,'17 July'),(3,'1994'),(1,'AMERICA'),(3,'World Cup FINAL'),(3,'Brazil aur Italy')]),
 ('इटली को यहां तक, बैजियो ही लाए थे... तीन नॉकआउट मैच, पांच गोल!', [(4,'Italy ko yahan tak'),(4,'BAGGIO hi laaye the...'),(3,'3 knockout match'),(2,'5 GOAL!')]),
 ('पर सेमीफाइनल में, जांघ में चोट लग गई!', [(3,'par semi-final mein'),(5,'jaangh mein CHOT lag gayi!')]),
 ('फाइनल, ज़ीरो ज़ीरो। अब पेनल्टी शूटआउट!', [(1,'final'),(2,'0-0'),(3,'ab PENALTY shootout!')]),
 ('इटली के दो खिलाड़ी चूक गए... अब बैजियो भी चूके, तो ब्राज़ील चैंपियन!', [(4,'Italy ke 2 khiladi'),(2,'CHOOK gaye...'),(4,'ab Baggio bhi chooke'),(3,'to BRAZIL champion!')]),
 ('शॉट... और गेंद, क्रॉसबार के ऊपर! ब्राज़ील, वर्ल्ड चैंपियन!', [(1,'SHOT...'),(2,'aur gend'),(3,'crossbar ke UPAR!'),(3,'Brazil, WORLD CHAMPION!')]),
 ('पर बैजियो का प्लान क्या था?', [(3,'par Baggio ka'),(3,'PLAN kya tha?')]),                # R
 ('उन्हें पता था, ब्राज़ील का कीपर हमेशा डाइव मारता है... तो सीधा, बीच में मारो!', [(3,'unhe pata tha'),(3,'Brazil ka keeper'),(4,'hamesha DIVE maarta hai...'),(2,'to seedha'),(3,'BEECH mein maaro!')]),   # A
 ('और कीपर ने, सच में डाइव मार दी! बीच का गोल, खाली था!', [(3,'aur keeper ne'),(5,'sach mein DIVE maar di!'),(3,'beech ka goal'),(2,'KHAALI tha!')]),
 ('पर गेंद, तीन मीटर ऊपर उड़ गई... बैजियो ने लिखा, मुझे नहीं पता कैसे!', [(2,'par gend'),(5,'3 METRE upar ud gayi...'),(3,'Baggio ne likha'),(4,'"mujhe nahi pata KAISE!"')]),
 ('और सुनो... गोल हो भी जाता, तो ब्राज़ील के पास, एक पेनल्टी और थी!', [(2,'aur suno...'),(4,'GOAL ho bhi jaata'),(4,'to Brazil ke paas'),(4,'1 penalty AUR thi!')]),
 ('चार साल बाद... फिर वर्ल्ड कप, फिर पेनल्टी, और इस बार... गोल!', [(3,'4 saal baad...'),(3,'phir World Cup'),(2,'phir PENALTY'),(3,'aur is baar...'),(1,'GOAL!')]),
 ('पर दो हज़ार दस में... एक खिलाड़ी ने, हाथ से गोल रोका, और हीरो बन गया! कैसे? वो, अगले वीडियो में।', [(5,'par 2010 mein...'),(3,'1 khiladi ne'),(4,'HAATH se goal roka'),(4,'aur HERO ban gaya!'),(1,'KAISE?'),(4,'wo, agle video mein')]),   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'bag.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'bag.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

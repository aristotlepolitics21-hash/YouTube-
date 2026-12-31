"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [
 ('छह गेंद... छह छक्के!', [(2,'6 gend...'),(2,'6 CHHAKKE!')]),                                                    # T
 ('पर युवराज का गुस्सा... स्टुअर्ट ब्रॉड पर, था ही नहीं!', [(4,'par Yuvraj ka GUSSA'),(3,'Stuart Broad par'),(3,'THA HI NAHI!')]),
 ('तो फ्लिंटॉफ ने, युवराज से क्या कहा था?', [(3,'to FLINTOFF ne'),(2,'Yuvraj se'),(3,'KYA KAHA THA?')]),
 ('उन्नीस सितंबर, दो हज़ार सात। डरबन। टी ट्वेंटी वर्ल्ड कप। भारत और इंग्लैंड।', [(2,'19 September'),(3,'2007'),(1,'DURBAN'),(4,'T20 WORLD CUP'),(3,'India aur England')]),
 ('मैच के बीच... फ्लिंटॉफ और युवराज, भिड़ गए!', [(3,'match ke beech...'),(3,'Flintoff aur Yuvraj'),(2,'BHID GAYE!')]),
 ('और अगला ओवर... इक्कीस साल के, स्टुअर्ट ब्रॉड का!', [(3,'aur agla over...'),(3,'21 saal ke'),(3,'STUART BROAD ka!')]),   # R
 ('पहली गेंद... छक्का!', [(2,'pehli gend...'),(1,'CHHAKKA!')]),
 ('दूसरी... छक्का!', [(1,'doosri...'),(1,'CHHAKKA!')]),
 ('तीसरी, लॉन्ग ऑफ के ऊपर... छक्का!', [(1,'teesri'),(4,'long-off ke upar...'),(1,'CHHAKKA!')]),
 ('चौथी, फुल टॉस... छक्का!', [(1,'chauthi'),(2,'full toss...'),(1,'CHHAKKA!')]),
 ('पांचवीं... छक्का!', [(1,'paanchvi...'),(1,'CHHAKKA!')]),
 ('अब बस, एक गेंद बाकी...', [(2,'ab bas'),(3,'1 GEND baaki...')]),
 ('छठी भी... छक्का!', [(2,'chhathi bhi...'),(1,'CHHAKKA!')]),
 ('एक ओवर में, छत्तीस रन! सिर्फ बारह गेंद में, पचास!', [(3,'1 over mein'),(2,'36 RUN!'),(4,'sirf 12 gend mein'),(1,'PACHAAS!')]),
 ('भारत जीता, अठारह रन से।', [(2,'Bharat JEETA'),(3,'18 run se')]),
 ('तो फ्लिंटॉफ ने, कहा क्या था?', [(3,'to Flintoff ne'),(3,'kaha KYA THA?')]),                                         # A
 ('युवराज के मुताबिक... तुम्हारा गला काट दूंगा!', [(3,'Yuvraj ke mutabik...'),(2,'"tumhara GALA'),(2,'KAAT DUNGA!"')]),
 ('और युवराज का जवाब... ये बल्ला देख रहे हो?', [(4,'aur Yuvraj ka jawab...'),(2,'"ye BALLA'),(3,'dekh rahe ho?"')]),
 ('पर छठे छक्के के बाद... पहली नज़र, फ्लिंटॉफ पर गई... और दूसरी, मैस्करेनहास पर!', [(5,'par 6th chhakke ke baad...'),(2,'pehli NAZAR'),(3,'Flintoff par gayi...'),(2,'aur DOOSRI'),(2,'MASCARENHAS par!')]),
 ('जिसने कुछ हफ्ते पहले, युवराज को ही, मारे थे पांच छक्के!', [(4,'jisne kuch hafte pehle'),(3,'Yuvraj ko hi'),(4,'maare the 5 CHHAKKE!')]),
 ('पर पांच दिन बाद, फाइनल का आखिरी ओवर... धोनी ने, जोगिंदर को ही, क्यों दिया? वो, अगले वीडियो में।', [(4,'par 5 din baad'),(4,'FINAL ka aakhri over...'),(2,'DHONI ne'),(3,'JOGINDER ko hi'),(2,'KYUN diya?'),(4,'wo, agle video mein')]),   # P
]   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'yuv.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'yuv.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

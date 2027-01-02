"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [
 ('एक हल्की सी लात... और सीधा रेड कार्ड!', [(4,'1 halki si LAAT...'),(4,'aur seedha RED CARD!')]),                       # T
 ('और पूरे इंग्लैंड ने, बेकहम को बना दिया... विलेन!', [(4,'aur poore England ne'),(4,'BECKHAM ko bana diya...'),(1,'VILLAIN!')]),
 ('पर सालों बाद, सिमिओने ने जो माना... उसने सब बदल दिया!', [(3,'par saalon baad'),(4,'SIMEONE ne jo maana...'),(4,'usne SAB badal diya!')]),
 ('तीस जून, उन्नीस सौ अट्ठानवे। फ्रांस। वर्ल्ड कप। इंग्लैंड और अर्जेंटीना। स्कोर, दो दो।', [(2,'30 June'),(3,'1998'),(3,'FRANCE, World Cup'),(3,'England aur Argentina'),(3,'score 2-2')]),
 ('सिमिओने ने पीछे से, बेकहम को गिरा दिया!', [(4,'Simeone ne peeche se'),(4,'Beckham ko GIRA diya!')]),
 ('और ज़मीन पर पड़े पड़े... बेकहम ने पैर चला दिया!', [(5,'aur zameen par pade pade...'),(5,'Beckham ne PAIR chala diya!')]),
 ('सिमिओने, गिर पड़े... और रेफरी ने निकाला, रेड कार्ड!', [(3,'Simeone GIR pade...'),(4,'aur referee ne nikaala'),(2,'RED CARD!')]),
 ('दस खिलाड़ी, फिर भी लड़ते रहे... पर पेनल्टी शूटआउट में, इंग्लैंड हार गया!', [(2,'10 khiladi'),(4,'phir bhi LADTE rahe...'),(4,'par penalty shootout mein'),(3,'England HAAR gaya!')]),   # R
 ('अगली सुबह, अखबार में छपा... दस बहादुर शेर, एक बेवकूफ लड़का!', [(2,'agli subah'),(3,'akhbaar mein chhapa...'),(3,'"10 bahadur SHER'),(3,'1 bewakoof LADKA!"')]),
 ('पुतले जले... जान से मारने की, धमकियां मिलीं!', [(2,'PUTLE jale...'),(4,'jaan se maarne ki'),(2,'DHAMKIYAN mili!')]),
 ('तो क्या वो लात, सच में इतनी ज़ोर की थी?', [(4,'to kya wo laat'),(3,'sach mein itni'),(3,'ZOR ki thi?')]),                # A
 ('नहीं! खुद सिमिओने ने माना... लात में, ज़ोर था ही नहीं!', [(1,'NAHI!'),(4,'khud SIMEONE ne maana...'),(2,'laat mein'),(4,'zor tha hi NAHI!')]),
 ('मैं गिरा, और रेफरी... जाल में फंस गया!', [(2,'"main GIRA'),(2,'aur referee...'),(4,'JAAL mein phans gaya!"')]),
 ('चार साल बाद... फिर वर्ल्ड कप, फिर अर्जेंटीना, और पेनल्टी पर... कप्तान बेकहम!', [(3,'4 saal baad...'),(3,'phir World Cup'),(2,'phir ARGENTINA'),(3,'aur penalty par...'),(2,'captain BECKHAM!')]),
 ('गोल! एक शून्य! विलेन, अब हीरो था!', [(1,'GOAL!'),(2,'1-0!'),(1,'villain'),(3,'ab HERO tha!')]),
 ('पर उन्नीस सौ चौरानवे के फाइनल में... बैजियो की एक पेनल्टी, आसमान में क्यों चली गई? वो, अगले वीडियो में।', [(5,'par 1994 ke'),(2,'FINAL mein...'),(4,'BAGGIO ki 1 penalty'),(2,'AASMAAN mein'),(3,'KYUN chali gayi?'),(4,'wo, agle video mein')]),   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'bec.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'bec.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

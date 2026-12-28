"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [('वर्ल्ड कप में एक खिलाड़ी ने, हाथ से गोल कर दिया!', [(6, 'World Cup mein ek khiladi ne'), (5, 'HAATH se goal kar diya!')]),                          # T
     ('और रेफरी ने, गोल मान भी लिया!', [(3, 'aur referee ne'), (4, 'GOAL maan bhi liya!')]),
     ('पर गोल होते ही, उसने अपने साथियों से क्या कहा था?', [(4, 'par goal hote hi'), (4, 'usne apne saathiyon se'), (3, 'kya kaha tha?')]),
     ('बाईस जून, उन्नीस सौ छियासी। मेक्सिको सिटी। अर्जेंटीना बनाम इंग्लैंड। क्वार्टर फाइनल।', [(2, '22 June'), (3, '1986'), (2, 'Mexico City'), (3, 'Argentina vs England'), (2, 'quarter-final')]),
     ('एक लाख से ज़्यादा लोग। स्कोर, ज़ीरो ज़ीरो।', [(5, '1 lakh se zyada log'), (3, 'score 0-0')]),
     ('इक्यावनवां मिनट। इंग्लैंड के खिलाड़ी की किक, उल्टा अपने ही गोल की तरफ़ उछल गई!', [(2, '51va minute'), (5, 'England ke khiladi ki kick'), (3, 'ulta apne hi'), (5, 'goal ki taraf uchhal gayi!')]),
     ('सामने था, माराडोना से करीब बीस सेंटीमीटर लंबा गोलकीपर।', [(2, 'saamne tha'), (2, 'Maradona se'), (3, 'kareeb 20 cm'), (2, 'LAMBA goalkeeper')]),
     ('दोनों उछले... और माराडोना ने, मुट्ठी से गेंद गोल में डाल दी!', [(2, 'dono uchhle...'), (3, 'aur Maradona ne'), (3, 'MUTTHI se gend'), (4, 'goal mein daal di!')]),
     ('इंग्लैंड चिल्लाया, हैंडबॉल! पर असली ट्विस्ट?', [(2, 'England chillaya'), (1, 'HANDBALL!'), (3, 'par asli twist?')]),                                      # R
     ('रेफरी को शक था। उसने लाइन्समैन को देखा... लाइन्समैन चुप रहा। गोल!', [(4, 'referee ko shak tha'), (4, 'usne linesman ko dekha...'), (3, 'linesman chup raha'), (1, 'GOAL!')]),
     ('और सिर्फ चार मिनट बाद, माराडोना अपने हाफ से दौड़े।', [(5, 'aur sirf 4 minute baad'), (5, 'Maradona apne half se daude')]),                           # R
     ('एक, दो, तीन, चार खिलाड़ी पीछे! गोलकीपर भी पीछे!', [(1, '1'), (1, '2'), (1, '3'), (3, '4 khiladi peeche!'), (3, 'goalkeeper bhi peeche!')]),
     ('ये कहलाया, सदी का सबसे महान गोल।', [(2, 'ye kehlaya'), (5, 'sadi ka sabse mahaan GOAL')]),
     ('अर्जेंटीना दो एक से जीता। और फिर, वर्ल्ड कप भी।', [(5, 'Argentina 2-1 se jeeta'), (2, 'aur phir'), (3, 'WORLD CUP bhi')]),
     ('तो उस पल, साथियों से कहा क्या था? माराडोना ने खुद बताया।', [(3, 'to us pal'), (5, 'saathiyon se kaha kya tha?'), (4, 'Maradona ne khud bataya')]),      # A
     ('आओ, मुझे गले लगाओ! वरना रेफरी गोल नहीं देगा!', [(4, '"aao, mujhe GALE lagao!'), (5, 'warna referee goal nahi dega!"')]),
     ('और मैच के बाद बोले, थोड़ा माराडोना का सिर, थोड़ा भगवान का हाथ।', [(5, 'aur match ke baad bole'), (4, '"thoda Maradona ka sir'), (4, 'thoda BHAGWAN ka haath"')]),
     ('और क्रिकेट में, एक कैच ने भारत को वर्ल्ड कप जिता दिया! वो, अगले वीडियो में।', [(3, 'aur cricket mein'), (3, 'ek CATCH ne'), (6, 'Bharat ko World Cup jita diya!'), (4, 'wo, agle video mein!')])]   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'mar.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'mar.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', OUT + 'narration.mp3', '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); print('seconds', len(z) / 16000)
from faster_whisper import WhisperModel
H = [(w.start, w.end, w.word) for s in WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4).transcribe(z, language='hi', word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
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

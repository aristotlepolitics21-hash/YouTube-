"""Hindi narration: raw voice (Speko, Google voice "Charon") -> pauses shortened, a little faster -> ../audio/narration.mp3 + captions.json (word times from whisper, matched to the script).
TRAP: Tease, Re-hook, Answer late, Push to next.   python narrate.py raw.wav [--text]"""
import json, subprocess, sys, os, re, difflib, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); TEMPO = 1.10; GAP = .26; W = '/root/work/'
L = [
 ('ये गेंद... गोल से, बहुत बाहर जा रही थी!', [(2,'ye gend...'),(2,'GOL se'),(5,'bahut BAHAR ja rahi thi!')]),     # T
 ('इतनी बाहर, कि बॉल बॉय भी, झुक गया!', [(2,'itni bahar,'),(4,'ki BALL BOY bhi'),(2,'JHUK gaya!')]),
 ('पर फिर जो हुआ... उसे वैज्ञानिकों ने, तेरह साल बाद समझाया!', [(4,'par phir jo hua...'),(3,'use SCIENTISTS ne'),(4,'13 SAAL baad samjhaya!')]),
 ('तीन जून, उन्नीस सौ सत्तानवे। फ्रांस का शहर, लियोन। ब्राज़ील और फ्रांस।', [(2,'3 June'),(3,'1997'),(4,'LYON, France'),(3,'BRAZIL vs FRANCE')]),
 ('ब्राज़ील को, फ्री किक मिली... पर गोल से, करीब पैंतीस मीटर दूर!', [(2,'Brazil ko'),(3,'FREE KICK mili...'),(3,'par gol se'),(4,'kareeb 35 METER door!')]),
 ('इतनी दूर से, सीधा गोल?', [(3,'itni door se'),(2,'SEEDHA GOL?')]),        # R
 ('सामने आए... रॉबर्टो कार्लोस!', [(2,'saamne aaye...'),(2,'ROBERTO CARLOS!')]),
 ('आगे, चार खिलाड़ियों की दीवार। पीछे, गोलकीपर बार्थेज़।', [(1,'aage'),(4,'4 khiladiyon ki DEEWAR'),(3,'peeche BARTHEZ')]),
 ('लंबा रन अप... और बाएं पैर से, पूरी ताकत!', [(3,'lamba RUN-UP...'),(4,'aur BAAYE pair se'),(2,'POORI TAAKAT!')]),
 ('गेंद, दीवार के दाईं तरफ से निकली... एकदम बाहर!', [(3,'gend, deewar ke'),(4,'daayi taraf se nikli...'),(2,'ekdam BAHAR!')]),
 ('और फिर अचानक... मुड़ी! पोस्ट से लगी... और गोल!', [(3,'aur phir achanak...'),(1,'MUDI!'),(3,'POST se lagi...'),(2,'aur GOOOL!')]),
 ('बार्थेज़, अपनी जगह से, हिले तक नहीं!', [(1,'Barthez'),(3,'apni jagah se'),(3,'HILE tak nahi!')]),
 ('तो ये, हुआ कैसे?', [(2,'to ye'),(2,'HUA KAISE?')]),      # A
 ('घूमती गेंद को, हवा, एक तरफ धकेलती है। इसे कहते हैं, मैग्नस इफेक्ट।', [(3,'GHOOMTI gend ko'),(5,'HAWA ek taraf dhakelti hai'),(3,'ise kehte hain'),(2,'MAGNUS EFFECT')]),
 ('पर असली राज़ था... दूरी!', [(4,'par asli RAAZ tha...'),(1,'DOORI!')]),
 ('हवा से, गेंद धीमी होती गई... पर उसका घूमना, लगभग वैसा ही रहा!', [(2,'hawa se'),(4,'gend DHEEMI hoti gayi...'),(3,'par uska GHOOMNA'),(4,'lagbhag waisa hi raha!')]),
 ('इसलिए, आखिर में, मोड़ और तेज़ हो गया!', [(3,'isliye aakhir mein'),(5,'MOD aur TEZ ho gaya!')]),
 ('यही किक, पास से होती... तो गेंद, इतना मुड़ती ही नहीं!', [(2,'yahi kick'),(3,'PAAS se hoti...'),(2,'to gend'),(4,'itna MUDTI hi nahi!')]),
 ('और कार्लोस? वो कहते हैं... मुझे आज तक नहीं पता, मैंने ये कैसे किया!', [(2,'aur CARLOS?'),(3,'wo kehte hain...'),(5,'"mujhe AAJ TAK nahi pata'),(4,'maine ye KAISE kiya!"')]),
 ('और अगले वीडियो में... धोनी ने, फाइनल का आखिरी ओवर, जोगिंदर को ही, क्यों दिया?', [(4,'aur agle video mein...'),(2,'DHONI ne'),(4,'FINAL ka aakhri over'),(3,'JOGINDER ko hi'),(2,'KYUN diya?')]),   # P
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
y = x[keep]; y.astype('f4').tofile(W + 'car.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + 'car.f32', '-af', f'atempo={TEMPO},highpass=f=60,loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '192k', OUT + 'narration.mp3'], check=True)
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

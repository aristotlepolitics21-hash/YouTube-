"""Hindi narration (ElevenLabs, one request), each line then placed on its own shot -> audio/narration.hi.wav + narration.hi.caps.json"""
import json, base64, subprocess, sys, os, numpy as np
V = 'nPczCjzI2devNBz1zQrb'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/narration.hi'); SR = 44100; END = 54.2
# (film time in s, spoken, [(number of spoken words, caption)])
L = [(0.0, 'मेलबर्न, उन्नीस सौ बानवे। वर्ल्ड कप का फाइनल।', [(1, 'Melbourne'), (3, '1992'), (4, 'World Cup ka final')]), (3.62, 'पाकिस्तान बनाम इंग्लैंड।', [(2, 'Pakistan banaam'), (1, 'England')]),
     (5.45, 'और गेंद है, वसीम अकरम के हाथ में...', [(3, 'aur gend hai'), (2, 'Wasim Akram'), (3, 'ke haath mein...')]), (8.15, 'सुल्तान ऑफ स्विंग।', [(3, 'Sultan of Swing')]),
     (10.0, 'इंग्लैंड को चाहिए, ढाई सौ रन।', [(3, 'England ko chahiye'), (3, '250 run')]), (12.45, 'स्कोर, एक सौ इकतालीस पर चार।', [(1, 'score'), (5, '141 par 4')]),
     (15.0, 'स्ट्राइक पर हैं, एलन लैम्ब।', [(3, 'strike par hain'), (2, 'Allan Lamb')]), (17.6, 'और अकरम आते हैं, राउंड द विकेट।', [(4, 'aur Akram aate hain'), (3, 'round the wicket')]),
     (20.2, 'गेंद अंदर आती है...', [(4, 'gend andar aati hai...')]), (22.0, 'और फिर, आखिर में बाहर निकलती है!', [(2, 'aur phir'), (2, 'aakhir mein'), (3, 'BAHAR nikalti hai!')]),
     (24.5, 'बल्ले को चकमा...', [(3, 'balle ko chakma...')]), (26.02, 'और ऑफ स्टंप उड़ गया!', [(3, 'aur OFF STUMP'), (2, 'ud gaya!')]),
     (27.65, 'अगली गेंद।', [(2, 'agli gend')]), (28.7, 'नए बल्लेबाज़, क्रिस लुईस।', [(2, 'naye ballebaaz'), (2, 'Chris Lewis')]),
     (30.6, 'ये गेंद बाहर से शुरू हुई...', [(4, 'ye gend bahar se'), (2, 'shuru hui...')]), (32.45, 'और अंदर घूम गई!', [(4, 'aur ANDAR ghoom gayi!')]),
     (34.5, 'बल्ले का किनारा...', [(3, 'balle ka kinara...')]), (36.05, 'और बोल्ड! पहली ही गेंद पर!', [(2, 'aur BOWLED!'), (4, 'pehli hi gend par!')]),
     (38.15, 'दो ड्रीम डिलीवरी। दो विकेट।', [(3, 'do dream delivery'), (2, 'do wicket')]), (40.55, 'इंग्लैंड, एक सौ इकतालीस पर छह।', [(1, 'England'), (5, '141 par 6')]),
     (43.0, 'पाकिस्तान ने फाइनल जीता, बाईस रन से!', [(4, 'Pakistan ne final jeeta'), (3, '22 run se!')]), (46.4, 'और पहली बार बना, वर्ल्ड चैंपियन!', [(4, 'aur pehli baar bana'), (2, 'World Champion!')]),
     (49.15, 'और प्लेयर ऑफ द मैच?', [(5, 'aur player of the match?')]), (50.95, 'वसीम अकरम...', [(2, 'Wasim Akram...')]), (52.35, 'सुल्तान ऑफ स्विंग।', [(3, 'Sultan of Swing')])]
T = ' '.join(x[1] for x in L); C = '/root/work/narration.hi.raw.json'
if not os.path.exists(C) or '--new' in sys.argv:
    r = subprocess.run(['curl', '-sS', '-m', '110', f'https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                        json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=7, voice_settings=dict(stability=.42, similarity_boost=.8, style=.35, speed=1.1)))], capture_output=True, text=True).stdout
    if 'audio_base64' not in r: sys.exit(r[:600])
    open(C, 'w').write(r)
d = json.load(open(C)); a = d['alignment']; s, e = a['character_start_times_seconds'], a['character_end_times_seconds']; assert len(s) == len(T)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=base64.b64decode(d['audio_base64']), capture_output=True, check=True).stdout; v = np.frombuffer(raw, 'f4')
i = 0; W = []
for _, t, _c in L:
    w = []
    for q in t.split(): w.append((s[i], e[i + len(q) - 1])); i += len(q) + 1
    W.append(w)
h = SR // 100; rms = np.sqrt(np.convolve(v ** 2, np.ones(h) / h, 'same')); out = np.zeros(int(55 * SR)); caps = []; busy = 0
for k, (t0, txt, cap) in enumerate(L):
    lo = (W[k - 1][-1][1] + W[k][0][0]) / 2 if k else 0; hi = (W[k][-1][1] + W[k + 1][0][0]) / 2 if k + 1 < len(L) else len(v) / SR
    seg = rms[int(lo * SR):int(hi * SR)]; on = np.where(seg > .012)[0]; lo, hi = lo + max(0, on[0] / SR - .04), lo + min(len(seg), on[-1] + .08 * SR) / SR; x = v[int(lo * SR):int(hi * SR)]
    st = max(t0, busy); room = (L[k + 1][0] if k + 1 < len(L) else END) - st; r = max(1, len(x) / SR / room)
    if r > 1: r = min(r, 1.18); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={r:.4f}', '-f', 'f32le', '-'], input=x.tobytes(), capture_output=True, check=True).stdout, 'f4')
    f = np.ones(len(x)); n = int(.012 * SR); f[:n] = np.linspace(0, 1, n); f[-n:] = np.linspace(1, 0, n); j = int(st * SR); out[j:j + len(x)] += x * f; end = st + len(x) / SR; busy = end + .02; q = 0
    assert sum(c[0] for c in cap) == len(W[k]), txt
    for n_, c in cap: caps.append([round(st + max(0, W[k][q][0] - lo) / r, 2), round(min(end, st + (W[k][q + n_ - 1][1] - lo) / r), 2), c]); q += n_
    print(f'{t0:6.2f} late {st - t0:4.2f} speed {r:4.2f} end {end:5.2f}', cap[0][1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', OUT + '.mp3', '-b:a', '192k'], input=out.astype('f4').tobytes(), check=True); json.dump(caps, open(OUT + '.caps.json', 'w'))

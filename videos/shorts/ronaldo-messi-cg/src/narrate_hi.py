"""Hindi narration on the English film's timing: one ElevenLabs request, cut into beats, each beat placed where its shot expects it
-> audio/narration.hi.mp3 (on the film's clock) and audio/captions.hi.json"""
import json, base64, subprocess, sys, os, numpy as np
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'nPczCjzI2devNBz1zQrb'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/'); SR = 44100; END = 48.4
# (start on the film's clock, spoken, [captions: (number of spoken words, text)])
B = [(0, 'रोनाल्डो... या मेस्सी?', [(1, 'रोनाल्डो...'), (2, 'या मेसी?')]), (1.7, 'छह राउंड। एक विजेता।', [(2, '6 राउंड'), (2, 'एक विजेता')]),
     (3.6, 'पहला राउंड। करियर गोल।', [(2, 'पहला राउंड'), (2, 'करियर गोल')]), (5.33, 'रोनाल्डो, नौ सौ बानवे।', [(1, 'रोनाल्डो'), (3, '992')]), (7.3, 'मेस्सी, नौ सौ सैंतीस।', [(1, 'मेसी'), (3, '937')]), (9.36, 'एक शून्य, रोनाल्डो आगे!', [(4, '1–0 रोनाल्डो आगे!')]),
     (11.34, "दूसरा राउंड। बैलन डी'ओर।", [(2, 'दूसरा राउंड'), (2, 'बैलन डी’ओर')]), (13.64, 'रोनाल्डो के पास पाँच।', [(4, 'रोनाल्डो के पास 5')]), (15.13, 'मेस्सी के पास आठ!', [(4, 'मेसी के पास 8!')]), (16.54, 'एक एक!', [(2, '1–1')]),
     (17.41, 'चैंपियंस लीग ख़िताब।', [(3, 'चैंपियंस लीग ख़िताब')]), (18.87, 'मेस्सी, चार।', [(1, 'मेसी'), (1, '4')]), (20.2, 'रोनाल्डो, पाँच!', [(1, 'रोनाल्डो'), (1, '5!')]), (21.9, 'दो एक, रोनाल्डो!', [(3, '2–1 रोनाल्डो')]),
     (23.56, 'अब वर्ल्ड कप।', [(3, 'अब वर्ल्ड कप')]), (24.8, 'मेस्सी ने जीता, दो हज़ार बाईस में।', [(3, 'मेसी ने जीता'), (4, '2022 में')]), (27.17, 'रोनाल्डो, कभी नहीं।', [(3, 'रोनाल्डो, कभी नहीं')]), (28.7, 'दो दो!', [(2, '2–2!')]),
     (29.5, 'देश के लिए गोल।', [(4, 'देश के लिए गोल')]), (30.75, 'मेस्सी, एक सौ छब्बीस।', [(1, 'मेसी'), (3, '126')]), (32.2, 'रोनाल्डो, एक सौ छियालीस!', [(1, 'रोनाल्डो'), (3, '146!')]), (34.47, 'तीन दो!', [(2, '3–2')]),
     (35.35, 'आख़िरी राउंड। वर्ल्ड कप के गोल।', [(2, 'आख़िरी राउंड'), (4, 'वर्ल्ड कप के गोल')]), (37.73, 'रोनाल्डो, ग्यारह।', [(1, 'रोनाल्डो'), (1, '11')]), (39.2, 'मेस्सी... इक्कीस!', [(1, 'मेसी...'), (1, '21!')]),
     (40.96, 'तीन तीन!', [(2, '3–3')]), (41.9, 'बीस साल बाद भी, मुक़ाबला बराबर।', [(4, '20 साल बाद भी'), (2, 'मुक़ाबला बराबर')]), (44.38, 'तो फ़ैसला आपका।', [(3, 'तो फ़ैसला आपका')]), (45.6, 'रोनाल्डो... या मेस्सी?', [(1, 'रोनाल्डो...'), (2, 'या मेसी?')])]
T = ' '.join(b[1] for b in B); raw = '/root/work/rm.hi.raw.json'
if not os.path.exists(raw):
    r = subprocess.run(['curl', '-sS', '-m', '110', f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                        json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=7, voice_settings=dict(stability=.42, similarity_boost=.8, style=.35, speed=1.1)))], capture_output=True, text=True).stdout
    if 'audio_base64' not in r: sys.exit(r[:600])
    open(raw, 'w').write(r)
d = json.load(open(raw)); a = d['alignment']; s, e = a['character_start_times_seconds'], a['character_end_times_seconds']; assert len(s) == len(T), (len(s), len(T))
dec = lambda b, *f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *f, '-i', 'pipe:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=b, capture_output=True, check=True).stdout, 'f4')
v = dec(base64.b64decode(d['audio_base64'])); env = np.sqrt(np.convolve(v ** 2, np.ones(441) / 441, 'same')); out = np.zeros(int(END * SR)); caps = []; i = 0; free = 0.
for k, (t, x, cap) in enumerate(B):
    ws = []
    for w in x.split(): ws.append([s[i], e[i + len(w) - 1]]); i += len(w) + 1
    lo = 0 if k == 0 else (ws[0][0] + pe) / 2; hi = (ws[-1][1] + s[i]) / 2 if i < len(s) else ws[-1][1]; pe = ws[-1][1]
    q = np.where(env[int(lo * SR):int(hi * SR)] > .012)[0]; p0 = lo + max(0, q[0] / SR - .03); p1 = min(hi, lo + q[-1] / SR + .06); L = p1 - p0
    at = max(t, free + .03); room = (B[k + 1][0] if k + 1 < len(B) else END) - at - .03; f = min(max(L / room, 1), 1.22); c = v[int(p0 * SR):int(p1 * SR)].copy()
    if f > 1: c = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-af', f'atempo={f:.4f}', '-f', 'f32le', '-'], input=c.tobytes(), capture_output=True, check=True).stdout, 'f4').copy()
    n = int(.008 * SR); c[:n] *= np.linspace(0, 1, n); c[-n:] *= np.linspace(1, 0, n); j = int(at * SR); c = c[:len(out) - j]; out[j:j + len(c)] += c; free = at + len(c) / SR
    print(f'{t:6.2f} at {at:6.2f} late {at - t:4.2f} len {L:4.2f} x{f:4.2f} ends {free:6.2f}', x); m = 0
    for cn, ct in cap: caps.append([round(at + max(0, ws[m][0] - p0) / f, 2), round(min(free, at + (ws[m + cn - 1][1] - p0) / f), 2), ct]); m += cn
    assert m == len(ws), x
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-b:a', '192k', OUT + 'narration.hi.mp3'], input=out.astype('f4').tobytes(), check=True); json.dump(caps, open(OUT + 'captions.hi.json', 'w'), ensure_ascii=False)

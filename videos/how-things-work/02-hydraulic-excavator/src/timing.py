"""Narration text, pause tightening and word times -> build/voice.wav, build/words_film.json. Run once after recording."""
import json, subprocess, os, numpy as np
from scipy.io import wavfile
TEXT = ["बाईस टन की यह मशीन पत्थर जैसी ज़मीन चीर देती है।", "मगर इसकी बांह में न कोई मोटर है, न कोई गियर।", "तो इतनी ताक़त आती कहां से है?", "चलिए, अंदर देखते हैं।", "यह डीज़ल इंजन सीधे बांह को नहीं हिलाता, यह पंप घुमाता है।",
        "पंप के अंदर घूमते पिस्टन तेल को खींचते हैं, और ज़ोर से आगे धकेलते हैं।", "दबाव साढ़े तीन सौ बार तक पहुंचता है।", "कार के टायर से क़रीब डेढ़ सौ गुना।", "अब असली खेल देखिए।", "जॉयस्टिक हिलते ही वाल्व खिसकता है, और तेल को रास्ता मिल जाता है।",
        "तेल लगभग दबता नहीं, इसलिए पूरा ज़ोर पिस्टन पर पड़ता है।", "एक ही सिलेंडर, क़रीब चालीस टन का धक्का।", "दो सिलेंडर बूम उठाते हैं, एक आर्म चलाता है, और एक बकेट मोड़ता है।", "और हर बार, क़रीब दो टन मिट्टी बाहर।", "यानी असली ताक़त लोहे में नहीं, तेल के दबाव में है।", "अगली बार कौन सी मशीन खोलें? कमेंट में बताइए।"]
# speech spans of the sixteen sentences in the raw take, from the silence map
SPAN = [(0, 3.59), (4.26, 7.45), (8.13, 10.10), (10.74, 12.11), (12.80, 16.90), (17.59, 22.59), (23.28, 25.69), (26.39, 28.47), (29.16, 30.52), (31.18, 35.45), (36.12, 39.94), (40.60, 43.24), (43.93, 49.04), (49.60, 52.06), (52.68, 56.05), (56.73, 60.13)]
GAP = [.42, .42, .36, .50, .42, .42, .36, .50, .34, .42, .42, .50, .45, .50, .50]; LEAD, TAIL = .25, 1.15
if __name__ == "__main__":
    SR = 48000; x = np.frombuffer(subprocess.run("ffmpeg -v error -i audio/voice.flac -ar 48000 -ac 1 -f f32le -", shell=True, capture_output=True).stdout, np.float32); t = LEAD; out, start = [np.zeros(int(LEAD * SR))], []
    for i, (a, b) in enumerate(SPAN):
        a0, b0 = max(0, a - .04), min(len(x) / SR, b + .07); y = x[int(a0 * SR):int(b0 * SR)].copy(); n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); y[-n * 2:] *= np.linspace(1, 0, n * 2); start.append((t, a0, t + len(y) / SR)); out.append(y); t += len(y) / SR
        g = (GAP[i] - .11) if i < len(GAP) else TAIL; out.append(np.zeros(int(g * SR))); t += g
    y = np.concatenate(out); wavfile.write("build/voice.wav", SR, y.astype(np.float32)); total = len(y) / SR
    # words: recogniser times (one entry per spoken word), mapped to the script's own spelling
    W = [w for w in json.load(open("audio/words.json"))]; rows = []
    for (t0, a0, t1), (a, b), tx in zip(start, SPAN, TEXT):
        ws = tx.split(); seg = [w for w in W if a - .5 <= w[1] < b - .1]; k = len(ws); L = np.cumsum([0] + [len(w) + 1.5 for w in ws]); L = L / L[-1]
        if len(seg) == k: on = [max(a, w[1]) for w in seg]; on[0] = a
        else: on = [a + (b - a) * u for u in L[:-1]]; print("by length:", tx, len(seg), k)
        off = on[1:] + [b]; rows.append([[w, round(t0 + p - a0, 3), round(t0 + q - a0, 3)] for w, p, q in zip(ws, on, off)])
    json.dump(dict(total=total, sent=rows), open("build/words_film.json", "w"), ensure_ascii=False); print("total", round(total, 2)); [print(i, r[0][1], r[-1][2], " ".join(w[0] for w in r)[:40]) for i, r in enumerate(rows)]

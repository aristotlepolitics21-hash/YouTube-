"""Narration text, pause tightening and word times -> build/voice.wav, build/words_film.json. Run once after recording."""
import json, subprocess, os, numpy as np
from scipy.io import wavfile
TEXT = ["आप गियर बदलते हैं, मगर अंदर गियर अपनी जगह से हिलते ही नहीं।", "आगे के सारे गियर हमेशा एक दूसरे में फंसे रहते हैं।", "तो फिर बदलता क्या है?", "चलिए, इसे खोलते हैं।", "इंजन नीचे वाली शाफ़्ट घुमाता है, और ऊपर वाली शाफ़्ट पहियों तक जाती है।", "छोटा गियर जब बड़े को घुमाता है, तो रफ़्तार घटती है, और ज़ोर बढ़ता है।", "पहले गियर में ज़ोर क़रीब साढ़े तीन गुना।", "अब असली राज़ देखिए।", "ऊपर वाले गियर शाफ़्ट से जुड़े ही नहीं हैं, वे उस पर खुले घूमते हैं।", "इनके बीच बैठा है एक छल्ला, स्लीव।", "लीवर सिर्फ़ इसी को खिसकाता है।", "स्लीव के दांत गियर को पकड़ लेते हैं, और गियर शाफ़्ट से जुड़ जाता है।", "मगर रफ़्तार अलग हो, तो दांत टकराएंगे।", "इसलिए पहले पीतल की रिंग रगड़ खाती है, और दोनों की रफ़्तार बराबर कर देती है।", "यानी गियर नहीं बदलता, सिर्फ़ कनेक्शन बदलता है।", "अगली बार क्या खोलें, क्रेन या डिफ़रेंशियल?", "कमेंट में बताइए।"]
# speech spans of the seventeen sentences in the raw take, from the silence map
SPAN = [(0.1, 4.26), (4.91, 8.33), (8.98, 10.2), (10.88, 12.23), (12.9, 17.62), (18.27, 22.97), (23.65, 26.19), (26.88, 28.24), (28.81, 33.22), (33.89, 36.64), (37.34, 39.29), (39.95, 44.34), (45.03, 47.67), (48.3, 53.28), (53.58, 56.53), (57.13, 59.72), (59.8, 60.83)]
GAP = [0.36, 0.4, 0.38, 0.46, 0.4, 0.44, 0.44, 0.34, 0.4, 0.36, 0.44, 0.4, 0.38, 0.48, 0.46, 0.14]; LEAD, TAIL = .22, 1.1
if __name__ == "__main__":
    SR = 48000; x = np.frombuffer(subprocess.run("ffmpeg -v error -i audio/voice.flac -ar 48000 -ac 1 -f f32le -", shell=True, capture_output=True).stdout, np.float32); t = LEAD; out, start = [np.zeros(int(LEAD * SR))], []
    for i, (a, b) in enumerate(SPAN):
        a0, b0 = max(0, a - .04), min(len(x) / SR, b + .07); y = x[int(a0 * SR):int(b0 * SR)].copy(); n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); y[-n * 2:] *= np.linspace(1, 0, n * 2); start.append((t, a0, t + len(y) / SR)); out.append(y); t += len(y) / SR
        g = (GAP[i] - .11) if i < len(GAP) else TAIL; out.append(np.zeros(int(g * SR))); t += g
    y = np.concatenate(out); wavfile.write("build/voice.wav", SR, y.astype(np.float32)); total = len(y) / SR
    # words: recogniser times (one entry per spoken word), mapped to the script's own spelling
    W = [w for w in json.load(open("audio/words.json"))]; rows = []
    for (t0, a0, t1), (a, b), tx in zip(start, SPAN, TEXT):
        ws = tx.split(); seg = [w for w in W if a - .3 <= w[1] < b - .02]; k = len(ws); L = np.cumsum([0] + [len(w) + 1.5 for w in ws]); L = L / L[-1]
        if len(seg) == k: on = [max(a, w[1]) for w in seg]; on[0] = a
        else: on = [a + (b - a) * u for u in L[:-1]]; print("by length:", tx, len(seg), k)
        off = on[1:] + [b]; rows.append([[w, round(t0 + p - a0, 3), round(t0 + q - a0, 3)] for w, p, q in zip(ws, on, off)])
    json.dump(dict(total=total, sent=rows), open("build/words_film.json", "w"), ensure_ascii=False); print("total", round(total, 2)); [print(i, r[0][1], r[-1][2], " ".join(w[0] for w in r)[:40]) for i, r in enumerate(rows)]

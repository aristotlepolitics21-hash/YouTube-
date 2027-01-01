"""Narration text, pause tightening and word times -> build/voice.wav, build/words_film.json. Run once after recording."""
import json, subprocess, os, numpy as np
from scipy.io import wavfile
TEXT = ["यह इंजन हर सेकंड क़रीब साढ़े तीन सौ किलो हवा खींचता है।", "इसके अंदर आग जलती है, मगर ज़्यादातर धक्का उस आग से नहीं आता।", "तो विमान को आगे कौन धकेलता है?", "चलिए, इसे खोलते हैं।", "सामने का पंखा हवा को दो हिस्सों में बांटता है।", "छोटा हिस्सा अंदर जाता है, जहां घूमते ब्लेड उसे क़रीब तीस गुना तक दबा देते हैं।", "फिर ईंधन मिलता है, और आग लगातार जलती रहती है।", "अब असली खेल देखिए।", "यह गैस इतनी गर्म है कि ब्लेड की धातु पिघल जाए।", "इसलिए ब्लेड के बारीक छेदों से ठंडी हवा निकलती है, और उसे बचाती है।", "यही गैस टर्बाइन घुमाती है, और टर्बाइन एक शाफ़्ट से आगे का पंखा घुमाता है।", "अब पंखे की ज़्यादातर हवा अंदर नहीं, बाहर से निकलती है।", "अंदर से पांच गुना ज़्यादा।", "विमान को सबसे बड़ा धक्का यही ठंडी हवा देती है।", "यानी आग पंखा घुमाती है, और पंखा विमान उड़ाता है।", "अगली बार क्या खोलें, गियरबॉक्स या क्रेन?", "कमेंट में बताइए।"]
# speech spans of the seventeen sentences in the raw take, from the silence map
SPAN = [(0.05, 3.95), (4.62, 9.04), (9.72, 11.75), (12.21, 13.61), (14.33, 17.07), (17.74, 22.93), (23.63, 26.95), (27.59, 28.9), (29.57, 32.77), (33.41, 37.91), (38.56, 43.7), (44.37, 47.97), (48.63, 50.1), (50.75, 53.75), (54.45, 57.99), (58.7, 61.17), (61.88, 62.85)]
GAP = [.36, .40, .36, .46, .38, .40, .46, .32, .38, .40, .42, .32, .36, .46, .46, .34]; LEAD, TAIL = .22, 1.1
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

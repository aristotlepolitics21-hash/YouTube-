"""Cut the Hindi recordings at their pauses and set each sentence on the film's timing -> build/hi/vo.wav, build/hi/subs.json, final/*.hi.srt"""
import json, re, difflib, subprocess, numpy as np; from scipy.io import wavfile
from script_hi import P, SHOW; from timeline import TOTAL, OFF, DUR, GAP
SR = 48000; vo = np.zeros(int(TOTAL * SR)); cues = []; late = []
nrm = lambda w: re.sub(r"[^\u0904-\u0939\u093e-\u094d0-9a-z]", "", w.lower().replace("\u093c", ""))
def db(x, a, b): s = x[max(0, int(a * SR)):max(1, int(b * SR))]; return np.sqrt((s**2).mean() + 1e-12) if len(s) else 0
prev = 0.
for n, L in P.items():
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"audio/hi/n{n:02d}.flac", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float); D = len(x) / SR
    W = json.load(open(f"build/hi/w{n:02d}.json")); A = "".join(nrm(w[0]) for w in W); tm = [w[1] + (w[2] - w[1]) * k / max(1, len(nrm(w[0]))) for w in W for k in range(len(nrm(w[0])))]
    S = ["".join(nrm(w) for w in t.split()) for _, t in L]; B = "".join(S); mp = [None] * len(B)          # letters of the script -> time
    for a, b, k in difflib.SequenceMatcher(None, B, A, autojunk=False).get_matching_blocks():
        for j in range(k): mp[a + j] = tm[b + j]
    ok = [i for i, v in enumerate(mp) if v is not None]; mp = np.interp(range(len(B)), ok, [mp[i] for i in ok])
    env = np.array([db(x, i * .01, i * .01 + .02) for i in range(int(D * 100))]); q = env < .012 * env.max() / .2 * .2 + .004
    sil = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 7: sil.append((i * .01, j * .01))
            i = j
        else: i += 1
    cut = [(0., sil[0][1] if sil and sil[0][0] < .05 else 0.)]; c = 0                                   # (end of previous, start of next)
    for s in S[:-1]:
        c += len(s); t = mp[min(c, len(B) - 1)]; g = [z for z in sil if z[0] - .35 < t < z[1] + .45]; cut.append(max(g, key=lambda z: z[1] - z[0]) if g else (None, t))
    endt = sil[-1][0] if sil and sil[-1][1] > D - .05 else D
    i = 0
    while i < len(L):                                                                                       # lines without a real pause between them stay joined
        j = i + 1
        while j < len(L) and (cut[j][0] is None or cut[j][1] - cut[j][0] < .16): j += 1
        a = cut[i][1]; e = cut[j][0] if j < len(L) else endt; want = L[i][0]; at = max(want, prev + .14); late.append((n, i, round(at - want, 2)))
        s = x[max(0, int((a - .03) * SR)):int((e + .06) * SR)].copy(); f = int(.012 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); k = int((at - .03) * SR); vo[k:k + len(s)] += s
        for m in range(i, j):
            t0 = at + (0 if m == i else (cut[m][1] - a)); t1 = at + ((cut[m + 1][0] or cut[m + 1][1]) - a if m + 1 < j else e - a); tx = L[m][1]
            for p, r in SHOW.items(): tx = tx.replace(p, r)
            cues.append([round(t0, 2), round(t1, 2), tx])
        prev = at + e - a; i = j
    lim = OFF[n] + DUR[n] + GAP[n]; print(n, f"ends {prev:.2f}, next part {lim:.2f}", "pauses", [round(b - a, 2) if a else None for a, b in cut[1:]], "TIGHT" if prev > lim else "")
for a, b in zip(cues, cues[1:]): a[1] = round(min(b[0] - .04, a[1] + .45), 2)
print("late by >0.25 s:", [l for l in late if l[2] > .25]); assert all(a[1] > a[0] and a[1] <= b[0] for a, b in zip(cues, cues[1:]))
wavfile.write("build/hi/vo.wav", SR, vo.astype(np.float32)); json.dump(cues, open("build/hi/subs.json", "w"), ensure_ascii=False); f = lambda t: f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(round(t%1*1000))%1000:03d}"
open("final/tunnel-boring-machine.hi.srt", "w").write("\n".join(f"{i}\n{f(a)} --> {f(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1)))

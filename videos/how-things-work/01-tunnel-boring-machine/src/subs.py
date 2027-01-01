"""Exact script text on whisper word timings -> build/subs.json + final/*.srt"""
import json, re, difflib, os
from script import N, SHOW; from timeline import OFF, DUR
W = json.load(open("build/words.json")); cues = []; nrm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
for n, txt in N.items():
    tok = txt.split(); ww = W[f"n{n:02d}"]; a = [nrm(x) for x in tok]; b = [nrm(x[0]) for x in ww]; T = [None] * len(tok)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i1 - i0): T[i0 + k] = (ww[j0 + k][1], ww[j0 + k][2])
        elif i1 > i0:
            s = ww[j0][1] if j1 > j0 else (ww[j0 - 1][2] if j0 else 0); e = ww[j1 - 1][2] if j1 > j0 else (ww[j0][1] if j0 < len(ww) else DUR[n])
            for k in range(i1 - i0): T[i0 + k] = (s + (e - s) * k / (i1 - i0), s + (e - s) * (k + 1) / (i1 - i0))
    cur = []
    def flush():
        global cur
        if cur: t = " ".join(tok[i] for i in cur); [t := t.replace(x, y) for x, y in SHOW.items()]; cues.append([round(OFF[n] + T[cur[0]][0], 2), round(OFF[n] + T[cur[-1]][1], 2), t])
        cur = []
    for i, w in enumerate(tok):
        cur.append(i); L = len(" ".join(tok[k] for k in cur))
        rest = next((k for k in range(i + 1, len(tok)) if tok[k][-1] in ".,?"), len(tok) - 1)
        nxt = len(" ".join(tok[k] for k in cur + list(range(i + 1, rest + 1))))
        if w[-1] in ".?" and L > 10 or w[-1] in ".?" and i + 1 == len(tok) or (w[-1] == "," and (L > 30 or nxt > 62)) or L > 63: flush()
    flush()
for a, b in zip(cues, cues[1:]): a[1] = round(min(b[0] - .04, a[1] + .45), 2)
json.dump(cues, open("build/subs.json", "w")); f = lambda t: f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(round(t%1*1000))%1000:03d}"
os.makedirs("final", exist_ok=True); open("final/tunnel-boring-machine.en.srt", "w").write("\n".join(f"{i}\n{f(a)} --> {f(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1)))
for c in cues: print(c)

"""python compose.py SHOT[,..]: frames -> 1080x1920 30 fps clip with labels and word-by-word Hindi captions. --still N writes one frame."""
import sys, json, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from timeline import SHOTS, SENT, TOTAL
W, H, S, OUT = 1080, 1920, 2, 30; CY, AM, WH = (70, 205, 255), (255, 184, 40), (250, 251, 253); _f = {}; ids = list(SHOTS)
def F(n, z):
    if (n, z) not in _f: _f[n, z] = ImageFont.truetype(f"src/fonts/Mukta-{n}.ttf", int(z * S))
    return _f[n, z]
def ez(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def fade(t, on, off, i=.22, o=.18): return ez((t - on) / i) * (1 - ez((t - (off - o)) / o))
# captions: 2-4 words at a time, the spoken word in amber
CAP = []
for s in SENT:
    g = []
    for i, w in enumerate(s):
        g.append(w); last = i == len(s) - 1
        if last or w[0][-1] in ",।?":                                    # split each clause evenly, never leaving one word alone
            k = max(1, -(-sum(len(x[0]) + 1 for x in g) // 26)); m = len(g); cut = [round(m * j / k) for j in range(k + 1)]; cut = [c if c in (0, m) else c + (g[c][0] in ("को", "की", "से", "में", "का", "के")) for c in cut]; CAP += [g[a:b] for a, b in zip(cut, cut[1:])]; g = []
_z = lambda g: sum(len(x[0]) + 1 for x in g); CAP = [q for g in CAP for q in ([g] if _z(g) <= 27 else [g[:len(g) // 2 + len(g) % 2], g[len(g) // 2 + len(g) % 2:]])]
for a, b in zip(CAP, CAP[1:]): a.append(min(b[0][1], a[-1][2] + .35))
CAP[-1].append(CAP[-1][-1][2] + .3)
class C:
    def __init__(s): s.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def al(s, c, a): return (*c[:3], int(255 * a))
    def text(s, x, y, t, f, c, a=1, anchor="la", st=0):
        s.d.text((x * S, y * S), t, font=f, fill=s.al(c, a), anchor=anchor, stroke_width=int(st * S), stroke_fill=(0, 0, 0, int(235 * a)))
    def line(s, p, c, a, w=2.5): s.d.line([(x * S, y * S) for x, y in p], fill=s.al(c, a), width=int(w * S), joint="curve")
    def plate(s, x0, y0, x1, y1, a, r=14, col=(7, 11, 19)): s.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), r * S, fill=s.al(col, a))
    def dot(s, x, y, r, c, a): s.d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=s.al(c, a))
wid = lambda t, f: f.getlength(t) / S
def label(c, l, q, t, D):
    x, y, z = q["at"]; x *= W; y *= H; a = fade(t, l["on"], l["off"] or D + 9)
    if a <= 0 or z <= 0: return
    k = l["size"]; f, g = F("Bold", 52 * k), F("Medium", 36); tw = wid(l["text"], f); sw = wid(l["sub"], g) if l["sub"] else 0; w = max(tw, sw) + 44; h = 74 * k + (48 if l["sub"] else 0); x0 = max(44, min(W - 44 - w, x + l["dx"] - w / 2)); y0 = max(170, min(1290 - h, y + l["dy"] - h / 2)); u = ez((t - l["on"]) / .28)
    x, y = max(20, min(W - 20, x)), max(20, min(1400, y)); ex, ey = max(x0 + 24, min(x0 + w - 24, x)), (y0 + h if y > y0 + h / 2 else y0); c.line([(x, y), (x + (ex - x) * u, y + (ey - y) * u)], (0, 0, 0), .45 * a, 8); c.line([(x, y), (x + (ex - x) * u, y + (ey - y) * u)], WH, a, 3.5); c.dot(x, y, 13, (0, 0, 0), .45 * a); c.dot(x, y, 9.5, CY, a); b = a * ez((t - l["on"] - .08) / .2)
    c.plate(x0, y0, x0 + w, y0 + h, .78 * b); c.plate(x0, y0 + 14, x0 + 6, y0 + h - 14, b, 3, CY); c.text(x0 + w / 2 + 2, y0 + 37 * k + 4, l["text"], f, WH, b, "mm")
    if l["sub"]: c.text(x0 + w / 2 + 2, y0 + 74 * k + 16, l["sub"], g, (165, 214, 240), b, "mm")
def arrow(c, l, q, t, D):
    a = fade(t, l["on"], l["off"] or D + 9)
    if a <= 0: return
    k = l.get("w", 1); u = ez((t - l["on"]) / .35) * (1 + .05 * np.sin(t * 7)); ax, ay, bx, by = q["a"][0] * W, q["a"][1] * H, q["b"][0] * W, q["b"][1] * H; bx, by = ax + (bx - ax) * u, ay + (by - ay) * u; d = np.hypot(bx - ax, by - ay)
    if d < 8: return
    ux, uy = (bx - ax) / d, (by - ay) / d; hd = min(34 * k, d * .5); mx, my = bx - ux * hd, by - uy * hd; p = [(ax, ay), (mx + ux * 3, my + uy * 3)]; c.line(p, (0, 0, 0), a * .5, 20 * k); c.line(p, WH, a, 12 * k); c.d.polygon([(bx * S, by * S), ((mx - uy * 22 * k) * S, (my + ux * 22 * k) * S), ((mx + uy * 22 * k) * S, (my - ux * 22 * k) * S)], fill=c.al(WH, a))
def stat(c, l, q, t, D):
    a = fade(t, l["on"], l["off"] or D + 9)
    if a <= 0: return
    f, g = F("ExtraBold", 132), F("SemiBold", 40); w = max(wid(l["text"], f), wid(l["sub"], g)) + 84; u = ez((t - l["on"]) / .3); h = 250 if l["sub"] else 176; y = l["y"] + 24 * (1 - u); m = l.get("cx", W / 2); c.plate(m - w / 2, y, m + w / 2, y + h, .74 * a, 22); c.text(m, y + 96, l["text"], f, AM, a, "mm")
    if l["sub"]: c.text(m, y + 204, l["sub"], g, WH, a, "mm")
def qn(c, l, q, t, D):
    a = fade(t, l["on"], D + 9); f = F("ExtraBold", 118); u = ez((t - l["on"]) / .3)
    if a > 0: c.text(W / 2, 330 + 24 * (1 - u), l["text"], f, WH, a, "mm", 5)
def end(c, l, q, t, D):
    a = ez((t - l["on"]) / .4)
    if a > 0: c.text(W / 2, 330, "गियरबॉक्स", F("ExtraBold", 128), WH, a, "mm", 5); c.text(W / 2, 440, "HOW THINGS WORK – 3D", F("Bold", 50), CY, a, "mm", 4)
K = dict(label=label, arrow=arrow, stat=stat, q=qn, end=end)
NOTE = {k: "सरलीकृत 3D दृश्य, रफ़्तार धीमी, रंग समझाने के लिए" for k in SHOTS if k not in ("s01a", "s03", "s16")}
def overlay(sid, D, i):
    t = i / OUT; c = C(); dur = SHOTS[sid]["dur"]
    for l, q in zip(D["labels"], D["rows"][min(i, len(D["rows"]) - 1)]): K[l["kind"]](c, l, q, t, dur)
    if sid in NOTE: f = F("Medium", 30); c.plate(40, 96, 72 + wid(NOTE[sid], f), 142, .5, 8); c.text(56, 119, NOTE[sid], f, (222, 230, 238), .95, "lm")
    T = SHOTS[sid]["start"] + t
    for g in CAP:
        if g[0][1] - .05 <= T < g[-1] - .05 or (g is CAP[-1] and g[0][1] <= T < g[-1]):
            f = F("ExtraBold", 84); ws = [w[0] for w in g[:-1]]; sp = wid(" ", f) * 1.15; L = [wid(w, f) for w in ws]; rows = [[]]; x = 0
            for w, n in zip(range(len(ws)), L):
                if rows[-1] and x + n > 900: rows.append([]); x = 0
                rows[-1].append(w); x += n + sp
            pop = 1 + 0 * T; y = 1400 - (len(rows) - 1) * 50
            for r in rows:
                x = W / 2 - (sum(L[k] for k in r) + sp * (len(r) - 1)) / 2
                for k in r: on = g[k][1] - .04 <= T; nxt = g[k + 1][1] if k + 1 < len(ws) else 99; cur = on and T < nxt - .04; c.text(x, y, ws[k], f, AM if cur else WH, 1, "lm", 6.5); x += L[k] + sp
                y += 104
    return c.im.reduce(S)
def grade(src): return f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.10,vignette=PI/7"
def run(sid):
    n = SHOTS[sid]["frames"]; D = json.load(open(f"build/overlay/{sid}.json")); os.makedirs("build/clips", exist_ok=True); tmp = f"build/clips/{sid}.tmp.mp4"
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-framerate", "30", "-i", f"build/steady/{sid}/%05d.png", "-vf", grade(0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "11", "-preset", "veryfast", "-threads", "1", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): im = Image.frombytes("RGB", (W, H), r.stdout.read(W * H * 3)); o = overlay(sid, D, i); im.paste(o, (0, 0), o); w.stdin.write(im.tobytes())
    w.stdin.close(); w.wait(); r.stdout.close(); r.wait(); os.replace(tmp, f"build/clips/{sid}.mp4"); print("CLIP", sid, n, flush=True)
if __name__ == "__main__":
    for s in sys.argv[1].split(","): run(s)

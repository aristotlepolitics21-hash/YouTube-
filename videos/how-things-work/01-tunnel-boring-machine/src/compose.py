"""[FILM_LANG=hi] python compose.py SHOT[,..]: frames -> 30 fps 1080p clip with crisp overlays and subtitles -> build/clips/SHOT.mp4"""
import sys, json, subprocess, os, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
from timeline import SHOTS, FPS, OUT
W, H, S = 1920, 1080, 2; FD = "/usr/share/fonts/opentype/inter/"; _f = {}
HI = os.environ.get("FILM_LANG") == "hi"; B = "build/hi" if HI else "build"                            # Hindi: own subtitles, labels, font and clips; same frames
if HI: from labels_hi import H as TR
sub_lines = {x[2] for x in json.load(open(f"{B}/subs.json"))}
def tr(t): return t if not HI or not t or t in sub_lines or re.fullmatch(r"[\d.,± ]+", t) else TR[t]
def F(n, z):
    if (n, z) not in _f: _f[n, z] = ImageFont.truetype(f"src/fonts/Mukta-{n.split(chr(45))[1]}.ttf", int(z * S * 1.04)) if HI else ImageFont.truetype(f"{FD}{n}.otf", int(z * S))
    return _f[n, z]
subs = json.load(open(f"{B}/subs.json")); CY = (70, 205, 255); AM = (255, 176, 62); WH = (245, 248, 252); ids = list(SHOTS)
def ez(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def fade(t, on, off, i=.3, o=.25): return ez((t - on) / i) * (1 - ez((t - (off - o)) / o))
class C:
    def __init__(s): s.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.used = False
    def al(s, c, a): return (*c[:3], int(255 * a))
    def text(s, x, y, t, f, c, a, anchor="la", sh=True):
        s.used = True; t = tr(t)
        if HI and anchor[1] == "a": y -= .13 * f.size / S                                            # Mukta sits lower than Inter
        if sh: s.d.text((x * S + 3, y * S + 4), t, font=f, fill=(0, 0, 0, int(190 * a)), anchor=anchor, stroke_width=3, stroke_fill=(0, 0, 0, int(95 * a)))
        s.d.text((x * S, y * S), t, font=f, fill=s.al(c, a), anchor=anchor)
    def line(s, p, c, a, w=2.5): s.used = True; s.d.line([(x * S, y * S) for x, y in p], fill=s.al(c, a), width=int(w * S), joint="curve")
    def plate(s, x0, y0, x1, y1, a, r=10, col=(6, 10, 18)): s.used = True; s.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), r * S, fill=s.al(col, a))
    def dot(s, x, y, r, c, a): s.used = True; s.d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=s.al(c, a))
def wid(t, f): return f.getlength(tr(t)) / S
def label(c, l, q, t):
    x, y, z = q["at"]; x *= W; y *= H; off = l["off"] if l["off"] is not None else 99; a = fade(t, l["on"], off)
    if a <= 0 or z <= 0 or not (-10 < x < W + 10 and -10 < y < H + 10): return
    k = l["size"]; f = F("Inter-SemiBold", 34 * k); g = F("Inter-Medium", 23); tw = wid(l["text"], f); sw = wid(l["sub"], g) if l["sub"] else 0; w = max(tw, sw); h = 42 * k + (30 if l["sub"] else 0)
    lx = x + l["dx"]; ly = y + l["dy"]; right = l["dx"] >= 0; x0 = lx if right else lx - w - 28; x0 = max(60, min(W - 60 - w - 28, x0)); y0 = max(56, min(880 - h, ly - h / 2)); u = ez((t - l["on"]) / .4)
    ex = x0 if x < x0 + w / 2 else x0 + w + 28; ey = y0 + h / 2 + 7
    if x0 < x < x0 + w + 28: ex = x; ey = y0 if y < y0 else y0 + h + 14
    c.line([(x, y), (x + (ex - x) * u, y + (ey - y) * u)], (0, 0, 0), a * .45, 5); c.line([(x, y), (x + (ex - x) * u, y + (ey - y) * u)], WH, a * .95, 2.2); c.dot(x, y, 9, (0, 0, 0), a * .4); c.dot(x, y, 6.5, CY, a)
    b = a * ez((t - l["on"] - .15) / .3)
    if b > 0:
        c.plate(x0, y0, x0 + w + 28, y0 + h + 14, .66 * b); c.d.rectangle((x0 * S, (y0 + 8) * S, (x0 + 4) * S, (y0 + h + 6) * S), fill=c.al(CY, b))
        c.text(x0 + 16, y0 + 5, l["text"], f, WH, b, sh=False)
        if l["sub"]: c.text(x0 + 16, y0 + 8 + 41 * k, l["sub"], g, (178, 200, 220), b, sh=False)
def arrow(c, l, q, t):
    a = fade(t, l["on"], l["off"]); 
    if a <= 0: return
    col = dict(blue=CY, amber=AM, white=WH)[l["col"]]; g = l.get("grow"); u = .35 + .65 * ez((t - g[0]) / (g[1] - g[0])) if g else ez((t - l["on"]) / .6); u *= 1 + .035 * np.sin(t * 5)
    ax, ay = q["a"][0] * W, q["a"][1] * H; bx, by = q["b"][0] * W, q["b"][1] * H; bx, by = ax + (bx - ax) * u, ay + (by - ay) * u; d = np.hypot(bx - ax, by - ay); 
    if d < 8: return
    ux, uy = (bx - ax) / d, (by - ay) / d; hd = min(30, d * .5); mx, my = bx - ux * hd, by - uy * hd; c.line([(ax, ay), (mx + ux * 2, my + uy * 2)], (0, 0, 0), a * .4, 14); c.line([(ax, ay), (mx + ux * 2, my + uy * 2)], col, a, 9)
    c.d.polygon([(bx * S, by * S), ((mx - uy * 17) * S, (my + ux * 17) * S), ((mx + uy * 17) * S, (my - ux * 17) * S)], fill=c.al(col, a))
def dim(c, l, q, t):
    a = fade(t, l["on"], l["off"]); 
    if a <= 0: return
    ax, ay = q["a"][0] * W, q["a"][1] * H; bx, by = q["b"][0] * W, q["b"][1] * H; u = ez((t - l["on"]) / .5); mx, my = (ax + bx) / 2, (ay + by) / 2
    if abs(by - ay) > abs(bx - ax): ax += 190; bx += 190; mx += 190
    ax, ay, bx, by = mx + (ax - mx) * u, my + (ay - my) * u, mx + (bx - mx) * u, my + (by - my) * u; d = np.hypot(bx - ax, by - ay) + .01; nx, ny = -(by - ay) / d * 14, (bx - ax) / d * 14
    c.line([(ax, ay), (bx, by)], (0, 0, 0), a * .5, 6); c.line([(ax, ay), (bx, by)], CY, a, 3); [c.line([(x - nx, y - ny), (x + nx, y + ny)], CY, a, 3) for x, y in ((ax, ay), (bx, by))]
    f = F("Inter-Bold", 42 if len(l["text"]) < 9 else 32); w = wid(l["text"], f); vert = abs(by - ay) > abs(bx - ax); px, py = (mx + 24, my - 28) if vert else (mx - w / 2 - 14, my - 84); c.plate(px, py, px + w + 28, py + 58, .66 * a); c.text(px + 14, py + 29, l["text"], f, WH, a, "lm", False)
def stat(c, l, q, t):
    a = fade(t, l["on"], l["off"]); 
    if a <= 0: return
    f, g = F("InterDisplay-Bold", 92), F("Inter-Medium", 27); w = max(wid(l["text"], f), wid(l["sub"], g)); x = W - 90 - w; y = 690 + 14 * (1 - ez((t - l["on"]) / .5))
    dy = 22 if HI else 0; c.plate(x - 28, y - 12, x + w + 28, y + 158 + dy, .72 * a, 14); c.text(x, y, l["text"], f, WH, a, sh=False); c.text(x + 3, y + 110 + dy, l["sub"], g, (150, 215, 245), a, sh=False)
def counter(c, l, q, t):
    a = fade(t, l["on"], l["off"]); 
    if a <= 0: return
    c.plate(70, 60, 430, 236, .58 * a, 14); c.text(96, 78, l["text"], F("Inter-SemiBold", 26), (150, 215, 245), a, sh=False); n = l["fmt"].format(q["fn"]); f = F("InterDisplay-Bold", 96); c.text(94, 110, n, f, WH, a, sh=False); c.text(94 + wid(n, f) + 14, 156, l["unit"], F("Inter-SemiBold", 48), WH, a, sh=False)
def gauges(c, l, q, t):
    a = fade(t, l["on"], l["off"]); 
    if a <= 0: return
    c.plate(1390, 56, 1850, 300, .72 * a, 14); f, g = F("Inter-SemiBold", 27), F("Inter-Medium", 22); p = q["press"]; ok = .40 < p < .60; pc = (88, 222, 140) if ok else AM
    for y, n, v, col in ((76, "Screw speed", q["speed"], CY), (176, "Chamber pressure", p, pc)):
        c.text(1416, y, n, f, WH, a, sh=False); c.plate(1416, y + 44, 1824, y + 66, .9 * a, 11, (42, 52, 66))
        if y > 100: c.plate(1416 + 408 * .40, y + 40, 1416 + 408 * .60, y + 70, .38 * a, 4, (88, 222, 140))
        c.plate(1416, y + 44, 1416 + 408 * max(.06, min(1, v)), y + 66, a, 11, col)
    c.text(1824, 76, "FASTER" if q["speed"] > .5 else "SLOWER" if q["speed"] < .15 else "", g, CY, a, "ra", False); c.text(1824, 178, "balanced" if ok else "too low" if p < .5 else "too high", g, pc, a, "ra", False); c.text(1416, 262, "Illustrative, not to scale. Green = balanced", F("Inter-Medium", 17), (150, 165, 182), a, sh=False)
def note(c, text, a):
    if HI and a > 0: f = F("Inter-Medium", 23); c.plate(58, 1018, 84 + wid(text, f), 1054, .5 * a, 6); c.text(70, 1020, text, f, (215, 224, 234), a * .9, sh=False); return   # small Devanagari needs a plate, not a shadow
    c.text(70, 1022, text, F("Inter-Medium", 20), (205, 214, 224), a * .8)
def title(c, l, q, t):
    a = fade(t, l["on"], l["off"], .5, .4); u = ez((t - l["on"]) / .9)
    if a <= 0: return
    f = F("InterDisplay-ExtraBold", 104); c.plate(-20, -20, W + 20, H + 20, .60 * a, 0); c.text(W / 2, 430 + 12 * (1 - u), "TUNNEL BORING", f, WH, a, "mm"); c.text(W / 2, 545 + 12 * (1 - u), "MACHINE", f, WH, a, "mm"); c.line([(W / 2 - 260 * u, 628), (W / 2 + 260 * u, 628)], CY, a, 4); c.text(W / 2, 672, "HOW THINGS WORK – 3D", F("Inter-SemiBold", 32), (170, 222, 248), a, "mm")
def end(c, l, q, t):
    a = ez((t - l["on"] - .2) / .8); 
    if a <= 0: return
    c.plate(-20, -20, W + 20, H + 20, .58 * a, 0); c.text(W / 2, 430, "One ring at a time.", F("InterDisplay-Bold", 92), WH, a, "mm"); c.line([(W / 2 - 200 * a, 512), (W / 2 + 200 * a, 512)], CY, a, 4); c.text(W / 2, 566, "HOW THINGS WORK – 3D", F("Inter-SemiBold", 34), (170, 222, 248), a, "mm"); c.text(W / 2, 640, "What should we take apart next?", F("Inter-Medium", 32), WH, ez((t - l["on"] - 1.1) / .7), "mm")
K = dict(label=label, arrow=arrow, dim=dim, stat=stat, counter=counter, gauges=gauges, title=title, end=end, note=lambda c, l, q, t: note(c, l["text"], fade(t, l["on"], l["off"])))
NOTE = {"s01b": "3D visualisation. Depth and city layout are illustrative", "s01c": "Simplified visual demonstration", "s02c": "3D model. Main dimensions to scale, details simplified", "s05a": "Simplified visual demonstration", "s05b": "Simplified visual demonstration", "s07a": "Shown much faster than real speed", "s09b": "Shown much faster than real speed", "s10c": "Shown much faster than real speed", "s12b": "Simplified visual demonstration"}
def overlay(sid, D, i, n):
    t = i / OUT; c = C(); row = D["rows"][min(i, len(D["rows"]) - 1)]
    for l, q in zip(D["labels"], row): K[l["kind"]](c, l, q, t)
    if sid in NOTE: note(c, NOTE[sid], fade(t, .2, n / OUT - .1))
    T = SHOTS[sid]["start"] + t
    for s0, s1, tx in subs:
        if s0 <= T < s1:
            f = F("Inter-SemiBold", 37); w = wid(tx, f); c.plate(W / 2 - w / 2 - 22, 938, W / 2 + w / 2 + 22, 998, .62, 10); c.text(W / 2, 968, tx, f, WH, 1, "mm", False)
    return c.im.reduce(S) if c.used else None
def run(sid):
    n = SHOTS[sid]["frames"] * OUT // FPS; D = json.load(open(f"build/overlay/{sid}.json")); os.makedirs(f"{B}/clips", exist_ok=True)
    half = all(os.path.exists(f"build/half/{sid}/{k:05d}.png") for k in range(SHOTS[sid]["frames"])); src, rate, mid = f"build/frames/{sid}", FPS, f"minterpolate=fps={OUT}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,"
    if half:                                # fast shots: real in-between frames, no interpolation
        src, rate, mid = f"build/full/{sid}", OUT, ""; os.makedirs(src, exist_ok=True)
        for k in range(SHOTS[sid]["frames"]):
            for j, q in enumerate(("frames", "half")):
                p = f"{src}/{2 * k + j:05d}.png"
                if not os.path.lexists(p): os.symlink(os.path.abspath(f"build/{q}/{sid}/{k:05d}.png"), p)
    vf = f"tpad=stop_mode=clone:stop_duration=0.3,{mid}scale={W}:{H}:flags=lanczos,unsharp=5:5:0.55,eq=contrast=1.04:saturation=1.06,vignette=PI/6"
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-framerate", str(rate), "-i", f"{src}/%05d.png", "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = f"{B}/clips/{sid}.tmp.mp4"; w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(OUT), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-threads", "2", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE); last = None
    prev = ids[ids.index(sid) - 1] if ids.index(sid) else None; dis = None
    if prev and SHOTS[prev]["n"] != SHOTS[sid]["n"]: dis = np.asarray(Image.open(f"build/frames/{prev}/{SHOTS[prev]['frames']-1:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
    for i in range(n):
        b = r.stdout.read(W * H * 3); fr = np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 else last; last = fr
        if dis is not None and i < 14: u = ez((i + 1) / 15); fr = (fr * u + dis * (1 - u)).astype(np.uint8)
        if sid == ids[0] and i < 36: fr = (fr * ez(i / 36)).astype(np.uint8)
        im = Image.fromarray(fr); o = overlay(sid, D, i, n)
        if o: im.paste(o, (0, 0), o)
        if sid == ids[-1] and n - i < 24: im = Image.fromarray((np.asarray(im) * ez((n - i - 1) / 24)).astype(np.uint8))
        w.stdin.write(im.tobytes())
    w.stdin.close(); w.wait(); r.stdout.close(); r.wait(); os.replace(tmp, f"{B}/clips/{sid}.mp4"); print("CLIP", sid, n, flush=True)
if __name__ == "__main__":
    for s in sys.argv[1].split(","): run(s)

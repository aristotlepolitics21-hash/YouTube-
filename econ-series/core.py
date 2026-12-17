"""Shared drawing core: canvas constants, fonts, text widgets, image utilities, map projection, paths, base Scene, charts."""
import json, math, os, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
KB = 1.1
BW, BH = int(W * KB), int(H * KB)
FPS = 25
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(HERE, "geo")

NAVY = (8, 14, 26)
TEAL = (25, 214, 200)
RED = (232, 72, 77)
GOLD = (242, 184, 75)
AMBER = (255, 150, 40)
WHITE = (240, 244, 248)
MUTED = (150, 165, 185)

FD = "/usr/share/fonts/opentype/inter/"


@functools.lru_cache(None)
def font(size, w="Bold", display=True):
    for name in (f"{'InterDisplay' if display else 'Inter'}-{w}.otf", f"Inter-{w}.otf"):
        p = FD + name
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eout(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def rev(t, t0, d=0.6):
    return ease((t - t0) / d)


def lerp(a, b, x):
    return a + (b - a) * x


def col(c, a):
    return (int(c[0]), int(c[1]), int(c[2]), int(clamp(a) * 255))


def mix(c1, c2, x):
    return tuple(int(lerp(c1[i], c2[i], x)) for i in range(3))


# ---------------------------------------------------------------- text widgets
def text_w(s, f, tr=0):
    return f.getlength(s) + tr * max(0, len(s) - 1)


def tracked(d, xy, s, f, fill, tr=0, anchor="l"):
    x, y = xy
    w = text_w(s, f, tr)
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    if tr == 0:
        d.text((x, y), s, font=f, fill=fill)
        return w
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tr
    return w


def label(d, xy, s, size=34, fill=WHITE, a=1.0, tr=4, anchor="l", w="Bold", shadow=True):
    if a <= 0:
        return
    f = font(size, w)
    if shadow:
        tracked(d, (xy[0] + 2, xy[1] + 3), s, f, (0, 0, 0, int(160 * a)), tr, anchor)
    tracked(d, xy, s, f, col(fill, a), tr, anchor)


def chip(d, xy, s, a, c=TEAL, size=30, anchor="l"):
    if a <= 0:
        return 0
    f = font(size, "SemiBold")
    w = text_w(s, f, 2) + 44
    h = size + 26
    x, y = xy
    if anchor == "c":
        x -= w / 2
    y += (1 - a) * 18
    d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=col((6, 12, 22), 0.78 * a), outline=col(c, a), width=3)
    tracked(d, (x + 22, y + 10), s, f, col(WHITE, a), 2)
    return w


def card(d, box, title, sub, a, c=TEAL, num=None):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    dy = (1 - a) * 30
    y0 += dy; y1 += dy
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=col((6, 12, 22), 0.84 * a), outline=col(c, 0.9 * a), width=3)
    d.rectangle((x0 + 3, y0 + 18, x0 + 10, y1 - 18), fill=col(c, a))
    tx, ty = x0 + 34, y0 + 24
    if num is not None:
        tracked(d, (tx, ty), num, font(24, "SemiBold"), col(c, a), 4)
        ty += 36
    tf = font(40, "Bold")
    while text_w(title, tf, 2) > (x1 - tx - 20) and tf.size > 24:
        tf = font(tf.size - 2, "Bold")
    tracked(d, (tx, ty), title, tf, col(WHITE, a), 2)
    if sub:
        d.text((tx, ty + 54), sub, font=font(26, "Regular", False), fill=col((190, 205, 220), a))


# ---------------------------------------------------------------- image utils
def vgrad(w, h, stops):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 1, 3), np.float32)
    for i in range(3):
        out[:, 0, i] = np.interp(ys, [s[0] for s in stops], [s[1][i] for s in stops])
    return Image.fromarray(np.repeat(out, w, axis=1).astype(np.uint8))


def radial(w, h, cx, cy, r, _=None, power=2.0, amt=1.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    return np.clip(1 - dd, 0, 1) ** power * amt


def add_light(img, a, rgb):
    arr = np.asarray(img).astype(np.float32) + a[..., None] * np.array(rgb, np.float32)[None, None, :]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def vignette(img, amt=0.55):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dd = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    m = 1 - amt * np.clip(dd, 0, 1) ** 2.2
    arr = np.asarray(img).astype(np.float32) * m[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def desat(img, amt, tint=None):
    arr = np.asarray(img).astype(np.float32)
    g = arr.mean(axis=2, keepdims=True)
    out = arr * (1 - amt) + g * amt
    if tint is not None:
        out = out * np.array(tint, np.float32)[None, None, :] / 255.0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def stars(img, n=400, seed=1, top=1.0):
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x, y = rng.uniform(0, img.size[0]), rng.uniform(0, img.size[1] * top)
        r = rng.choice([0.6, 0.9, 1.4], p=[0.6, 0.3, 0.1])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col((210, 225, 255), rng.uniform(0.2, 0.8)))
    return img


# ---------------------------------------------------------------- projection and paths
class MapProj:
    def __init__(self, lon0, lon1, lat0, lat1, w, h):
        self.lon0, self.lon1, self.lat0, self.lat1, self.w, self.h = lon0, lon1, lat0, lat1, w, h

    def __call__(self, lon, lat):
        x = (np.asarray(lon) - self.lon0) / (self.lon1 - self.lon0) * self.w
        y = (self.lat1 - np.asarray(lat)) / (self.lat1 - self.lat0) * self.h
        return x, y

    def pt(self, lon, lat):
        x, y = self(lon, lat)
        return float(x), float(y)


def fit_bbox(lon_c, lat_c, lon_span, w=BW, h=BH):
    k = math.cos(math.radians(lat_c))
    lat_span = lon_span * k * h / w
    return MapProj(lon_c - lon_span / 2, lon_c + lon_span / 2, lat_c - lat_span / 2, lat_c + lat_span / 2, w, h)


def densify(pts, n=12):
    out = []
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        for i in range(n):
            f = i / n
            out.append((a + (c - a) * f, b + (d - b) * f))
    out.append(pts[-1])
    return np.array(out)


def poly_len(xy):
    seg = np.sqrt(((xy[1:] - xy[:-1]) ** 2).sum(1))
    return np.concatenate([[0], np.cumsum(seg)])


def sub_path(xy, f0, f1):
    L = poly_len(xy)
    tot = L[-1]
    if tot == 0 or f1 <= f0:
        return None
    s = np.linspace(f0 * tot, f1 * tot, max(2, int((f1 - f0) * len(xy) * 2)))
    return np.stack([np.interp(s, L, xy[:, 0]), np.interp(s, L, xy[:, 1])], 1)


def draw_path(d, xy, c, a, width=3, glow=True):
    if xy is None or len(xy) < 2:
        return
    pts = [tuple(p) for p in xy.tolist()]
    if glow:
        d.line(pts, fill=col(c, 0.12 * a), width=width * 5, joint="curve")
        d.line(pts, fill=col(c, 0.25 * a), width=width * 2 + 2, joint="curve")
    d.line(pts, fill=col(mix(c, (255, 255, 255), 0.35), a), width=width, joint="curve")


def flow_dashes(d, xy, c, a, phase, dash=0.04, gap=0.08, width=4):
    period = dash + gap
    f = -period + (phase % 1) * period
    while f < 1:
        p = sub_path(xy, max(0, f), min(1, f + dash))
        if p is not None:
            pts = [tuple(q) for q in p.tolist()]
            d.line(pts, fill=col(c, 0.25 * a), width=width * 3)
            d.line(pts, fill=col(mix(c, (255, 255, 255), 0.5), a), width=width)
        f += period


def pulse(d, xy, c, t, r=14, a=1.0, speed=1.2, rings=2):
    x, y = xy
    for k in range(rings):
        ph = (t * speed + k / rings) % 1
        rr = r + ph * r * 4
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col(c, (1 - ph) * 0.8 * a), width=3)
    d.ellipse((x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.8), fill=col(c, 0.18 * a))
    d.ellipse((x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6), fill=col(mix(c, (255, 255, 255), 0.5), a))


def bezier(p0, p1, lift, n=60):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * lift, my + dx / L * lift
    ts = np.linspace(0, 1, n)[:, None]
    return (1 - ts) ** 2 * np.array([x0, y0]) + 2 * (1 - ts) * ts * np.array([cx, cy]) + ts ** 2 * np.array([x1, y1])


# ---------------------------------------------------------------- scenes
class Scene:
    kb = (1.0, 1.08, (0.5, 0.5), (0.5, 0.5))

    def __init__(self, info):
        self.info = info
        self.D = info["dur"]
        self.S = info["sents"]
        self.setup()

    def st(self, k, off=0.0):
        return (self.S[k]["t0"] if k < len(self.S) else self.D) + off

    def setup(self):
        self.base = Image.new("RGB", (BW, BH), NAVY)

    def frame(self, t):
        img = self.base.copy()
        d = ImageDraw.Draw(img, "RGBA")
        r = self.anim(d, t, img)
        return r if r is not None else img

    def anim(self, d, t, img):
        pass

    def ui(self, d, t, fr):
        pass

    def post(self, fr, t, fi):
        return fr

    def title(self, d, t, small, big, t0=0.3, c=TEAL, xy=(90, 80)):
        a = rev(t, t0, 0.7)
        if small:
            label(d, (xy[0], xy[1]), small, 26, c, a, tr=6, w="SemiBold")
        if big:
            label(d, (xy[0], xy[1] + 38), big, 58, WHITE, a, tr=2)


def line_chart(d, box, ser, x0, x1, ymin, ymax, prog, a=1.0, log=False, yticks=(), fmt=str, xticks=(), endfmt=None, tick_size=24, lw=6):
    l, tp, r, b = box
    tf = lambda v: math.log10(max(v, 1e-12)) if log else v
    X = lambda yr: l + (yr - x0) / (x1 - x0) * (r - l)
    Y = lambda v: b - (tf(v) - tf(ymin)) / (tf(ymax) - tf(ymin)) * (b - tp)
    f = font(tick_size, "Medium", False)
    for v in yticks:
        y = Y(v)
        d.line((l, y, r, y), fill=col((90, 110, 140), 0.35 * a), width=1)
        d.text((l - 14, y), fmt(v), font=f, fill=col((170, 185, 205), a), anchor="rm")
    for yr in xticks:
        d.text((X(yr), b + 14), str(yr), font=f, fill=col((170, 185, 205), a), anchor="ma")
    d.line((l, b, r, b), fill=col((140, 160, 185), 0.6 * a), width=2)
    for name, c, s in ser:
        ys = sorted(k for k in s if x0 <= k <= x1)
        pts = []
        for i, yr in enumerate(ys):
            if yr > prog:
                if i > 0:
                    p0 = ys[i - 1]
                    fr = (prog - p0) / (yr - p0)
                    v = s[p0] * (s[yr] / s[p0]) ** fr if log and s[p0] > 0 and s[yr] > 0 else s[p0] + (s[yr] - s[p0]) * fr
                    pts.append((X(prog), Y(v)))
                break
            pts.append((X(yr), Y(s[yr])))
        if len(pts) < 2:
            continue
        d.line(pts, fill=col(c, 0.25 * a), width=lw * 3, joint="curve")
        d.line(pts, fill=col(c, a), width=lw, joint="curve")
        ex, ey = pts[-1]
        d.ellipse((ex - lw * 1.6, ey - lw * 1.6, ex + lw * 1.6, ey + lw * 1.6), fill=col(c, a))
        cur = min(ys, key=lambda k: abs(k - prog))
        txt = (endfmt or fmt)(s[cur])
        if name:
            txt = f"{name}  {txt}" if txt else name
        label(d, (ex + 18, ey - 18), txt, tick_size + 8, c, a, tr=1, w="Bold")

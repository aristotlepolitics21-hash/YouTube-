"""Generic, spec-driven scene engine (realistic maps, 3D terrain flyovers, 3D globe, real photos, charts)."""
import os, sys, json, math, functools, importlib.util, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from core import *
from sat import sat_map, Terrain3D, Globe as Globe3D, country_rings
from media import find_photos, wb

FADE = 0.35
EPMOD = None


def load_spec(path):
    spec = importlib.util.spec_from_file_location("ep", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def acc():
    return tuple(EPMOD.EP.get("accent", GOLD)) if EPMOD else GOLD


def sent_t(sc, k, off=0.0):
    return sc.st(k, off) if k >= 0 else off


def grain(img, amt=5):
    arr = np.asarray(img).astype(np.float32)
    n = np.random.default_rng().normal(0, amt, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr + n, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- shared visuals
def cover(img, w=BW, h=BH):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((int(iw * s + 1), int(ih * s + 1)), Image.LANCZOS)
    x, y = (img.size[0] - w) // 2, (img.size[1] - h) // 2
    return img.crop((x, y, x + w, y + h))


def grade_photo(img, hist=False):
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.05)
    if hist:
        img = desat(img, 0.75, (255, 236, 210))
    return vignette(img, 0.45)


@functools.lru_cache(None)
def photo(q, idx=0, hist=False):
    res = find_photos(q, idx + 1)
    if not res:
        return None, None
    r = res[min(idx, len(res) - 1)]
    return grade_photo(cover(Image.open(r["path"]).convert("RGB")), hist), r


def highlight(d, proj, a3, color, a=1.0, fill=0.16, width=5):
    for r in country_rings(a3):
        if r[:, 0].max() < proj.lon0 - 5 or r[:, 0].min() > proj.lon1 + 5:
            continue
        x, y = proj(r[:, 0], r[:, 1])
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) < 3:
            continue
        if fill:
            d.polygon(pts, fill=col(color, fill * a))
        d.line(pts + [pts[0]], fill=col(color, 0.35 * a), width=width * 3, joint="curve")
        d.line(pts + [pts[0]], fill=col(mix(color, (255, 255, 255), 0.3), a), width=width, joint="curve")


def bg_image(spec, dim=0.35):
    if spec and "q" in spec:
        im, _ = photo(spec["q"], spec.get("i", 0), spec.get("hist", False))
        if im is not None:
            im = im.filter(ImageFilter.GaussianBlur(spec.get("blur", 6)))
            return Image.fromarray((np.asarray(im).astype(np.float32) * dim).astype(np.uint8)), None
    c = (spec or {}).get("c", EPMOD.EP["center"])
    proj, im = sat_map(*c)
    return Image.fromarray((np.asarray(im).astype(np.float32) * dim).astype(np.uint8)), proj


def credit_text(d, r, a=1.0):
    if not r:
        return
    s = f"Photo: {r['artist']} · {r['license']} · Wikimedia Commons"
    d.text((W - 24, 22), s[:110], font=font(17, "Regular", False), fill=(255, 255, 255, int(170 * a)), anchor="ra", stroke_width=2, stroke_fill=(0, 0, 0, int(140 * a)))


def head(sc, d, t, P, t0=0.3):
    if P.get("tag") or P.get("head"):
        sc.title(d, t, P.get("tag"), P.get("head"), t0, tuple(P.get("color", acc())))


def chips(sc, d, t, P, y0=240):
    y = y0
    for it in P.get("chips", []):
        c = tuple(it[2]) if len(it) > 2 else acc()
        chip(d, (90, y), it[1], rev(t, sent_t(sc, it[0], 0.3)), c, 30)
        y += 76


def stat_box(d, t, sc, P):
    st_ = P.get("stat")
    if not st_:
        return
    k, big, small = st_[0], st_[1], st_[2]
    sub = st_[3] if len(st_) > 3 else ""
    a = rev(t, sent_t(sc, k, 0.4), 0.6)
    if a <= 0:
        return
    x0, y0 = 1300, 640
    d.rounded_rectangle((x0, y0, 1840, y0 + 230), radius=18, fill=col((5, 8, 14), 0.86 * a), outline=col(acc(), a), width=3)
    label(d, (x0 + 30, y0 + 20), small, 22, acc(), a, tr=4, w="SemiBold")
    label(d, (x0 + 30, y0 + 56), big, 92 if len(big) <= 8 else 66, WHITE, a, tr=2, w="Black")
    if sub:
        label(d, (x0 + 30, y0 + 186), sub, 20, MUTED, a, tr=3, w="SemiBold")


# ---------------------------------------------------------------- scenes
class Photo(Scene):
    def setup(self):
        P = self.P = self.info["p"]
        qs = P.get("qs") or [P.get("q")]
        self.imgs = []
        for q in qs:
            im, r = photo(q, 0, P.get("hist", False))
            if im is None:
                im = sat_map(*EPMOD.EP["center"])[1]; r = None
            self.imgs.append((im.resize((BW, BH), Image.LANCZOS), r))
        seed = sum(map(ord, qs[0] or "x"))
        z0, z1 = (1.0, 1.1) if seed % 2 else (1.1, 1.0)
        cx0, cx1 = (0.45, 0.55) if seed % 3 else (0.55, 0.45)
        self.kb = (z0, z1, (cx0, 0.5), (cx1, 0.5))
        n, S = len(self.imgs), len(self.S)
        self.switch = [self.st(min(S - 1, int(round(i * S / n))), -0.2) if i else -1 for i in range(n)]

    def cur(self, t):
        return max(k for k, s in enumerate(self.switch) if t >= s or k == 0)

    def frame(self, t):
        i = self.cur(t)
        img = self.imgs[i][0]
        if i > 0:
            f = clamp((t - self.switch[i]) / 0.7)
            if f < 1:
                img = Image.blend(self.imgs[i - 1][0], img, f)
        return img.copy()

    def ui(self, d, t, fr):
        head(self, d, t, self.P); chips(self, d, t, self.P); stat_box(d, t, self, self.P)
        credit_text(d, self.imgs[self.cur(t)][1], rev(t, 0.2))


class Map(Scene):
    def setup(self):
        P = self.P = self.info["p"]
        c = P.get("c", EPMOD.EP["center"])
        self.proj, self.base = sat_map(*c, night=P.get("night", False))
        z = P.get("zoom", (1.0, 1.08))
        f = P.get("focus")
        if f:
            fx, fy = self.proj.pt(*f)
            self.kb = (z[0], z[1], (0.5, 0.5), (fx / BW, fy / BH))
        else:
            self.kb = (z[0], z[1], (0.5, 0.5), (0.5, 0.5))
        self.routes = []
        for r in P.get("routes", []):
            pts = densify([tuple(p) for p in r[0]], 16)
            x, y = self.proj(pts[:, 0], pts[:, 1])
            self.routes.append((np.stack([x, y], 1), r[1], tuple(r[2]) if len(r) > 2 else acc()))
        self.arcs = [(bezier(self.proj.pt(*r[0]), self.proj.pt(*r[1]), r[3] if len(r) > 3 else 80, 70), r[2], tuple(r[4]) if len(r) > 4 else acc()) for r in P.get("arcs", [])]

    def anim(self, d, t, img):
        P = self.P
        for i, a3 in enumerate(P.get("hl", [])):
            c = tuple(P["hl_c"][i]) if P.get("hl_c") else acc()
            k = P["hl_t"][i] if P.get("hl_t") else -1
            highlight(d, self.proj, a3, c, rev(t, sent_t(self, k, 0.3), 1.0))
        for pts, k, c in self.routes:
            f = eout((t - sent_t(self, k, 0.2)) / 2.2)
            if f > 0:
                draw_path(d, sub_path(pts, 0, f), c, 0.9, 4)
                if f >= 1:
                    flow_dashes(d, pts, mix(c, (255, 255, 255), 0.5), 0.9, t * 0.25, 0.03, 0.08, 4)
        for pts, k, c in self.arcs:
            f = eout((t - sent_t(self, k, 0.2)) / 1.6)
            if f > 0:
                draw_path(d, sub_path(pts, 0, f), c, 0.8, 3)
                if f >= 1:
                    flow_dashes(d, pts, mix(c, (255, 255, 255), 0.5), 0.9, t * 0.3, 0.03, 0.1, 4)
        for p in P.get("pulses", []):
            a = rev(t, sent_t(self, p[2], 0.2), 0.5)
            if a > 0:
                pulse(d, self.proj.pt(p[0], p[1]), tuple(p[3]) if len(p) > 3 else acc(), t + p[0], 12, a)
        for lb in P.get("labels", []):
            x, y = self.proj.pt(lb[1], lb[2])
            label(d, (x, y), lb[0], lb[4] if len(lb) > 4 else 32, WHITE, rev(t, sent_t(self, lb[3] if len(lb) > 3 else -1, 0.4)), tr=6, anchor="c")

    def ui(self, d, t, fr):
        head(self, d, t, self.P); chips(self, d, t, self.P); stat_box(d, t, self, self.P)


@functools.lru_cache(None)
def terrain(box, exag, night):
    return Terrain3D(*box, res=1600, exag=exag, night=night)


class Fly(Scene):
    kb = (1.0, 1.0, (0.5, 0.5), (0.5, 0.5))
    RW, RH = 1152, 648

    def setup(self):
        P = self.P = self.info["p"]
        self.T = terrain(tuple(P["box"]), P.get("exag", 1.6), P.get("night", False))
        self.path = P["path"]
        self.night = P.get("night", False)
        self.sky = ((6, 10, 24), (26, 34, 62)) if self.night else ((46, 88, 152), (196, 214, 234))
        self.fog = (26, 34, 62) if self.night else (192, 208, 226)

    def cam(self, t):
        u = ease(t / self.D) * (len(self.path) - 1)
        i = min(int(u), len(self.path) - 2)
        f = u - i
        a, b = self.path[i], self.path[i + 1]
        dh = ((b[3] - a[3] + 180) % 360) - 180
        lon, lat = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
        alt = max(lerp(a[2], b[2], f), self.T.ground(lon, lat) + 1.0)
        return lon, lat, alt, a[3] + dh * f

    def frame(self, t):
        cam = self.cam(t)
        im = self.T.render(*cam, rw=self.RW, rh=self.RH, sky=self.sky, fog=self.fog, night=self.night)
        im = im.resize((BW, BH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2))
        d = ImageDraw.Draw(im, "RGBA")
        k = BW / self.RW
        for lb in self.P.get("labels", []):
            p = self.T.project(cam, lb[1], lb[2], self.RW, self.RH)
            if p is None:
                continue
            x, y = p[0] * k, p[1] * k
            if not (40 < x < BW - 40 and 160 < y < BH):
                continue
            a = rev(t, sent_t(self, lb[3] if len(lb) > 3 else -1, 0.3))
            d.line((x, y, x, y - 90), fill=col(WHITE, 0.8 * a), width=3)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col(acc(), a))
            label(d, (x, y - 140), lb[0], 32, WHITE, a, tr=5, anchor="c")
        return vignette(im, 0.3)

    def ui(self, d, t, fr):
        head(self, d, t, self.P); chips(self, d, t, self.P); stat_box(d, t, self, self.P)

    def post(self, fr, t, fi):
        return grain(fr, 3.5)


class GlobeScene(Scene):
    kb = (1.0, 1.0, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        P = self.P = self.info["p"]
        self.lons = P.get("lon", (EPMOD.EP["center"][0] - 40, EPMOD.EP["center"][0]))
        bg = stars(vgrad(BW, BH, [(0, (2, 3, 8)), (1, (5, 8, 18))]), 900, 7)
        self.g = Globe3D(self.lons[0], P.get("lat", 20), P.get("R", 500), night=P.get("night", False))
        self.bg = self.g.paste(bg, BW / 2, BH / 2 + P.get("dy", 0))

    def frame(self, t):
        g = self.g.render(lerp(self.lons[0], self.lons[1], eout(t / (self.D * 0.85))))
        img = g.paste_only(self.bg.copy())
        d = ImageDraw.Draw(img, "RGBA")
        for r in self.P.get("arcs", []):
            a = rev(t, sent_t(self, r[2], 0.2), 0.6)
            x0, y0, v0 = g.proj(*r[0]); x1, y1, v1 = g.proj(*r[1])
            if a > 0 and v0 and v1:
                pts = bezier((float(x0), float(y0)), (float(x1), float(y1)), 60, 50)
                draw_path(d, sub_path(pts, 0, eout((t - sent_t(self, r[2], 0.2)) / 1.4)), acc(), 0.9 * a, 3)
        for p in self.P.get("pulses", []):
            x, y, v = g.proj(p[0], p[1])
            a = rev(t, sent_t(self, p[2], 0.2), 0.5)
            if v and a > 0:
                c = tuple(p[3]) if len(p) > 3 else acc()
                for r_, a_ in [(80, 0.08), (40, 0.15)]:
                    d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=col(c, a_ * a))
                pulse(d, (float(x), float(y)), c, t + p[0], 10, a)
                if len(p) > 4:
                    label(d, (float(x) + 26, float(y) - 18), p[4], 30, WHITE, a, tr=5)
        return img

    def ui(self, d, t, fr):
        head(self, d, t, self.P); chips(self, d, t, self.P); stat_box(d, t, self, self.P)


FMT = {"usd": lambda v: f"${v / 1000:.0f}K" if v >= 10000 else (f"${v / 1000:.1f}K" if v >= 1000 else f"${v:.0f}"),
       "pct": lambda v: f"{v:.0f}%", "num": lambda v: f"{v:,.0f}", "m": lambda v: f"{v / 1e6:.1f}M", "bn": lambda v: f"${v / 1e9:.0f}B"}


class Chart(Scene):
    kb = (1.0, 1.03, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        P = self.P = self.info["p"]
        self.base, _ = bg_image(P.get("bg"), 0.28)
        x0 = P.get("x", (1960, 2025))[0]
        data = wb(P.get("ind", "NY.GDP.PCAP.CD"), [s[0] for s in P["series"]], x0, 2025)
        self.ser = [(lab, tuple(c), {k: v for k, v in data.get(code, {}).items() if k >= x0}) for code, lab, c in P["series"]]
        self.ser = [s for s in self.ser if s[2]]
        self.x0 = max(x0, min(min(s) for _, _, s in self.ser))
        self.x1 = max(max(s) for _, _, s in self.ser)
        hi = max(max(s.values()) for _, _, s in self.ser)
        lo = min(min(s.values()) for _, _, s in self.ser)
        self.log = P.get("log", hi / max(lo, 1e-9) > 40)
        if self.log:
            self.ylo = 10 ** math.floor(math.log10(max(lo, 1e-9))); self.yhi = 10 ** math.ceil(math.log10(hi))
            self.ticks = [10 ** k for k in range(int(math.log10(self.ylo)), int(math.log10(self.yhi)) + 1)]
        else:
            step = 10 ** math.floor(math.log10(hi / 2))
            step *= 5 if hi / step > 20 else 2 if hi / step > 8 else 1
            self.ylo, self.yhi = 0, math.ceil(hi * 1.1 / step) * step
            self.ticks = list(np.arange(0, self.yhi + 1e-9, step))

    def ui(self, d, t, fr):
        P = self.P
        a = rev(t, 0.2)
        label(d, (90, 50), P.get("head", ""), 48, WHITE, a, tr=4)
        label(d, (92, 112), P.get("sub", "GDP PER PERSON, CURRENT US$") + ("  (LOG SCALE)" if self.log else ""), 22, MUTED, a, tr=5, w="SemiBold")
        yr = lerp(self.x0, self.x1, ease((t - 0.5) / max(2.5, self.D * 0.7)))
        fm = FMT[P.get("fmt", "usd")]
        step = 10 if self.x1 - self.x0 > 30 else 5
        xt = list(range(int(math.ceil(self.x0 / step) * step), self.x1 + 1, step))
        line_chart(d, (250, 200, 1470, 840), self.ser, self.x0, self.x1, self.ylo, self.yhi, max(self.x0 + 0.01, yr), a, log=self.log,
                   yticks=self.ticks, fmt=fm, xticks=xt, endfmt=fm, tick_size=22)
        y = 300
        for it in P.get("chips", []):
            chip(d, (1660, y), it[1], rev(t, sent_t(self, it[0], 0.3)), tuple(it[2]) if len(it) > 2 else acc(), 26, anchor="c")
            y += 70
        d.text((W - 60, H - 20), "Source: World Bank", font=font(20, "Regular", False), fill=col(MUTED, a), anchor="rd")


class Bars(Scene):
    kb = (1.0, 1.03, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        self.P = self.info["p"]
        self.base, _ = bg_image(self.P.get("bg"), 0.3)

    def ui(self, d, t, fr):
        P = self.P
        a = rev(t, 0.2)
        label(d, (W / 2, 60), P.get("head", ""), 48, WHITE, a, tr=5, anchor="c")
        if P.get("sub"):
            label(d, (W / 2, 125), P["sub"], 22, MUTED, a, tr=6, anchor="c", w="SemiBold")
        items = P["items"]; n = len(items)
        mx = max(it[1] for it in items)
        bw = min(240, 1400 / n - 60)
        fm = FMT[P.get("fmt", "usd")]
        for i, it in enumerate(items):
            c = tuple(it[2]) if len(it) > 2 else acc()
            f = eout((t - 0.4 - i * 0.25) / 1.6)
            h = 520 * it[1] / mx * f
            x = W / 2 + (i - (n - 1) / 2) * (bw + 70)
            d.rectangle((x - bw / 2, 800 - h, x + bw / 2, 800), fill=col(c, a * clamp(f * 4)))
            label(d, (x, 800 - h - 70), (P.get("vals") or [None] * n)[i] or fm(it[1]), 48 if n <= 4 else 36, WHITE, a * clamp(f * 3), tr=1, anchor="c")
            label(d, (x, 822), it[0], 28 if n <= 4 else 22, c, a * clamp(f * 4), tr=4, anchor="c")
        if P.get("src"):
            d.text((W - 60, H - 20), "Source: " + P["src"], font=font(20, "Regular", False), fill=col(MUTED, a), anchor="rd")


class Title(Scene):
    kb = (1.0, 1.06, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        self.proj, b = sat_map(*EPMOD.EP["center"])
        self.base = Image.fromarray((np.asarray(b).astype(np.float32) * 0.55).astype(np.uint8))

    def anim(self, d, t, img):
        highlight(d, self.proj, EPMOD.EP["a3"], acc(), rev(t, 0.3, 1.2), 0.1)

    def ui(self, d, t, fr):
        E = EPMOD.EP
        label(d, (W / 2, 330), f"EPISODE {E['n']}", 34, acc(), rev(t, 0.3, 1.0), tr=16, anchor="c", w="SemiBold")
        name = E["name"].upper()
        size = 170 if len(name) <= 8 else 140 if len(name) <= 11 else 110 if len(name) <= 15 else 86
        label(d, (W / 2, 390), name, size, WHITE, rev(t, 0.6, 1.2), tr=max(8, 30 - len(name)), anchor="c", w="Black")
        label(d, (W / 2, 640), "WHY WEALTH CONCENTRATES WHERE IT DOES", 28, (225, 225, 225), rev(t, 1.4, 1.0), tr=8, anchor="c", w="SemiBold")


class ActCard(Scene):
    kb = (1.0, 1.04, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        b = sat_map(*EPMOD.EP["center"])[1]
        self.base = Image.fromarray((np.asarray(b.filter(ImageFilter.GaussianBlur(8))).astype(np.float32) * 0.3).astype(np.uint8))
        _, self.n, self.name = self.info["name"].split(":", 2)

    def ui(self, d, t, fr):
        a = rev(t, 0.2, 0.8)
        label(d, (W / 2, 400), f"ACT {self.n}", 36, acc(), a, tr=18, anchor="c", w="SemiBold")
        label(d, (W / 2, 460), self.name.upper(), 72 if len(self.name) < 30 else 56, WHITE, rev(t, 0.45, 0.9), tr=4, anchor="c")
        lw = 600 * eout((t - 0.5) / 1.4)
        d.rectangle((W / 2 - lw / 2, 580, W / 2 + lw / 2, 584), fill=col(acc(), a))


class End(Scene):
    kb = (1.0, 1.0, (0.5, 0.5), (0.5, 0.5))

    def setup(self):
        P = self.P = self.info["p"]
        self.nx = P.get("next_c", EPMOD.EP["center"])
        bg = stars(vgrad(BW, BH, [(0, (3, 6, 14)), (1, (8, 14, 28))]), 500, 41)
        self.g = Globe3D(self.nx[0] - 30, max(-50, min(50, self.nx[1])), 380)
        self.base = self.g.paste(bg, BW * 0.3, BH / 2)

    def frame(self, t):
        g = self.g.render(self.nx[0] - 30 + 30 * eout(t / 4))
        img = g.paste_only(self.base.copy())
        x, y, v = g.proj(self.nx[0], self.nx[1])
        if v:
            pulse(ImageDraw.Draw(img, "RGBA"), (float(x), float(y)), acc(), t, 12, rev(t, 2.5))
        return img

    def ui(self, d, t, fr):
        P = self.P
        x0 = W * 0.56 / KB
        a = rev(t, 0.3)
        label(d, (x0, 330), "NEXT EPISODE", 30, acc(), a, tr=10, w="SemiBold")
        nm = P["next"].upper()
        label(d, (x0, 370), nm, 84 if len(nm) <= 12 else 60, WHITE, a, tr=4, w="Black")
        label(d, (x0, 490), P.get("line", ""), 32, (210, 215, 225), rev(t, 0.8), tr=1, w="Medium")
        chip(d, (x0, 580), "SUBSCRIBE  ·  COMMENT WHERE WE GO NEXT", rev(t, 1.3), TEAL, 30)


SCENES = {"photo": Photo, "map": Map, "fly": Fly, "globe": GlobeScene, "chart": Chart, "bars": Bars, "title": Title, "end": End}


def make(info):
    return ActCard(info) if info["name"].startswith("act:") else SCENES[info["kind"]](info)


# ---------------------------------------------------------------- render
def chunks(sents):
    out = []
    for s in sents:
        words = s["text"].split()
        if len(words) <= 13:
            out.append((s["t0"], s["t1"], s["text"])); continue
        n = math.ceil(len(words) / 12); size = math.ceil(len(words) / n)
        parts, cur = [], []
        for w_ in words:
            cur.append(w_)
            if len(cur) >= size or (len(cur) >= size - 3 and w_[-1] in ",:;"):
                parts.append(" ".join(cur)); cur = []
        if cur:
            if len(cur) <= 2 and parts:
                parts[-1] += " " + " ".join(cur)
            else:
                parts.append(" ".join(cur))
        tot = sum(len(p) for p in parts); t = s["t0"]
        for p in parts:
            dd = (s["t1"] - s["t0"]) * len(p) / tot
            out.append((t, t + dd, p)); t += dd
    return out


def wrap(text, f, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        tst = (cur + " " + w_).strip()
        if f.getlength(tst) > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = tst
    lines.append(cur)
    return lines


def caption(d, t, ch):
    for t0, t1, txt in ch:
        if t0 - 0.05 <= t <= t1 + 0.25:
            f = font(40, "SemiBold", False)
            lines = wrap(txt, f, 1500)
            lh = 54
            tw = max(f.getlength(l) for l in lines)
            y0 = H - 70 - lh * len(lines)
            d.rounded_rectangle((W / 2 - tw / 2 - 28, y0 - 14, W / 2 + tw / 2 + 28, H - 70 + 12), radius=14, fill=(0, 0, 0, 150))
            for i, l in enumerate(lines):
                d.text((W / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255), anchor="ma")
            return


def render_frame(sc, ch, t, fi):
    img = sc.frame(t)
    z0, z1, c0, c1 = sc.kb
    e = ease(t / sc.D)
    z = lerp(z0, z1, e)
    cw, chh = BW / z, BH / z
    cx = clamp(lerp(c0[0], c1[0], e) * BW, cw / 2, BW - cw / 2)
    cy = clamp(lerp(c0[1], c1[1], e) * BH, chh / 2, BH - chh / 2)
    fr = img.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2))
    d = ImageDraw.Draw(fr, "RGBA")
    fr = sc.ui(d, t, fr) or fr
    fr = sc.post(fr, t, fi)
    caption(ImageDraw.Draw(fr, "RGBA"), t, ch)
    k = min(clamp(t / FADE), clamp((sc.D - t) / FADE))
    if k < 1:
        fr = Image.fromarray((np.asarray(fr).astype(np.float32) * k).astype(np.uint8))
    return fr


def setup_ep(epdir):
    global EPMOD
    EPMOD = load_spec(os.path.join(epdir, "spec.py"))
    return json.load(open(os.path.join(epdir, "timing.json")))


def render_beat(epdir, T, i):
    info = T[i]
    t0 = time.time()
    sc = make(info)
    ch = chunks(info["sents"])
    out = os.path.join(epdir, "clips", f"b{i:02d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "2", out + ".part.mp4"], stdin=subprocess.PIPE)
    for fi in range(info["frames"]):
        p.stdin.write(render_frame(sc, ch, fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
    os.replace(out + ".part.mp4", out)
    print(f"beat {i} {info['name']} {info['frames']}f {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    epdir = sys.argv[1]
    T = setup_ep(epdir)
    if sys.argv[2] == "preview":
        os.makedirs(os.path.join(epdir, "preview"), exist_ok=True)
        idx = [int(a) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(T))
        for i in idx:
            info = T[i]
            render_frame(make(info), chunks(info["sents"]), info["dur"] * 0.8, 0).save(os.path.join(epdir, "preview", f"p{i:02d}.jpg"), quality=80)
        print("previews done")
    else:
        os.makedirs(os.path.join(epdir, "clips"), exist_ok=True)
        for a in sys.argv[2].split(","):
            render_beat(epdir, T, int(a))

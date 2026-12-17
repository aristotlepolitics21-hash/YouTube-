"""Realistic geography: NASA Blue Marble / Black Marble, Sentinel-2 10 m imagery, Terrarium elevation, a 3D terrain renderer and a 3D globe."""
import os, io, math, json, functools, time, hashlib, urllib.request, ssl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import *

ASSETS = os.path.join(HERE, "assets")
UA = "EconGeoVideoBot/1.0 (https://github.com/aristotlepolitics21-hash/YouTube-; educational documentary research) python-urllib"
CA = "/root/.ccr/ca-bundle.crt"
_CTX = ssl.create_default_context(cafile=CA)
for k, v in {"GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES", "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
             "CURL_CA_BUNDLE": CA, "GDAL_CURL_CA_BUNDLE": CA, "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "2"}.items():
    os.environ.setdefault(k, v)
Image.MAX_IMAGE_PIXELS = None


def http_get(url, tries=4):
    for a in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60, context=_CTX) as r:
                return r.read()
        except Exception:
            if a == tries - 1:
                raise
            time.sleep(2 + a * 3)


@functools.lru_cache(None)
def bm():
    p = os.path.join(ASSETS, "bm.npy")
    if not os.path.exists(p):
        np.save(p, np.asarray(Image.open(os.path.join(ASSETS, "bm.jpg")).convert("RGB")))
    return np.load(p, mmap_mode="r")


@functools.lru_cache(None)
def tex4096(kind="day"):
    p = os.path.join(ASSETS, f"{kind}_4096.png")
    if not os.path.exists(p):
        src = os.path.join(ASSETS, "bm.jpg" if kind == "day" else "night.jpg")
        Image.open(src).convert("RGB").resize((4096, 2048), Image.LANCZOS).save(p)
    return np.asarray(Image.open(p).convert("RGB"))


def bm_crop(lon0, lon1, lat0, lat1, w, h):
    a = bm()
    th, tw = a.shape[:2]
    k = tw / 360.0
    x0f, x1f = (lon0 + 180) * k, (lon1 + 180) * k
    y0f, y1f = (90 - lat1) * k, (90 - lat0) * k
    x0, x1 = int(math.floor(x0f)) - 1, int(math.ceil(x1f)) + 1
    y0, y1 = max(0, int(math.floor(y0f)) - 1), min(th, int(math.ceil(y1f)) + 1)
    xs = np.arange(x0, x1) % tw
    crop = np.ascontiguousarray(a[y0:y1][:, xs])
    return Image.fromarray(crop).resize((w, h), Image.BICUBIC, box=(x0f - x0, y0f - y0, x1f - x0, y1f - y0))


# ---------------------------------------------------------------- Sentinel-2 true colour (10 m)
def s2_mosaic(lon0, lon1, lat0, lat1, w, h, max_cloud=5):
    """True-colour Sentinel-2 L2A mosaic on an equirectangular grid (cached). Returns PIL image or None."""
    key = hashlib.md5(f"{lon0:.4f},{lon1:.4f},{lat0:.4f},{lat1:.4f},{w},{h}".encode()).hexdigest()[:16]
    p = os.path.join(ASSETS, "s2", key + ".jpg")
    if os.path.exists(p):
        return Image.open(p).convert("RGB")
    try:
        import rasterio, pystac_client
        from rasterio.vrt import WarpedVRT
        from rasterio.enums import Resampling
        from rasterio.transform import from_bounds
    except ImportError:
        return None
    os.makedirs(os.path.dirname(p), exist_ok=True)
    try:
        c = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
        items = list(c.search(collections=["sentinel-2-c1-l2a"], bbox=[lon0, lat0, lon1, lat1], query={"eo:cloud_cover": {"lt": max_cloud}},
                              max_items=300, sortby=[{"field": "properties.eo:cloud_cover", "direction": "asc"}]).items())
        # best scene per MGRS tile first, then the rest as gap fillers
        tile = lambda it: it.properties.get("grid:code") or it.id.split("_")[1]
        seen, first, rest = set(), [], []
        for it in items:
            (rest if tile(it) in seen else first).append(it)
            seen.add(tile(it))
        items = first + rest
    except Exception:
        return None
    # prefer summer-ish, low-cloud scenes; one best scene per MGRS tile first
    out = np.zeros((3, h, w), np.float32)
    have = np.zeros((h, w), bool)
    tr = from_bounds(lon0, lat0, lon1, lat1, w, h)
    nfirst = len(first)
    for k, it in enumerate(items):
        if have.mean() > 0.998 or k >= nfirst + 6 or k >= 24:
            break
        a = it.assets.get("visual")
        if a is None:
            continue
        try:
            with rasterio.open(a.href) as src:
                with WarpedVRT(src, crs="EPSG:4326", transform=tr, width=w, height=h, resampling=Resampling.bilinear) as v:
                    arr = v.read().astype(np.float32)
        except Exception:
            continue
        m = (arr.max(0) > 0) & ~have
        if m.sum() < 0.002 * w * h:
            continue
        out[:, m] = arr[:, m]
        have |= m
    if have.mean() < 0.3:
        return None
    img = out.transpose(1, 2, 0)
    if not have.all():  # fill gaps (e.g. open sea) from Blue Marble
        fill = np.asarray(bm_crop(lon0, lon1, lat0, lat1, w, h), np.float32)
        img = np.where(have[..., None], img, fill)
    # exposure: map the 99.5th percentile of brightness to ~228, then a gentle gamma
    lum = img.mean(axis=2)
    pct = float(np.percentile(lum[have], 99.5)) if have.any() else 200.0
    img = np.clip(img * (228.0 / max(pct, 120.0)), 0, 255)
    img = 255 * (np.clip(img / 255, 0, 1) ** 0.92)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    im.save(p, quality=93)
    return im


# ---------------------------------------------------------------- elevation
def _tile(z, x, y):
    p = os.path.join(ASSETS, "dem", str(z), str(x), f"{y}.png")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(http_get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"))
    a = np.asarray(Image.open(p).convert("RGB"), np.float32)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def _merc_y(lat):
    lat = np.clip(lat, -85.0, 85.0)
    return (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / math.pi) / 2


def dem(lon0, lon1, lat0, lat1, w, h, zmax=11):
    degpp = (lon1 - lon0) / w
    z = int(min(zmax, max(2, math.ceil(math.log2(360 / (256 * degpp))))))
    while True:
        n = 2 ** z
        tx0, tx1 = int((lon0 + 180) / 360 * n), int((lon1 + 180) / 360 * n)
        ty0, ty1 = int(_merc_y(lat1) * n), int(_merc_y(lat0) * n)
        if (tx1 - tx0 + 1) * (ty1 - ty0 + 1) <= 200 or z <= 2:
            break
        z -= 1
    key = os.path.join(ASSETS, "dem", f"grid_{lon0:.3f}_{lon1:.3f}_{lat0:.3f}_{lat1:.3f}_{w}_{h}_{z}.npy")
    if os.path.exists(key):
        return np.load(key)
    mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = _tile(z, tx % n, ty)
    px = (((np.linspace(lon0, lon1, w) + 180) / 360 * n) - tx0) * 256
    py = (_merc_y(np.linspace(lat1, lat0, h)) * n - ty0) * 256
    xi = np.clip(px, 0, mos.shape[1] - 1.001); yi = np.clip(py, 0, mos.shape[0] - 1.001)
    x0i, y0i = xi.astype(int), yi.astype(int)
    fx, fy = (xi - x0i)[None, :], (yi - y0i)[:, None]
    out = (mos[y0i][:, x0i] * (1 - fx) * (1 - fy) + mos[y0i][:, x0i + 1] * fx * (1 - fy) + mos[y0i + 1][:, x0i] * (1 - fx) * fy + mos[y0i + 1][:, x0i + 1] * fx * fy).astype(np.float32)
    np.save(key, out)
    return out


def hillshade(E, cell_m_x, cell_m_y, az=315, alt=40, exag=1.0):
    gy, gx = np.gradient(E * exag, cell_m_y, cell_m_x)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    azr, altr = math.radians(360 - az + 90), math.radians(alt)
    hs = np.sin(altr) * np.cos(slope) + np.cos(altr) * np.sin(slope) * np.cos(azr - aspect)
    return np.clip(hs, 0, 1).astype(np.float32)


@functools.lru_cache(None)
def admin0():
    gj = json.load(open(os.path.join(GEO, "ne_10m_admin_0_countries.geojson")))
    out = {}
    for ft in gj["features"]:
        a3 = ft["properties"].get("ADM0_A3")
        g = ft["geometry"]
        rings = [np.array(p[0]) for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]])]
        out.setdefault(a3, []).extend(rings)
    return out


def country_rings(a3):
    return admin0().get(a3, [])


def imagery(lon0, lon1, lat0, lat1, w, h):
    """Best available true-colour imagery: Sentinel-2 for small areas, Blue Marble otherwise."""
    span = lon1 - lon0
    if span <= 4.0:
        im = s2_mosaic(lon0, lon1, lat0, lat1, w, h)
        if im is not None:
            return im
    return bm_crop(lon0, lon1, lat0, lat1, w, h)


@functools.lru_cache(None)
def sat_map(lon_c, lat_c, span, w=BW, h=BH, shade=0.75, night=False, grade=1.0, borders=0.35):
    proj = fit_bbox(lon_c, lat_c, span, w, h)
    if night:
        img = Image.fromarray(tex4096("night")).resize((w, h), Image.BICUBIC, box=(
            (proj.lon0 + 180) / 360 * 4096, (90 - proj.lat1) / 180 * 2048, (proj.lon1 + 180) / 360 * 4096, (90 - proj.lat0) / 180 * 2048))
        arr = np.asarray(img).astype(np.float32)
    else:
        img = imagery(proj.lon0, proj.lon1, proj.lat0, proj.lat1, w, h)
        arr = np.asarray(img).astype(np.float32)
        if shade > 0:
            gw, gh = w // 2, h // 2
            E = dem(proj.lon0, proj.lon1, proj.lat0, proj.lat1, gw, gh)
            cx = (proj.lon1 - proj.lon0) / gw * 111320 * math.cos(math.radians(lat_c))
            cy = (proj.lat1 - proj.lat0) / gh * 110540
            hs = hillshade(E, cx, cy, exag=max(1.0, min(4.0, span / 4)))
            hs = np.asarray(Image.fromarray((hs * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
            lm = np.asarray(Image.fromarray(((E > 0) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32)[..., None] / 255
            f = (0.55 + 0.9 * (hs - 0.55))[..., None]
            k = shade * (0.6 if span <= 4 else 1.0)
            arr = arr * (1 - lm * k) + arr * f * lm * k
        arr = (arr * 1.18 + 6) * grade
        arr = arr + np.array([-6, 0, 10], np.float32)[None, None, :] * (1 - arr.mean(axis=2, keepdims=True) / 255)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if borders > 0:
        d = ImageDraw.Draw(img, "RGBA")
        for a3, rings in admin0().items():
            for r in rings:
                if r[:, 0].max() < proj.lon0 or r[:, 0].min() > proj.lon1 or r[:, 1].max() < proj.lat0 or r[:, 1].min() > proj.lat1:
                    continue
                x, y = proj(r[:, 0], r[:, 1])
                d.line(list(zip(x.tolist(), y.tolist())), fill=(255, 255, 255, int(255 * borders * 0.6)), width=2)
    return proj, vignette(img, 0.35)


# ---------------------------------------------------------------- 3D terrain
class Terrain3D:
    """Heightfield renderer (voxel-space) with real imagery, sun shading, sky and aerial perspective."""

    def __init__(self, lon0, lon1, lat0, lat1, res=1600, exag=1.6, night=False, sun_az=300, sun_alt=32):
        self.lon0, self.lon1, self.lat0, self.lat1 = lon0, lon1, lat0, lat1
        latm = (lat0 + lat1) / 2
        kx = 111.32 * math.cos(math.radians(latm))
        wkm, hkm = (lon1 - lon0) * kx, (lat1 - lat0) * 110.54
        if wkm >= hkm:
            gw, gh = res, max(64, int(res * hkm / wkm))
        else:
            gh, gw = res, max(64, int(res * wkm / hkm))
        self.gw, self.gh, self.kx = gw, gh, kx
        self.cell = wkm / gw
        E = np.maximum(dem(lon0, lon1, lat0, lat1, gw, gh), 0)
        if night:
            col_ = np.asarray(Image.fromarray(tex4096("night")).resize((gw, gh), Image.BICUBIC, box=(
                (lon0 + 180) / 360 * 4096, (90 - lat1) / 180 * 2048, (lon1 + 180) / 360 * 4096, (90 - lat0) / 180 * 2048)), np.float32)
        else:
            tw, th = min(4000, gw * 2), min(4000, gh * 2)
            img = imagery(lon0, lon1, lat0, lat1, tw, th)
            col_ = np.asarray(img.resize((gw, gh), Image.LANCZOS), np.float32)
        hs = hillshade(E, self.cell * 1000, (hkm / gh) * 1000, az=sun_az, alt=sun_alt, exag=exag)
        land = (E > 1)[..., None]
        shade = np.clip(0.62 + 0.6 * hs, 0.45, 1.12)[..., None]
        col_ = np.where(land, col_ * shade, col_ * 0.95)
        self.E = (E * exag / 1000.0).astype(np.float32)
        self.C = np.clip(col_, 0, 255).astype(np.float32)
        self.sun_az = sun_az

    def xy(self, lon, lat):
        return (lon - self.lon0) * self.kx, (self.lat1 - lat) * 110.54

    def ground(self, lon, lat):
        x, y = self.xy(lon, lat)
        gx, gy = int(clamp(x / self.cell, 0, self.gw - 1)), int(clamp(y / self.cell, 0, self.gh - 1))
        return float(self.E[max(0, gy - 4):gy + 5, max(0, gx - 4):gx + 5].max())

    def render(self, lon, lat, alt_km, heading, rw=1152, rh=648, fov=62, horizon=0.38, zfar=None, steps=640,
               sky=((52, 96, 160), (190, 210, 232)), fog=(185, 202, 220), fogk=0.9, night=False):
        cx, cy = self.xy(lon, lat)
        zfar = zfar or max(70.0, alt_km * 22)
        hz = rh * horizon
        scale = (rw / 2) / math.tan(math.radians(fov / 2))
        ang = np.radians(heading) + np.arctan((np.arange(rw) - rw / 2) / scale)
        corr = 1 / np.cos(ang - math.radians(heading))
        sx, sy = np.sin(ang), -np.cos(ang)
        # sky: gradient + sun glow
        yy = np.arange(rh, dtype=np.float32)[:, None, None]
        f = np.clip(yy / (hz + 1), 0, 1)
        img = np.array(sky[0], np.float32)[None, None] * (1 - f) + np.array(sky[1], np.float32)[None, None] * f
        img = np.repeat(img, rw, axis=1)
        if not night:
            sun_rel = ((self.sun_az - heading + 180) % 360) - 180
            sxp = rw / 2 + math.tan(math.radians(clamp(sun_rel, -80, 80))) * scale
            g = radial(rw, rh, sxp, hz * 0.55, rw * 0.6, None, 2.2, 0.55)[..., None]
            img = img + g * np.array([255, 230, 190], np.float32)
        ybuf = np.full(rw, rh, np.float32)
        zs = np.geomspace(max(0.3, alt_km * 0.4), zfar, steps)
        rows = np.arange(rh, dtype=np.float32)[:, None]
        fogc = np.array(fog, np.float32)
        E, C = self.E, self.C
        for z in zs:
            dd = z * corr
            px = (cx + sx * dd) / self.cell
            py = (cy + sy * dd) / self.cell
            ok = (px >= 0) & (px < self.gw - 2) & (py >= 0) & (py < self.gh - 2)
            pxc = np.clip(px, 0, self.gw - 2.001); pyc = np.clip(py, 0, self.gh - 2.001)
            pxi, pyi = pxc.astype(np.int32), pyc.astype(np.int32)
            fx, fy = pxc - pxi, pyc - pyi
            hgt = (E[pyi, pxi] * (1 - fx) + E[pyi, pxi + 1] * fx) * (1 - fy) + (E[pyi + 1, pxi] * (1 - fx) + E[pyi + 1, pxi + 1] * fx) * fy
            ys = np.where(ok, hz + (alt_km - hgt) / z * scale, rh + 1)
            y0 = int(max(0, np.floor(ys.min()))); y1 = int(min(rh, np.ceil(ybuf.max())))
            if y0 >= y1:
                ybuf = np.minimum(ybuf, ys); continue
            seg = rows[y0:y1]
            m = (seg >= ys[None, :]) & (seg < ybuf[None, :])
            if m.any():
                fx3, fy3 = fx[:, None], fy[:, None]
                c = (C[pyi, pxi] * (1 - fx3) + C[pyi, pxi + 1] * fx3) * (1 - fy3) + (C[pyi + 1, pxi] * (1 - fx3) + C[pyi + 1, pxi + 1] * fx3) * fy3
                k = 1 - math.exp(-z / (zfar * fogk))
                k = k ** 0.8
                c = c * (1 - k) + fogc * k
                blk = img[y0:y1]
                blk[m] = np.broadcast_to(c[None], blk.shape)[m]
            ybuf = np.minimum(ybuf, ys)
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    def project(self, cam, lon, lat, rw, rh, fov=62, horizon=0.38):
        clon, clat, alt, hd = cam
        cx, cy = self.xy(clon, clat)
        px, py = self.xy(lon, lat)
        dx, dy = px - cx, py - cy
        hr = math.radians(hd)
        fwd = dx * math.sin(hr) - dy * math.cos(hr)
        side = dx * math.cos(hr) + dy * math.sin(hr)
        if fwd <= 0.5:
            return None
        h_km = self.ground(lon, lat)
        scale = (rw / 2) / math.tan(math.radians(fov / 2))
        return rw / 2 + side / fwd * scale, rh * horizon + (alt - h_km) / fwd * scale


# ---------------------------------------------------------------- 3D globe
class Globe:
    def __init__(self, lon0, lat0, R, night=False, atmo=(80, 150, 235)):
        self.lon0, self.lat0, self.R, self.atmo = lon0, lat0, R, atmo
        S = 2 * R + 1
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
        x = (xx - R) / R; y = (R - yy) / R
        rho = np.sqrt(x * x + y * y)
        inside = rho <= 1
        rc = np.clip(rho, 1e-9, 1)
        c = np.arcsin(rc)
        la0 = math.radians(lat0)
        lat = np.arcsin(np.clip(np.cos(c) * math.sin(la0) + y * np.sin(c) * math.cos(la0) / rc, -1, 1))
        self.dlon = np.degrees(np.arctan2(x * np.sin(c), rc * np.cos(c) * math.cos(la0) - y * np.sin(c) * math.sin(la0))).astype(np.float32)
        self.tex = tex4096("night" if night else "day")
        th = self.tex.shape[0]
        self.v = np.clip(((90 - np.degrees(lat)) / 180 * th).astype(np.int32), 0, th - 1)
        z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        L = np.array([-0.5, 0.45, 0.74]); L /= np.linalg.norm(L)
        lam = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
        shade = (0.18 + 0.95 * lam) if not night else (0.9 + 0.1 * z)
        # specular glint on oceans
        h = np.array([L[0], L[1], L[2] + 1]); h /= np.linalg.norm(h)
        self.spec = (np.clip(x * h[0] + y * h[1] + z * h[2], 0, 1) ** 40 * 120 * inside)[..., None].astype(np.float32) if not night else None
        self.shade3 = (shade * inside)[..., None].astype(np.float32)
        rim = np.clip((rho - 0.78) / 0.22, 0, 1) ** 2.2 * inside
        self.rimadd = (rim[..., None] * np.array(atmo, np.float32) * 0.7).astype(np.float32)
        self.alpha = Image.fromarray((np.clip((1 - rho) * R, 0, 1) * 255).astype(np.uint8))
        self.night = night
        self.render(lon0)

    def render(self, lon0=None):
        if lon0 is not None:
            self.lon0 = lon0
        tw = self.tex.shape[1]
        u = (((self.dlon + self.lon0 + 180) % 360) / 360 * tw).astype(np.int32) % tw
        t = self.tex[self.v, u].astype(np.float32)
        rgb = t * self.shade3 + self.rimadd
        if self.spec is not None:
            ocean = ((t[..., 2:3] > t[..., 0:1] + 12) & (t[..., 2:3] > 40)).astype(np.float32)
            rgb = rgb + self.spec * ocean
        self.rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        return self

    def image(self):
        im = Image.fromarray(self.rgb).convert("RGBA")
        im.putalpha(self.alpha)
        return im

    def paste(self, base, cx, cy):
        R = self.R
        halo = Image.new("L", base.size, 0)
        ImageDraw.Draw(halo).ellipse((cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6), fill=255)
        halo = halo.filter(ImageFilter.GaussianBlur(R * 0.07))
        arr = np.asarray(base).astype(np.float32) + np.asarray(halo, np.float32)[..., None] / 255 * np.array(self.atmo, np.float32) * 0.55
        base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        self.cx, self.cy = cx, cy
        self.paste_only(base)
        return base

    def paste_only(self, img):
        im = self.image()
        img.paste(im, (int(self.cx - self.R), int(self.cy - self.R)), im)
        return img

    def proj(self, lon, lat):
        lon = np.radians(np.asarray(lon, np.float64)); lat = np.radians(np.asarray(lat, np.float64))
        l0, p0 = math.radians(self.lon0), math.radians(self.lat0)
        x = np.cos(lat) * np.sin(lon - l0)
        y = math.cos(p0) * np.sin(lat) - math.sin(p0) * np.cos(lat) * np.cos(lon - l0)
        cosc = math.sin(p0) * np.sin(lat) + math.cos(p0) * np.cos(lat) * np.cos(lon - l0)
        return self.cx + x * self.R, self.cy - y * self.R, cosc > 0

    def pt(self, lon, lat):
        x, y, v = self.proj(lon, lat)
        return float(x), float(y)

"""Real photos from Wikimedia Commons (freely licensed, with attribution) and World Bank data."""
import os, re, json, time, hashlib, html, urllib.parse
from PIL import Image
from sat import http_get, ASSETS

FREE = re.compile(r"^(cc0|public domain|pd|cc by(-sa)?( \d\.\d)?|cc-by(-sa)?-\d\.\d|attribution|no restrictions)", re.I)
BAD = re.compile(r"(logo|map|flag|coat of arms|diagram|chart|graph|seal|emblem|icon|svg|locator|banknote|coin|stamp|poster|scan|document|page|text|signature|\.tif)", re.I)
_last = [0.0]


def _api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(params, format="json"))
    for a in range(5):
        wait = 2.0 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            return json.loads(http_get(url))
        except Exception as e:
            print("wiki api error", e, flush=True)
            time.sleep(30 * (a + 1) if "429" in str(e) else 5 + 5 * a)
    return {}


def _clean(s):
    s = re.sub(r"<[^>]+>", "", html.unescape(s or ""))
    return re.sub(r"\s+", " ", s).strip()[:120]


def find_photos(query, n=1, minw=1600):
    """Up to n dicts {path,title,artist,license,url} for freely licensed landscape photos matching query."""
    key = hashlib.md5(f"{query}|{n}".encode()).hexdigest()[:12]
    cache = os.path.join(ASSETS, "photos", f"q_{key}.json")
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    if os.path.exists(cache):
        res = json.load(open(cache))
        if all(os.path.exists(r["path"]) for r in res):
            return res[:n]
    data = _api({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": 6, "gsrlimit": 40,
                 "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1920})
    if "query" not in data and "batchcomplete" not in data:
        return []  # API failure or rate limit: do not cache
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 999))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        t = p.get("title", "")
        if ii.get("mime") != "image/jpeg" or BAD.search(t):
            continue
        w, h = ii.get("width", 0), ii.get("height", 1)
        if w < minw or not (1.25 <= w / h <= 2.1):
            continue
        md = ii.get("extmetadata", {})
        lic = _clean(md.get("LicenseShortName", {}).get("value", ""))
        if not FREE.search(lic):
            continue
        fn = os.path.join(ASSETS, "photos", hashlib.md5(t.encode()).hexdigest()[:16] + ".jpg")
        if not os.path.exists(fn):
            try:
                open(fn, "wb").write(http_get(ii.get("thumburl") or ii.get("url")))
                Image.open(fn).convert("RGB").save(fn, quality=92)
            except Exception:
                continue
        out.append({"path": fn, "title": t, "artist": _clean(md.get("Artist", {}).get("value", "")) or "Unknown",
                    "license": lic, "url": ii.get("descriptionurl", "")})
        if len(out) >= n + 2:
            break
    json.dump(out, open(cache, "w"))
    return out[:n]


def wb(indicator, codes, y0=1960, y1=2025):
    key = os.path.join(ASSETS, "wb", f"{indicator}_{'_'.join(sorted(codes))}.json")
    os.makedirs(os.path.dirname(key), exist_ok=True)
    if not os.path.exists(key):
        r = {}
        for c in codes:
            for a in range(6):
                try:
                    d = json.loads(http_get(f"https://api.worldbank.org/v2/country/{c}/indicator/{indicator}?format=json&per_page=200"))
                    break
                except Exception:
                    time.sleep(5 + 5 * a)
            else:
                raise RuntimeError(f"World Bank API failed for {c} {indicator}")
            for x in (d[1] if len(d) > 1 and d[1] else []):
                if x["value"] is not None:
                    r.setdefault(x["countryiso3code"] or c, {})[str(x["date"])] = x["value"]
        json.dump(r, open(key, "w"))
    return {c: {int(k): v for k, v in s.items() if y0 <= int(k) <= y1} for c, s in json.load(open(key)).items()}

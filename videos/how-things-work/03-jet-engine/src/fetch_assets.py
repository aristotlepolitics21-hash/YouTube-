"""Download the CC0 skies and runway texture from Poly Haven into build/assets/."""
import json, os, urllib.request as U
def get(u): return U.urlopen(U.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=120).read()
os.makedirs("build/assets", exist_ok=True); api = lambda a: json.loads(get(f"https://api.polyhaven.com/files/{a}"))
jobs = [(api("kloofendal_48d_partly_cloudy_puresky")["hdri"]["4k"]["hdr"]["url"], "day.hdr"), (api("qwantani_sunset_puresky")["hdri"]["4k"]["hdr"]["url"], "dusk.hdr"), (api("studio_small_09")["hdri"]["1k"]["hdr"]["url"], "studio.hdr")]
for a in ("asphalt_02",):
    d = api(a)
    for k, n in (("Diffuse", "col"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")): jobs.append((d[k]["2k"]["jpg"]["url"], f"{a}_{n}.jpg"))
for u, n in jobs:
    p = f"build/assets/{n}"
    if not os.path.exists(p): open(p, "wb").write(get(u))
    print(n, os.path.getsize(p))

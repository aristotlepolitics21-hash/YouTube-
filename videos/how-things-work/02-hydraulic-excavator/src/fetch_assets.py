"""Download the CC0 sky and soil textures from Poly Haven into build/assets/."""
import json, os, urllib.request as U
def get(u): return U.urlopen(U.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=120).read()
os.makedirs("build/assets", exist_ok=True); api = lambda a: json.loads(get(f"https://api.polyhaven.com/files/{a}"))
jobs = [(api("quarry_01")["hdri"]["4k"]["hdr"]["url"], "sky.hdr"), (api("studio_small_09")["hdri"]["1k"]["hdr"]["url"], "studio.hdr")]
for a in ("brown_mud_dry", "dry_ground_rocks"):
    d = api(a); print(a, [k for k in d][:20])
    for k, n in (("Diffuse", "col"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")): jobs.append((d[k]["2k"]["jpg"]["url"], f"{a}_{n}.jpg"))
for u, n in jobs:
    p = f"build/assets/{n}"
    if not os.path.exists(p): open(p, "wb").write(get(u))
    print(n, os.path.getsize(p))

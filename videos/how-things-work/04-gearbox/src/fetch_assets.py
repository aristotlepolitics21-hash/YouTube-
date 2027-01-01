"""Download the CC0 studio light from Poly Haven into build/assets/."""
import json, os, urllib.request as U
def get(u): return U.urlopen(U.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=120).read()
os.makedirs("build/assets", exist_ok=True); p = "build/assets/studio.hdr"
if not os.path.exists(p): open(p, "wb").write(get(json.loads(get("https://api.polyhaven.com/files/studio_small_09"))["hdri"]["1k"]["hdr"]["url"]))
print(p, os.path.getsize(p))

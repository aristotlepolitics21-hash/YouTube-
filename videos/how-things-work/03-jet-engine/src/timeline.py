"""Cut points, tied to the words of the narration. 30 real frames a second."""
import json; FPS = OUT = 30; _w = json.load(open("build/words_film.json")); SENT = _w["sent"]; TOTAL = round(_w["total"] * 30) / 30
_c = [("s01a", 0), ("s01b", 2.30), ("s02a", 4.33), ("s02b", 6.50), ("s03", 9.13), ("s04", 11.53), ("s05", 13.47), ("s06a", 16.53), ("s06b", 18.90), ("s07", 22.10), ("s08", 25.87), ("s09", 31.10), ("s10a", 36.0), ("s10b", 38.23), ("s11", 41.53), ("s12", 45.47), ("s13", 47.30), ("s14", 50.73), ("s15", 54.73), ("", TOTAL)]
SHOTS = {}
for (k, a), (_, b) in zip(_c, _c[1:]): i, j = round(a * 30), round(b * 30); SHOTS[k] = dict(start=i / 30, dur=(j - i) / 30, frames=j - i)

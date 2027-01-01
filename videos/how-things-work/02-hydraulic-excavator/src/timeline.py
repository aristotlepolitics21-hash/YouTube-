"""Cut points, tied to the words of the narration. 30 real frames a second."""
import json; FPS = OUT = 30; _w = json.load(open("build/words_film.json")); SENT = _w["sent"]; TOTAL = round(_w["total"] * 30) / 30
_c = [("s01a", 0), ("s01b", 2.0), ("s02", 4.07), ("s03", 7.67), ("s04", 9.97), ("s05", 11.90), ("s06", 16.37), ("s07", 21.80), ("s08a", 27.13), ("s08b", 30.20), ("s09", 33.57), ("s10", 37.80), ("s11a", 40.90), ("s11b", 43.17), ("s11c", 44.80), ("s12", 46.50), ("s13", 49.40), ("s14", 53.27), ("", TOTAL)]
SHOTS = {}
for (k, a), (_, b) in zip(_c, _c[1:]): i, j = round(a * 30), round(b * 30); SHOTS[k] = dict(start=i / 30, dur=(j - i) / 30, frames=j - i)

"""Shot boundaries in seconds, derived from the narration files. Scene gaps are deliberate breaths."""
DUR = {1: 22.6, 2: 18.8, 3: 24.2, 4: 22.56, 5: 21.2, 6: 12.6, 7: 17.08, 8: 22.92, 9: 13.32, 10: 15.56, 11: 17.68, 12: 18.24, 13: 18.32}
GAP = {1: 1.6, 2: .9, 3: .9, 4: .9, 5: .6, 6: .8, 7: .7, 8: .7, 9: .8, 10: 1.0, 11: 1.0, 12: 1.0, 13: 4.2}
PRE = 1.6
OFF = {}; t = PRE
for n in DUR: OFF[n] = t; t += DUR[n] + GAP[n]
TOTAL = round(t, 2)
# shot id -> (narration part, local start). A shot ends where the next begins.
CUTS = [("s01a", 1, -PRE), ("s01b", 1, 6.9), ("s01c", 1, 17.1), ("s02a", 2, -.8), ("s02b", 2, 7.35), ("s02c", 2, 12.1),
        ("s03a", 3, -.45), ("s03b", 3, 11.7), ("s04a", 4, -.45), ("s04b", 4, 5.75), ("s04c", 4, 8.4), ("s04d", 4, 11.8), ("s04e", 4, 15.6),
        ("s05a", 5, -.45), ("s05b", 5, 10.3), ("s06a", 6, -.3), ("s06b", 6, 10.1), ("s07a", 7, -.4), ("s07b", 7, 7.5), ("s07c", 7, 13.1),
        ("s08a", 8, -.35), ("s08b", 8, 11.6), ("s08c", 8, 17.5), ("s09a", 9, -.35), ("s09b", 9, 5.0), ("s10a", 10, -.4), ("s10b", 10, 6.3), ("s10c", 10, 12.0),
        ("s11a", 11, -.5), ("s11b", 11, 9.4), ("s12a", 12, -.5), ("s12b", 12, 10.9), ("s13a", 13, -.5), ("s13b", 13, 8.8), ("s13c", 13, 14.3)]
FPS, OUT = 15, 30
SHOTS = {}
_st = [round((OFF[n] + a) * FPS) for _, n, a in CUTS] + [round(TOTAL * FPS)]
for (i, n, a), f0, f1 in zip(CUTS, _st, _st[1:]): SHOTS[i] = dict(n=n, f0=f0, frames=f1 - f0, start=f0 / FPS, dur=(f1 - f0) / FPS)
def loc(sid, t):
    """narration-local time -> seconds since the shot began"""
    s = SHOTS[sid]; return OFF[s["n"]] + t - s["start"]
if __name__ == "__main__":
    print(TOTAL, sum(s["frames"] for s in SHOTS.values()))
    for k, s in SHOTS.items(): print(k, round(s["start"], 1), round(s["dur"], 1))

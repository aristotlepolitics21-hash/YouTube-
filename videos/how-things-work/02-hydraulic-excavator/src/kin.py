"""Arm geometry of a 22-tonne-class excavator (side plane: x forward, z up), solved from real joint positions.
Boom 5.7 m, stick 2.9 m, boom foot 1.8 m up; cylinder strokes 1.26 / 1.504 / 1.104 m from the spec sheet."""
import math
import numpy as np
FOOT = np.array((.15, 1.80)); LB, LS = 5.70, 2.90
BOOM_BASE, BOOM_PIN = np.array((.92, 1.30)), np.array((2.35, .72))      # frame / boom-local
STICK_BASE, STICK_TAIL = np.array((2.62, 1.50)), np.array((-.76, .10))   # boom-local / stick-local
BKT_BASE, IDLER, R1, R2, PIN2 = np.array((.12, .60)), np.array((2.46, .03)), .60, .56, np.array((.0, .46))
TIP = 1.50
def rot(a): c, s = math.cos(a), math.sin(a); return np.array(((c, -s), (s, c)))
def pose(b, s, k):
    """world angles (deg) of boom chord, stick and bucket tip direction -> every pin position"""
    b, s, k = map(math.radians, (b, s, k)); RB, RS, RK = rot(b), rot(s), rot(k); J = {}
    J["tip"] = FOOT + RB @ (LB, 0); J["boom_pin"] = FOOT + RB @ BOOM_PIN; J["boom_base"] = BOOM_BASE
    J["stick_base"] = FOOT + RB @ STICK_BASE; J["stick_tail"] = J["tip"] + RS @ STICK_TAIL; J["bkt"] = J["tip"] + RS @ (LS, 0)
    J["bkt_base"] = J["tip"] + RS @ BKT_BASE; J["idler"] = J["tip"] + RS @ IDLER; J["pin2"] = J["bkt"] + RK @ PIN2; J["teeth"] = J["bkt"] + RK @ (TIP, 0)
    d = J["pin2"] - J["idler"]; D = np.hypot(*d); a = (R1**2 - R2**2 + D * D) / (2 * D); h2 = R1**2 - a * a
    if h2 < 0: raise ValueError(f"linkage open {D:.2f}")
    n = np.array((-d[1], d[0])) / D; J["Q"] = J["idler"] + d * a / D + n * math.sqrt(h2); J["ang"] = (b, s, k)
    J["len"] = tuple(float(np.hypot(*(J[q] - J[p]))) for p, q in (("boom_base", "boom_pin"), ("stick_base", "stick_tail"), ("bkt_base", "Q"))); return J
def ik(x, z, k):
    """bucket pivot at (x, z), bucket tip direction k degrees"""
    d = np.array((x, z)) - FOOT; D = min(np.hypot(*d), LB + LS - .02); a = math.acos((LB**2 + D * D - LS**2) / (2 * LB * D)); b = math.atan2(d[1], d[0]) + a
    t = np.array((x, z)) - FOOT - rot(b) @ (LB, 0); return math.degrees(b), math.degrees(math.atan2(t[1], t[0])), k
if __name__ == "__main__":
    for nm, rng, f in (("boom 1.26", range(-38, 61, 7), lambda v: pose(v, v - 90, v - 140)["len"][0]), ("stick 1.504", range(-165, -44, 10), lambda v: pose(0, v, v - 20)["len"][1])): L = [f(v) for v in rng]; print(nm, round(min(L), 2), round(max(L), 2), "stroke", round(max(L) - min(L), 2))
    for rel in range(40, -150, -10):
        try: print(rel, round(pose(20, -90, -90 + rel)["len"][2], 2), end=" | ")
        except ValueError as e: print(rel, e, end=" | ")
    print()
    for p in ((7.7, 1.5, -70), (7.2, .9, -95), (6.2, .7, -120), (5.2, .8, -150), (5.0, 1.6, -178), (5.4, 3.0, -182), (6.5, 4.5, -182)):
        b, s, k = ik(*p)
        try: J = pose(b, s, k); print(p, round(b), round(s), [round(x, 2) for x in J["len"]], "teeth", J["teeth"].round(2))
        except ValueError as e: print(p, b, s, e)

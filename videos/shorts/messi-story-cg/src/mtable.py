"""shot -> (first, last) frame at 24 fps, from cut points in the raw narration (seconds), played 1.06x faster"""
K = 1.06; CUTS = [0, 3.95, 7.42, 9.38, 11.38, 14.12, 18.0, 19.9, 21.78, 24.77, 27.65, 30.2, 32.32, 33.76, 35.86, 37.34, 39.3, 41.08, 44.9, 46.86, 48.9, 50.35, 52.2, 55.17, 57.32, 60.8, 62.9]
F = [round(c / K * 24) for c in CUTS]; SHOTS = {f'm{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(F, F[1:]))}; SHOTS['cv'] = (0, 1)
def at(shot, t): return max(1, round(t / K * 24) - SHOTS[shot][0])      # raw narration second -> frame inside the shot

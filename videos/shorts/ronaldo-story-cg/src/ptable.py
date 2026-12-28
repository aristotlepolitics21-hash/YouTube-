"""shot -> (first, last) frame at 24 fps, from cut points in the raw narration (seconds), played 1.06x faster"""
K = 1.06; CUTS = [0, 2.1, 5.1, 7.35, 11.9, 14.5, 17.6, 19.5, 22.15, 24.45, 27.1, 28.55, 31.2, 33.4, 36.4, 39.3, 42.2, 44.45, 48.3, 50.45, 51.95, 53.2, 56.15, 60.1, 62.15, 64.9]
F = [round(c / K * 24) for c in CUTS]; SHOTS = {f'p{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(F, F[1:]))}; SHOTS['cv'] = (0, 1)
def at(shot, t): return max(1, round(t / K * 24) - SHOTS[shot][0])      # raw narration second -> frame inside the shot

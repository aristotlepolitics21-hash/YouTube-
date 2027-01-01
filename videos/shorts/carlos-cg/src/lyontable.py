t = [0, 2.20, 4.26, 7.75, 10.63, 12.21, 15.52, 16.98, 19.0, 20.94, 22.87, 24.63, 25.51, 28.93, 30.33, 32.63, 35.13, 36.02, 40.44, 42.46, 46.23, 48.51, 51.79, 55.85]
f = [round(x * 24) for x in t]; SHOTS = {f'c{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(f, f[1:]))}; SHOTS['cv'] = (0, 2)
REUSED = dict(c24=('d25', 12, 72), c25=('d26', 8, 48))      # closing push: the Dhoni scene of the Yuvraj short (shot, first frame, count)
for k, (_, _, n) in REUSED.items(): e = max(b for a, b in SHOTS.values()); SHOTS[k] = (e, e + n)
if __name__ == '__main__': print(f[-1], {k: b - a for k, (a, b) in SHOTS.items()})

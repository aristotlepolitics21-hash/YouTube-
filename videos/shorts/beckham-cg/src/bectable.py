t = [0, 1.12, 2.36, 5.3, 7.3, 9.02, 10.95, 13.95, 15.37, 17.6, 19.08, 20.46, 22.16, 23.92, 25.95, 27.46, 28.62, 30.5, 32.95, 34.0, 35.63, 38.05, 39.65, 41.9, 43.05, 44.17, 46.6, 48.6, 50.2, 51.87, 53.9, 55.28, 58.3]
B = [round(x * 24) for x in t]; SHOTS = {f'b{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(B, B[1:]))}; SHOTS['cv'] = (0, 2)   # cv: the cover still
REUSED = dict(b13=('f30', 1))      # the red card was already filmed for the end of the Dhoni short: (shot, first frame)
if __name__ == '__main__': print(B[-1], {k: b - a for k, (a, b) in SHOTS.items()})

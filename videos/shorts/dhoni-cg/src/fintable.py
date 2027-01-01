t = [0, 2.02, 4.05, 6.0, 8.2, 10.68, 13.62, 15.44, 17.1, 18.78, 20.2, 22.22, 23.92, 25.95, 27.9, 29.2, 30.66, 32.0, 34.25, 35.6, 37.6, 38.95, 41.2, 42.6, 44.6, 45.92, 48.2, 50.1, 51.88, 53.6, 55.7, 58.3]
B = [round(x * 24) for x in t]; SHOTS = {f'f{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(B, B[1:]))}; SHOTS['cv'] = (0, 2)   # cv: the cover still
REUSED = dict(f02=('d26', 12), f04=('d25', 16))      # the handover was already filmed for the end of the Yuvraj short: (shot, first frame)
if __name__ == '__main__': print(B[-1], {k: b - a for k, (a, b) in SHOTS.items()})

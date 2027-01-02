t = [0, 2.1, 3.56, 6.18, 7.6, 10.45, 13.1, 15.2, 17.2, 19.4, 21.3, 23.3, 25.94, 27.45, 28.8, 30.9, 32.8, 35.92, 37.18, 38.9, 40.26, 42.15, 44.5, 46.3, 48.7, 50.7, 52.6, 54.3, 55.9, 56.87, 58.6]
B = [round(x * 24) for x in t]; SHOTS = {f'g{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(B, B[1:]))}; SHOTS['cv'] = (0, 2)   # cv: the cover still
REUSED = dict(g02=('b32', 1), g04=('b32', 37))      # the ball over the bar was already filmed for the end of the Beckham short: (shot, first frame)
if __name__ == '__main__': print(B[-1], {k: b - a for k, (a, b) in SHOTS.items()})

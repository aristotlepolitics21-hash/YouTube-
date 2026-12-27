"""shot -> (first, last) frame at 24 fps, cut to the narration's word timings"""
B = [0, 97, 187, 252, 326, 428, 478, 570, 640, 722, 808, 866, 940, 1020, 1092, 1158, 1213, 1309, 1450]
SHOTS = {f'c{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(B, B[1:]))}

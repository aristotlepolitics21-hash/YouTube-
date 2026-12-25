"""shot -> (first, last) frame at 24 fps, cut to the narration's word timings"""
B = [0, 88, 170, 232, 322, 424, 482, 580, 652, 710, 810, 866, 942, 1016, 1084, 1138, 1195, 1320, 1432]
SHOTS = {f'c{i + 1:02d}': (a, b) for i, (a, b) in enumerate(zip(B, B[1:]))}

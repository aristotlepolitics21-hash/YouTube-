# लिफ़्ट की सारी रस्सियाँ टूट जाएँ तो? (Hindi Short / Reel, 9:16, ~41 s)

- `align.py`: tightens the raw take, writes the placed narration and `lines_hi.json`.
- `render.py`: 13 procedural Blender shots (reuses helpers from `../submarine` and `../pressure-cooker`).
- `finish.py`: synthesised sound and music, Hindi captions and labels, final encode.
- `narration_hi.mp3`: Speko, Google voice "Charon", already placed on the shot grid.

    python render.py FRAMES 720 4 0 993
    python finish.py narration_hi.mp3 FRAMES WORK out.mp4

TRAP: Tease = rope snaps in the first seconds. Re-hook = "what if all of them snap?" and "should you jump?". Answer late = governor and jaws. Push = the mistake people make in a stuck lift.

Facts: lifts hang on several steel ropes. An overspeed governor locks when the car goes too fast and pulls wedges that grip the guide rails.
California rules set the trip at no less than 115% of rated speed for car governors (Title 8, section 3036).
Simplified: the long fall is exaggerated (a real governor trips early), and the governor and jaws are drawn enlarged. Hydraulic lifts work differently.

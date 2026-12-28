# बाइक का इंजन कैसे काम करता है (Hindi Short, 9:16, ~58 s)

- `align.py`: tightens the raw take, writes the placed narration and `lines_hi.json`.
- `render.py`: 16 procedural Blender shots (reuses helpers from `../submarine` and `../pressure-cooker`). Piston, rod and crank follow the real slider-crank geometry.
- `finish.py`: synthesised sound and music, Hindi captions and labels, final encode.
- `narration_hi.mp3`: Speko, Google voice "Charon", already placed on the shot grid.

    python render.py FRAMES 720 4 0 1402
    python finish.py narration_hi.mp3 FRAMES WORK out.mp4

Facts: four-stroke, one firing per two turns, so 50 firings a second is 6000 rpm. Peak gas temperature is roughly 2000 °C or more; pure aluminium melts at 660 °C.
Compression of about 10:1 is typical of petrol bikes. The flywheel is drawn larger than on a real bike.

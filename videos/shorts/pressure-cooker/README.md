# प्रेशर कुकर कैसे काम करता है (Hindi Short, 9:16, ~62 s)

- `render.py`: 13 procedural Blender shots (reuses helpers from `../submarine/render.py`).
- `finish.py`: voice placement, synthesised whistle, sound and music, Hindi captions and labels, final encode.
- `narration_hi.mp3`: Speko, Google voice "Charon". `words_raw_hi.json`: raw word timings.

    python render.py FRAMES 720 4 0 1481
    python finish.py narration_hi.mp3 words_raw_hi.json FRAMES WORK out.mp4

Facts: water boils at 100 °C at sea level; at about 1 bar (15 psi) above atmospheric pressure it boils at about 120 °C.
The lid's safety plug is a fusible (melting) metal. Hawkins and Prestige manuals say to reduce the heat once full pressure is reached.

# How a submarine dives and surfaces (Short, 9:16, ~61 s)

- `render.py`: Blender (bpy 5.1) scenes, 12 shots, 24 fps. Everything is procedural; no downloaded models.
- `finish.py`: synthesised sound effects and music, word-by-word captions, labels, final encode.
- `narration.mp3`: Speko, Soniox voice "Adrian", one take. `words.json`: word timings that the shots are cut to.

    python render.py FRAMES 720 4 0 1476            # OUT WIDTH SAMPLES START END [STEP OFFSET]; resumable
    python finish.py narration.mp3 FRAMES WORK submarine.mp4

Shown: a double-hull submarine, with ballast tanks between the hulls. 300 m of seawater is about 3 MPa, or roughly 300 tonnes-force per square metre.

Hindi version: Speko, Google voice "Charon"; `narration_hi.mp3` is already placed on the shot grid by `hindi_align.py`. Font: Mukta (licence in `fonts/`).

    LANG_CODE=hi python finish.py narration_hi.mp3 FRAMES WORK submarine_hindi.mp4

# Track switch (38 s reel, realistic re-render)

Path-traced rebuild of the low-poly "how a train changes track" reel: same shots, cuts, captions and soundtrack.

- `render.py OUT WIDTH SAMPLES START END [STEP OFFSET]` renders frames (Blender as a Python module, Cycles CPU); `render.py labels 270 1 0 0` writes `labels.json`.
- `finish.py FRAMES SOURCE_REEL OUT [narration_hi.mp3]` upscales to 1080x1920 and adds captions, tags and the original audio at about -16 LUFS, peaks below -1 dBTP.

Look: generated PBR textures with normal and roughness maps, golden-hour sun with a soft disc, ambient occlusion, subsurface and translucent foliage,
path-traced reflections, volume-scatter fog, compositor bloom, shutter motion blur, ACES 1.3 tone mapping. Coaches are lettered INDIAN RAILWAYS.
- `narration_hi.mp3`: Hindi voiceover (Speko, Google voice "Charon"), already placed on the shot grid; passing it to `finish.py` also switches captions and tags to Hindi.

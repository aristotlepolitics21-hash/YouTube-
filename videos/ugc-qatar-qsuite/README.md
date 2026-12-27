# Qsuite UGC-style Reel (Blender)

15 s, 1080x1920. A 3D presenter (MakeHuman CC0 assets via the MPFB add-on) films herself in a Qsuite-style cabin.
Unofficial: no airline logo is used and the cabin is an approximation.

1. `python character.py build/character.blend toigo_light_skin_female_bronze culturalibre_hair_01` (needs `bpy`, MPFB, and the
   MakeHuman packs: system assets, hair01, skins01, shirts01, faceunits01, visemes02)
2. `build/vo.wav`: the voiceover (Speko, Cartesia "Skylar"); `words.json` holds its word timings, which drive the lip-sync.
3. `BLENDER_PYTHON=... bash render.sh` renders the frames (resumable, about 40 min on 4 cores).
4. `python finish.py` adds sound effects and captions, and writes `final/`.

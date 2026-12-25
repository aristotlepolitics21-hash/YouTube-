# Pelé (Hindi) – realistic CG version

Rebuild of `Pele-3D-Hindi.mp4` in the "CG people on a blue grid floor" look. Same narration and timing (45.8 s, 1080×1920, 24 fps), all-new pictures, no paid AI credits.

| file | what it does |
|---|---|
| `src/people.py` | realistic humans and football kits (MPFB / MakeHuman) |
| `src/anim.py`, `src/mocap_bake.py` | CMU motion capture retargeted to them, plus arm IK |
| `src/sets.py` | grid floor, sky, pitch, village, goal, balls, trophies, crown, confetti |
| `src/cast.py` | players, boy, parents, crowd |
| `src/shots.py`, `src/shots_table.py` | the 19 shots and their frame ranges |
| `src/all.sh OUT WIDTH SPP` | render all shots (resumable) |
| `src/finish.py SOURCE.mp4 OUT.mp4` | captions + original audio |

Setup: Python 3.13 venv with `bpy` 5.3 and Pillow in `/root/bl`; MPFB 2.0.18 from extensions.blender.org; MakeHuman CC0 packs
(system assets, shirts01, pants01, shoes01, hair01, skins01–03); textures and sky in `/root/dl`; then `mocap_bake.py`, `mkcrowd.py`, `all.sh`.

Render time: about 5.5 s per frame on 4 CPU cores at 576×1024, 8 samples (≈1.7 h).

## Credits
- Humans, clothes, hair, skins: MakeHuman community asset packs, CC0. Textures: ambientCG, CC0. Sky: Poly Haven, CC0.
- Motion: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- The player is a generic CG character, not a likeness of Pelé; kits and trophies carry no real badges.

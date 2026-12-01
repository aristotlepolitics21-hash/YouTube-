# shorts3d — animated 3D explainer Shorts

Builds vertical (9:16) 3D-animated Shorts in the style of fast science-explainer
channels: a smooth clay human, an x-ray dissolve to the skeleton, macro "inside
the body" shots, fast cuts, word-by-word captions and sound effects.
Everything is original: the character is the CC0 *Human Base Meshes* bundle from
Blender, and every prop is built procedurally.

```
python -m shorts3d.make_short videos/shorts/<name>/short.json [--preview] [--only-shots s01,s05]
```

Output: `videos/shorts/<name>/final/<slug>.mp4` (1080×1920) plus `<slug>.srt`.

## What it does

1. **Narration.** Each shot's `line` is spoken by Piper TTS. Lines are cached by text and voice.
2. **Timeline.** Each shot lasts as long as its line, plus `gap_seconds` and an optional `hold`.
3. **Rendering.** Each shot is rendered by Blender in a separate process (`render_shot.py`) with Cycles on the CPU.
   - Frames go to `build/frames/<shot>_<hash of the shot spec>/`.
   - Frames that already exist are skipped, so an interrupted render can be resumed.
4. **Encoding.** Frames are upscaled to 1080×1920 and the shots are concatenated.
5. **Audio.**
   - The narration track gets procedural SFX synced to the animation: whooshes on cuts, cracks, pops, chimes, thunder, an electric buzz, heartbeats, ECG beeps, a flatline tone and rain.
   - A ducked ambient bed plays underneath.
   - The mix is loudness-normalised to −14 LUFS.
6. **Captions.** Whisper gives word timings. The captions are burned-in ASS: 2 words per cue, with the active word in yellow.

## Shot types (`visual.type`)

| type | what it shows | main keys |
|---|---|---|
| `character` | The posed, rigged human. | `look` is `clay`, `xray`, or `{from, to, at:[a,b]}` for a dissolve.<br>`pose` / `pose_to` (see `rig.body_pose`).<br>`crack {side, times, curl}`, `bone_glow {at, color}`.<br>`camera {from, to}`, each with an `anchor` (head, chest, hips, hands, hand.L, hand.R), an `offset` in metres and a `lens`. |
| `joint` | A macro of one finger joint: bones, capsule and synovial fluid. | `side`, `finger`, `separate [t0, t1, metres]`, `bubble {at, size, shrink}`, `mri`, `progress`, `orbit`, `distance` |
| `trophy` | A spinning gold cup on a plinth. | `spin` |
| `compare` | A lightning icon vs a sun, with bars growing to a ratio and a label such as "5×". | `ratio` |
| `crowd` | Rows of simple coloured figures. After a lightning flash, one greys out and topples. | `count`, `cols`, `flash_at`, `victim` |
| `count` | A big gold number, with lightning icons popping in one by one. | `count`, `text`, `span` |

**Extra `character` options** (all in `fx.py`):

| key | what it does |
|---|---|
| `env: "storm"` | Purple gradient sky, wet reflective floor and coloured lights. |
| `rain: true` | Rain falling for the whole shot. |
| `outfit` | Colours for `skin`, `shirt`, `pants` and `boots`, painted from bone weights. `shirt: null` leaves the chest bare. |
| `hat` | A ranger hat in the given colour. |
| `bolt {at, seed, from}` | A lightning strike on the head, with a sky flash and thunder. |
| `flashover {at:[a,b], strength}` | Glowing electric veins crawling over the skin, with a buzz. |
| `heart {beats:[[a,b],...], bpm, ecg}` | A glowing heart that beats only inside the given stretches of the shot, plus an ECG line that draws itself. Between the stretches you get a flatline tone. |
| `lichtenberg {reveal:[a,b], fade:[a,b]}` | A fern-shaped Lichtenberg figure that grows on the back, then fades. |

Shot `sfx` entries (`{"type": "chime", "at": 0.15}`) add extra sounds.

## Disaster-explained Shorts (`videos/disasters/`)

A second Short format, modelled on fast "real disaster explained" channels:

- **Pacing.** A new shot every 2–4 s.
- **Labels.** A small yellow stat label at the top of every shot, set with the shot's `label`.
- **Captions.** Two-word captions in the lower third, with the key word of each pair in a rotating accent colour. Turn this on with `"caption_style": "story"`.
- **Sound.** Procedural SFX: `drill`, `crumble`, `clinks`, `siren`, plus the existing set.
  - A shot's `sfx` entry can also take `seconds`.

`videos/disasters/common_disaster.py` holds the defaults:

- 576×1024 at 12 fps, interpolated to 24 fps and upscaled to 1080×1920.
- The Kokoro `am_michael` voice.
- Hard-hat cast presets: `WORKER`, `ENGINEER` and `RESCUER`.

```
cd videos/disasters/01-silkyara && python build_spec.py
PYTHONPATH=shorts3d:docforge SHORTS3D_BLENDER_PYTHON=~/blender-venv/bin/python \
  docforge/.venv/bin/python -m shorts3d.make_short videos/disasters/01-silkyara/short.json [--preview]
```

**Disaster props** (`disaster.py`, merged into the stage prop list):

| prop | what it shows | main args |
|---|---|---|
| `mountains` | A Himalayan valley: a snow-capped mountainside, pines and the sun.<br>A concrete tunnel portal sits at the origin, facing −Y, with a road leading to it. | `trees`, `dust [t0,t1]`, `portal`, `road`, `sun` |
| `tunnel` | A horseshoe tunnel bore along +Y: shotcrete, steel ribs, a vent duct, work lights and a wet floor. | `length`, `radius`, `rubble_y`, `collapse [t0,t1]`, `flicker [t0,t1]`, `dust`, `lights`, `ducts` |
| `rubble` | A rubble plug with bent girders. It can fall in from the roof. | `length`, `radius`, `collapse` |
| `auger` | An auger boring machine on rails, pushing a steel casing.<br>`stall` stops it with sparks and a flashing red beacon. | `stall`, `spin`, `rubble` |
| `steel_pipe` | A casing pipe along +Y. `cut` opens the top so you can see inside. | `radius`, `length`, `cut` |
| `supply_pipe` | A cut-away lifeline pipe with dry fruit, puffed rice and water bottles sliding through it. | `flow` |
| `rathole` | A cut-away rescue pipe.<br>Prone miners hammer and scoop, a trolley hauls the rubble back, and the face retreats. | `dig`, `advance`, `trolley` |
| `stretcher` | A wheeled stretcher with a strapped-in worker, sliding along −Y. | `slide`, `from_y`, `to_y` |
| `workers` | A group of simple hard-hat workers. | `n`, `area`, `cheer`, `wave`, `lamps` |
| `ambulances` | White "108" ambulances with flashing light bars. | `n`, `spacing`, `flash` |
| `diyas` | Clay oil lamps with flickering flames. | `n`, `radius`, `arc` |
| `section` | A mountain cross-section diagram.<br>It shows the bore, the debris, glowing trapped workers, and pipe progress (`pipe` for the machine, `hand` for digging by hand) and a vertical bore. | `pipe`, `hand`, `vdrill`, `collapse` |

**Stage additions:**

- **`env: "dark"`** for tunnels and mines.
- **`env: "valley"`** for big outdoor scenes. It is sky only; `mountains` brings the ground and the sun.
- **`hardhat: [r,g,b]`** on a cast member, with an optional `lamp`.
- **`camera.shake: [t0, t1, metres]`** for camera judder.

## Setup

- **Blender as a Python module.** This needs Python 3.13:
  `python3.13 -m venv ~/blender-venv && ~/blender-venv/bin/pip install bpy`.
  - If the venv lives somewhere else, point `SHORTS3D_BLENDER_PYTHON` at it.
- **The DocForge environment.** `make_short` runs in it, because it reuses DocForge's Piper, Whisper and FFmpeg helpers. See `docforge/README.md`.
- **The character bundle.** It is downloaded on the first run to `~/.cache/shorts3d/` (CC0, download.blender.org).
- **Set PYTHONPATH:**
  `PYTHONPATH=shorts3d:docforge python -m shorts3d.make_short …`

## Cost and speed

There are no paid APIs. On 4 CPU cores at 540×960 and 12 samples, it takes about
4–6 s per frame. A 45 s Short (~1,050 frames) renders in roughly 1.5 h.
Use `--preview`, which renders first, middle and last frames only, to check framing first.

## Tested here / known limits

- **Tested:** the knuckle-cracking Short, end to end, in this repo's cloud container.
- **The rig is home-made.** An armature is built from the skeleton's joints and the skin uses automatic weights.
  - Extreme poses deform poorly; forearm twist is the weakest point.
  - Keep cameras frontal for hand close-ups.
- **No facial animation and no lip sync.**
- **Sound effects and music are procedural placeholders.** A real SFX library would sound better.
- **The background limit.** Long renders here hit the 2-hour limit on background jobs. Render in halves with `--only-shots`; finished frames are reused.

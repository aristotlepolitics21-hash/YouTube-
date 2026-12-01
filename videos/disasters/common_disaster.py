"""Shared defaults for 'real disaster explained' Shorts (vertical, ~60-75 s), modelled on fast 3D
explainer channels: a cut every 2-4 s, a yellow stat label at the top of each shot, two-word
captions in the lower third with the spoken word in a rotating accent colour, procedural SFX.

Renders at 576x1024, 12 fps (motion-interpolated to 24 and upscaled to 1080x1920) so a whole
Short fits in a couple of hours of CPU rendering."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "longform"))
from common import STAND, P, ShotList, T, cam, stage, who  # noqa: E402,F401

DISASTER_DEFAULTS = {
    "format": "short",
    "render": {"width": 576, "height": 1024, "samples": 10, "fps": 12},
    "still_render": {"width": 1080, "height": 1920, "samples": 24},
    "output_fps": 24,
    "voice": {"engine": "kokoro", "kokoro_voice": "am_michael", "speed": 1.06},
    "music_mood": "tension",
    "music_gain": 0.16,
    "whisper_model": "small.en",
    "gap_seconds": 0.1,
    "lead_seconds": 0.2,
    "burn_captions": True,
    "caption_style": "story",
    "caption_font": "Inter ExtraBold",
}

# A construction worker for the rigged cast: hard hat with head lamp, hi-vis orange shirt.
SKIN = [0.45, 0.28, 0.17]
WORKER = {"hair": [0.05, 0.04, 0.03], "sleeves": "long", "hardhat": [0.95, 0.75, 0.05], "lamp": True,
          "outfit": {"skin": SKIN, "shirt": [0.95, 0.42, 0.08], "pants": [0.12, 0.14, 0.2], "boots": [0.06, 0.05, 0.04]}}
ENGINEER = {**WORKER, "hardhat": [0.95, 0.95, 0.92],
            "outfit": {**WORKER["outfit"], "shirt": [0.12, 0.25, 0.55], "skin": [0.5, 0.32, 0.2]}}
RESCUER = {**WORKER, "hardhat": [0.95, 0.45, 0.08], "lamp": False,
           "outfit": {**WORKER["outfit"], "shirt": [0.95, 0.55, 0.1], "pants": [0.2, 0.2, 0.22]}}


def write(here, spec, shots):
    spec = {**DISASTER_DEFAULTS, **spec, "shots": shots}
    (Path(here) / "short.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    words = sum(len(s["line"].split()) for s in shots)
    print(f"{len(shots)} shots, {words} words (~{words / 2.75:.0f} s of narration)")

"""UPSC 3D Short #1: The Tropic of Cancer and India (GS-1 Geography).  python build_spec.py"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "sciencefacts"))
from common_short import STAND, P, ShotList, T, cam, stage, who, write  # noqa: E402

GOLD = (1.0, 0.85, 0.3)
SAFFRON = (1.0, 0.6, 0.2)
GLOBE = cam((0, -4.2, 0.3), (0, -3.8, 0.25), (0, 0, -0.3))
CLASS = cam((0.0, -6.4, 1.3), (0.0, -6.1, 1.3), (0.0, 0, 1.15))
TOP = cam((0, -4.8, 4.4), (0.3, -4.4, 4.1), (0, 0, -0.7))
TEACHER = {"hair": [0.08, 0.06, 0.05], "sleeves": "long",
           "outfit": {"skin": [0.55, 0.38, 0.28], "shirt": [0.95, 0.95, 0.92], "pants": [0.12, 0.12, 0.16], "boots": [0.1, 0.08, 0.06]}}

S = ShotList()


def globe(**kw):
    return P("india_globe", args=kw)


S("One invisible line explains India's heat, its seasons, and even its monsoon.",
  stage("space", GLOBE, props=[globe(rings=("cancer",), ring_draw=(0.45, 0.9), marker_at=0.15)],
        texts=[T("INDIA", (0, -2.0, -0.6), 0.14, GOLD, pop=0.2)]))
S("Earth's axis is tilted by about twenty-three and a half degrees.",
  stage("space", GLOBE, props=[globe(axis_line=True, rings=("equator",), marker=False)],
        texts=[T("TILT 23.5°", (0, -2.0, -0.6), 0.15, GOLD, pop=0.3)]))
S("So as Earth goes around the Sun, the spot where the Sun is directly overhead moves north and south.",
  stage("space", TOP, props=[P("orbit", args={"travel": [0.0, 0.5]})]))
S("Its northern limit is the Tropic of Cancer, at twenty-three and a half degrees north.",
  stage("space", GLOBE, props=[globe(rings=("cancer", "equator"), ring_draw=(0.1, 0.5), marker=False)],
        texts=[T("TROPIC OF CANCER", (0, -2.0, -0.5), 0.1, SAFFRON, pop=0.35), T("23.5° N", (0, -2.0, -0.72), 0.14, GOLD, pop=0.55)]))
S("Around the twenty-first of June, the Sun stands right above it. That is the summer solstice.",
  stage("space", cam((0, -4.4, 0.3), (0, -4.0, 0.25), (0, 0, -0.1)), props=[P("sun_ball", (-1.3, 3, 1.7), scale=0.5),
        globe(rings=("cancer",), ring_draw=(0.0, 0.25), marker=False)],
        texts=[T("21 JUNE", (0, -2.0, -0.55), 0.15, GOLD, pop=0.3), T("SUMMER SOLSTICE", (0, -2.0, -0.75), 0.09, SAFFRON, pop=0.7)]))
S("This line runs through eight Indian states, from Gujarat to Mizoram.",
  stage("lab", CLASS, cast=[who(TEACHER, at=(-1.15, 0.2, 0), turn=20, pose=STAND)],
        props=[P("blackboard", (0.35, 0.6, 0), args={"lines": ["Gujarat  Rajasthan  MP", "Chhattisgarh  Jharkhand", "West Bengal  Tripura  Mizoram"]})]))
S("In summer, the land under it heats up fast and creates low pressure over north-west India.",
  stage("space", GLOBE, props=[globe(rings=("cancer",), ring_draw=(0.0, 0.2), marker_at=0.1)],
        texts=[T("HOT LAND", (0, -2.0, -0.5), 0.12, SAFFRON, pop=0.3), T("= LOW PRESSURE", (0, -2.0, -0.7), 0.1, SAFFRON, pop=0.6)]))
S("That low pressure helps pull in moist winds from the ocean. The south-west monsoon.",
  stage("space", cam((0, -5.2, 0.4), (0, -4.6, 0.3), (0, 0, -0.3)), props=[globe(rings=("cancer",), ring_draw=(0.0, 0.2), spin=(-15, 10))],
        texts=[T("SOUTH-WEST", (0, -2.0, -0.5), 0.12, (0.55, 0.85, 1.0), pop=0.55), T("MONSOON", (0, -2.0, -0.7), 0.14, (0.55, 0.85, 1.0), pop=0.6)]))
S("For prelims, remember: twenty-three and a half degrees, eight states, and the twenty-first of June.",
  stage("lab", CLASS, cast=[who(TEACHER, at=(-1.15, 0.2, 0), turn=20, pose=STAND)],
        props=[P("blackboard", (0.35, 0.6, 0), args={"lines": ["23.5° N", "8 states", "21 June"]})]))

write(HERE, {
    "slug": "tropic-of-cancer-india",
    "title": "The Invisible Line That Controls India's Seasons | UPSC Geography",
    "description": "The Tropic of Cancer (23.5°N) crosses 8 Indian states and shapes India's summer and monsoon. "
                   "UPSC GS-1 Geography. #upsc #geography #shorts",
    "music_mood": "wonder",
    "render": {"width": 720, "height": 1280, "samples": 8, "fps": 24},
    "tags": ["upsc", "upsc geography", "tropic of cancer", "gs1", "monsoon", "ncert geography", "shorts"],
    "sources": ["NCERT Class 9 Contemporary India I, Ch. 1 and Ch. 4",
                "NCERT Class 11 India: Physical Environment, Ch. 4"],
}, S.shots)

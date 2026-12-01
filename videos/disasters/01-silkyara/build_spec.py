"""Disaster Short #1: 41 Men Trapped in a Himalayan Tunnel for 17 Days (Silkyara, Uttarakhand, 2023).

  python build_spec.py      # writes short.json
  PYTHONPATH=shorts3d:docforge SHORTS3D_BLENDER_PYTHON=~/blender-venv/bin/python \
      docforge/.venv/bin/python -m shorts3d.make_short videos/disasters/01-silkyara/short.json [--preview]
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common_disaster import ENGINEER, RESCUER, WORKER, P, ShotList, cam, stage, who, write  # noqa: E402

DARK = {}
SECTION_ENV = {"horizon": [0.03, 0.06, 0.1], "zenith": [0.0, 0.0, 0.01], "floor": [0.01, 0.01, 0.015], "light_scale": 0.55,
               "focus": [-2.5, 0, 1.0], "key": [1.0, 0.95, 0.88], "rim": [0.85, 0.92, 1.0], "fill": [0.8, 0.8, 0.85]}
VALLEY = {"horizon": [0.92, 0.8, 0.62], "zenith": [0.15, 0.35, 0.75]}
SEC = lambda **a: P("section", args=a)  # noqa: E731
FRONT = lambda x0=-3.0: cam((x0, -6.2, 0.75), (x0 + 0.15, -5.7, 0.7), (x0, 0, 0.75), lens=35)  # noqa: E731


def bore(y, length=45, **a):
    """The tunnel, starting at world y."""
    return P("tunnel", (0, y, 0), args={"length": length, **a})


S = ShotList()
S("Forty-one men were trapped inside a Himalayan mountain for seventeen days.",
  stage("dark", cam((0.6, -5.0, 1.75), (0.4, -3.6, 1.7), (0, 6, 2.1), lens=26),
        cast=[who(WORKER, at=(-0.6, 0.6, 0), turn=180), who(ENGINEER, at=(0.9, 1.4, 0), turn=175)],
        props=[bore(-20, rubble_y=28), P("workers", (0, 1.6, 0), rot=(0, 0, 180), args={"n": 9, "area": [6.5, 2.5]})]),
  label="41 workers · 17 days")
S("The Silkyara tunnel, in Uttarakhand, India.",
  stage("valley", cam((-55, -150, 42), (-26, -70, 16), (0, 60, 40), target_to=(0, 0, 8), lens=26),
        props=[P("mountains")], env_opts=VALLEY),
  label="Silkyara tunnel · 4.5 km")
S("Diwali morning, twenty twenty-three. The night shift is still inside.",
  stage("dark", cam((0.25, -2.9, 0.45), (0.15, -2.4, 0.4), (0, -0.4, 0.15), lens=40, ) | {"dof": 2.0},
        props=[bore(-6, length=50), P("diyas", (0, -1.4, 0), scale=1.4),
               P("workers", (0, 9, 0), args={"n": 7, "area": [6, 4], "sway": 4})]),
  label="12 Nov 2023 · Diwali")
S("At five thirty a.m., about two hundred metres in, the roof caves in.",
  stage("dark", cam((1.5, -4.2, 1.6), (1.2, -3.0, 1.6), (0, 10, 3.0), lens=24) | {"shake": [0.15, 0.8, 0.07]},
        props=[bore(-20, rubble_y=30, collapse=[0.15, 0.7], flicker=[0.12, 0.6], dust=[0.35, 1.0])]),
  label="~200 m from the entrance", sfx=[{"type": "crumble", "at": 0.12, "gain": 0.9}])
S("Sixty metres of rock and steel seal the tunnel shut.",
  stage("dark", cam((-2.6, -0.5, 1.1), (2.4, 0.3, 1.5), (0, 8, 2.4), lens=24), props=[bore(-20, rubble_y=30)]),
  label="60 m of debris", sfx=[{"type": "thud", "at": 0.05, "gain": 0.5}])
S("Forty-one workers are on the other side.",
  stage("dark", cam((0.2, -1.8, 1.6), (0.1, -0.9, 1.6), (0, 3, 1.5), lens=28),
        cast=[who(WORKER, at=(-0.3, 1.8, 0)), who(ENGINEER, at=(0.9, 2.9, 0), turn=-10)],
        props=[bore(-12, length=40, light_every=8), P("workers", (0, 6, 0), args={"n": 10, "area": [6.5, 4]})]),
  label="41 trapped")
S("They have two kilometres of tunnel, lights, water, and one thin pipe through the rubble.",
  stage("studio", cam((-1.0, -5.6, 0.7), (-1.4, -5.0, 0.65), (-1.2, 0, 0.7), lens=35),
        props=[SEC(collapse=[0.0, 0.01])], env_opts=SECTION_ENV),
  label="2 km of space")
S("Through it: oxygen, dry fruit and puffed rice.",
  stage("dark", cam((0.55, 0.4, 0.6), (0.45, 1.0, 0.55), (0, 2.8, 0.12), lens=32),
        props=[bore(-10, length=30, light_every=4, ducts=False), P("supply_pipe")]),
  label="Lifeline: one 4-inch pipe")
S("The Air Force flies in a giant American auger drill.",
  stage("dark", cam((3.6, -11.0, 2.7), (2.8, -9.0, 2.3), (0, -2, 0.9), lens=26),
        props=[bore(-14, length=34, rubble_y=24, rubble_len=12), P("auger", args={"rubble": False})]),
  label="American auger drill", sfx=[{"type": "drill", "at": 0.2, "gain": 0.45}])
S("It bores into the debris, pushing in wide steel pipes.",
  stage("dark", cam((1.7, -2.9, 1.35), (1.45, -2.6, 1.25), (0, -3.25, 0.85), lens=32),
        props=[bore(-14, length=34, rubble_y=24, rubble_len=12), P("auger", args={"rubble": False})]),
  label="800 mm steel pipes", sfx=[{"type": "drill", "at": 0.0, "gain": 0.55}])
S("Forty-seven metres in, it hits buried steel, and its blades break.",
  stage("dark", cam((2.7, -6.9, 1.8), (2.4, -6.2, 1.7), (0, -3.0, 0.9), lens=30) | {"shake": [0.4, 0.6, 0.03]},
        props=[bore(-14, length=34, rubble_y=24, rubble_len=12),
               P("auger", args={"stall": 0.4, "rubble": False})]),
  label="47 m · drill broken",
  sfx=[{"type": "drill", "at": 0.0, "gain": 0.55, "seconds": 1.4}, {"type": "zap", "at": 0.4, "gain": 0.5}])
S("Crews even start drilling straight down: eighty-six metres of rock.",
  stage("studio", cam((-2.3, -6.6, 1.6), (-2.3, -6.0, 1.7), (-2.3, 0, 1.4), lens=35),
        props=[SEC(pipe=[0.0, 0.01, 0.78], vdrill=[0.1, 0.9, 0.45])], env_opts=SECTION_ENV),
  label="Vertical drill · 86 m", sfx=[{"type": "drill", "at": 0.1, "gain": 0.3}])
S("So they call in the last resort: twelve rat-hole miners.",
  stage("valley", cam((3.0, -25, 2.0), (2.4, -21, 1.9), (0, -8, 2.6), lens=30),
        props=[P("mountains", args={"trees": 260}), P("workers", (0, -10, 0), args={"n": 12, "area": [7, 3]})],
        env_opts=VALLEY),
  label="12 rat-hole miners")
S("Their method is so dangerous, it's banned in coal mines.",
  stage("dark", cam((1.9, 0.9, 2.1), (1.6, 1.8, 1.8), (0, 5.6, 0.4), lens=28), props=[P("rathole")]),
  label="Banned in coal mines · 2014")
S("They crawl into the pipe and dig by hand.",
  stage("dark", cam((0.75, 4.2, 1.0), (0.6, 4.6, 0.95), (0, 6.7, 0.45), lens=30), props=[P("rathole")]),
  label="Dug by hand", sfx=[{"type": "clinks", "at": 0.0, "gain": 0.5}])
S("One man digs, one scoops, one hauls the rubble out.",
  stage("dark", cam((0.9, -1.6, 1.3), (0.8, -0.8, 1.2), (0, 3, 0.4), lens=28), props=[P("rathole")]),
  label="Dig · scoop · haul", sfx=[{"type": "clinks", "at": 0.0, "gain": 0.3}])
S("In about a day, they clear the last twelve metres.",
  stage("studio", FRONT(-3.0), props=[SEC(pipe=[0.0, 0.01, 0.8], hand=[0.1, 0.85, 0.8, 1.0])], env_opts=SECTION_ENV),
  label="The last 12 m")
S("November twenty-eighth: breakthrough.",
  stage("dark", cam((1.8, -3.2, 1.6), (1.4, -2.4, 1.6), (0.5, 5, 1.7), lens=26),
        props=[bore(-6, length=40, rubble_y=16),
               P("steel_pipe", (0.5, 9.8, 1.2), rot=(0, 0, 180), args={"length": 5},
                 anim=[[0.2, {"at": [0.5, 9.8, 1.2]}], [0.45, {"at": [0.5, 8.4, 1.2]}]]),
               P("workers", (0, 1.4, 0), rot=(0, 0, 180), args={"n": 8, "area": [6, 2.5], "cheer": 0.5})]),
  label="28 Nov · breakthrough", sfx=[{"type": "crumble", "at": 0.25, "gain": 0.5, "seconds": 1.2}])
S("One by one, all forty-one men are pulled out on wheeled stretchers.",
  stage("dark", cam((2.2, -2.6, 1.3), (1.9, -2.0, 1.2), (0, 2.5, 0.4), lens=28),
        cast=[who(RESCUER, at=(-1.2, 1.0, 0), turn=-60), who(RESCUER, at=(1.3, 0.2, 0), turn=70)],
        props=[bore(-10, length=40, rubble_y=20), P("steel_pipe", (0, 8.0, 0), rot=(0, 0, 180), args={"length": 5}),
               P("stretcher", args={"slide": [0.05, 0.85], "from_y": 5.0, "to_y": 0.6})]),
  label="41 of 41 out")
S("Seventeen days underground, and every single one came home.",
  stage("valley", cam((-6, -27, 3.2), (-4.5, -22, 2.8), (0, -10, 2.0), lens=30),
        props=[P("mountains", args={"trees": 260}), P("ambulances", (0, -15, 0)),
               P("workers", (0, -9.5, 0), args={"n": 10, "area": [7, 2.5], "cheer": 0.2}),
               P("diyas", (0, -7.2, 0), scale=2.2)], env_opts=VALLEY),
  label="0 deaths", sfx=[{"type": "siren", "at": 0.0, "gain": 0.25}])
S("A machine got them most of the way. Bare hands finished the job.",
  stage("studio", cam((-3.0, -6.2, 1.1), (-1.6, -11.5, 1.5), (-3.0, 0, 0.9), target_to=(-1.2, 0, 1.3), lens=35),
        props=[SEC(pipe=[0.0, 0.01, 0.8], hand=[0.0, 0.01, 0.8, 1.0])], env_opts=SECTION_ENV),
  label="47 m machine · 12 m by hand")

write(HERE, {
    "slug": "silkyara-tunnel-rescue",
    "title": "41 Men Trapped Inside a Mountain for 17 Days #shorts",
    "description": "A Himalayan tunnel collapsed on Diwali morning 2023. A giant American drill broke 47 m in. "
                   "Twelve rat-hole miners dug the last 12 m by hand, and all 41 workers walked free. "
                   "#shorts #india #uttarakhand #silkyara #rescue #engineering",
    "tags": ["silkyara tunnel", "uttarakhand tunnel rescue", "rat hole miners", "india", "tunnel collapse",
             "engineering disaster", "shorts"],
    "voice": {"engine": "kokoro", "kokoro_voice": "am_michael", "speed": 1.06,
              "pronunciations": {"Silkyara": "Silk-yaara", "Uttarakhand": "Uttara-khand", "a.m.": "A M"}},
    "sources": ["https://en.wikipedia.org/wiki/2023_Uttarakhand_tunnel_collapse",
                "https://www.bbc.com/news/world-asia-india-67550374",
                "https://www.thehindu.com/news/national/uttarakhand-tunnel-collapse-rescue/article67582364.ece"],
}, S.shots)

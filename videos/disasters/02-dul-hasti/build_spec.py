"""Disaster/engineering Short #2: the 24-year fight to build the Dul Hasti hydro project (Kishtwar, J&K).

  python build_spec.py      # writes short.json
  PYTHONPATH=shorts3d:docforge SHORTS3D_BLENDER_PYTHON=~/blender-venv/bin/python \
      docforge/.venv/bin/python -m shorts3d.make_short videos/disasters/02-dul-hasti/short.json [--preview]

Facts (see sources): foundation stone 1983, target 1988; turnkey contract to a French consortium in
1989, which abandoned the project in 1992 after insurgency and the 1991 abduction of a French engineer;
Jaiprakash Industries (with Statkraft Anlegg of Norway on the tunnel boring machine) restarted it in
1997; the 8.3 m Robbins TBM met a fault zone with ~60 m3/min of high-pressure water and a ~4,000 m3
inrush of pebbles, was stuck for months, and bored only ~2.9 km before drill-and-blast took over;
cost rose from ~Rs 160 crore to ~Rs 5,228 crore; completed March 2007, all three 130 MW units
running by 7 April 2007; dedicated to the nation by PM Manmohan Singh on 26 April 2008.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common_disaster import ENGINEER, WORKER, P, ShotList, T, cam, stage, who, write  # noqa: E402

SECTION_ENV = {"horizon": [0.03, 0.06, 0.1], "zenith": [0.0, 0.0, 0.01], "floor": [0.01, 0.01, 0.015], "light_scale": 0.55,
               "focus": [0, 0, 0.6], "key": [1.0, 0.95, 0.88], "rim": [0.85, 0.92, 1.0], "fill": [0.8, 0.8, 0.85]}
VALLEY = {"horizon": [0.92, 0.8, 0.62], "zenith": [0.15, 0.35, 0.75]}
NIGHT = {"world": [0.01, 0.015, 0.03]}
SEC = lambda **a: P("hydro_section", (0, 0, 1.4), args=a)  # noqa: E731
WHOLE = cam((0, -9.2, 2.05), (0, -8.7, 2.0), (0, 0, 2.05), lens=28)
RIGHT = cam((2.0, -4.0, 1.5), (2.2, -3.5, 1.4), (2.4, 0, 1.25), lens=30)
AERIAL = cam((-21, -280, 170), (-21, -230, 150), (0, 0, 30), lens=28)
NIGHT_CAM = cam((-14, -170, 45), (-10, -140, 42), (-5, 0, 45), lens=28)
TBM_SIDE = cam((-14, -13, 6.5), (-12.8, -11.5, 6.2), (0.5, -3.5, 4.0), lens=24)
FACE_CAM = cam((-1.2, -21, 4.0), (-1.0, -17.5, 3.9), (0, 0, 3.6), lens=26)

S = ShotList()
S("This power plant took almost twenty-five years to build, and it was nearly abandoned.",
  stage("valley", AERIAL, props=[P("gorge", args={"spill": [0.0, 0.05]})], env_opts=VALLEY),
  label="390 MW · 24 years to build", sfx=[{"type": "swell", "at": 0.0, "gain": 0.3}])
S("Dul Hasti, on the Chenab river, in Kishtwar, Jammu and Kashmir.",
  stage("valley", cam((-14, -175, 9), (-8, -120, 12), (0, 0, 40), lens=24), props=[P("gorge")], env_opts=VALLEY),
  label="Kishtwar · Chenab river")
S("The plan: dam the river, and send its water through a ten-kilometre tunnel inside the mountain.",
  stage("studio", WHOLE, props=[SEC(tunnel_full=True, flow=[0.25, 0.95])], env_opts=SECTION_ENV),
  label="~10 km head race tunnel")
S("At the far end, it falls onto three turbines and makes electricity.",
  stage("studio", RIGHT, props=[SEC(tunnel_full=True, flow=[0.0, 0.2], power=0.35)], env_opts=SECTION_ENV),
  label="3 turbines × 130 MW")
S("In 1983, the foundation stone is laid. The deadline: 1988.",
  stage("sky", cam((0.9, -3.8, 1.35), (0.45, -3.0, 1.25), (0, 0, 1.05), lens=40),
        cast=[who(ENGINEER, at=(-1.5, 0.1, 0), turn=20), who(WORKER, at=(1.5, 0.3, 0), turn=-25)],
        props=[P("foundation_stone", args={"reveal": [0.12, 0.4]})]),
  label="1983 · deadline 1988")
S("In 1989, a group of French companies wins the contract.",
  stage("dark", FACE_CAM, props=[P("drill_blast", args={"drill": [0.1, 0.9]})]),
  label="1989 · French consortium", sfx=[{"type": "drill", "at": 0.1, "gain": 0.35}])
S("But insurgency is sweeping through Kashmir.",
  stage("dark", NIGHT_CAM, props=[P("gorge", args={"night": True})], env_opts=NIGHT),
  label="Early 1990s · insurgency")
S("In 1991, a French engineer on the project is kidnapped.",
  stage("dark", cam((0.8, -3.0, 1.7), (0.6, -1.0, 1.7), (0, 12, 2.2), lens=26),
        props=[P("tunnel", (0, -8, 0), args={"length": 40, "flicker": [0.2, 0.95], "light_every": 7})]),
  label="1991 · engineer abducted")
S("The French firms walk away. For five years, the site goes silent.",
  stage("dark", NIGHT_CAM, props=[P("gorge", args={"night": True, "lights_off": 0.25})], env_opts=NIGHT),
  label="1992–1997 · work stops")
S("In 1997, Jaiprakash Industries takes over, with Norwegian tunnel experts.",
  stage("dark", cam((-12, -33, 7.5), (-11, -27, 6.8), (0, -9, 4.5), lens=24),
        props=[P("tbm", args={"spin": [0.35, 1.0]})]),
  label="1997 · Jaiprakash + Statkraft", sfx=[{"type": "drill", "at": 0.35, "gain": 0.3}])
S("Their tunnel boring machine is over eight metres wide.",
  stage("dark", cam((-5.5, 10.5, 5.5), (-4.5, 9.0, 5.2), (0, 0, 4.5), lens=24),
        props=[P("tbm", args={"spin": [0.0, 1.0], "face": False, "crew": False})],
        lights=[{"at": [-4, 9, 8], "target": [0, 0, 4.5], "energy": 3000, "size": 3}]),
  label="8.3 m boring machine", sfx=[{"type": "drill", "at": 0.0, "gain": 0.45}])
S("Deep inside, it hits a fault: shattered rock, full of water.",
  stage("studio", WHOLE, props=[SEC(dig=[0.05, 0.6, 0.0, 0.42], fault=0.6)], env_opts=SECTION_ENV),
  label="Fault zone", sfx=[{"type": "thud", "at": 0.6, "gain": 0.5}])
S("Water bursts in at sixty thousand litres a minute.",
  stage("dark", TBM_SIDE | {"shake": [0.1, 0.5, 0.05]},
        props=[P("tbm", args={"spin": [0.0, 1.0], "fault": True, "flood": [0.1, 0.8], "crew": False})]),
  label="60,000 L per minute", sfx=[{"type": "crumble", "at": 0.1, "gain": 0.6}])
S("Then, four thousand cubic metres of mud and pebbles pour in. The machine is stuck for months.",
  stage("dark", cam((-15, -15, 7), (-13.5, -13.5, 6.5), (0, -3, 3.2), lens=24),
        props=[P("tbm", args={"spin": [0.0, 1.0], "fault": True, "flood": [0.0, 0.02], "mud": [0.05, 0.55],
                              "stuck": 0.3, "crew": False})]),
  label="~4,000 m³ of mud · stuck", sfx=[{"type": "crumble", "at": 0.05, "gain": 0.8}])
S("So crews switch to the old way: drill, blast, clear, repeat.",
  stage("dark", FACE_CAM, props=[P("drill_blast", args={"drill": [0.0, 0.3], "blast": 0.6})]),
  label="Drill and blast", sfx=[{"type": "drill", "at": 0.0, "gain": 0.3, "seconds": 1.0},
                                {"type": "thud", "at": 0.6, "gain": 0.9}])
S("The bill explodes: from a hundred and sixty crore rupees to over five thousand crore.",
  stage("studio", cam((0.2, -10.5, 2.4), (0, -9.2, 3.0), (0, 0, 1.6), target_to=(0, 0, 3.0), lens=35),
        props=[P("coin_stacks", args={"values": [160, 5228], "grow": [0.3, 0.85]})],
        texts=[T("₹160 cr", (-0.8, -0.7, 0.55), size=0.32, pop=0.05), T("₹5,228 cr", (0.8, -0.7, 6.25), size=0.38, pop=0.85)],
        env_opts={"horizon": [0.05, 0.05, 0.07], "zenith": [0.0, 0.0, 0.01], "focus": [0, 0, 2.5], "light_scale": 0.8,
                  "key": [1.0, 0.92, 0.8], "rim": [1.0, 0.75, 0.4], "fill": [0.6, 0.6, 0.7]}),
  label="₹160 cr → ₹5,228 cr", sfx=[{"type": "chime", "at": 0.85, "gain": 0.4}])
S("In March 2007, the tunnel is finally finished.",
  stage("studio", WHOLE, props=[SEC(dig=[0.0, 0.55, 0.82, 1.0], flow=[0.6, 1.0])], env_opts=SECTION_ENV),
  label="March 2007")
S("Water rushes through the mountain, and all three turbines spin up.",
  stage("dark", cam((-23, -10, 9), (-19, -9, 8), (0, 2, 2.5), lens=22),
        props=[P("powerhouse", args={"spin": [0.05, 0.6], "power": 0.45})]),
  label="7 April 2007 · 390 MW online", sfx=[{"type": "rumble", "at": 0.1, "gain": 0.35}])
S("A year later, the Prime Minister dedicates it to the nation.",
  stage("valley", cam((-40, -240, 175), (-30, -200, 160), (0, 0, 35), lens=28),
        props=[P("gorge", args={"spill": [0.05, 0.4]})], env_opts=VALLEY),
  label="26 April 2008")
S("Insurgency, floods and mud. Nearly a quarter century later, the Chenab finally makes power.",
  stage("night", cam((-3.5, -9.5, 2.6), (-2.4, -8.2, 2.2), (1.0, 1.0, 1.3), lens=28),
        props=[P("houses", (0, 0, 0), scale=1.4, args={"on": [0.35, 0.95]}),
               P("pylons", (4.5, -4, 0), args={"current": [0.05, 0.4]})]),
  label="Light from the Chenab")

write(HERE, {
    "slug": "dul-hasti-power-project",
    "title": "The Power Plant That Took 24 Years to Build #shorts",
    "description": "Dul Hasti, on the Chenab in Kishtwar, J&K: started in 1983, abandoned by its French builders in "
                   "1992 amid insurgency, restarted in 1997, flooded by a fault zone that trapped its boring machine, "
                   "and finally switched on in 2007. #shorts #india #kashmir #hydropower #engineering",
    "tags": ["dul hasti", "dulhasti power project", "kishtwar", "chenab river", "nhpc", "hydropower", "india",
             "engineering", "tunnel boring machine", "shorts"],
    "voice": {"engine": "kokoro", "kokoro_voice": "am_michael", "speed": 1.06,
              "pronunciations": {"Dul Hasti": "Dull Husty", "Chenab": "Chen-aab", "Kishtwar": "Kisht-waar",
                                 "Jaiprakash": "Jai-prakaash", "1983": "nineteen eighty-three",
                                 "1988": "nineteen eighty-eight", "1989": "nineteen eighty-nine",
                                 "1991": "nineteen ninety-one", "1997": "nineteen ninety-seven",
                                 "2007": "two thousand seven"}},
    "sources": ["https://en.wikipedia.org/wiki/Dul_Hasti_Hydroelectric_Plant",
                "https://www.tribuneindia.com/2004/20040207/j&k.htm",
                "http://www.jammu-kashmir.com/archives/archives2007/kashmir20070508a.html",
                "https://www.oneindia.com/2008/04/26/pm-dedicates-390-mw-dul-hasti-power-project-to-nation-1209204316.html",
                "https://www.waterpowermagazine.com/analysis/engineering-himalayan-headrace-tunnels-with-tbms/",
                "https://tunnel.no/wp-content/uploads/sites/3/2020/04/Publication-11.pdf"],
}, S.shots)

"""Disaster/engineering Short #3: every big hydro project on the Chenab, and what they do to the river.

  python build_spec.py      # writes short.json
  PYTHONPATH=shorts3d:docforge SHORTS3D_BLENDER_PYTHON=~/blender-venv/bin/python \
      docforge/.venv/bin/python -m shorts3d.make_short videos/disasters/03-chenab-dams/short.json [--preview]

Facts (see sources): the Chenab rises in Lahaul (Himachal Pradesh) as the Chandra and Bhaga and flows
through J&K into Pakistan. Operating: Salal 690 MW (1987), Baglihar 900 MW (2008/2015), Dul Hasti
390 MW (2007) = 1,980 MW. Under construction: Pakal Dul 1,000 MW (Marusudar), Kiru 624 MW, Kwar 540 MW,
Ratle 850 MW = 3,014 MW. Sawalkote 1,856 MW got environmental clearance in 2025 after the Indus Waters
Treaty was put in abeyance; it diverts 847 ha of forest and needs >2.2 lakh trees felled. Salal and
Baglihar were flushed in May 2025, leaving the bed downstream nearly dry. SANDRP: Salal, Baglihar and
Dul Hasti already block mahseer migration; in Aug 2025 the Chenab crossed its highest flood level near
Ratle and muck dumped by the Ratle project worsened it; the Chasoti (Kishtwar) cloudburst of 14 Aug 2025
killed dozens; there is no credible cumulative impact study of the basin. Lahaul groups protest
further projects on the Chandrabhaga.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common_disaster import P, ShotList, T, cam, stage, write  # noqa: E402

SECTION_ENV = {"horizon": [0.03, 0.06, 0.1], "zenith": [0.0, 0.0, 0.01], "floor": [0.01, 0.01, 0.015], "light_scale": 0.55,
               "focus": [0, 0, 0.9], "key": [1.0, 0.95, 0.88], "rim": [0.85, 0.92, 1.0], "fill": [0.8, 0.8, 0.85]}
VALLEY = {"horizon": [0.92, 0.8, 0.62], "zenith": [0.15, 0.35, 0.75]}
STORM = {"horizon": [0.35, 0.38, 0.42], "zenith": [0.12, 0.14, 0.18]}
MAPWORLD = {"world": [0.02, 0.025, 0.04]}

OP = [{"name": "Salal", "mw": 690, "status": "op", "u": 0.79, "side": 1},
      {"name": "Dul Hasti", "mw": 390, "status": "op", "u": 0.40, "side": 1},
      {"name": "Baglihar", "mw": 900, "status": "op", "u": 0.58, "side": 1}]
UC = [{"name": "Kiru", "mw": 624, "status": "uc", "u": 0.20, "side": 1},
      {"name": "Kwar", "mw": 540, "status": "uc", "u": 0.27, "side": -1},
      {"name": "Pakal Dul", "mw": 1000, "status": "uc", "u": 0.45, "side": -1, "trib": True},
      {"name": "Ratle", "mw": 850, "status": "uc", "u": 0.47, "side": -1}]
PLAN = [{"name": "Sawalkote", "mw": 1856, "status": "plan", "u": 0.67, "side": -1}]


def at(dams, t0, step=0.0):
    return [d | {"pop": t0 + step * i} for i, d in enumerate(dams)]


ALL0 = at(OP + UC + PLAN, 0.0)
MAP = lambda **a: P("river_map", args=a)  # noqa: E731
MAP_WIDE = cam((0, -10.8, 12.2), (0, -10.0, 11.4), (0, -0.3, 0), lens=30)
MAP_UP = cam((0, -9.0, 10.0), (0, -10.8, 12.2), (0, -0.3, 0), lens=30)
FISH_CAM = cam((-1.0, -6.0, 0.3), (0.0, -5.6, 0.35), (0.8, 0.6, 0.2), lens=28)
MUCK_CAM = cam((1.0, -19, 11), (0.0, -16, 10), (-6, 0, 2.5), lens=26)

S = ShotList()
S("One Himalayan river is being turned into a staircase of dams.",
  stage("dark", MAP_WIDE, props=[MAP(dams=at(OP + UC + PLAN, 0.12, 0.07))], env_opts=MAPWORLD),
  label="Chenab river · 8 big dams", sfx=[{"type": "swell", "at": 0.0, "gain": 0.3}])
S("The Chenab rises in Lahaul, in Himachal Pradesh, and cuts through Jammu and Kashmir into Pakistan.",
  stage("dark", cam((1.2, 1.0, 10.0), (-1.0, -10.5, 10.0), (1.3, 5.8, 0), target_to=(-1.2, -5.6, 0), lens=30),
        props=[MAP(draw=[0.0, 0.85])], env_opts=MAPWORLD),
  label="Lahaul → J&K → Pakistan")
S("Salal came first, in 1987. Then Dul Hasti, and Baglihar.",
  stage("dark", cam((-0.2, -7.4, 10.0), (-0.2, -6.8, 9.4), (-0.2, -1.4, 0), lens=30),
        props=[MAP(dams=[OP[0] | {"pop": 0.1}, OP[1] | {"pop": 0.5}, OP[2] | {"pop": 0.72}])], env_opts=MAPWORLD),
  label="Running: 1,980 MW", sfx=[{"type": "pop", "at": 0.1, "gain": 0.4}, {"type": "pop", "at": 0.5, "gain": 0.4},
                                  {"type": "pop", "at": 0.72, "gain": 0.4}])
S("Four more are being built right now: Kiru, Kwar, Pakal Dul and Ratle.",
  stage("dark", cam((0.8, -2.2, 9.5), (0.8, -1.8, 9.0), (0.9, 2.5, 0), lens=30),
        props=[MAP(dams=at(OP, 0.0) + at(UC, 0.35, 0.12))], env_opts=MAPWORLD),
  label="Being built: 3,014 MW", sfx=[{"type": "pop", "at": 0.35 + 0.12 * i, "gain": 0.35} for i in range(4)])
S("And in 2025, the biggest of all, Sawalkote, was cleared.",
  stage("dark", cam((-0.2, -6.8, 6.5), (-0.4, -6.0, 5.2), (-0.7, -2.4, 0.6), lens=30),
        props=[MAP(dams=at(OP + UC, 0.0) + at(PLAN, 0.45))], env_opts=MAPWORLD),
  label="Sawalkote · 1,856 MW", sfx=[{"type": "chime", "at": 0.45, "gain": 0.4}])
S("Together: nearly seven thousand megawatts of clean power, with no coal smoke.",
  stage("studio", cam((0.9, -7.6, 1.9), (0.8, -6.8, 2.0), (0.9, 0, 1.7), lens=35),
        props=[P("mw_bars", args={"grow": [[0.05, 0.25], [0.25, 0.45], [0.45, 0.62]]})],
        texts=[T("RUNNING 1,980", (1.55, -0.4, 0.42), size=0.21, color=(0.3, 0.95, 0.5), pop=0.2),
               T("BEING BUILT 3,014", (1.7, -0.4, 1.5), size=0.21, color=(1.0, 0.6, 0.15), pop=0.42),
               T("CLEARED 1,856", (1.55, -0.4, 2.55), size=0.21, color=(1.0, 0.3, 0.25), pop=0.6),
               T("6,850 MW", (0, -0.4, 3.35), size=0.42, pop=0.72)],
        env_opts=SECTION_ENV | {"focus": [0, 0, 1.6]}),
  label="~6,850 MW in total", sfx=[{"type": "chime", "at": 0.72, "gain": 0.4}])
S("But what does all this do to the river?",
  stage("valley", cam((-21, -280, 170), (-21, -240, 150), (0, 0, 30), lens=28), props=[P("gorge", args={"camp": False})],
        env_opts=VALLEY),
  label="The other side", sfx=[{"type": "swell", "at": 0.0, "gain": 0.25}])
S("Each dam turns a wild river into a still lake, and below it, the riverbed can run thin.",
  stage("valley", cam((-14, -175, 22), (-10, -140, 20), (0, -20, 30), lens=24),
        props=[P("gorge", args={"camp": False, "dry": [0.4, 0.9]})], env_opts=VALLEY),
  label="Lakes above · thin rivers below")
S("Fish like the golden mahseer swim upstream to breed. Salal, Baglihar and Dul Hasti block their way.",
  stage("dark", FISH_CAM, props=[P("fish_run", args={"block": 0.6})], env_opts={"world": [0.01, 0.05, 0.08]}),
  label="Mahseer: route blocked", sfx=[{"type": "thud", "at": 0.6, "gain": 0.35}])
S("Dams also trap silt. Behind Salal, it has filled much of the reservoir.",
  stage("studio", cam((-0.1, -7.2, 2.1), (-0.1, -6.7, 2.0), (-0.1, 0, 1.9), lens=28),
        props=[P("silt_section", (0, 0, 0.9), args={"fill": [0.1, 0.85]})], env_opts=SECTION_ENV),
  label="Silt piles up behind dams")
S("In May 2025, Salal and Baglihar were flushed. Mud poured downstream, and the river below ran nearly dry.",
  stage("valley", cam((-40, -240, 120), (-32, -205, 110), (0, -20, 30), lens=28),
        props=[P("gorge", args={"camp": False, "spill": [0.05, 0.4], "muddy": True})], env_opts=VALLEY),
  label="May 2025 · dams flushed", sfx=[{"type": "rumble", "at": 0.05, "gain": 0.4}])
S("Building dams means blasting tunnels. The broken rock, called muck, often ends up on the riverbank.",
  stage("valley", MUCK_CAM, props=[P("muck_dump", args={"dump": [0.15, 0.8]})], env_opts=VALLEY),
  label="Tunnel muck in the river", sfx=[{"type": "crumble", "at": 0.35, "gain": 0.6}])
S("In August 2025, the Chenab hit record flood levels, and activists said dumped muck made it worse.",
  stage("valley", MUCK_CAM | {"shake": [0.3, 0.6, 0.03]},
        props=[P("muck_dump", args={"dump": [0.0, 0.02], "truck": False, "flood": [0.1, 0.85], "rain": True})],
        env_opts=STORM),
  label="Aug 2025 · record flood", sfx=[{"type": "thunder", "at": 0.08, "gain": 0.6}])
S("That same month, a cloudburst at Chasoti in Kishtwar killed dozens. The valley is fragile.",
  stage("valley", cam((-14, -175, 22), (-10, -150, 24), (0, 0, 40), lens=24),
        props=[P("gorge", args={"dam": False, "reservoir": False, "rain": True, "muddy": True})], env_opts=STORM),
  label="Chasoti cloudburst · Aug 2025", sfx=[{"type": "thunder", "at": 0.15, "gain": 0.7}])
S("Sawalkote alone will need more than two lakh trees cut.",
  stage("valley", cam((-16, -18, 11), (-13, -15, 10), (0, 10, 2), lens=26),
        props=[P("forest", args={"fell": [0.1, 0.85]})], env_opts=VALLEY),
  label="2.2 lakh trees · 847 ha forest", sfx=[{"type": "crumble", "at": 0.2, "gain": 0.3}])
S("And critics say no one has fully studied what all these dams do together.",
  stage("dark", cam((2.5, -10.0, 9.0), (3.5, -11.5, 12.0), (0, -0.5, 0), lens=30),
        props=[MAP(dams=ALL0)], env_opts=MAPWORLD),
  label="No basin-wide impact study")
S("Upstream in Lahaul, villagers are protesting plans for even more.",
  stage("sky", cam((1.2, -8.0, 2.4), (0.8, -7.0, 2.3), (0, 0, 1.6), lens=30),
        props=[P("protest", args={"raise_at": 0.1})],
        env_opts={"sky": {"horizon": [0.85, 0.88, 0.95], "zenith": [0.2, 0.4, 0.8]}, "floor": [0.3, 0.27, 0.2]}),
  label="Lahaul says no")
S("Clean power, or a river with no river left?",
  stage("dark", MAP_UP, props=[MAP(dams=ALL0)], env_opts=MAPWORLD),
  label="The Chenab's choice")

write(HERE, {
    "slug": "chenab-dams-environment",
    "title": "One River, 8 Big Dams: What's Happening to the Chenab #shorts",
    "description": "Salal, Dul Hasti, Baglihar, Kiru, Kwar, Pakal Dul, Ratle and Sawalkote: nearly 7,000 MW of "
                   "hydropower on one Himalayan river. Here's what it costs the Chenab: blocked fish, silted "
                   "reservoirs, muck in the river, felled forests and a fragile valley. "
                   "#shorts #india #kashmir #chenab #environment #hydropower",
    "tags": ["chenab river", "chenab dams", "salal", "baglihar", "dul hasti", "ratle", "pakal dul", "kiru", "kwar",
             "sawalkote", "kishtwar", "lahaul", "hydropower", "environment", "india", "shorts"],
    "voice": {"engine": "kokoro", "kokoro_voice": "am_michael", "speed": 1.06,
              "pronunciations": {"Dul Hasti": "Dull Husty", "Pakal Dul": "Puckle Dull", "Chenab": "Chen-aab",
                                 "Kishtwar": "Kisht-waar", "Lahaul": "Lah-haul", "Salal": "Sa-laal",
                                 "Baglihar": "Bug-lee-har", "Kiru": "Kee-roo", "Kwar": "Kwaar", "Ratle": "Rut-lay",
                                 "Sawalkote": "Saa-wal-kote", "Chasoti": "Chuh-so-tee", "mahseer": "mah-seer",
                                 "1987": "nineteen eighty-seven", "2025": "twenty twenty-five"}},
    "sources": ["https://sandrp.in/wp-content/uploads/2018/03/dams_on_chenab_how_many_are_too_many_dec2012.pdf",
                "https://sandrp.in/2025/08/27/aug-2025-chenab-tawi-and-tributaries-cross-highest-flood-levels-muck-dumping-worsens-the-impacts/",
                "https://sandrp.in/2025/08/15/devastation-at-chasoti-underlining-the-vulnerability-of-chenab-basin-again/",
                "https://www.businesstoday.in/india/story/india-flushes-salal-baglihar-dams-in-kashmir-what-this-means-and-how-it-hits-pakistans-indus-lifeline-474683-2025-05-05",
                "https://www.tribuneindia.com/news/j-k/near-dry-chenab-riverbed-along-pak-border-stuns-jammu-residents",
                "https://www.tribuneindia.com/news/j-k/after-iwt-suspension-centre-clears-strategic-jk-sawalkot-project",
                "https://organiser.org/2025/10/11/320440/bharat/1856-mw-sawalakote-hydropower-project-on-chenab-gets-fresh-environmental-clearance-dam-building-process-gets-hastened/amp/",
                "https://www.downtoearth.org.in/governance/mass-protest-in-himachal-pradeshs-lahaul-spiti-against-proposed-hydropower-projects-in-chenab-valley",
                "https://thediplomat.com/2022/10/indias-grand-plan-for-kashmir-dams/",
                "https://en.wikipedia.org/wiki/Pakal_Dul_Dam", "https://en.wikipedia.org/wiki/Kiru_Hydroelectric_Project",
                "https://en.wikipedia.org/wiki/Kwar_Hydroelectric_Project", "https://en.wikipedia.org/wiki/Baglihar_Dam"],
}, S.shots)

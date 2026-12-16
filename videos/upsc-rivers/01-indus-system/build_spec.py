"""UPSC rivers Short #1: the Indus river system, its tributaries and the dams on them.

  python build_spec.py      # writes short.json
  PYTHONPATH=shorts3d:docforge SHORTS3D_BLENDER_PYTHON=~/blender-venv/bin/python \
      docforge/.venv/bin/python -m shorts3d.make_short videos/upsc-rivers/01-indus-system/short.json [--preview]

Facts (NCERT Class XI 'India: Physical Environment' ch. 3 and the sources below): the Indus rises in
Tibet near Lake Mansarovar (Bokhar Chu glacier), runs NW through Ladakh, is joined by the Zanskar (left)
and the Shyok, Gilgit and Kabul (right), turns south through Pakistan and reaches the Arabian Sea near
Karachi; ~2,880 km long. Jhelum: Verinag spring, Srinagar, Wular Lake; Uri (480 MW) and Kishanganga
(330 MW, on the Kishanganga/Neelum). Chenab: Chandra + Bhaga at Tandi (HP), largest tributary of the
Indus; Salal 690, Baglihar 900, Dul Hasti 390 MW; Ratle, Pakal Dul, Kiru, Kwar under construction.
Ravi: Kullu hills, Chamba valley; Ranjit Sagar (Thein) dam on the Punjab-J&K border. Beas: Beas Kund near
Rohtang Pass, entirely in India; Pong dam (Maharana Pratap Sagar). Sutlej: Rakas Tal (Langchen Khambab),
enters India at Shipki La; Nathpa Jhakri 1,500 MW; Bhakra (Gobind Sagar). Beas meets Sutlej at Harike,
where the Indira Gandhi Canal begins. The five rivers join as the Panjnad, which meets the Indus a little
above Mithankot. Indus Waters Treaty 1960: eastern rivers (Ravi, Beas, Sutlej) to India, western
(Indus, Jhelum, Chenab) to Pakistan; India placed it in abeyance on 23 April 2025 after the Pahalgam attack.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "disasters"))
from common_disaster import P, ShotList, cam, stage, write  # noqa: E402

MAPWORLD = {"world": [0.02, 0.025, 0.04]}
EAST, WEST = (0.3, 1.0, 0.45), (1.0, 0.6, 0.15)


def look(cx, cy, d, push=0.08, lens=30, to=None, steep=0.78):
    """Camera looking down at (cx, cy) from distance d, slowly pushing in (or panning to `to`)."""
    tx, ty = to or (cx, cy)
    d = d * 1.3 if d < 10 else d
    k = 1 - push
    return cam((cx, cy - steep * d, 0.95 * d), (tx, ty - steep * d * k, 0.95 * d * k), (cx, cy, 0),
               target_to=(tx, ty, 0), lens=lens)


def MAP(**a):
    return P("basin_map", args=a)


LIFT = {"Baglihar": 0.6, "Nathpa Jhakri": 0.55, "Kishanganga": 0.35}


def dams(*names, t0=0.0, step=0.0, side=None):
    side = side or {}
    return [{"name": n, "pop": t0 + step * i, "side": side.get(n, 1), "lift": LIFT.get(n, 0.0)}
            for i, n in enumerate(names)]


def pops(t0, step, n, gain=0.35):
    return [{"type": "pop", "at": t0 + step * i, "gain": gain} for i in range(n)]


INDIA_DAMS = ("Nimoo Bazgo", "Kishanganga", "Uri", "Dul Hasti", "Baglihar", "Salal", "Ranjit Sagar", "Pong",
              "Nathpa Jhakri", "Bhakra")
SIDES = {"Uri": -1, "Kishanganga": 1, "Salal": -1, "Baglihar": -1, "Dul Hasti": 1, "Ranjit Sagar": -1, "Pong": -1,
         "Bhakra": -1, "Nathpa Jhakri": -1, "Nimoo Bazgo": -1}
ALL_DAMS = dams(*INDIA_DAMS, side=SIDES)
RL_ALL = [{"name": "Indus", "at": (79.6, 33.3)}, {"name": "Jhelum", "at": (73.0, 32.6)},
          {"name": "Chenab", "at": (73.3, 31.2)}, {"name": "Ravi", "at": (74.0, 31.95)},
          {"name": "Beas", "at": (76.4, 32.15)}, {"name": "Sutlej", "at": (74.0, 30.25)}]
WIDE = look(0.9, 1.4, 13.0, push=0.06, steep=0.42)
WIDE_T = look(0.6, 1.2, 12.5, push=0.04, steep=0.42)

S = ShotList()
S("The Indus river system, in about ninety seconds: six rivers, and the dams India has built on them.",
  stage("dark", WIDE, props=[MAP(dams=dams(*INDIA_DAMS, t0=0.25, step=0.05, side=SIDES), river_labels=RL_ALL)],
        env_opts=MAPWORLD),
  label="UPSC · Indus River System", sfx=[{"type": "swell", "at": 0.0, "gain": 0.3}] + pops(0.25, 0.05, 10, 0.2))
S("The Indus rises in Tibet, near Lake Mansarovar.",
  stage("dark", look(6.6, 1.4, 6.0, to=(5.6, 2.4)),
        props=[MAP(show=["Indus"], draw={"Indus": [0.1, 1.6]}, flow=False, places=True,
                   pools=[{"at": (81.45, 30.65), "r": 0.25}],
                   river_labels=[{"name": "Indus", "at": (80.3, 32.6), "pop": 0.3}],
                   notes=[{"text": "MANSAROVAR", "at": (6.9, -0.1, 0.9), "size": 0.3, "pop": 0.15,
                           "color": (0.6, 0.9, 1.0)}])],
        env_opts=MAPWORLD),
  label="Origin: Tibet, near Mansarovar")
S("It flows northwest through Ladakh. The Zanskar joins from the left; the Shyok, Gilgit and Kabul from the right.",
  stage("dark", look(2.6, 5.6, 7.6, to=(-0.2, 6.0)),
        props=[MAP(show=["Indus", "Zanskar", "Shyok", "Gilgit", "Kabul"],
                   draw={"Zanskar": [0.12, 0.3], "Shyok": [0.4, 0.58], "Gilgit": [0.6, 0.75], "Kabul": [0.74, 0.9]},
                   river_labels=[{"name": "Zanskar", "text": "ZANSKAR (L)", "at": (76.6, 33.6), "pop": 0.15},
                                 {"name": "Shyok", "text": "SHYOK (R)", "at": (77.0, 35.4), "pop": 0.45},
                                 {"name": "Gilgit", "text": "GILGIT (R)", "at": (73.6, 36.55), "pop": 0.62},
                                 {"name": "Kabul", "text": "KABUL (R)", "at": (70.9, 34.9), "pop": 0.78}])],
        env_opts=MAPWORLD),
  label="Left: Zanskar · Right: Shyok, Gilgit, Kabul")
S("Then it turns south through Pakistan, and reaches the Arabian Sea near Karachi. About two thousand eight "
  "hundred and eighty kilometres in all.",
  stage("dark", look(-1.6, 4.0, 8.5, push=0.0, to=(-3.6, -3.8)),
        props=[MAP(focus=["Indus"], notes=[{"text": "KARACHI", "at": (-5.0, -5.9, 0.6), "size": 0.32, "pop": 0.55}])],
        env_opts=MAPWORLD),
  label="Length ≈ 2,880 km")
S("In Ladakh, India's Nimoo Bazgo project sits on the Indus itself.",
  stage("dark", look(2.4, 5.3, 5.0),
        props=[MAP(focus=["Indus"], dams=dams("Nimoo Bazgo", t0=0.25))], env_opts=MAPWORLD),
  label="Nimoo Bazgo · Indus", sfx=pops(0.25, 0, 1))
S("The Jhelum rises at Verinag spring, and flows through Srinagar into Wular Lake.",
  stage("dark", look(0.2, 5.0, 5.0),
        props=[MAP(focus=["Jhelum", "Kishanganga"], draw={"Jhelum": [0.05, 0.95]},
                   pools=[{"at": (74.6, 34.36), "r": 0.2}],
                   river_labels=[{"name": "Jhelum", "at": (73.9, 33.55), "pop": 0.05}],
                   notes=[{"text": "VERINAG", "at": (1.3, 4.15, 0.6), "size": 0.24, "pop": 0.12},
                          {"text": "SRINAGAR", "at": (0.8, 5.0, 0.6), "size": 0.24, "pop": 0.45},
                          {"text": "WULAR", "at": (-0.1, 6.15, 0.6), "size": 0.24, "pop": 0.7}])],
        env_opts=MAPWORLD),
  label="Jhelum: Verinag → Wular Lake")
S("On it and its tributary, the Kishanganga, stand the Uri and Kishanganga projects.",
  stage("dark", look(0.3, 5.5, 5.4),
        props=[MAP(focus=["Jhelum", "Kishanganga"], pools=[{"at": (74.6, 34.36), "r": 0.2}],
                   dams=dams("Uri", "Kishanganga", t0=0.3, step=0.3, side=SIDES))], env_opts=MAPWORLD),
  label="Uri · Kishanganga", sfx=pops(0.3, 0.3, 2))
S("The Chenab begins at Tandi in Himachal, where the Chandra and Bhaga meet. It is the Indus's largest tributary.",
  stage("dark", look(2.1, 3.5, 5.6, to=(1.5, 3.5)),
        props=[MAP(focus=["Chenab", "Chandra", "Bhaga"],
                   draw={"Chandra": [0.02, 0.2], "Bhaga": [0.02, 0.2], "Chenab": [0.22, 0.85]},
                   river_labels=[{"name": "Chandra", "at": (76.8, 32.2), "pop": 0.05},
                                 {"name": "Bhaga", "at": (77.6, 33.1), "pop": 0.08},
                                 {"name": "Chenab", "at": (75.9, 33.75), "pop": 0.4}],
                   notes=[{"text": "TANDI", "at": (2.55, 3.45, 0.9), "size": 0.24, "pop": 0.2}])],
        env_opts=MAPWORLD),
  label="Chandra + Bhaga = Chenab")
S("Salal, Baglihar and Dul Hasti run on it, and four more are being built.",
  stage("dark", look(1.2, 4.1, 5.0),
        props=[MAP(focus=["Chenab", "Chandra", "Bhaga"],
                   dams=[d | {"pop": t} for d, t in zip(dams("Salal", "Baglihar", "Dul Hasti", side=SIDES),
                                                         (0.1, 0.3, 0.5))],
                   notes=[{"text": "+4 BEING BUILT", "at": (2.3, 4.9, 1.6), "size": 0.3, "pop": 0.72,
                           "color": (1.0, 0.6, 0.15)}])],
        env_opts=MAPWORLD),
  label="Salal · Baglihar · Dul Hasti", sfx=pops(0.1, 0.2, 3) + [{"type": "chime", "at": 0.72, "gain": 0.3}])
S("The Ravi flows through the Chamba valley. The Ranjit Sagar dam stands where Punjab meets Jammu and Kashmir.",
  stage("dark", look(1.1, 2.4, 4.6),
        props=[MAP(focus=["Ravi"], draw={"Ravi": [0.02, 0.6]}, dams=dams("Ranjit Sagar", t0=0.6, side=SIDES),
                   river_labels=[{"name": "Ravi", "at": (76.75, 32.05), "pop": 0.05}],
                   notes=[{"text": "CHAMBA", "at": (1.6, 3.15, 0.6), "size": 0.22, "pop": 0.25}])],
        env_opts=MAPWORLD),
  label="Ravi · Ranjit Sagar (Thein) dam", sfx=pops(0.6, 0, 1))
S("The Beas rises near Rohtang Pass, and flows only through India. The Pong dam holds it back.",
  stage("dark", look(1.7, 1.9, 4.6),
        props=[MAP(focus=["Beas"], draw={"Beas": [0.02, 0.6]}, dams=dams("Pong", t0=0.66, side=SIDES),
                   river_labels=[{"name": "Beas", "at": (76.65, 31.5), "pop": 0.05}],
                   notes=[{"text": "ROHTANG", "at": (2.75, 3.0, 0.6), "size": 0.22, "pop": 0.12}])],
        env_opts=MAPWORLD),
  label="Beas · Pong dam", sfx=pops(0.66, 0, 1))
S("The Sutlej rises at Rakas Tal in Tibet, and enters India through Shipki La.",
  stage("dark", look(6.0, 0.9, 5.6, push=0.0, to=(3.6, 1.4)),
        props=[MAP(focus=["Sutlej"], draw={"Sutlej": [0.02, 1.4]}, pools=[{"at": (81.2, 30.65), "r": 0.2}],
                   river_labels=[{"name": "Sutlej", "at": (80.0, 31.75), "pop": 0.05}],
                   notes=[{"text": "RAKAS TAL", "at": (6.5, -0.15, 0.6), "size": 0.26, "pop": 0.1},
                          {"text": "SHIPKI LA", "at": (4.2, 2.55, 0.9), "size": 0.26, "pop": 0.6,
                           "color": (1.0, 0.85, 0.35)}])],
        env_opts=MAPWORLD),
  label="Sutlej: Rakas Tal → Shipki La")
S("It powers Nathpa Jhakri, and Bhakra, one of India's tallest dams, with Gobind Sagar lake behind it.",
  stage("dark", look(2.7, 1.5, 5.2),
        props=[MAP(focus=["Sutlej"], dams=dams("Nathpa Jhakri", "Bhakra", t0=0.15, step=0.35, side=SIDES))],
        env_opts=MAPWORLD),
  label="Nathpa Jhakri · Bhakra", sfx=pops(0.15, 0.35, 2))
S("At Harike, the Beas joins the Sutlej. The Indira Gandhi Canal starts here.",
  stage("dark", look(0.3, 0.2, 6.0, to=(-0.4, -1.0)),
        props=[MAP(focus=["Sutlej", "Beas"], canal=[0.5, 0.95],
                   notes=[{"text": "HARIKE", "at": (1.05, 0.55, 0.6), "size": 0.26, "pop": 0.1},
                          {"text": "INDIRA GANDHI CANAL", "at": (0.1, -2.6, 0.7), "size": 0.26, "pop": 0.6,
                           "color": (0.3, 1.0, 0.8)}])],
        env_opts=MAPWORLD),
  label="Harike: Beas meets Sutlej")
S("In Pakistan, the five rivers merge as the Panjnad, and join the Indus near Mithankot.",
  stage("dark", look(-2.2, 0.6, 7.0, to=(-2.9, -1.0)),
        props=[MAP(focus=["Jhelum", "Chenab", "Ravi", "Beas", "Sutlej", "Panjnad", "Indus"],
                   draw={"Panjnad": [0.35, 0.6]},
                   river_labels=[{"name": "Panjnad", "at": (71.6, 28.75), "pop": 0.4, "size": 0.32}],
                   notes=[{"text": "MITHANKOT", "at": (-4.6, -2.4, 0.6), "size": 0.26, "pop": 0.65}])],
        env_opts=MAPWORLD),
  label="Panjnad → Indus at Mithankot")
TREATY_TINT = {"Ravi": EAST, "Beas": EAST, "Sutlej": EAST, "Indus": WEST, "Jhelum": WEST, "Chenab": WEST,
               "Panjnad": WEST}
S("Under the Indus Waters Treaty of 1960, India got the eastern rivers: Ravi, Beas and Sutlej. Pakistan got "
  "the western ones: Indus, Jhelum and Chenab.",
  stage("dark", WIDE_T,
        props=[MAP(focus=list(TREATY_TINT), tint=TREATY_TINT, river_labels=RL_ALL,
                   notes=[{"text": "EAST → INDIA", "at": (2.4, -1.2, 1.2), "size": 0.42, "pop": 0.15, "color": EAST},
                          {"text": "WEST → PAKISTAN", "at": (-1.2, 2.4, 1.6), "size": 0.42, "pop": 0.55,
                           "color": WEST}])],
        env_opts=MAPWORLD),
  label="Indus Waters Treaty · 1960", sfx=[{"type": "chime", "at": 0.15, "gain": 0.3},
                                            {"type": "chime", "at": 0.55, "gain": 0.3}])
S("In April 2025, after the Pahalgam attack, India put the treaty in abeyance.",
  stage("dark", look(0.6, 1.2, 12.0, push=0.05, steep=0.42),
        props=[MAP(focus=list(TREATY_TINT), tint=TREATY_TINT,
                   notes=[{"text": "IN ABEYANCE", "at": (0.3, -0.2, 2.2), "size": 0.95, "pop": 0.35,
                           "color": (1.0, 0.2, 0.2), "tilt": 45}])],
        env_opts=MAPWORLD),
  label="Treaty in abeyance · April 2025", sfx=[{"type": "thud", "at": 0.35, "gain": 0.5}])
S("Save this map for your revision.",
  stage("dark", look(0.9, 1.4, 12.0, push=-0.08, steep=0.42), props=[MAP(dams=ALL_DAMS, river_labels=RL_ALL)],
        env_opts=MAPWORLD),
  label="Quick revision ✓")

write(HERE, {
    "slug": "upsc-indus-river-system",
    "title": "Indus River System in 90 Seconds: Tributaries & Dams | UPSC Geography #shorts",
    "description": "The Indus river system for UPSC prelims and mains in one map: origin near Mansarovar, "
                   "Zanskar, Shyok, Gilgit and Kabul, the Jhelum, Chenab, Ravi, Beas and Sutlej, the Panjnad, "
                   "and the dams India built on them: Nimoo Bazgo, Uri, Kishanganga, Salal, Baglihar, Dul Hasti, "
                   "Ranjit Sagar, Pong, Nathpa Jhakri and Bhakra. Plus the Indus Waters Treaty of 1960 and its "
                   "abeyance in 2025. Map is schematic, not to scale. "
                   "#shorts #upsc #geography #indus #rivers #ias #upscprelims",
    "tags": ["indus river system", "upsc geography", "indian rivers", "tributaries of indus", "jhelum", "chenab",
             "ravi", "beas", "sutlej", "panjnad", "bhakra nangal", "pong dam", "indus waters treaty", "upsc prelims",
             "ias", "ncert geography", "shorts"],
    "voice": {"engine": "kokoro", "kokoro_voice": "am_michael", "speed": 1.08,
              "pronunciations": {"Jhelum": "Jay-lum", "Chenab": "Chen-aab", "Ravi": "Raa-vee", "Beas": "Bee-aas",
                                 "Sutlej": "Sut-lej", "Zanskar": "Zun-skar", "Shyok": "Shyoke",
                                 "Nimoo Bazgo": "Nee-moo Baaz-go", "Verinag": "Vay-ree-naag", "Wular": "Woo-lar",
                                 "Kishanganga": "Kishen-gunga", "Uri": "Oo-ree", "Tandi": "Taan-dee",
                                 "Chandra": "Chun-dra", "Bhaga": "Bhaa-ga", "Chamba": "Chum-ba",
                                 "Ranjit Sagar": "Run-jeet Saa-gar", "Rohtang": "Roh-taang",
                                 "Rakas Tal": "Raa-kus Taal", "Shipki La": "Ship-kee Laa",
                                 "Nathpa Jhakri": "Nuth-pa Jhuk-ree", "Bhakra": "Bhaa-kra",
                                 "Gobind Sagar": "Go-bind Saa-gar", "Harike": "Ha-ree-kay", "Panjnad": "Punj-nud",
                                 "Mithankot": "Mith-un-kote", "Mansarovar": "Maan-sa-ro-var",
                                 "Pahalgam": "Puh-hul-gaam", "Dul Hasti": "Dull Husty", "Salal": "Sa-laal",
                                 "Baglihar": "Bug-lee-har", "Himachal": "Hi-maa-chal", "Karachi": "Ka-raa-chee",
                                 "1960": "nineteen sixty", "2025": "twenty twenty-five"}},
    "sources": ["https://ncert.nic.in/textbook/pdf/kegy103.pdf",
                "https://en.wikipedia.org/wiki/Indus_River", "https://en.wikipedia.org/wiki/Indus_Waters_Treaty",
                "https://en.wikipedia.org/wiki/Nimoo_Bazgo_Power_Project",
                "https://en.wikipedia.org/wiki/Kishanganga_Hydroelectric_Plant",
                "https://en.wikipedia.org/wiki/Uri_Hydroelectric_Plant", "https://en.wikipedia.org/wiki/Ranjit_Sagar_Dam",
                "https://en.wikipedia.org/wiki/Pong_Dam", "https://en.wikipedia.org/wiki/Nathpa_Jhakri_Dam",
                "https://en.wikipedia.org/wiki/Bhakra_Dam", "https://en.wikipedia.org/wiki/Harike_Wetland",
                "https://en.wikipedia.org/wiki/Panjnad_River"],
}, S.shots)

"""Build the presenter (MakeHuman CC0 assets through MPFB) and save character.blend.
usage: python character.py out.blend [skin] [hair]"""
import bpy, addon_utils, sys, os
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True, persistent=True)
from bl_ext.user_default.mpfb.services.locationservice import LocationService
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.faceservice import FaceService
out = sys.argv[1]
skin = sys.argv[2] if len(sys.argv) > 2 else "toigo_light_skin_with_natural_makeup"
hair = sys.argv[3] if len(sys.argv) > 3 else "o4saken_long01"
D = LocationService.get_user_data()
def find(folder, ext):
    p = os.path.join(D, folder); return os.path.join(p, next(f for f in sorted(os.listdir(p)) if f.endswith(ext)))
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True, persistent=True)
macro = dict(gender=0.0, age=0.5, muscle=0.45, weight=0.45, proportions=0.75, height=0.5, cupsize=0.4, firmness=0.6,
             race=dict(asian=0.2, caucasian=0.65, african=0.15))
body = HumanService.create_human(macro_detail_dict=macro)
body.name = "Body"
rig = HumanService.add_builtin_rig(body, "default"); rig.name = "Rig"
parts = {}
for key, folder, kind in [("eyes", "eyes/high-poly", "Eyes"), ("brows", "eyebrows/"+(sys.argv[4] if len(sys.argv)>4 else "eyebrow001"), "Eyebrows"),
        ("lashes", "eyelashes/eyelashes02", "Eyelashes"), ("teeth", "teeth/teeth_base", "Teeth"),
        ("tongue", "tongue/tongue01", "Tongue"), ("hair", "hair/" + hair, "Hair"),
        ("sweater", "clothes/toigo_fisherman_sweater", "Clothes")]:
    parts[key] = HumanService.add_mhclo_asset(find(folder, ".mhclo"), body, asset_type=kind, subdiv_levels=1)
    parts[key].name = key
HumanService.set_character_skin(find("skins/" + skin, ".mhmat"), body, skin_type="ENHANCED_SSS")
FaceService.load_targets(body, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True)
FaceService.interpolate_targets(body)
for o in bpy.data.objects:
    if o.type == "MESH":
        print("OBJ", o.name, len(o.data.vertices), [m.type for m in o.modifiers], len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,
              [m.name for m in o.data.materials])
print("KEYS", [k.name for k in body.data.shape_keys.key_blocks])
for b in ("head", "eye.L", "upperarm01.L", "lowerarm01.L", "wrist.L", "root", "spine03"):
    p = rig.data.bones[b]; print("BONE", b, [round(x, 3) for x in p.head_local], [round(x, 3) for x in p.tail_local])
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out)

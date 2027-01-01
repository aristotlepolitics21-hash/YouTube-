"""Bakes posed, dressed workers from the repo's CC0 human into build/people.blend (static meshes)."""
import sys, os
sys.path[:0] = ["/home/user/YouTube-/shorts3d", os.path.dirname(__file__)]
import bpy
from mathutils import Vector as V
from shorts3d import stage
from geo import Part, plain
BUN = os.path.expanduser("~/.cache/shorts3d/human_base_meshes_bundle.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
HV = {"skin": [.50, .32, .23], "shirt": [.95, .28, .02], "pants": [.95, .28, .02], "boots": [.05, .04, .035]}
OLD = {"skin": [.50, .33, .25], "shirt": [.42, .38, .31], "pants": [.12, .09, .07], "boots": [.04, .03, .025]}
C = {
 "worker_stand": dict(outfit=HV, sleeves="long", pose=dict(raise_arm={"L": -38, "R": -38}, elbow={"L": 12, "R": 12}, curl={"L": 25, "R": 25}), hat=(.95, .95, .95)),
 "worker_panel": dict(outfit=HV, sleeves="long", pose=dict(raise_arm={"L": -35, "R": -35}, arm_forward={"L": 35, "R": 20}, elbow={"L": 60, "R": 75}, curl={"L": 40, "R": 40}), hat=(.95, .75, .05)),
 "miner_dig": dict(outfit=OLD, sleeves="long", pose=dict(raise_arm={"L": -30, "R": -30}, arm_forward={"L": 50, "R": 80}, elbow={"L": 55, "R": 35}, curl={"L": 70, "R": 70}, leg_forward={"L": 25}, knee={"L": 25}, spine_bend=12), hat=None)}
out = []
for i, (name, c) in enumerate(C.items()):
    hat = c.pop("hat"); rig = stage.add_character(c, 1, {"bundle": BUN}, i); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and o not in out]
    new = []; 
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        n = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(n); new.append(n)
    top = max((v.co for n in new for v in n.data.vertices), key=lambda c: c.z); zs = [v.co for n in new for v in n.data.vertices if v.co.z > top.z - .10]
    cx = sum(p.x for p in zs) / len(zs); cy = sum(p.y for p in zs) / len(zs)
    if hat:
        h = Part("hat"); m = plain("hat" + name, hat, .3); h.sph((cx, cy, top.z - .075), 1, m, 4, (.108, .135, .115)); h.cyl((cx, cy - .02, top.z - .085), (cx, cy - .02, top.z - .070), .145, m, seg=40); new.append(h.done())
        b = Part("bands"); r = plain("refl", (.85, .87, .85), .25, .6)
    bpy.ops.object.select_all(action="DESELECT")
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; out.append(o)
    for x in objs: x.hide_render = True
    print("BAKED", name, len(o.data.vertices), tuple(round(d, 2) for d in o.dimensions), [m.name for m in o.data.materials])
bpy.data.libraries.write("build/people.blend", set(out), fake_user=True)

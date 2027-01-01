"""Seated operator from the repo's CC0 human, two hand poses with the same topology -> build/operator.blend"""
import sys, os
sys.path[:0] = ["/home/user/YouTube-/shorts3d", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01-tunnel-boring-machine/src")]
import bpy; from mathutils import Vector as V; from shorts3d import stage; from geo import Part, plain
BUN = os.path.expanduser("~/.cache/shorts3d/human_base_meshes_bundle.blend"); out = []
bpy.ops.wm.read_factory_settings(use_empty=True)
HV = {"skin": [.42, .26, .17], "shirt": [.95, .28, .02], "pants": [.05, .07, .12], "boots": [.05, .04, .035]}
for i, (nm, fw) in enumerate((("op_a", 22), ("op_b", 30))):
    c = dict(outfit=HV, sleeves="long", pose=dict(raise_arm={"L": -38, "R": -38}, arm_forward={"L": 22, "R": fw}, elbow={"L": 66, "R": 66 - (fw - 22)}, twist={"L": -35, "R": -35}, thumb={"L": 62, "R": 62}, curl={"L": 104, "R": 104}, leg_forward={"L": 82, "R": 82}, knee={"L": 72, "R": 72}))
    rig = stage.add_character(c, 1, {"bundle": BUN}, i); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and o not in out]; new = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); n = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(n); new.append(n)
    top = max((v.co for n in new for v in n.data.vertices), key=lambda c: c.z); zs = [v.co for n in new for v in n.data.vertices if v.co.z > top.z - .10]; cx = sum(p.x for p in zs) / len(zs); cy = sum(p.y for p in zs) / len(zs)
    bt = plain("boot" + nm, (.045, .03, .02), .45)
    for sg in (-1, 1):                                                 # work boots: smooth hull around each foot
        import bmesh; b = bmesh.new(); F = [v.co for n in new for v in n.data.vertices if v.co.z < .50 and v.co.x * sg > 0]; c0 = sum(F, V()) / len(F); [b.verts.new(c0 + (p - c0) * 1.10) for p in F]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); hp = Part("boot"); hp._merge(b, bt); new.append(hp.done(angle=70))
    h = Part("hat"); m = plain("hat" + nm, (.92, .92, .9), .3); h.sph((cx, cy, top.z - .075), 1, m, 4, (.108, .135, .115)); h.cyl((cx, cy - .02, top.z - .085), (cx, cy - .02, top.z - .070), .145, m, seg=40); new.append(h.done())
    bpy.ops.object.select_all(action="DESELECT"); [n.select_set(True) for n in new]; bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = nm; out.append(o)
    lo = [round(min(v.co[k] for v in o.data.vertices), 2) for k in range(3)]; hi = [round(max(v.co[k] for v in o.data.vertices), 2) for k in range(3)]
    print("BAKED", nm, len(o.data.vertices), lo, hi, [m.name for m in o.data.materials])
    for b in ("hand.L", "hand.R", "thigh.L", "forearm.R"):
        p = rig.pose.bones.get(b); print("  ", b, p and [round(x, 3) for x in rig.matrix_world @ p.head], p and [round(x, 3) for x in rig.matrix_world @ p.tail])
    for x in objs: x.hide_render = True
bpy.data.libraries.write("build/operator.blend", set(out), fake_user=True)
# quick look
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 8; s.cycles.use_denoising = True; s.render.resolution_x = s.render.resolution_y = 500; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .7, .7, 1)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; out[1].hide_render = True; c.data.lens = 50
for k, (l, t) in enumerate((((-2.2, -2.2, 1.9), (0, -.2, .9)), ((-.75, -.95, 1.45), (-.19, -.38, 1.1)))):
    c.location = l; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (V(t) - V(l)).to_track_quat("-Z", "Y"); s.render.filepath = os.path.abspath(f"build/op{k}.png"); bpy.ops.render.render(write_still=True)

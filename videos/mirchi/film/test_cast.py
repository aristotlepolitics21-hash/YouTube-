import sys; sys.path.insert(0, "."); from cast import *; import time
which = sys.argv[1]; reset(); t0 = time.time(); sc = bpy.context.scene
A = {"hero": lambda: Biped("hero"), "bear": lambda: Biped("bear"), "buck": lambda: Quad("buck"), "camel": lambda: Quad("camel"), "cart": Cart}[which](); s = dict(hero=.95, bear=2.9, buck=1.9, camel=3.9, cart=4)[which]
if which == "hero": A.wag(0); A.face(.15, 8); A.arm["L"][0].rot = E(-18, 0, 0); A.arm["R"][0].rot = E(18, 0, 0); A.arm["R"][1].rot = E(0, -40, 0); [A.step(k, (0, y * .07, .03)) for k, y in (("L", 1), ("R", -1))]
if which == "bear": A.face(.25, 16); A.arm["L"][0].rot = E(-22, 0, 0); A.arm["R"][0].rot = E(22, 0, 0); A.arm["R"][1].rot = E(0, -50, 0); A.jaw.rot = E(0, 12, 0)
if which in ("buck", "camel"): A.gallop(.1)
bake(lambda t: None, 1, 24); sc.frame_set(0)
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4; sun.angle = .03; so = link(bpy.data.objects.new("s", sun)); so.rotation_euler = (math.radians(50), 0, math.radians(35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.35, .45, .6, 1)
link(bpy.data.objects.new("g", grid_mesh("g", *[a * 8 for a in np.meshgrid([-1., 1], [-1., 1], indexing="ij")], np.zeros((2, 2)))))
cd = bpy.data.cameras.new("c"); cam = link(bpy.data.objects.new("c", cd)); cd.lens = 50; sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = 12; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.cycles.use_denoising = True; sc.render.resolution_x = 460; sc.render.resolution_y = 540; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
for i, a in enumerate((-35, -80) if len(sys.argv) < 3 else (float(sys.argv[2]),)):
    d = s * 1.55; a = math.radians(a); c = V(.0, 0, s * .45); cam.location = c + V(math.cos(a) * d, math.sin(a) * d, s * .12); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"/tmp/m/{which}{i}.png"; t1 = time.time(); bpy.ops.render.render(write_still=True); print(which, "build", round(t1 - t0), "render", round(time.time() - t1, 1))

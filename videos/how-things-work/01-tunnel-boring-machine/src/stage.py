import math, bpy
from mathutils import Vector as V
from geo import *
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); SCROLL.clear()
    import model; model._cache.clear()
def setup(w, h, spp, world=(0.012, 0.016, 0.024), strength=1.0):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"
    c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transparent_max_bounces = 10; c.transmission_bounces = 2
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 20
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100
    s.render.use_persistent_data = False; s.render.threads_mode = "AUTO"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.image_settings.compression = 15
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes["Background"]
    b.inputs[0].default_value = (*world, 1); b.inputs[1].default_value = strength
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam
    cam.data.sensor_width = 36; cam.data.clip_end = 800; cam.data.clip_start = 0.05
    return s, cam
def aim(cam, loc, tgt, lens=35, roll=0, dof=None, fstop=2.8):
    loc, tgt = V(loc), V(tgt); cam.location = loc; cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y"); cam.data.lens = lens
    cam.data.dof.use_dof = dof is not None
    if dof is not None: cam.data.dof.focus_distance = dof; cam.data.dof.aperture_fstop = fstop
def area(loc, tgt, power, size, col=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.size = size; l.color = col
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(tgt) - V(loc)).to_track_quat("-Z", "Y"); return o
def point(loc, power, col=(1, .85, .65), r=0.12):
    l = bpy.data.lights.new("p", "POINT"); l.energy = power; l.color = col; l.shadow_soft_size = r
    o = bpy.data.objects.new("p", l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o

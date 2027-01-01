"""Outdoor and studio lighting from CC0 panoramas, plus the shared camera helpers."""
import bpy, math
from stage import *; import model as T
def reset2(): bpy.ops.wm.read_factory_settings(use_empty=True); SCROLL.clear(); T.XRAY.clear(); T.FLOW.clear()
def sky(name="sky", turn=0., strength=1.0, sun=True, show=True, blur=0):
    """Panorama as light and backdrop. turn: degrees about Z. Sun sits at azimuth (turn+36) from -X... measured once in test renders."""
    w = bpy.context.scene.world; nt = w.node_tree; b = nt.nodes["Background"]; e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(f"{T.AS}/{name}.hdr", check_existing=True); c = nt.nodes.new("ShaderNodeTexCoord"); m = nt.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value[2] = math.radians(turn); nt.links.new(c.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength
    if not show:                                                     # light with the panorama but show a dark backdrop
        o = nt.nodes["World Output"] if "World Output" in nt.nodes else next(n for n in nt.nodes if n.type == "OUTPUT_WORLD"); b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value = (.010, .014, .022, 1); lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])

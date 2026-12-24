# Quick Cycles stills for checking the models.
import bpy, math
from mathutils import Vector
def tex_mat(name, col=None, color=(0.5,0.5,0.5), rough=0.5, alpha=False, normal=None, scale=None, metal=0.0, vcol=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Base Color"].default_value = (*color, 1)
    if col:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(col, check_existing=True)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    return m
def shoot(path, at, look, lens=60, size=(600, 700), samples=24, key=(1.2, -2, 1.2), power=60):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith("LOOK")]: bpy.data.objects.remove(o)
    c = bpy.data.objects.new("LOOKcam", bpy.data.cameras.new("c")); sc.collection.objects.link(c)
    c.location = at; c.data.lens = lens; c.data.clip_start = 0.01
    c.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c
    for off, p, sz, colr in ((key, power, 0.6, (1, .93, .85)), ((-1.6, -1, .4), power * .3, 1.2, (.7, .85, 1)), ((-.6, 2, 1.4), power * .9, .5, (1, .8, .6))):
        d = bpy.data.lights.new("l", "AREA"); d.energy, d.size, d.color = p, sz, colr
        o = bpy.data.objects.new("LOOKl", d); sc.collection.objects.link(o)
        o.location = Vector(look) + Vector(off); o.rotation_euler = (-Vector(off)).to_track_quat("-Z", "Y").to_euler()
    if not sc.world: sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.03, .034, .04, 1)
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

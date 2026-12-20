import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--") + 1:]
obj, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj, **({"forward_axis":"Y","up_axis":"Z"} if len(argv)>2 else {}))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Roughness"].default_value = 0.9
        try: bsdf.inputs["Specular IOR Level"].default_value = 0.1
        except Exception: pass
    for n in nt.nodes:
        if n.type == "TEX_IMAGE": n.interpolation = "Linear"
    m.blend_method = "CLIP" if hasattr(m, "blend_method") else None
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.5, 0.75, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), 0, math.radians(30))
cams = {"batter": ((0, -9, 3.0), (math.radians(84), 0, 0)),
        "aerial": ((0, -60, 45), (math.radians(58), 0, 0)),
        "lf": ((40, 30, 6), (math.radians(85), 0, math.radians(110))),
        "rf": ((-40, 30, 6), (math.radians(85), 0, math.radians(-110)))}
for name, (loc, rot) in cams.items():
    cd = bpy.data.cameras.new(name); cd.lens = 18; cd.clip_end = 2000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = rot
    sc.camera = c
    sc.render.filepath = f"{out}_{name}.png"
    bpy.ops.render.render(write_still=True)
print("RENDERED")

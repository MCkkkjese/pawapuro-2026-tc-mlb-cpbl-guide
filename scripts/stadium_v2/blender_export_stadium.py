# Blender: import OOTP Fenway, same placement as the old pipeline, clean field area, export OBJ with materials (no baking)
import bpy, bmesh, math, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
src, out = argv[0], argv[1]
sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=src)
meshes=[o for o in bpy.data.objects if o.type=="MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
if len(meshes)>1: bpy.ops.object.join()
m=bpy.context.active_object
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m.rotation_euler=(0,0,math.radians(45.0))
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if os.environ.get("OFFSET"):   # 模型本壘不在原點（辛辛那提 Cinergy）：旋轉後、縮放前平移
    ox, oy, oz = (float(a) for a in os.environ["OFFSET"].split(","))
    for v in m.data.vertices: v.co.x -= ox; v.co.y -= oy; v.co.z -= oz
    m.data.update()
m.scale=(float(os.environ.get("XY_SCALE","1.06")),)*2+(1.0,)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
zs=[v.co.z for v in m.data.vertices if abs(v.co.x)<22 and -8<v.co.y<38 and -3<v.co.z<3]
gz=sorted(zs)[len(zs)//2] if zs else 0.0
for v in m.data.vertices: v.co.z-=gz
m.data.update()
# reuse the old cleanup (removes roof over home plate, field-area faces, slivers)
import importlib.util
spec=importlib.util.spec_from_file_location("b26","/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models/build_fenway_26slot.py")
b26=importlib.util.module_from_spec(spec); spec.loader.exec_module(b26)
b26.clean_geometry(m)
bpy.ops.object.select_all(action="DESELECT"); m.select_set(True)
bpy.ops.wm.obj_export(filepath=out, export_selected_objects=True, export_materials=True, export_normals=True, export_uv=True, forward_axis="Y", up_axis="Z", path_mode="ABSOLUTE")
print("EXPORTED", out, len(m.data.vertices), len(m.data.polygons))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
offline_chk_verify.py — 直接反讀最終要塞進遊戲的 D<STEM>.CHK / N<STEM>.CHK 與 SPECT*.CHK，
用 Blender EEVEE 在電腦上離線模擬遊戲光照 (×2.1) 渲染 4 視角高清總覽圖，不用每次都開遊戲！

用法：
  /Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/tex_venv/bin/python3 offline_chk_verify.py dodger fenway wrigley petco camden
"""
import os, sys, json, struct, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
LIBS = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs"
for p in (HERE, WORK, LIBS):
    if p not in sys.path:
        sys.path.insert(0, p)

import chkmodel, txlib
import stadiums

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
OUT_ROOT = os.path.join(HERE, "verify", "offline")
FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"


def export_chk_to_obj(name):
    sc = stadiums.CFG[name]
    stem, spect = sc["stem"], sc["spect"]
    out_dir = os.path.join(HERE, sc["dir"], "out")
    dchk = os.path.join(out_dir, f"D{stem}.CHK")
    nchk = os.path.join(out_dir, f"N{stem}.CHK")
    chk_path = dchk if os.path.exists(dchk) else nchk
    chk_name = os.path.basename(chk_path)
    slots_p = os.path.join(out_dir, "slots.json")
    assert os.path.exists(chk_path) and os.path.exists(slots_p), f"缺少檔案: {chk_path}"

    raw = open(chk_path, "rb").read()
    M = chkmodel.parse(raw)
    slots = json.load(open(slots_p)).get(chk_name, [])
    slot_map = {e["slot_mesh"]: e for e in slots}
    mesh_by_name = {m["name"]: m for m in M["meshes"]}

    # 定位貼圖 (只解碼 slots.json 實際用到的)
    loc = txlib.locate(raw)
    tex_by_name = {t["name"]: (t, off) for t, off in loc}

    tmp_dir = os.path.join(OUT_ROOT, f"_tmp_{name}")
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    tex_dir = os.path.join(tmp_dir, "tex")
    os.makedirs(tex_dir, exist_ok=True)

    obj_p = os.path.join(tmp_dir, f"{name}.obj")
    mtl_p = os.path.join(tmp_dir, f"{name}.mtl")
    mtl_lines = []
    obj_lines = [f"mtllib {name}.mtl"]
    v_base = 1
    used_mtl = set()

    def write_mat(mid, tex_file=None, kd=(0.5, 0.5, 0.5), alpha=False):
        if mid in used_mtl:
            return
        used_mtl.add(mid)
        mtl_lines.append(f"newmtl {mid}")
        mtl_lines.append(f"Kd {kd[0]:.3f} {kd[1]:.3f} {kd[2]:.3f}")
        mtl_lines.append("Ks 0.0 0.0 0.0")
        mtl_lines.append("d 1.0")
        if tex_file:
            mtl_lines.append(f"map_Kd tex/{tex_file}")
            if alpha:
                mtl_lines.append(f"map_d tex/{tex_file}")

    # 1) 匯出所有注入的 3D 網格＋真實 BC7 貼圖
    n_mesh = 0
    for sm, e in slot_map.items():
        me = mesh_by_name.get(sm)
        if not me or me["stride"] < 36 or me["v_cnt"] < 3:
            continue
        vc = (me["v_cnt"] // 3) * 3
        vbuf = np.frombuffer(raw, np.uint8, count=vc * me["stride"], offset=me["v_off"]).reshape(vc, me["stride"])
        pos = np.frombuffer(vbuf[:, 0:12].tobytes(), "<f4").reshape(vc, 3)
        uv = np.frombuffer(vbuf[:, 24:28].tobytes(), "<f2").reshape(vc, 2).astype(np.float32)
        if not np.isfinite(pos).all():
            continue

        tname = e.get("tex_slot")
        tex_file = None
        if tname and tname in tex_by_name:
            t, off = tex_by_name[tname]
            if t["fmt"] == 75:
                try:
                    arr = txlib.decode_bc7(raw, t, off)
                    # 模擬遊戲約 ×2.1 的光照亮度（避免離線圖太暗，直接看見真實明暗與慘白問題）
                    f_arr = arr.astype(np.float32)
                    f_arr[:, :, :3] = np.clip(f_arr[:, :, :3] * 1.9, 0, 255)
                    tex_file = f"t_{n_mesh:03d}.png"
                    Image.fromarray(f_arr.astype(np.uint8), "RGBA").save(os.path.join(tex_dir, tex_file))
                except Exception:
                    tex_file = None

        mid = f"m_{n_mesh:03d}"
        write_mat(mid, tex_file=tex_file, alpha=bool(e.get("alpha")))
        obj_lines.append(f"o {mid}")
        obj_lines.append(f"usemtl {mid}")
        # 遊戲座標 (X 右, Y 上, Z 朝本壘外) → Blender (X 右, Y 遠離本壘, Z 上)
        for p in pos:
            obj_lines.append(f"v {p[0]:.3f} {-p[2]:.3f} {p[1]:.3f}")
        for u in uv:
            # Blender V 方向與遊戲相反
            obj_lines.append(f"vt {u[0]:.4f} {1.0 - u[1]:.4f}")
        for t_i in range(0, vc, 3):
            a, b, c = v_base + t_i, v_base + t_i + 1, v_base + t_i + 2
            obj_lines.append(f"f {a}/{a} {b}/{b} {c}/{c}")
        v_base += vc
        n_mesh += 1

    # 2) 匯出遊戲內 p01_ground 地面簡要色塊（讓離線圖清楚看出內野紅土／外野草皮／界線位置）
    write_mat("g_turf", kd=(0.24, 0.56, 0.17))
    write_mat("g_dirt", kd=(0.68, 0.40, 0.23))
    # 內野紅土圓與外野草皮參考平面（精準對應遊戲 Y=0）
    def add_quad(mid, pts):
        nonlocal v_base
        obj_lines.append(f"o {mid}_{v_base}")
        obj_lines.append(f"usemtl {mid}")
        for p in pts:
            obj_lines.append(f"v {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}")
            obj_lines.append("vt 0 0")
        a, b, c, d = v_base, v_base + 1, v_base + 2, v_base + 3
        obj_lines.append(f"f {a}/{a} {b}/{b} {c}/{c}")
        obj_lines.append(f"f {a}/{a} {c}/{c} {d}/{d}")
        v_base += 4

    add_quad("g_turf", [(-120, -25, -0.02), (120, -25, -0.02), (120, 145, -0.02), (-120, 145, -0.02)])
    add_quad("g_dirt", [(-28, -5, 0.01), (28, -5, 0.01), (28, 42, 0.01), (-28, 42, 0.01)])

    # 3) 讀取 SPECT*.CHK 全部觀眾座標並輸出為 JSON 供 Blender 產生小點陣
    sp_pts = []
    sp_p = os.path.join(out_dir, f"{spect}.CHK")
    if os.path.exists(sp_p):
        sp = open(sp_p, "rb").read()
        if sp[0x60:0x64] == b"SPLD":
            nblk, nseat = struct.unpack_from("<HH", sp, 0x64)
            seat0 = 0x6c + nblk * 0x8c
            for i in range(nseat):  # 顯示 100% 全部觀眾點位（先前抽樣 1/3 會誤以為沒坐滿）
                x, y, z = struct.unpack_from("<3f", sp, seat0 + i * 28)
                if y > -50 and np.isfinite(x) and np.isfinite(y) and np.isfinite(z):
                    sp_pts.append([round(x, 2), round(-z, 2), round(y, 2)])
    open(os.path.join(tmp_dir, "spect.json"), "w").write(json.dumps(sp_pts))

    open(mtl_p, "w").write("\n".join(mtl_lines))
    open(obj_p, "w").write("\n".join(obj_lines))
    print(f"[{name}] exported {n_mesh} meshes, {len(sp_pts)} sampled spectators from {chk_name}")
    return tmp_dir, obj_p, os.path.join(tmp_dir, "spect.json"), chk_name


BLENDER_SCRIPT = r"""
import bpy, sys, math, json
argv = sys.argv[sys.argv.index("--") + 1:]
obj_p, sp_p, out_prefix = argv[0], argv[1], argv[2]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_p, forward_axis='Y', up_axis='Z')

for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Roughness"].default_value = 1.0
        try: bsdf.inputs["Specular IOR Level"].default_value = 0.0
        except Exception: pass
    # 讓貼圖呈現接近遊戲無 PBR 的平面明亮色（避免 EEVEE 陰影過黑）
    tex_node = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    if tex_node and bsdf:
        tex_node.interpolation = "Linear"
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.55

# 疊加 SPECT*.CHK 觀眾點位（橘黃色小點，一眼抓浮空／空席）
pts = json.load(open(sp_p))
if pts:
    me = bpy.data.meshes.new("spect_pts")
    verts, faces = [], []
    s = 0.45
    for idx, (x, y, z) in enumerate(pts):
        b = idx * 4
        verts += [(x - s, y, z), (x + s, y, z), (x + s, y, z + 1.4), (x - s, y, z + 1.4)]
        faces.append((b, b + 1, b + 2, b + 3))
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("spect_pts", me)
    mat = bpy.data.materials.new("spect_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.72, 0.20, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.20, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.9
    me.materials.append(mat)
    bpy.context.collection.objects.link(ob)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
try: sc.eevee.taa_render_samples = 8
except Exception: pass
sc.view_settings.view_transform = "Standard"

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.37, 0.65, 0.88, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy = 1.2
sun.rotation_euler = (math.radians(42), 0, math.radians(28))

# 4 個固定驗證視角：打者、本後、中外野看本壘、高空鳥瞰
cams = [
    ("batter",   (0, -10, 3.2),  (math.radians(84), 0, 0)),
    ("backstop", (0, 22, 5.5),   (math.radians(82), 0, math.radians(180))),
    ("cf_home",  (0, 95, 16.0),  (math.radians(78), 0, math.radians(180))),
    ("aerial",   (0, -68, 78.0), (math.radians(52), 0, 0)),
]
for cname, loc, rot in cams:
    cd = bpy.data.cameras.new(cname); cd.lens = 18; cd.clip_end = 2500
    c = bpy.data.objects.new(cname, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = rot
    sc.camera = c
    sc.render.filepath = f"{out_prefix}_{cname}.png"
    bpy.ops.render.render(write_still=True)
print("OFFLINE_RENDER_OK")
"""


def render_4view(name):
    tmp_dir, obj_p, sp_p, chk_name = export_chk_to_obj(name)
    bl_p = os.path.join(tmp_dir, "_render.py")
    open(bl_p, "w").write(BLENDER_SCRIPT)
    prefix = os.path.join(tmp_dir, "view")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", bl_p, "--", obj_p, sp_p, prefix],
                       capture_output=True, text=True)
    assert "OFFLINE_RENDER_OK" in r.stdout, f"Blender render failed for {name}:\n{r.stdout[-1200:]}\n{r.stderr[-1200:]}"

    # 拼成 1920x1080 4 格總覽圖
    os.makedirs(OUT_ROOT, exist_ok=True)
    canvas = Image.new("RGB", (1920, 1080), (16, 22, 34))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT_PATH, 28)
    labels = [("batter", "打者視角 (往外野)"), ("backstop", "本壘後方"),
              ("cf_home", "中外野看本壘"), ("aerial", f"{name.upper()} 鳥瞰 ({chk_name})")]
    for i, (k, lbl) in enumerate(labels):
        im = Image.open(f"{prefix}_{k}.png").convert("RGB").resize((960, 540))
        x, y = (i % 2) * 960, (i // 2) * 540
        canvas.paste(im, (x, y))
        draw.rectangle([x + 8, y + 8, x + 380, y + 50], fill=(0, 0, 0))
        draw.text((x + 18, y + 14), lbl, font=font, fill=(255, 240, 120))
    out_png = os.path.join(OUT_ROOT, f"{name}_offline_4view.png")
    canvas.save(out_png)
    print(f"[{name}] SAVED -> {out_png}")
    return out_png


if __name__ == "__main__":
    targets = sys.argv[1:] or ["fenway", "dodger", "wrigley", "petco", "camden"]
    for t in targets:
        render_4view(t)

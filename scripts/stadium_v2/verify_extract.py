"""把產出的 CHK 反向拆回 OBJ+貼圖（完全按遊戲讀取規則：SINF 綁定、strip 索引、half UV、BC7 swizzle），供 Blender 離線渲染比對。"""
import sys, os, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work")
import chkmodel, txlib, texture2ddecoder as td
from PIL import Image
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
raw = open(src, "rb").read()
M = chkmodel.parse(raw)
offs = []; acc = M["P"]["start_off"]
for s in M["P"]["sizes"]:
    offs.append(acc); acc += s
texdone = {}
def tex_png(ti):
    if ti in texdone: return texdone[ti]
    t = M["tex"][ti]; c = t["chunk"]
    w, h = struct.unpack_from("<II", raw, c + 0x40); fmt = raw[c + 0x54]; bh = struct.unpack_from("<I", raw, c + 0xDC)[0]
    body = raw[offs[t["slot"]]:offs[t["slot"]] + M["P"]["sizes"][t["slot"]]]
    fn = None
    if fmt == 75 and w >= 4:
        wb = ((w + 3) // 4) * 16; hb = (h + 3) // 4
        need = txlib._addr(wb, hb, 1 << bh)[1] if False else None
        lin = txlib.unswizzle(body, wb, hb, 1 << bh).tobytes()
        a = np.frombuffer(td.decode_bc7(lin, w, h), np.uint8).reshape(h, w, 4)[:, :, [2, 1, 0, 3]]
        fn = f"t{ti}.png"; Image.fromarray(a).save(os.path.join(outdir, fn))
    texdone[ti] = fn
    return fn
obj = open(os.path.join(outdir, "scene.obj"), "w"); mtl = open(os.path.join(outdir, "scene.mtl"), "w")
obj.write("mtllib scene.mtl\n")
vbase = 1; nm = 0
for m in M["mats"]:
    me = m["mesh"]
    if not me or me["stride"] not in (60, 68) or "shadow" in me["name"]: continue
    v = np.frombuffer(raw, np.uint8, count=me["v_cnt"] * me["stride"], offset=me["v_off"]).reshape(-1, me["stride"])
    pos = np.frombuffer(v[:, 0:12].tobytes(), "<f4").reshape(-1, 3)
    if np.all(pos[:, 1] == -500.0): continue
    uv = np.frombuffer(v[:, 24:28].tobytes(), "<f2").reshape(-1, 2).astype(np.float32)
    ch = raw[me["chunk_pos"]:me["chunk_pos"] + me["chunk_sz"]]; ga = ch.find(b"GADR")
    irel = struct.unpack_from("<I", ch, ga + 28)[0]
    so = ch.find(b"STRP", ga); ic = struct.unpack_from("<I", ch, so + 8)[0]
    idx = np.frombuffer(raw, "<u2", count=ic, offset=me["gpu_off"] + irel).astype(np.int64)
    tris = []
    for k in range(len(idx) - 2):
        a, b, c = idx[k], idx[k + 1], idx[k + 2]
        if a == b or b == c or a == c: continue
        tris.append((a, c, b) if k % 2 else (a, b, c))
    ti = m["subs"][0][0]; fn = tex_png(ti)
    mn = f"m{m['k']}"
    mtl.write(f"newmtl {mn}\nKd 1 1 1\n" + (f"map_Kd {fn}\n" + (f"map_d {fn}\n" if m["flags"] in (176, 177, 128, 144) else "") if fn else "Kd 0.5 0.5 0.5\n"))
    for p in pos: obj.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
    for t in uv: obj.write(f"vt {t[0]:.5f} {1-t[1]:.5f}\n")
    obj.write(f"o {me['name']}\nusemtl {mn}\n")
    for a, b, c in tris: obj.write(f"f {a+vbase}/{a+vbase} {b+vbase}/{b+vbase} {c+vbase}/{c+vbase}\n")
    vbase += len(pos); nm += 1
print("meshes", nm, "verts", vbase - 1)

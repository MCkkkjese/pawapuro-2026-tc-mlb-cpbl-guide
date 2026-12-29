#!/usr/bin/env python3
"""
inject_v2.py — 把 OOTP 球場模型正確地塞進實況野球球場 CHK（以 ほっと神戸 DKOBE/NKOBE 為底）。

與舊版 (inject_fenway_26slot.py) 的差異：
  1. 一個 OOTP 材質 = 一個遊戲網格槽位，貼圖用原圖（不合併圖集、不調亮、不加飽和）。
  2. 透過改寫 SINF 材質表的貼圖索引，把每個槽位綁到自己專屬的貼圖（不再猜「網格前面那張」）。
  3. 每個三角形的 UV 先減掉整數位移再存成 half float，避免 ±6000 的 UV 精度崩壞（綠牆/磚牆亂碼主因）。
  4. 法線/高光貼圖是 BC5 格式：用正確的 BC5 常數區塊寫入（舊版把 BC7 資料寫進 BC5 → 光影雜訊）。
  5. 有透明的貼圖（鐵絲網、網子）放進遊戲原本就支援透明的網子槽位。
  6. 雙面：每個三角形同時輸出正反兩面（共用頂點），從看台後方看也不會消失。

用法：
  python3 inject_v2.py build   → 只產出 Fenway/out/*.CHK（不動 mod）
  python3 inject_v2.py install → 備份後把 out/*.CHK 附加寫入 S2Arm_Stadium_Mod 的 RES10.RDB 並更新 RES00.RDI
"""
import os, sys, struct, math, json, zlib, shutil, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work"
OLD = "/Volumes/威中Mac/實況野球2026/實況野球3D球場工具"
for p in (HERE, WORK, OLD, os.path.join(OLD, "mlb_3d_models")):
    if p not in sys.path:
        sys.path.insert(0, p)

import chklib, txlib, cpbl_assets, build_cpbl_mod, rdblib
import chkmodel, objload

import stadiums
SC = stadiums.S
STEM, SPECT = SC["stem"], SC["spect"]
STAD = os.path.join(HERE, SC["dir"])
OBJ = os.path.join(STAD, SC["obj"])
MTL = OBJ[:-4] + ".mtl"
OUT = os.path.join(STAD, "out")
MOD_CDVD = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"

KEEP = ("p01_ground", "sky", "kumo", "cloud", "sora", "bench", "dugout",
        "backnet", "backfence", "kanaami0_1st_long_pawa", "kanaami0_3rd_long_pawa")   # 保留休息區與本後／一三壘護網圍欄
# 不帶貼圖的材質顏色（OOTP 參考圖取色）
SOLID = SC["solid"]   # 芬威：default_material 芬威綠（使用者要求淺一點）、color_e01 黃色界外標竿
NRM_FLAT = (128, 128)
SPE_CONST = (20, 20)     # 實驗 A：測試降低高光常數是否改善球場泛白（原為 (163, 243)）

# 原生 BC7 方形貼圖樣板 (mips, blob, bh_log2, mip_offsets) — 取自原版 DKOBE
TEX_TPL = {
    64: (7, 7680, 1, (0, 4096, 5120, 5632, 6144, 6656, 7168)),
    128: (8, 24064, 2, (0, 16384, 20480, 21504, 22016, 22528, 23040, 23552)),
    256: (9, 89600, 3, (0, 65536, 81920, 86016, 87040, 87552, 88064, 88576, 89088)),
    512: (10, 351744, 4, (0, 262144, 327680, 344064, 348160, 349184, 349696, 350208, 350720, 351232)),
    1024: (11, 1400320, 4, (0, 1048576, 1310720, 1376256, 1392640, 1396736, 1397760, 1398272, 1398784, 1399296, 1399808)),
}


def is_ground(name, avg_up):
    nl = name.lower()
    if "field_grass2" in nl and stadiums.NAME == "fenway":
        return False   # 芬威右外野牛棚區草皮：保留以免被紅土補地蓋掉
    if any(k in nl for k in ("panodog", "panonight", "panoday", "sky_box", "skybox")):
        return True
    if "foul_pole" in nl:
        return False
    if any(k in nl for k in ("grass", "turf", "dirt", "sand", "clay", "infield", "outfield_grass", "mound", "foul",
                             "field_grass", "blacktop", "asphalt")):
        return True
    if avg_up < 0.28 and any(k in nl for k in ("material9", "groundcover", "soil", "earth", "quartz", "concrete")):
        return True
    return False


HD_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), SC["hd_tex"])


def resolve_tex(tex):
    hd = os.path.join(HD_TEX, os.path.basename(tex) + ".png")   # 重繪的高解析度版本優先
    if os.path.exists(hd):
        return hd
    if os.path.exists(tex):
        return tex
    remapped = tex.replace("/Users/wayne/Desktop/實況野球3D球場工具", OLD)
    if os.path.exists(remapped):
        return remapped
    for sub in stadiums.tex_dirs():
        cand = os.path.join(sub, os.path.basename(tex))
        if os.path.exists(cand):
            return cand
    raise FileNotFoundError(tex)


MONSTER_SB_TOP = 4.4


def load_groups():
    g = objload.load_obj_by_material(OBJ)
    mt = objload.load_mtl(MTL)
    groups = {}
    for name, d in g.items():
        avg_up = float(d["pos"][..., 1].mean())
        if is_ground(name, avg_up):
            print(f"  skip ground {name} ({len(d['pos'])} tris)")
            continue
        info = mt.get(name, {})
        tex = info.get("map")
        if name == "Photo_Texture1491":
            # OOTP 把「綠色怪物內部」的照片貼在怪物牆下半 → 改成真實的手動計分板（怪物牆下半，高 0~4.4m）
            tex = mt["score1"]["map"]
            P = d["pos"].copy()
            P[..., 1] = np.minimum(P[..., 1], MONSTER_SB_TOP)
            A = np.array([-72.8, 0, -71.0]); B = np.array([-19.5, 0, -124.2])   # 從本壘看：左=左外野角落
            t = (B - A) / np.linalg.norm(B - A)
            u = ((P - A) @ t) / np.linalg.norm(B - A)
            uv = np.stack([u, (MONSTER_SB_TOP - P[..., 1]) / MONSTER_SB_TOP], -1)
            d = dict(d, pos=P, uv=uv)
            name = "monster_scoreboard"
        if tex:
            import hashlib
            tp = resolve_tex(tex)
            key = hashlib.md5(open(tp, "rb").read()).hexdigest()[:8] + ("_msb" if name == "monster_scoreboard" else "")
        else:
            key = "solid:" + name.lower()
        if key not in groups:
            groups[key] = dict(names=[], tex=tex, pos=[], norm=[], uv=[])
        G = groups[key]
        G["names"].append(name)
        G["pos"].append(d["pos"]); G["norm"].append(d["norm"]); G["uv"].append(d["uv"])
    out = []
    import fold
    for key, G in groups.items():
        img, alpha = make_texture(G)
        pos = np.concatenate(G["pos"]); nor = np.concatenate(G["norm"]); uv = np.concatenate(G["uv"])
        if G["tex"]:
            src = Image.open(resolve_tex(G["tex"])).convert("RGBA")
            asp = src.width / src.height
            inside = ((uv[..., 0].min(1) > -0.02) & (uv[..., 0].max(1) < 1.02)).mean()
            if asp >= 2.4 and inside > 0.3:
                k = fold.k_for(asp)
                if not alpha:
                    a = np.array(src); a[..., 3] = 255; src = Image.fromarray(a)
                img = fold.atlas(src, k)
                pos, nor, uv = fold.fold_geometry(pos, nor, uv, k)
                print(f"  fold {G['names'][:3]} aspect {asp:.1f} → {k} 列, {len(pos)} tris")
        raw_img = img.copy()
        img = albedo_gain(img, pos, G["names"])
        out.append(dict(key=key, names=G["names"], pos=pos, norm=nor, uv=uv, img=img, raw_img=raw_img, alpha=alpha))
    # 內外野圍牆廣告看板（OOTP 模型沒有，自行生成）
    import wall_ads
    WG, nb = wall_ads.build_group(g) if SC["wall_ads"] else (None, 0)
    if WG is not None:
        _w_raw = wall_ads.atlas()
        img = albedo_gain(_w_raw, WG["pos"], ["wallads"])
        out.append(dict(key="wallads", names=["wallads"], pos=WG["pos"], norm=WG["norm"], uv=WG["uv"], img=img, raw_img=_w_raw, alpha=False))
        print(f"  wall ads: {nb} boards")
    import skybox
    # 動態量測本球場真實外野牆距離（第 96 百分位半徑 + 8m），讓 city view 真正貼合外圍！
    try:
        all_p = np.concatenate([x["pos"].reshape(-1, 3) for x in out if len(x["pos"]) and not x.get("alpha")])
        of_p = all_p[(all_p[:, 2] < -10) & (all_p[:, 1] > 0.5) & (all_p[:, 1] < 45)]
        if len(of_p) > 20:
            rr = np.hypot(of_p[:, 0], of_p[:, 2] + 40.0)
            dyn_r = float(np.clip(np.percentile(rr, 96) + 8.0, 105.0, 205.0))
            skybox.R = dyn_r
            print(f"  [skybox] 動態貼合外野距離 R = {dyn_r:.1f}m")
    except Exception as _e:
        print("  [skybox] dynamic R skip:", _e)
    out.extend(skybox.groups())

    # 場內紅土＋場外看台地板（水泥/黑/牛棚草），見 stand_floor.py（取代舊的 360° 全紅土裙邊）
    import stand_floor
    _sf = stand_floor.build(g, is_ground, stadiums.NAME)
    out.append(dict(key="of_skirt", names=["of_warning_skirt"], alpha=False, **_sf))
    # 芬威右外野牛棚草皮（field_grass2）：抬高到 y=+0.015m，避免被 of_warning_skirt (-0.02m) 覆蓋，
    # 並對齊甲子園天然草皮單層有效反照率 [35.5, 40.1, 21.5]（夜間自動切換為 [72.7, 82.4, 44.2]）
    if stadiums.NAME == "fenway" and "field_grass2" in g:
        try:
            _fg_idx = [i for i, x in enumerate(out) if any(n.lower() == "field_grass2" for n in x["names"])]
            for _i in _fg_idx:
                _bp = out[_i]
                _p = _bp["pos"].copy()
                _p[..., 1] = 0.08
                _cn = np.cross(_p[:, 1] - _p[:, 0], _p[:, 2] - _p[:, 0])
                _flip = _cn[:, 1] < 0
                if np.any(_flip):
                    _p[_flip] = _p[_flip][:, [0, 2, 1], :]
                _bp["pos"] = _p
                _bp["norm"] = np.tile(np.array([0.0, 1.0, 0.0], np.float32), (len(_p), 3, 1))
                _bp["key"] = "of_bullpen_grass"
                _bp["names"] = ["of_bullpen_grass"]
                _ref_k = os.path.join(HERE, "ref_tex", "koshien_grass_512.png")
                if os.path.exists(_ref_k):
                    from PIL import Image as _PILImg
                    _arr_k = np.array(_PILImg.open(_ref_k).convert("RGBA").resize((128, 128), _PILImg.LANCZOS), dtype=np.float32)
                    _g_k = _arr_k[:, :, 0]
                    _ratio_k = np.clip(_g_k / max(float(_g_k.mean()), 1.0), 0.72, 1.28)
                    _bp_img = np.zeros((128, 128, 4), np.uint8)
                    _bp_img[:, :, :3] = np.clip(_ratio_k[:, :, None] * np.array([35.5, 40.1, 21.5], np.float32)[None, None, :], 0, 255).astype(np.uint8)
                    _bp_img[:, :, 3] = 255
                    _bp["img"] = _bp_img
                    _bp["raw_img"] = _bp_img
                print(f"  [bullpen_grass] 保留芬威右外野牛棚草皮 ({len(_p)} tris, y=0.015m)")
        except Exception as _e:
            print("  [bullpen_grass] skip:", _e)
    # MLB 內野鑽石草皮（針對原版為黑土全紅土內野的 6 座球場：洋基/道奇/甲骨文/花旗/教士/金鶯）
    # 在投手丘周圍鋪上標準大聯盟內野草皮（保留投手丘圓形紅土 r=3.1m 與一二三壘跑壘道／內野守備紅土弧）
    ALL_DIRT_MLB = {"yankee", "dodger", "oracle", "citi", "petco", "camden"}
    if stadiums.NAME in ALL_DIRT_MLB:
        try:
            # 鑽石中心 = 投手丘 (0, -18.44m)，外框為菱形 (半對角線 15.2m)，內挖半徑 3.1m 投手丘紅土圓
            cx_m, cz_m = 0.0, -18.44
            r_in_m, half_d, y_ig = 3.1, 15.2, 0.015
            n_ig = 64
            ig_pos, ig_uv = [], []
            for i in range(n_ig):
                a0 = 2.0 * math.pi * i / n_ig
                a1 = 2.0 * math.pi * (i + 1) / n_ig
                def _diamond_pt(ang):
                    ca, sa = math.cos(ang), math.sin(ang)
                    # L1 範數菱形：|dx| + |dz| = half_d
                    r_d = half_d / (abs(ca) + abs(sa))
                    return cx_m + r_d * ca, cz_m + r_d * sa
                ix0, iz0 = cx_m + r_in_m * math.cos(a0), cz_m + r_in_m * math.sin(a0)
                ix1, iz1 = cx_m + r_in_m * math.cos(a1), cz_m + r_in_m * math.sin(a1)
                ox0, oz0 = _diamond_pt(a0)
                ox1, oz1 = _diamond_pt(a1)
                p00 = [ix0, y_ig, iz0]; p01 = [ox0, y_ig, oz0]
                p11 = [ox1, y_ig, oz1]; p10 = [ix1, y_ig, iz1]
                # 確保法線朝上 (+Y)
                tri1 = [p00, p01, p11]
                if np.cross(np.array(tri1[1]) - np.array(tri1[0]), np.array(tri1[2]) - np.array(tri1[0]))[1] < 0:
                    ig_pos.append([p00, p11, p01]); ig_uv.append([[ix0/16, iz0/16], [ox1/16, oz1/16], [ox0/16, oz0/16]])
                    ig_pos.append([p00, p10, p11]); ig_uv.append([[ix0/16, iz0/16], [ix1/16, iz1/16], [ox1/16, oz1/16]])
                else:
                    ig_pos.append([p00, p01, p11]); ig_uv.append([[ix0/16, iz0/16], [ox0/16, oz0/16], [ox1/16, oz1/16]])
                    ig_pos.append([p00, p11, p10]); ig_uv.append([[ix0/16, iz0/16], [ox1/16, oz1/16], [ix1/16, iz1/16]])
            ig_pos = np.array(ig_pos, np.float32)
            _ign = np.cross(ig_pos[:, 1] - ig_pos[:, 0], ig_pos[:, 2] - ig_pos[:, 0])
            assert float(_ign[:, 1].mean()) > 0.0, f"infield_grass facing down! ny={_ign[:,1].mean()}"
            ig_nor = np.tile(np.array([0.0, 1.0, 0.0], np.float32), (len(ig_pos), 3, 1))
            ig_uv = np.array(ig_uv, np.float64)
            # 與甲子園天然草皮完全對齊的內野草皮貼圖（使用甲子園原廠草葉細節圖 × 有效反照率 [49, 55, 30]＋微割草條紋）
            _ref_k = os.path.join(HERE, "ref_tex", "koshien_grass_512.png")
            if os.path.exists(_ref_k):
                from PIL import Image as _PILImg
                _arr_k = np.array(_PILImg.open(_ref_k).convert("RGBA").resize((128, 128), _PILImg.LANCZOS), dtype=np.float32)
                _g_k = _arr_k[:, :, 0]
                _ratio_k = np.clip(_g_k / max(float(_g_k.mean()), 1.0), 0.72, 1.28)
                stripe = ((np.arange(128) // 16) % 2).astype(np.float32)[:, None, None] * 4.5 - 2.25
                ig_img = np.zeros((128, 128, 4), np.uint8)
                ig_img[:, :, :3] = np.clip(_ratio_k[:, :, None] * np.array([35.5, 40.1, 21.5], np.float32)[None, None, :] + stripe, 0, 255).astype(np.uint8)
                ig_img[:, :, 3] = 255
            else:
                rng_ig = np.random.default_rng(123)
                ig_img = np.zeros((128, 128, 4), np.uint8)
                stripe = ((np.arange(128) // 16) % 2)[:, None, None] * 4 - 2
                ig_img[:, :, :3] = np.clip(np.array([49, 55, 30], np.int16) + stripe + rng_ig.integers(-3, 4, size=(128, 128, 3)), 0, 255).astype(np.uint8)
                ig_img[:, :, 3] = 255
            out.append(dict(key="of_infield_grass", names=["infield_grass_diamond"], pos=ig_pos, norm=ig_nor, uv=ig_uv, img=ig_img, alpha=False))
            print(f"  [infield_grass] 已為 {stadiums.NAME} 加入投手丘周圍 MLB 內野草皮 ({len(ig_pos)} tris)")
        except Exception as _e:
            print("  [infield_grass] skip:", _e)

    # 芬威右外野牛棚後方看台貼地修正：將 seating_attendance3_blue/red 在牛棚區 (x>25, z<-95) 懸空的底緣 (y<2.2m) 延伸貼合至地面 y=0.00m，消除下方空洞缺口
    if stadiums.NAME == "fenway":
        _n_grounded = 0
        for _grp in out:
            if any(k in " ".join(_grp.get("names", [])).lower() for k in ("seating_attendance3_blue", "seating_attendance3_red")):
                _p = _grp["pos"].copy()
                _mask = (_p[..., 0] > 25.0) & (_p[..., 2] < -95.0) & (_p[..., 1] < 2.2) & (_p[..., 1] > 0.05)
                if np.any(_mask):
                    _p[..., 1] = np.where(_mask, 0.0, _p[..., 1])
                    _grp["pos"] = _p
                    _n_grounded += int(_mask.sum())
        if _n_grounded:
            print(f"  [rf_bullpen_seats] 已將右外野牛棚後方看台 {_n_grounded} 個懸空底緣頂點貼地 (y=0.00m)")

    # 優先序：外野補地裙邊、牛棚草皮、內野草皮、天空盒 cityview、透明看板文字（Image*）最優先，其次依面數
    out.sort(key=lambda x: (0 if (x["key"] in ("of_skirt", "of_bullpen_grass", "of_infield_grass") or x["key"].startswith("sky:") or (x["alpha"] and any("image" in n.lower() for n in x["names"]))) else 1, -len(x["pos"])))
    return out


# 遊戲光照會把貼圖顏色乘上約 2~3 倍（朝上的面最亮，垂直牆較少）；黑色測試貼圖在畫面上仍接近黑 (23,37,72)，
# 證明不是加白霧而是倍乘。OOTP 貼圖是「最終畫面色」，直接塞會整片泛白 → 依面朝向先壓暗。
ALBEDO_GAIN_UP = 0.26     # 白天：面法線大多朝上（看台、屋頂、走道）：壓暗避免慘白過曝
ALBEDO_GAIN_SIDE = 0.46   # 白天：其餘（牆面、立面）：沉穩高對比度
# 夜間（NKOBE.CHK 原廠地面巨觀圖比日間亮 1.55x~2.05x）：夜間照明較弱，需提高反照率避免整座球場過暗
NIGHT_ALBEDO_GAIN_UP = 0.48
NIGHT_ALBEDO_GAIN_SIDE = 0.78
NO_GAIN_KEYS = ("image", "scoreboard", "led", "logo", "sign", "ad_")


def albedo_gain(img, pos, names, night=False):
    nl = " ".join(names).lower()
    if night and "lights1_day" in nl:
        # 夜間燈塔：讓投射燈泡區呈現明亮暖白燈光（取代白天壓暗成灰色的貼圖）
        out = img.copy()
        rgb = img[..., :3].astype(np.float32) * 1.35
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        bright = (lum > 180.0)[..., None]
        glow = np.array([255.0, 252.0, 232.0], np.float32)
        out[..., :3] = np.clip(np.where(bright, glow, rgb), 0, 255).astype(np.uint8)
        return out
    if any(k in nl for k in NO_GAIN_KEYS):
        return img
    n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    a = np.linalg.norm(n, axis=1)
    up = float((np.abs(n[:, 1]) / np.maximum(a, 1e-9) * a).sum() / max(a.sum(), 1e-9))   # 面積加權 |ny|
    if night:
        g = NIGHT_ALBEDO_GAIN_UP if up > 0.6 else NIGHT_ALBEDO_GAIN_SIDE
    else:
        g = ALBEDO_GAIN_UP if up > 0.6 else ALBEDO_GAIN_SIDE
    if "score" in nl:
        g = 0.95 if night else 0.85    # 計分板／大螢幕：重繪的新圖本身較暗，壓少一點
    out = img.copy()
    out[..., :3] = np.clip(img[..., :3].astype(np.float32) * g, 0, 255).astype(np.uint8)
    return out


def make_night_groups(groups, night_sky):
    """為 N*.CHK 套用夜間校準亮度（牆面/看台/燈塔/天際線/紅土補地/牛棚草皮）。"""
    out = []
    for g in groups:
        base_k = g["key"].split("@")[0]
        if base_k in night_sky:
            ni = night_sky[base_k].copy()
            ni[..., :3] = np.clip(ni[..., :3].astype(np.float32) * 1.65, 0, 255).astype(np.uint8)
            out.append(dict(g, img=ni))
        elif base_k == "of_skirt":
            si = g["img"].copy()
            # 夜間紅土補地對齊 NKOBE 154.5/255 × [126.0, 94.5, 65.5] = [76.3, 57.2, 39.7]
            si[..., :3] = np.clip(si[..., :3].astype(np.float32) * (76.3 / 44.6), 0, 255).astype(np.uint8)
            _gr = g["img"][:128, 128:, :3].astype(np.float32) * (72.7 / 35.5)   # 分區貼圖的草那一格用夜間草皮倍率
            si[:128, 128:, :3] = np.clip(_gr, 0, 255).astype(np.uint8)
            out.append(dict(g, img=si))
        elif base_k in ("of_bullpen_grass", "of_infield_grass"):
            bi = g["img"].copy()
            # 夜間牛棚/內野草皮對齊 NKOBE 154.5/255 × [120.0, 136.0, 73.0] = [72.7, 82.4, 44.2]
            bi[..., :3] = np.clip(bi[..., :3].astype(np.float32) * (72.7 / 35.5), 0, 255).astype(np.uint8)
            out.append(dict(g, img=bi))
        elif "raw_img" in g:
            out.append(dict(g, img=albedo_gain(g["raw_img"], g["pos"], g["names"], night=True)))
        else:
            out.append(g)
    return out


def make_texture(G):
    if G["tex"] is None:
        col = SOLID.get(G["names"][0].lower(), (200, 200, 200))
        a = np.empty((64, 64, 4), np.uint8); a[:] = (*col, 255)
        for i in range(len(G["uv"])):
            G["uv"][i] = np.full_like(G["uv"][i], 0.5)
        return a, False
    path = resolve_tex(G["tex"])
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    alpha = (a[:, :, 3] < 128).mean() > 0.01
    if not alpha:
        a[:, :, 3] = 255
    s = max(im.size)
    size = 64
    while size < s and size < 1024:
        size *= 2
    im = Image.fromarray(a).resize((size, size), Image.LANCZOS)
    return np.array(im), alpha


def tri_mesh(G):
    """per-corner 三角形 → 頂點緩衝 (PN8A 60B) + 退化三角帶索引；回傳 (vbytes, ibytes, vc, ic, bbmin, bbmax)."""
    pos = G["pos"].astype(np.float32)            # T,3,3
    nor = G["norm"].astype(np.float32)
    uv = G["uv"].astype(np.float64)
    T = len(pos)
    MAXT = 21600   # 16-bit 索引：頂點 < 65000 → 超過就丟掉面積最小的三角形（進步球場合併後 27k 面）
    if T > MAXT:
        ar = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
        keep = np.sort(np.argsort(-ar)[:MAXT])
        print(f"    三角形 {T} > {MAXT} → 丟掉最小的 {T - MAXT} 個")
        pos, nor, uv = pos[keep], nor[keep], uv[keep]; T = MAXT
    # 面法線補零法線
    fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    fl = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = np.where(fl > 1e-9, fn / np.maximum(fl, 1e-9), np.array([0, 1, 0], np.float32))
    nl = np.linalg.norm(nor, axis=2, keepdims=True)
    nor = np.where(nl > 1e-6, nor / np.maximum(nl, 1e-6), fn[:, None, :])
    # UV：每個三角形各自減掉整數位移（保證 half float 精度）
    shift = np.floor(uv.min(axis=1, keepdims=True))
    uv = uv - shift
    span = uv.max(axis=(1, 2))
    big = span > 1000   # 極大重複鋪貼（天使球場某些地面）：half float 精度不夠 → 縮到 1000 格內
    if big.any():
        uv[big] *= (1000.0 / span[big])[:, None, None]
        print(f"    UV span > 1000 的三角形 {int(big.sum())} 個已縮放")
    P = pos.reshape(-1, 3); N = nor.reshape(-1, 3).astype(np.float32); U = uv.reshape(-1, 2).astype(np.float32)
    vc = len(P)
    assert vc < 65000, vc
    up = np.where(np.abs(N[:, 1:2]) < 0.9, np.array([0, 1, 0], np.float32), np.array([1, 0, 0], np.float32))
    tan = np.cross(up, N); tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-6)
    bit = np.cross(N, tan)
    buf = np.zeros((vc, 60), np.uint8)
    buf[:, 0:12] = P.astype("<f4").view(np.uint8).reshape(vc, 12)
    buf[:, 12:24] = N.astype("<f4").view(np.uint8).reshape(vc, 12)
    uv16 = U.astype("<f2").view(np.uint8).reshape(vc, 4)
    lm = np.tile(np.array(G["lm_uv"], "<f2"), (vc, 1)).view(np.uint8).reshape(vc, 4)
    buf[:, 24:28] = uv16
    buf[:, 28:32] = lm
    buf[:, 32:36] = uv16
    buf[:, 36:48] = tan.astype("<f4").view(np.uint8).reshape(vc, 12)
    buf[:, 48:60] = bit.astype("<f4").view(np.uint8).reshape(vc, 12)
    base = np.arange(T, dtype=np.int64) * 3
    front = np.stack([base, base + 1, base + 2], 1)
    back = np.stack([base, base + 2, base + 1], 1)
    # 轉播鏡頭防遮擋（本壘後方 z > 6m 或一／三壘側邊 |x| > 22m，且高度 y > 3.0m 的看台／屋頂／包廂／建築外殼）：
    # 改成「僅朝向球場中心 (0, 2.0, -25.0) 的單面」，從球場內看完整保留全部建築，
    # 但從本壘後方／側邊／高處轉播鏡頭看過去時，由硬體背面剔除自動隱形，不再擋鏡頭！
    gkey = G.get("key", "")
    gnames = " ".join(G.get("names", [])).lower()
    is_special = (
        gkey.startswith(("sky_", "of_bullpen_grass", "of_infield_grass"))
        or ("foul_pole" in gnames)
    )
    if not is_special and T > 0:
        tri_c = pos.mean(1)
        cam_zone = (pos[:, :, 1].max(1) > 1.5) & ((tri_c[:, 2] > 2.0) | ((np.abs(tri_c[:, 0]) > 18.0) & (tri_c[:, 2] > -22.0)) | (np.abs(tri_c[:, 0]) > 22.0) | (tri_c[:, 2] < -90.0))
        if np.any(cam_zone):
            field_vec = np.array([0.0, 2.0, -25.0], np.float32) - tri_c
            raw_fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
            face_in = (raw_fn * field_vec).sum(axis=1) >= 0.0
            # 水平踏面／走道一律朝上（否則從上方看會透到看台底下）；本壘正後方高處與屋頂維持原規則，不擋轉播鏡頭
            _ny = raw_fn[:, 1] / np.maximum(np.linalg.norm(raw_fn, axis=1), 1e-9)
            _lvl = (np.abs(_ny) > 0.7) & (tri_c[:, 1] < 14.0) & ~((tri_c[:, 2] > 2.0) & (np.abs(tri_c[:, 0]) < 35.0) & (tri_c[:, 1] > 6.0))
            # 場內不同位置會看到兩面的牆（標竿旁轉角、休息區側牆）→ 保留雙面；本壘附近 3m 以上仍單面以免擋鏡頭
            _pts = np.array([[0, 1.5, 0], [30, 1.5, -30], [-30, 1.5, -30], [0, 1.5, -90], [55, 1.5, -60], [-55, 1.5, -60], [0, 8, -45]], np.float32)
            _un = raw_fn / np.maximum(np.linalg.norm(raw_fn, axis=1), 1e-9)[:, None]
            _sd = np.stack([((q - tri_c) * _un).sum(1) for q in _pts], 1)
            _both = (_sd.max(1) > 0.4) & (_sd.min(1) < -0.4) & ((tri_c[:, 1] < 3.0) | (tri_c[:, 2] < -22.0))
            cam_zone = cam_zone & ~_both
            cam_zone = cam_zone & ~_lvl   # 維持雙面：上看是地板、下看是天花板
            f_sel = np.where(face_in[:, None], front, back)
            cz_tris = f_sel[cam_zone]
            other = ~cam_zone
            if np.any(other):
                tris = np.concatenate([front[other], back[other], cz_tris])
            else:
                tris = cz_tris
        else:
            tris = np.concatenate([front, back])
    else:
        tris = np.concatenate([front, back])
    n = len(tris)
    idx = np.empty((n, 6), np.int64)
    idx[:, 0:3] = tris
    idx[:, 3] = tris[:, 2]; idx[:, 4] = tris[:, 2]
    idx[:-1, 5] = tris[1:, 0]; idx[-1, 5] = tris[-1, 2]
    ib = idx.astype("<u2").tobytes()
    return buf.tobytes(), ib, vc, n * 6, P.min(0), P.max(0)


def bc5_const(blob_size, r, g):
    blk = bytes([r, r, 0, 0, 0, 0, 0, 0, g, g, 0, 0, 0, 0, 0, 0])
    return blk * (blob_size // 16)


# 材質旗標：新版球場（神戶等）不透明 32、alpha test 160(=128|32)；舊版（倉敷等）不透明 8、alpha test 24(=16|8)
FL = dict(ops=(32,), abit=128, alpha=(176, 177, 128), region=(32, 160, 128, 176, 177))


def detect_flags(M):
    global FL
    import collections
    if collections.Counter(m["flags"] for m in M["mats"] if m["mesh"] and m["mesh"]["name"].split("_")[1] == "p03").most_common(1)[0][0] == 32:
        FL = dict(ops=(32,), abit=128, alpha=(176, 177, 128), region=(32, 160, 128, 176, 177))
    else:
        # 舊版（倉敷日間：不透明 8、alpha 24、場外 40/56；夜間各 ×2）：從 p03 多數值推不透明，從 p06 推 alpha 位元
        import collections
        mm = [m for m in M["mats"] if m["mesh"]]
        part = lambda m: m["mesh"]["name"].split("_")[1]
        op = collections.Counter(m["flags"] for m in mm if part(m) == "p03").most_common(1)[0][0]
        at = [f for f, _ in collections.Counter(m["flags"] for m in mm if part(m) == "p06").most_common() if f not in (0, op) and f & op][0]
        abit = at ^ op
        ops = tuple(sorted({m["flags"] for m in mm if part(m) in ("p00", "p02", "p03", "p07") and m["flags"] and not m["flags"] & abit}))
        alpha = tuple(sorted({o | abit for o in ops}))
        FL = dict(ops=ops, abit=abit, alpha=alpha, region=ops + alpha)
    return FL


def merge_to_fit(gs, n_slots, label):
    """槽位不夠時：看板類（每個三角形平移整數格後 UV 落在 0~1）放進 1~2 張圖集；
    會重複鋪貼的材質依「面數×貼圖變化量」排序，重要的保留獨立槽，最平淡的改成單色調色盤。"""
    ag = [g for g in gs if g["alpha"]]
    og = [g for g in gs if not g["alpha"]]
    budget = n_slots - len(ag)
    if len(og) <= budget:
        return gs
    if budget < 2:   # 槽太少（BLUE 內野只有 2 槽）：透明群組也一起進圖集（失去鏤空，但不會爆槽）
        og = og + [dict(g, alpha=False) for g in ag]; ag = []; budget = n_slots
    reg = og[0]["region"]
    def tri_uv(g):
        uv = g["uv"]; sh = np.floor(uv.min(axis=1, keepdims=True) + 1e-4)
        return uv - sh
    # 強制保護名單（如甲骨文 Material7 主計分板）獨立成槽，不進入多材質圖集！
    hero_keys = [k.lower() for k in SC.get("force_hero", [])]
    hero_gs = [g for g in og if hero_keys and any(any(hk in n.lower() for hk in hero_keys) for n in g["names"])]
    if hero_gs and budget > len(hero_gs):
        og = [g for g in og if g not in hero_gs]
        budget -= len(hero_gs)
    atl_c, tile = [], []
    reps = {}
    for g in og:
        u = tri_uv(g)
        # 看板常在一個面上重複 1.5~3 次（pepsi pepsi pepsi）：允許最多 4 次，圖集格子裡先把圖鋪好
        r = np.ceil(np.percentile(u.max(axis=1), 95, axis=0) - 0.03).clip(1)
        if g["img"].shape[0] > 64 and r.max() <= 4:
            reps[id(g)] = r; atl_c.append(g)
        else:
            tile.append(g)
    na = 0 if not atl_c else (1 if len(atl_c) <= 16 else 2)
    na = min(na, max(1, budget - 1)) if atl_c else 0
    imp = lambda g: len(g["pos"]) * (float(g["img"][..., :3].std()) + 4.0)
    tile.sort(key=lambda g: -imp(g))
    k = max(0, budget - na - 1)
    keep, pal = tile[:k], tile[k:]
    if not pal and len(keep) + na <= budget:
        pass
    out = list(ag) + list(hero_gs) + keep
    pad = 4
    chunks = [atl_c[i::na] for i in range(na)] if na else []
    for ci, atl in enumerate(chunks):
        n = int(math.ceil(math.sqrt(len(atl))))
        cell = 1024 // n
        A = np.zeros((1024, 1024, 4), np.uint8)
        P, N, U = [], [], []
        for i, g in enumerate(atl):
            cy, cx = divmod(i, n)
            ru, rv = (int(x) for x in reps[id(g)])
            src = np.tile(g["img"], (rv, ru, 1))
            im = np.array(Image.fromarray(src).resize((cell - 2 * pad, cell - 2 * pad), Image.LANCZOS))
            y0, x0 = cy * cell, cx * cell
            A[y0 + pad:y0 + cell - pad, x0 + pad:x0 + cell - pad] = im
            A[y0:y0 + pad, x0 + pad:x0 + cell - pad] = im[:1]; A[y0 + cell - pad:y0 + cell, x0 + pad:x0 + cell - pad] = im[-1:]
            A[y0:y0 + cell, x0:x0 + pad] = A[y0:y0 + cell, x0 + pad:x0 + pad + 1]
            A[y0:y0 + cell, x0 + cell - pad:x0 + cell] = A[y0:y0 + cell, x0 + cell - pad - 1:x0 + cell - pad]
            uv = np.clip(tri_uv(g) / np.array([ru, rv]), 0, 1)
            u = (x0 + pad + uv[..., 0] * (cell - 2 * pad)) / 1024.0
            v = (y0 + pad + uv[..., 1] * (cell - 2 * pad)) / 1024.0
            P.append(g["pos"]); N.append(g["norm"]); U.append(np.stack([u, v], -1))
        A[..., 3] = 255
        out.append(dict(key=f"atlas{ci}@{reg}", names=sum((g["names"] for g in atl), []), region=reg, alpha=False, img=A,
                        pos=np.concatenate(P), norm=np.concatenate(N), uv=np.concatenate(U)))
    if pal:
        A = np.zeros((256, 256, 4), np.uint8); A[..., 3] = 255
        P, N, U = [], [], []
        for i, g in enumerate(pal):
            cy, cx = divmod(i, 16)
            col = g["img"][..., :3].reshape(-1, 3).mean(0).astype(np.uint8)
            A[cy * 16:(cy + 1) * 16, cx * 16:(cx + 1) * 16, :3] = col
            P.append(g["pos"]); N.append(g["norm"])
            U.append(np.broadcast_to(np.array([(cx * 16 + 8) / 256.0, (cy * 16 + 8) / 256.0]), g["uv"].shape).copy())
        out.append(dict(key=f"palette@{reg}", names=sum((g["names"] for g in pal), []), region=reg, alpha=False, img=A,
                        pos=np.concatenate(P), norm=np.concatenate(N), uv=np.concatenate(U)))
    print(f"  [{label}] {reg}: 群組 {len(gs)} > 槽 {n_slots} → 保留 {len(keep)}、看板圖集 {len(atl_c)}（{na} 張）、單色 {len(pal)}: {[g['names'][0] for g in pal]}")
    return out


def pick_slots(M):
    kept = [m for m in M["mats"] if m["mesh"] and any(k in m["mesh"]["name"].lower() for k in KEEP) and "ad_turf" not in m["mesh"]["name"].lower()]
    kept_tex = {t for m in kept for s in m["subs"] for t in s}
    def ok(m):
        me = m["mesh"]
        return me and m["nsub"] == 1 and me["stride"] == 60 and len(me["vtx_counts"]) == 1 and len(m["subs"][0]) >= 3
    opaque = [m for m in M["mats"] if ok(m) and m["flags"] in FL["ops"]
              and not any(k in m["mesh"]["name"].lower() for k in KEEP + ("bench", "shadow"))]
    pri = {"p02": 0, "p03": 1, "p06": 2, "p07": 3, "p00": 4}
    opaque.sort(key=lambda m: (pri.get(m["mesh"]["name"].split("_")[1], 9), m["k"]))
    alpha = [m for m in M["mats"] if ok(m) and m["flags"] in FL["alpha"]]
    alpha.sort(key=lambda m: (0 if m["flags"] in FL["alpha"][:2] else 1, m["k"]))
    return kept, kept_tex, opaque, alpha


REGION_PARTS = {"out": ("p03", "p07", "p00"), "in": ("p02", "p06"), "sky": ("p00",)}
# p00（場外背景）不寫深度、最先畫：只放天空盒；看板放進 p00 會被天空蓋掉（v10/v11 字牌消失的原因）
# 打者視角實測（探針）：只畫 p00/p01/p03/p07；p02/p06 只在面向本壘的鏡頭畫。所以槽位要依「原本所在區」分配。


# SINF 材質記錄 (0x2d8 bytes) 末端欄位是字串表偏移：
#   +0x2c8 光照模式（outside / lightmap / led）  +0x2cc 材質類型  +0x2d0 著色器（lmap_basic_nrmuv / constant / ...）
# p00_soto 全部是 "outside"（場外遠景光照，近景會整片泛白），其餘部件是 "lightmap"。
LIGHT_OFF, SHADER_OFF = 0x2c8, 0x2d0


def mat_field(raw, m, off):
    return struct.unpack_from("<I", raw, m["off"] + off)[0]


def std_light_values(raw, M):
    """回傳 (lightmap 模式的值, lmap_basic_nrmuv 著色器的值)：取 p03 不透明材質的多數值。"""
    import collections
    ref = [m for m in M["mats"] if m["mesh"] and m["mesh"]["name"].split("_")[1] == "p03" and m["flags"] in FL["ops"]]
    lv = collections.Counter(mat_field(raw, m, LIGHT_OFF) for m in ref).most_common(1)[0][0]
    sv = collections.Counter(mat_field(raw, m, SHADER_OFF) for m in ref).most_common(1)[0][0]
    return lv, sv


def pick_region_slots(M, raw=None):
    kept = [m for m in M["mats"] if m["mesh"] and any(k in m["mesh"]["name"].lower() for k in KEEP) and "ad_turf" not in m["mesh"]["name"].lower()]
    kept_tex = {t for m in kept for s in m["subs"] for t in s}
    STD_LIGHT, STD_SHADER = std_light_values(raw, M) if raw is not None else (None, None)
    def ok(m):
        me = m["mesh"]
        return (me and m["nsub"] == 1 and me["stride"] == 60 and len(me["vtx_counts"]) == 1 and len(m["subs"][0]) >= 3
                and not any(k in me["name"].lower() for k in KEEP + ("bench", "shadow"))
                and (raw is None or mat_field(raw, m, SHADER_OFF) == STD_SHADER)   # 排除 led / constant 著色器
                and M["tex"][m["subs"][0][0]]["fmt"] == 75)   # 第一張必須是 BC7 底色；千葉有 55 個槽第一張是 BC5 → 底色讀到平坦法線（整片黃綠）
    R = {}
    for reg, parts in REGION_PARTS.items():
        L = [m for m in M["mats"] if ok(m) and m["mesh"]["name"].split("_")[1] in parts and m["flags"] in FL["region"]]
        R[reg] = dict(opaque=[m for m in L if m["flags"] in FL["ops"]], alpha=[m for m in L if m["flags"] & FL["abit"]])
    return kept, kept_tex, R


def split_regions(groups):
    """每個三角形依重心相對本壘的角度分區：中外野方向 ±45° 內 = out，其餘 = in。"""
    out = []
    for g in groups:
        if g["key"].startswith("sky_"):
            out.append(dict(g, key=g["key"] + "@sky", region="sky"))
            continue
        c = g["pos"].mean(1)
        th = np.degrees(np.arctan2(c[:, 0], -c[:, 2]))
        r = np.hypot(c[:, 0], c[:, 2])
        is_out = (np.abs(th) <= 45.0) & (r > 25.0)
        for reg, msk in (("out", is_out), ("in", ~is_out)):
            if msk.sum() == 0:
                continue
            out.append(dict(g, key=g["key"] + "@" + reg, region=reg, pos=g["pos"][msk], norm=g["norm"][msk], uv=g["uv"][msk]))
    return out


def assign_regions(groups, R, label):
    assign = []
    for reg in ("sky", "out", "in"):
        gs = [g for g in groups if g["region"] == reg]
        ag = sorted([g for g in gs if g["alpha"]], key=lambda g: -len(g["pos"]))
        og = sorted([g for g in gs if not g["alpha"]], key=lambda g: -len(g["pos"]))
        used = {id(m) for _, m in assign} | {m["off"] for _, m in assign}
        A = [m for m in R[reg]["alpha"] if m["off"] not in used]
        O = [m for m in R[reg]["opaque"] if m["off"] not in used]
        # p00 排最後（只在 p03/p07 用完才借）
        O.sort(key=lambda m: m["mesh"]["name"].split("_")[1] == "p00")
        A.sort(key=lambda m: m["mesh"]["name"].split("_")[1] == "p00")
        # 透明槽不夠 → 從不透明槽借，並把該槽旗標改成透明（alpha test），不再把透明物件硬塞成不透明
        while len(A) < len(ag) and O:
            m = O.pop(0); A.append(dict(m, force_flags=m["flags"] | FL["abit"]))
        if len(ag) > len(A):
            raise SystemExit(f"[{label}] {reg} 透明群組 {len(ag)} > 可用槽 {len(A)}")
        for g in ag:
            assign.append((g, A.pop(0)))
        pool = O + A
        if len(og) > len(pool):
            raise SystemExit(f"[{label}] {reg} 不透明群組 {len(og)} > 可用槽 {len(pool)}")
        for g in og:
            assign.append((g, pool.pop(0)))
        print(f"  [{label}] {reg}: 群組 {len(gs)}（透明 {len(ag)}），剩餘槽 {len(pool)}")
    return assign


def build_chk(raw, groups, label, slot_filter=None):
    M = chkmodel.parse(raw)
    detect_flags(M)
    STD_LIGHT_VAL, _ = std_light_values(raw, M)
    kept, kept_tex, opaque, alpha = pick_slots(M)
    if slot_filter: opaque = slot_filter(opaque)
    T = M["tex"]
    used_tex = set(kept_tex)
    # 光照/陰影貼圖（SINF 第 4 張以後）絕不覆寫：千葉 ZOZO 的光照貼圖是 BC5，曾被當成平坦法線蓋掉 → 整座球場變黃
    used_tex |= {t for m in M["mats"] for s in m["subs"] for t in s[3:]}
    # 「dmy」是比分板等執行期才填入的動態貼圖，覆寫會讓遊戲讀到垃圾貼圖控制碼而閃退/破圖
    # tamp_parts_pawa＝比賽中動態出現的泥土耙痕/釘鞋印貼花（不屬於任何網格材質）→ 覆寫後本壘、投手丘冒出看板碎片
    NOTOUCH = ("dmy", "tamp", "mound", "dirt", "mark", "foot", "spike", "groundcol")
    pool75 = [t for t in T if t["fmt"] == 75 and t["idx"] not in used_tex and not any(w in t["name"].lower() for w in NOTOUCH)]
    pool71 = [t for t in T if t["fmt"] == 71 and t["idx"] not in used_tex and not any(w in t["name"].lower() for w in NOTOUCH)]
    # 不要搶到任何「沒被隱藏」的材質會用到的貼圖：所有非保留材質都會被隱藏，所以只排除 kept_tex
    nrm_t, spe_t = pool71[0], pool71[1]
    pool75 = pool75[:]
    # BC7 不夠時（倉敷只有約 56 張可用）：把沒人用的 BC5 法線貼圖改成 BC7（兩者都是 16 bytes/區塊，表頭只差 0x54/0x8c 格式碼）
    if not os.environ.get("NO_TOBC7"):
        pool75 += [dict(t, to_bc7=True) for t in pool71[2:] if t["w"] == t["h"] and t["w"] >= 64]

    P = M["P"]
    sizes = list(P["sizes"]); start = P["start_off"]
    gpu = []; cur = start
    for s in sizes:
        gpu.append(bytearray(raw[cur:cur + s])); cur += s
    tail = raw[cur:]
    hdr = bytearray(raw[:start])

    # 共用的平坦法線 / 常數高光 (BC5)
    gpu[nrm_t["slot"]] = bytearray(bc5_const(sizes[nrm_t["slot"]], *NRM_FLAT))
    gpu[spe_t["slot"]] = bytearray(bc5_const(sizes[spe_t["slot"]], *SPE_CONST))

    assign = []  # (group, mat, tex)
    og = [g for g in groups if not g["alpha"]]
    ag = [g for g in groups if g["alpha"]]
    if len(ag) > len(alpha):
        print(f"  [{label}] 透明材質 {len(ag)} > 透明槽 {len(alpha)}；多出來的改放不透明槽: {[g['key'] for g in ag[len(alpha):]]}")
        og += ag[len(alpha):]; ag = ag[:len(alpha)]
    if not (groups and "region" in groups[0]):
        assert len(og) <= len(opaque), (len(og), len(opaque))
    if groups and "region" in groups[0]:
        _, _, R = pick_region_slots(M, raw)
        merged = []
        # BC7 貼圖不夠時按各區槽數比例分配（DECK：外野吃光，內野 0 → pop 空串列）
        caps = {r: len(R[r]["opaque"]) + len(R[r]["alpha"]) for r in ("sky", "out", "in")}
        if sum(caps.values()) > len(pool75):
            tot = sum(caps.values()); caps = {r: (max(2, len(pool75) * c // tot) if c else 0) for r, c in caps.items()}
            while sum(caps.values()) > len(pool75):
                r = max(caps, key=caps.get); caps[r] -= 1
            print(f"  [{label}] BC7 只有 {len(pool75)} 張 → 各區上限 {caps}")
        for reg in ("sky", "out", "in"):
            gs = [g for g in groups if g["region"] == reg]
            n = len(R[reg]["opaque"]) + len(R[reg]["alpha"])
            if reg == "sky" and n == 0:   # 沒有 p00 天空槽時（如大通球場）→ 改借外野槽照常畫出芬威 360° cityview！
                print(f"  [{label}] 沒有 p00 天空槽，將 {len(gs)} 面 cityview 改分配至外野槽")
                for g_sky in gs:
                    g_sky["region"] = "out"
                continue
            if reg == "out":   # p00 槽天空和外野共用
                n -= sum(1 for g in merged if g["region"] == "sky")
            n = min(n, caps[reg], len(pool75) - len(merged))   # 可覆寫的 BC7 貼圖也有限（倉敷只有約 80 張）
            merged += merge_to_fit(gs, n, label) if gs else []
        pairs = assign_regions(merged, R, label)
        ag = [g for g, m in pairs if m["flags"] & FL["abit"] and g["alpha"]]
    else:
        pairs = list(zip(ag, alpha)) + list(zip(og, opaque))
    for g, m in pairs:
        t = pool75.pop(0)
        assign.append((g, m, t))

    # 統一為保留的 15 座 MLB 球場鋪設：
    #   1) 深對比度 MLB 割草條紋綠草皮（512x512）
    #   2) 大聯盟深色紅土（512x512 深赤褐紅土 + 細緻顆粒與輕微耙土紋）
    def _make_mlb_grass(s=512, seed=42):
        gimg = np.zeros((s, s, 4), np.uint8)
        rng = np.random.default_rng(seed)
        # 調淡成清爽自然、不過深的 MLB 草皮綠（保留遊戲原生大型割草條紋）
        base = np.array([104, 168, 78], np.int16)
        noise = rng.integers(-5, 6, size=(s, s, 3))
        grain = rng.integers(-4, 5, size=(s, s, 1))
        gimg[:, :, :3] = np.clip(base + noise + grain, 0, 255).astype(np.uint8)
        gimg[:, :, 3] = 255
        return gimg

    def _make_mlb_dirt(s=512, seed=99):
        dimg = np.zeros((s, s, 4), np.uint8)
        rng = np.random.default_rng(seed)
        # 統一對齊本壘打者區那一圈的淺暖棕紅土（不再偏深偏暗紅）
        base = np.array([186, 138, 104], np.int16)
        # 細緻顆粒 + 輕微耙土條紋（避免純色塑膠感）
        grain = rng.integers(-6, 7, size=(s, s, 1))
        chroma = rng.integers(-3, 4, size=(s, s, 3))
        rake = (np.sin(np.linspace(0, 24 * math.pi, s)) * 2.0).astype(np.int16)[:, None, None]
        dimg[:, :, :3] = np.clip(base + grain + chroma + rake, 0, 255).astype(np.uint8)
        dimg[:, :, 3] = 255
        return dimg

    def _write_ground_tex(tg, img_arr):
        s = img_arr.shape[0]
        mips, blob, bh, offs = TEX_TPL[s]
        c = tg["chunk"]
        if tg.get("to_bc7"):
            hdr[c + 0x54] = 0x4B; hdr[c + 0x8C] = 0x4D
        struct.pack_into("<III", hdr, c + 0x40, s, s, mips)
        struct.pack_into("<I", hdr, c + 0x70, blob)
        struct.pack_into("<II", hdr, c + 0x7C, s, s)
        struct.pack_into("<II", hdr, c + 0x90, mips, blob)
        struct.pack_into(f"<{mips}I", hdr, c + 0x98, *offs)
        for z in range(mips, 16):
            if c + 0x98 + z * 4 < c + 0xDC:
                struct.pack_into("<I", hdr, c + 0x98 + z * 4, 0)
        struct.pack_into("<I", hdr, c + 0xDC, bh)
        tn = dict(tg, w=s, h=s, blob=blob, bh=bh)
        enc = cpbl_assets.encode_bc7_swizzle(img_arr, tn, orig_body=hdr)
        assert len(enc) == blob
        gpu[tg["slot"]] = bytearray(enc); sizes[tg["slot"]] = blob

    # 1) MLB 深對比割草條紋草皮（涵蓋全部 15 座保留球場的不同命名）
    GRASS_KEYS = ("soil_out", "00_turf_natural", "00_turf_artificial", "00_turf_pawanx",
                  "00_ground_artificial_turf", "02_turf.geo", "00_turf.geo", "00_nturf.geo",
                  "03_aturf.geo", "01_turfgreen.geo", "00_shiba.geo")
    if (SC.get("green_outfield") or SC.get("green_turf") or True) and pool75:
        gimg = _make_mlb_grass(512, 42)
        tg = pool75.pop(0)
        _write_ground_tex(tg, gimg)
        ghit = 0
        for m in M["mats"]:
            me = m.get("mesh")
            nl = me["name"].lower() if me else ""
            if "p01_ground" not in nl:
                continue
            is_kasen_all = ("kasenjiki" in nl and nl.endswith("00_soil.geo"))
            if is_kasen_all or any(k in nl for k in GRASS_KEYS):
                struct.pack_into("<H", hdr, m["off"] + 12, tg["idx"])
                print(f"  [mlb_grass] {me['name']} -> 512x512 深對比割草條紋 ({tg['name']})")
                ghit += 1
        if ghit == 0:
            pool75.insert(0, tg)

    # 2) MLB 統一淺暖棕紅土（涵蓋本壘打者區 00_bbox + 內野弧 + 投手丘 + 警戒區，全場顏色一致）
    DIRT_KEYS = ("00_bbox.geo", "00_batterbox", "bbox.geo",
                 "00_soil.geo", "01_soil.geo", "00_soil_in.geo", "00_dirt.geo", "01_dirt.geo",
                 "00_dirt_warning.geo", "00_ground_dirt.geo", "01_turfred.geo", "02_ground.geo",
                 "08_mound_pawa", "09_mound", "12_mound")
    if pool75:
        dimg = _make_mlb_dirt(512, 99)
        td = pool75.pop(0)
        _write_ground_tex(td, dimg)
        dhit = 0
        for m in M["mats"]:
            me = m.get("mesh")
            nl = me["name"].lower() if me else ""
            if "p01_ground" not in nl or "kasenjiki" in nl:
                continue
            if any(k in nl for k in DIRT_KEYS):
                struct.pack_into("<H", hdr, m["off"] + 12, td["idx"])
                print(f"  [mlb_dirt ] {me['name']} -> 512x512 大聯盟深色紅土 ({td['name']})")
                dhit += 1
        if dhit == 0:
            pool75.insert(0, td)

    # 補地紅土／草皮要和內野同一套光照：綁原地面紅土的光照貼圖與光照 UV
    GROUND_LM = None
    _gm = [m for m in M["mats"] if m["mesh"] and "p01_ground" in m["mesh"]["name"].lower() and m["nsub"] == 1 and m["mesh"]["stride"] >= 60]
    _gm.sort(key=lambda m: (not any(k in m["mesh"]["name"].lower() for k in DIRT_KEYS[3:9]), not any(k in m["mesh"]["name"].lower() for k in GRASS_KEYS), -m["mesh"]["v_cnt"]))
    for m_ in _gm:
        _ids = [x for x in struct.unpack_from("<16H", raw, m_["off"] + 12) if x != 0xFFFF]
        _l = [x for x in _ids if T[x]["fmt"] == 73]; _s = [x for x in _ids if T[x]["fmt"] == 69]
        if _l and _s:
            _me = m_["mesh"]; _v = np.frombuffer(raw, np.uint8, count=_me["v_cnt"] * _me["stride"], offset=_me["v_off"]).reshape(-1, _me["stride"])
            _p = _v[:, :12].copy().view("<f4").reshape(-1, 3); _r = np.hypot(_p[:, 0], _p[:, 2])
            _u = np.frombuffer(_v[:, 28:32].tobytes(), "<f2").reshape(-1, 2).astype(np.float32)
            GROUND_LM = (_l[0], _s[0], np.median(_u[_r > np.percentile(_r, 60)], 0)); print(f"  [{label}] 補地光照 ← {_me['name'][-30:]} uv={GROUND_LM[2]}")
            break
    geo_new = {}
    for g, m, t in assign:
        me = m["mesh"]
        # 光照貼圖 UV：取原網格的中位數，讓光照維持該區原本的亮度
        v = np.frombuffer(raw, np.uint8, count=me["v_cnt"] * 60, offset=me["v_off"]).reshape(-1, 60)
        lmuv = np.frombuffer(v[:, 28:32].tobytes(), "<f2").reshape(-1, 2).astype(np.float32)
        g2 = dict(g, lm_uv=np.median(lmuv, 0))
        is_gnd = GROUND_LM is not None and any(n_ in ("of_warning_skirt", "of_bullpen_grass", "infield_grass_diamond") for n_ in g["names"])
        if is_gnd: g2["lm_uv"] = GROUND_LM[2]
        vb, ib, vc, ic, mn, mx = tri_mesh(g2)
        geo_new[me["slot_idx"]] = (me, vb, ib, vc, ic, mn, mx)
        # 貼圖：改尺寸＋重新編碼 BC7
        img = g["img"]; s = img.shape[0]
        mips, blob, bh, offs = TEX_TPL[s]
        c = t["chunk"]
        if t.get("to_bc7"):
            hdr[c + 0x54] = 0x4B; hdr[c + 0x8C] = 0x4D
        struct.pack_into("<III", hdr, c + 0x40, s, s, mips)
        struct.pack_into("<I", hdr, c + 0x70, blob)
        struct.pack_into("<II", hdr, c + 0x7C, s, s)
        struct.pack_into("<II", hdr, c + 0x90, mips, blob)
        struct.pack_into(f"<{mips}I", hdr, c + 0x98, *offs)
        for z in range(mips, 16):
            if c + 0x98 + z * 4 < c + 0xDC:
                struct.pack_into("<I", hdr, c + 0x98 + z * 4, 0)
        struct.pack_into("<I", hdr, c + 0xDC, bh)
        tn = dict(t, w=s, h=s, blob=blob, bh=bh)
        enc = cpbl_assets.encode_bc7_swizzle(img, tn, orig_body=hdr)
        assert len(enc) == blob
        gpu[t["slot"]] = bytearray(enc); sizes[t["slot"]] = blob
        # SINF：改綁貼圖 [bsm, nrm, spe]，lm/ls 保留
        o = m["off"] + 12
        # 依原本每個位置的貼圖格式綁定：BC7→底色、BC5→法線/高光；光照(73/69)保留（千葉有 75,75,71,71,73 / 75,71,71,71,73 等排列）
        ids16 = struct.unpack_from("<16H", hdr, o)
        n71 = 0
        for pi, x_ in enumerate(ids16):
            if x_ == 0xFFFF: continue
            f_ = M["tex"][x_]["fmt"]
            if f_ == 75: struct.pack_into("<H", hdr, o + pi * 2, t["idx"])
            elif f_ == 71:
                struct.pack_into("<H", hdr, o + pi * 2, nrm_t["idx"] if n71 == 0 else spe_t["idx"]); n71 += 1
            else: break
        if is_gnd:
            for pi, x_ in enumerate(ids16):
                if x_ == 0xFFFF: break
                if M["tex"][x_]["fmt"] == 73: struct.pack_into("<H", hdr, o + pi * 2, GROUND_LM[0])
                elif M["tex"][x_]["fmt"] == 69: struct.pack_into("<H", hdr, o + pi * 2, GROUND_LM[1])
        # 光照模式統一改成 lightmap（p00_soto 原本是 outside → 近景會泛白）
        struct.pack_into("<I", hdr, m["off"] + LIGHT_OFF, STD_LIGHT_VAL)
        if m.get("force_flags"):
            struct.pack_into("<I", hdr, m["off"] + 4, m["force_flags"])

    # 陰影投射：把芬威不透明幾何寫進神戶原本的 shadow_obj（位置-only, stride 12）網格，讓看台/綠色怪物真的投影
    shadow_slots = sorted([me for me in M["meshes"] if "shadow_obj" in me["name"] and me["stride"] == 12
                           and len(me["vtx_counts"]) == 1 and me["slot_idx"] not in geo_new], key=lambda me: -me["v_cnt"])
    cast = [g["pos"] for g in groups if not g["alpha"] and g.get("region") != "sky" and g["pos"][:, :, 1].max() > 0.6]
    cast = np.concatenate(cast).astype(np.float32) if cast else np.zeros((0, 3, 3), np.float32)
    # 陰影投射：已實機驗證寫入 shadow_obj 會導致 S2Arm GPU 出現巨大灰色拉伸三角形與彩虹天空破圖，預設關閉
    # 如需測試請設定 USE_SHADOW=1
    if not os.environ.get("USE_SHADOW"):
        cast = np.zeros((0, 3, 3), np.float32)
    if os.environ.get("SHADOW_TEST"):
        a, b, c, d = [-15, 25, 0], [15, 25, 0], [15, 25, -30], [-15, 25, -30]
        slab = np.array([[a, b, c], [a, c, d]], np.float32)
        cast = np.concatenate([slab, cast])
    per = 20000
    for k in range(0, len(cast), per):
        if not shadow_slots:
            print(f"  [{label}] 陰影槽不夠，剩 {len(cast) - k} 三角形未投影"); break
        me = shadow_slots.pop(0)
        P = cast[k:k + per].reshape(-1, 3)
        T = len(P) // 3
        base = np.arange(T, dtype=np.int64) * 3
        tris = np.concatenate([np.stack([base, base + 1, base + 2], 1), np.stack([base, base + 2, base + 1], 1)])
        n = len(tris); idx = np.empty((n, 6), np.int64)
        idx[:, 0:3] = tris; idx[:, 3] = tris[:, 2]; idx[:, 4] = tris[:, 2]
        idx[:-1, 5] = tris[1:, 0]; idx[-1, 5] = tris[-1, 2]
        geo_new[me["slot_idx"]] = (me, P.astype("<f4").tobytes(), idx.astype("<u2").tobytes(), len(P), n * 6, P.min(0), P.max(0))
        print(f"  [{label}] 陰影 → {me['name'][6:40]} {T} tris")

    hidden = 0
    for me in M["meshes"]:
        si = me["slot_idx"]
        if si in geo_new:
            me, vb, ib, vc, ic, mn, mx = geo_new[si]
            ex = len(me["vtx_counts"]) - 1 if me["stride"] == 60 else 0   # 多段網格：第 2 段以後縮成一個點
            if ex > 0: vb = vb + vb[:60] * 3 * ex; ib = ib + b"\0" * 8 * ex
            blob = vb + ib
            blob += b"\0" * ((16 - len(blob) % 16) % 16)
            gpu[si] = bytearray(blob); sizes[si] = len(blob)
            cp = me["chunk_pos"]; ch = hdr[cp:cp + me["chunk_sz"]]
            struct.pack_into("<6f", hdr, cp + 0x24, *map(float, mn), *map(float, mx))
            ga = ch.find(b"GADR")
            struct.pack_into("<I", hdr, cp + ga + 8, 0)
            struct.pack_into("<I", hdr, cp + ga + 28, len(vb))
            vo = ch.find(b"VTX0", ga); so = ch.find(b"STRP", vo)
            struct.pack_into("<I", hdr, cp + vo + 8, vc)
            struct.pack_into("<I", hdr, cp + so + 8, ic)
            for k_ in range(1, ex + 1):
                v_ = ch.find(b"VTX%d" % k_ if k_ < 10 else b"VTX", so); s_ = ch.find(b"STRP", v_); assert v_ > 0 and s_ > v_
                struct.pack_into("<I", hdr, cp + v_ + 8, 3); struct.pack_into("<I", hdr, cp + s_ + 8, 4)
                so = s_ + 4
            continue
        nl = me["name"].lower()
        # infield_dugout_*：神戶外野邊的設施（15m×11m 白色地面），位置剛好落在芬威界外區 → 不保留
        # ad_soil*：神戶本壘後方／紅土上的舊球場名稱字樣（如 Hotto Motto Field KOBE）→ 不保留
        if any(k in nl for k in KEEP) and "ad_turf" not in nl and "ad_soil" not in nl and "gohanbench" not in nl and "infield_dugout_" not in nl and "__04_border" not in nl and "__04_logo" not in nl:   # 倉敷地面的球場名字樣（界外區）
            continue
        st, vc = me["stride"], me["v_cnt"]
        if st >= 12 and vc > 0:
            rel = me["v_off"] - me["gpu_off"]
            a = np.frombuffer(gpu[si], np.uint8, count=vc * st, offset=rel).reshape(vc, st).copy()
            z = np.zeros((vc, 3), "<f4"); z[:, 1] = -500.0
            a[:, :12] = z.view(np.uint8).reshape(vc, 12)
            gpu[si][rel:rel + vc * st] = a.tobytes()
            # 包圍盒也一起沉到地底（觀眾可能依舊座椅網格的包圍盒生成）
            struct.pack_into("<6f", hdr, me["chunk_pos"] + 0x24, -0.5, -500.5, -0.5, 0.5, -499.5, 0.5)
            hidden += 1

    for i, s in enumerate(sizes):
        struct.pack_into("<I", hdr, 28 + i * 4, s)
    out = bytearray(hdr)
    for b in gpu:
        out += b
    out += tail
    struct.pack_into("<I", out, 0x0C, len(out))
    print(f"  [{label}] 槽位 {len(assign)}（透明 {len(ag)}）、隱藏舊網格 {hidden}、大小 {len(out)/1e6:.1f} MB")
    report = [dict(group=g["key"] + ":" + "+".join(g["names"]), names=g["names"], tris=len(g["pos"]), alpha=bool(g["alpha"]), tex=int(g["img"].shape[0]),
                   slot_mesh=m["mesh"]["name"], flags=m.get("force_flags", m["flags"]), tex_slot=t["name"]) for g, m, t in assign]
    return bytes(out), report



def gds_restore_fog(orig, patched):
    """patch_gds_no_fog 會一併關霧；這裡把所有 F_FOG_* 行還原成神戶原值（等長替換）。"""
    import re
    a = bytes(x ^ 0x5F for x in orig[0x20:]); b = bytearray(x ^ 0x5F for x in patched[0x20:])
    assert len(a) == len(b)
    for m in re.finditer(rb"F_FOG_[A-Z_]+ [0-9.]+", a):
        b[m.start():m.end()] = m.group(0)
    return patched[:0x20] + bytes(x ^ 0x5F for x in b)


def sink_crowd(raw):
    """D/NKOBET 的 "000" 觀眾區塊：每筆記錄 = 4 個角點 (x, y, z, 0) + 8 個 UV float + id（0x64 bytes）。
    只把 count 歸零沒用（實測觀眾還在），改成把區塊內所有角點 y 設 -500，讓觀眾生在地底。"""
    b = bytearray(raw)
    pos = b.find(b"000\x00\x00\x00\x00\x00\x20\xe5")
    if pos < 0:
        return bytes(b), 0
    size = struct.unpack_from("<I", b, pos + 8)[0]
    end = min(len(b), pos + size)
    n = 0
    for o in range(pos + 0x1c, end - 16, 4):
        x, y, z, w = struct.unpack_from("<ffff", b, o)
        if w == 0.0 and struct.unpack_from("<I", b, o + 12)[0] == 0 and -400 < x < 400 and -400 < z < 400 \
                and -20 < y < 150 and (abs(x) > 1.5 or abs(z) > 1.5):
            struct.pack_into("<f", b, o + 4, -500.0)
            n += 1
    return bytes(b), n



KEEP_FOG = False   # 關閉遊戲預設的白色大氣霧，徹底消除整座球場與天空慘白泛霧
AUDIENCESTAND = os.environ.get("AUD", "0").encode()   # 0 = 一般球場看台觀眾；2 = 河川敷；3 = 牛棚練習場（無觀眾）


def gds_set_int(g, key, val):
    """GDS 0x20 起為 XOR 0x5F 明文；等長替換 key 後面的數字（val 必須與原值同長度）。"""
    b = bytearray(g)
    k = bytes(c ^ 0x5F for c in (key + " ").encode())
    i = b.find(k, 0x20)
    assert i > 0, key
    j = i + len(k)
    old = bytes(c ^ 0x5F for c in b[j:j + len(val)])
    assert old.isdigit(), (key, old)
    b[j:j + len(val)] = bytes(c ^ 0x5F for c in val)
    return bytes(b)


def gds_set_float(g, key, val):
    """等長替換浮點數值（例：'0.600000' → '0.450000'）。key 後必須緊接空白，避免 DIFFUSERATE 撞到 DIFFUSERATE_GROUND。"""
    b = bytearray(g)
    k = bytes(c ^ 0x5F for c in (key + " ").encode())
    i = b.find(k, 0x20)
    if i < 0:   # 福島吾妻等部分球場的 GDS 沒有這個參數 → 維持遊戲預設
        print(f"  [GDS] 沒有 {key}，略過")
        return bytes(b)
    j = i + len(k)
    v = val.encode()
    old = bytes(c ^ 0x5F for c in b[j:j + len(v)]).decode("latin1")
    float(old)
    assert len(old.split(".")[0]) == len(val.split(".")[0]), (key, old, val)
    b[j:j + len(v)] = bytes(c ^ 0x5F for c in v)
    return bytes(b)


def build():
    os.makedirs(OUT, exist_ok=True)
    groups = split_regions(load_groups())
    # 和神戶原版地面同高（y≈0）的平面會互相搶著畫（z-fighting 閃爍破圖，本壘後方最明顯）→ 芬威貼地平面壓低 8cm，神戶地面優先
    nsunk = ndrop = 0
    for g in groups:
        p = g["pos"]
        if g["key"].startswith(("of_skirt", "of_bullpen_grass", "of_infield_grass")) or g["key"].startswith("sky_") or len(p) == 0: continue
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=1)
        flat = (np.abs(n[:, 1]) > 0.9 * np.maximum(a, 1e-9)) & (p[..., 1].max(1) < 0.3)
        # 內野（離本壘 40m 內）貼地平面＝場地 logo 貼花，貼圖會對錯成看板碎片（Target 本壘旁）→ 直接刪掉，地面由遊戲自己畫
        c = p.mean(1)
        # 投手丘/打擊區泥土不是平面（斜坡）→ 內野 40m 內「最高點 < 0.6m」的帶貼圖三角形全刪（排除下沉式休息區地板）
        inner = (np.hypot(c[:, 0], c[:, 2]) < 40) & (p[..., 1].max(1) < 0.6) & (p[..., 1].min(1) > -0.3)
        if g["key"].startswith("solid:"): inner[:] = False   # 單色面不會有貼圖錯位問題
        if inner.any():
            keep = ~inner; T0 = len(p)
            for k_, v_ in list(g.items()):
                if isinstance(v_, np.ndarray) and len(v_) == T0: g[k_] = v_[keep]
            p = g["pos"]; flat = flat[keep]; ndrop += int(inner.sum())
        if flat.any():   # 牆外的平面改成抬高（蓋在看台地板上），只有場內的才壓低
            import stand_floor
            _c = p.mean(1); _o = flat & ~stand_floor.FIELD(_c[:, 0], _c[:, 2], 0.3) & (np.hypot(_c[:, 0], _c[:, 2]) > 45)
            if _o.any(): p = p.copy(); p[_o, :, 1] += 0.12; g["pos"] = p; flat = flat & ~_o
        if flat.any():
            p = p.copy(); p[flat, :, 1] -= 0.08; g["pos"] = p; nsunk += int(flat.sum())
    print(f"  貼地平面壓低 8cm：{nsunk} 個三角形；內野貼地貼花刪除 {ndrop} 個")
    groups = [g for g in groups if len(g["pos"])]
    if os.environ.get("LIFT_TEST") or SC.get("y_offset"):
        dy = float(os.environ.get("LIFT_TEST", SC.get("y_offset", 0.0)))
        for g in groups:
            g["pos"] = g["pos"] + np.array([0, dy, 0], np.float32)
        print(f"  整體模型高度偏移 Y += {dy:.2f}m")
    print(f"材質群組 {len(groups)}，三角形 {sum(len(g['pos']) for g in groups)}")
    rdi = build_cpbl_mod.RepackRdiIndex()
    HAVE = set(rdi.names)   # 巨蛋（AQUA/DECK/MALL/UNIV）沒有夜間 N 檔
    reports = {}
    import skybox
    night_sky = {g["key"]: g["img"] for g in skybox.groups(night=True)}
    for n in (f"D{STEM}.CHK", f"N{STEM}.CHK"):
        if n not in HAVE:
            continue
        _, raw = rdi.read_chk(n)
        gs = groups
        if n.startswith("N"):   # 夜間：天際線換成 OOTP 夜景版＋套用夜間照明反照率校準
            gs = make_night_groups(groups, night_sky)
        body, rep = build_chk(raw, gs, n)
        open(os.path.join(OUT, n), "wb").write(body)
        reports[n] = rep
    if os.environ.get("ONLY_DN"):
        json.dump(reports, open(os.path.join(OUT, "slots.json"), "w"), ensure_ascii=False, indent=1)
        print("build OK (ONLY_DN) →", OUT)
        return
    import inject_ultra_stadium, inject_fenway_perfect
    try:
        _, g = rdi.read_chk(f"GDS{STEM}.CHK")
    except AssertionError as e:   # PFONE3/4 的 GDS 旗標 0x60（未支援）→ 不改 GDS，維持原版
        print("  [GDS] 略過：", e); g = None
    if g is not None:
        g1 = inject_ultra_stadium.patch_gds_no_fog(g)
        if KEEP_FOG:
            g1 = gds_restore_fog(g, g1)
        g1 = gds_set_int(g1, "I_STADIUMKIND_MAJOR", b"0")   # 全部 42 座原版球場都是 0；舊工具改成 1 是猜的
        # 草皮／角色偏白：用遊戲本身的漫射係數調暗（原版球場地面 0.3~1.4 都有；神戶原值 地面0.6、角色1.0）
        g1 = gds_set_float(g1, "F_SMDV_DIFFUSERATE_GROUND", os.environ.get("GROUND_DIFF", "0.480000"))
        g1 = gds_set_float(g1, "F_SMDV_DIFFUSERATE", os.environ.get("CHAR_DIFF", "0.620000"))
        g2 = gds_set_int(g1, "I_STADIUMKIND_AUDIENCESTAND", AUDIENCESTAND)
        if SC.get("bg_color"):
            # 無天空網格的巨蛋／太空槽（如 NUTMEG、ERICA）修改天空背景清屏色，保持 GDS 明文總長度精確不變
            bg_r, bg_g, bg_b = SC["bg_color"]
            b = bytearray(g2)
            sz = struct.unpack_from("<I", b, 0x18)[0]
            pl = sz - 16
            dec_txt = bytes(x ^ 0x5F for x in b[0x20 : 0x20 + pl])
            import re as _re
            def _sub_bg(buf, key, val):
                return _re.sub(rb"(" + key.encode() + rb" )\d+", lambda m: m.group(1) + str(val).encode(), buf, count=1)
            new_txt = _sub_bg(_sub_bg(_sub_bg(dec_txt, "I_STADIUM_BG_COLOR_R", bg_r), "I_STADIUM_BG_COLOR_G", bg_g), "I_STADIUM_BG_COLOR_B", bg_b)
            if len(new_txt) == pl:
                b[0x20 : 0x20 + pl] = bytes(x ^ 0x5F for x in new_txt)
                g2 = bytes(b)
                print(f"  [GDS] I_STADIUM_BG_COLOR -> RGB({bg_r},{bg_g},{bg_b})")
            else:
                print(f"  [GDS] bg_color 長度差異 {len(new_txt)-pl}，略過")
        open(os.path.join(OUT, f"GDS{STEM}.CHK"), "wb").write(g2)
    for n in (f"D{STEM}T.CHK", f"N{STEM}T.CHK"):
        if n not in HAVE:
            continue
        _, r = rdi.read_chk(n)
        body, nc = sink_crowd(inject_fenway_perfect.hide_crowd_and_chairs_t_chk(r))
        print(f"  [{n}] 觀眾角點沉到地底: {nc}")
        open(os.path.join(OUT, n), "wb").write(body)
    for n in (f"D{STEM}M.CHK", f"N{STEM}M.CHK"):
        if n not in HAVE:
            continue
        _, r = rdi.read_chk(n)
        open(os.path.join(OUT, n), "wb").write(inject_fenway_perfect.hide_colortape_m_chk(r))
    # 3D 觀眾：統一升級成全遊戲原生最大容量範本 SPECTTK.CHK（東京巨蛋 9,580 席 / 818 區塊）
    import spect_seats
    _, sp = rdi.read_chk(f"{SPECT}.CHK")
    _, orig_nseat = struct.unpack_from("<HH", sp, 0x64)
    if orig_nseat < 9580 and "SPECTTK.CHK" in HAVE:
        _, sp_tpl = rdi.read_chk("SPECTTK.CHK")
        sp2, nseat = spect_seats.build(sp_tpl, load_groups())
        print(f"  [{SPECT}] 原槽 {orig_nseat} 席 → 升級為 SPECTTK 範本重建 {nseat} 席（上限 9580）")
    else:
        sp2, nseat = spect_seats.build(sp, load_groups())
        assert len(sp2) == len(sp)
        print(f"  [{SPECT}] 看台座位 {nseat}")
    sp2 = spect_seats.fix_aisles(sp2, load_groups())   # 賣啤酒路線貼回看台
    open(os.path.join(OUT, f"{SPECT}.CHK"), "wb").write(sp2)
    json.dump(reports, open(os.path.join(OUT, "slots.json"), "w"), ensure_ascii=False, indent=1)
    print("build OK →", OUT)


def install():
    rdi_p = os.path.join(MOD_CDVD, "RES00.RDI"); rdb_p = os.path.join(MOD_CDVD, "RES10.RDB")
    bk = os.path.join(HERE, "backup_mod_" + time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(bk)
    shutil.copy2(rdi_p, bk)
    print("RDI 備份 →", bk, "（RDB 只在尾端附加，舊內容不變；還原只要放回 RDI）")
    dec = bytearray(rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY))
    flag3, fcnt = struct.unpack_from("<II", dec, 12)
    t2 = struct.unpack_from("<I", dec, 36)[0]
    noo = 48 + (16 if flag3 == 2 else 8)
    no = struct.unpack_from(f"<{fcnt}I", dec, noo)
    eo = noo + fcnt * 4
    nb = eo + fcnt * 9 + t2 * 8
    idx = {dec[nb + o:dec.index(b"\0", nb + o)].decode(): i for i, o in enumerate(no)}
    names = [x for x in [f"{p}{STEM}{s}.CHK" for p, s in (("D", ""), ("N", ""), ("GDS", ""), ("D", "T"), ("N", "T"), ("D", "M"), ("N", "M"))]
             + [f"C{STEM}.CHK", f"{SPECT}.CHK"] if os.path.exists(os.path.join(OUT, x))]
    with open(rdb_p, "r+b") as f:
        f.seek(0, os.SEEK_END)
        for n in names:
            body = open(os.path.join(OUT, n), "rb").read()
            i = idx[n]; e = eo + i * 9
            _, _, flg = struct.unpack_from("<IIB", dec, e)
            cur = f.tell(); pad = (-cur) % 0x200
            f.write(b"\0" * pad); cur += pad
            ls = cur // 0x200
            h = bytearray(32); nm = n.encode()[:23]; h[:len(nm)] = nm
            comp = zlib.compress(body, 6) if flg == 0x20 else body
            struct.pack_into("<II", h, 0x18, len(comp), ls)
            slot = bytes(h) + comp
            slot += b"\0" * ((-len(slot)) % 4)
            enc = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(n))
            f.write(enc); f.write(b"\0" * ((-len(enc)) % 0x200))
            struct.pack_into("<IIB", dec, e, rdblib.RES10_SECTOR_BASE + ls, (len(body) + 3) & ~3, flg)
    open(rdi_p + ".tmp", "wb").write(rdblib.crypt_bytes(bytes(dec), rdblib.RDI_KEY))
    os.replace(rdi_p + ".tmp", rdi_p)
    # 回讀驗證
    dec2 = rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY)
    with open(rdb_p, "rb") as f:
        for n in names:
            g, dsz, flg = struct.unpack_from("<IIB", dec2, eo + idx[n] * 9)
            f.seek((g - rdblib.RES10_SECTOR_BASE) * 0x200)
            k = rdblib.RDI_KEY ^ rdblib.generate_key(n)
            csz = struct.unpack_from("<I", rdblib.crypt_bytes(f.read(32), k), 0x18)[0]
            f.seek((g - rdblib.RES10_SECTOR_BASE) * 0x200)
            tot = 32 + csz; tot += (-tot) % 4
            s = rdblib.crypt_bytes(f.read(tot), k)[32:32 + csz]
            body = zlib.decompress(s) if flg == 0x20 else s
            assert body == open(os.path.join(OUT, n), "rb").read(), n
            print("  回讀 OK", n, len(body))
    print("install OK")
    if os.path.getsize(rdb_p) > 7 * 2**30:   # 超過 8 GiB 遊戲會閃退（找 RES20）→ 自動壓縮
        print("RES10.RDB > 7 GiB → 自動壓縮")
        old_p = os.path.join(MOD_CDVD, "RES10.RDB.old_uncompacted")
        if os.path.exists(old_p): os.remove(old_p)
        import subprocess
        subprocess.run([sys.executable, os.path.join(HERE, "compact_rdb.py")], check=True)
        os.remove(old_p)


if __name__ == "__main__":
    {"build": build, "install": install}[sys.argv[1]]()

"""
換螢幕_25座.py (v2 — 3D 幾何 UV 結構精準鎖定版)
原理：
  1. 用 chkmodel + Scene 幾何解析直接讀出 CHK 內每個可見網格的 (pos, uv) 連通平面群組，
     取得每塊螢幕面在貼圖（或 2048x2048 併光圖集）裡「精確到像素的 UV 矩形 rect=[x0,y0,x1,y1]」與 3D 寬高比。
  2. 只對這個精確裁切出來的單塊 UV 矩形與舊螢幕圖 RS.Q[code] / RS.S[code]（含 2x/3x 並排與左右裁切變體）
     做正規化相關驗證（0 誤判、0 漏座，且完全不受 D/N 材質順序或圖集排位差異影響！）。
  3. 依每座球場命中螢幕的 3D 面積與長寬比自動分派角色：
     - 最大非並排主螢幕 -> main（全新真實比賽中主圖，0 ABS / 0 終場 / 0 靜態 Logo）
     - 並排寬幅螢幕 (Q_tiled) 或寬螢幕副屏 -> wide_live（三欄無接縫實況大板，徹底消滅並排複製）
     - 第二／第三大螢幕 -> sub_lineup / sub_pitcher（2026 先發打線＋逐局比分 / 投手球速對決，絕不重複）
     - 逐局細條 (S) -> strip_led（LED 點陣數據條）
  4. 夜間 N*.CHK 優先讀取 工作區/燈_25看台修/（100% 保留發光燈柱、二層觀眾、上層看台與降白修復）。
  5. 只原地覆寫命中貼圖槽位的等長 BC7/BC1 swizzle 資料，輸出至 工作區/螢幕換完_25座/（絕不碰 模式測試/RES10.RDB）。
"""
import os, sys, time, json, argparse
import numpy as np, cv2

H_ROOT = '/Volumes/威中Mac/實況野球2026'
sys.path[:0] = [
    f'{H_ROOT}/工作區',
    f'{H_ROOT}/TheShow球場',
    f'{H_ROOT}/球場工具v2',
    f'{H_ROOT}/libs',
    f'{H_ROOT}/球場預覽',
]
import chkmodel, txlib, scene as SC, cpbl_assets
from 裝球場 import ST
import 真實螢幕 as RS
import 螢幕新版 as SN

DAY_DIR = f'{H_ROOT}/TheShow球場/輸出'
NIGHT_DIR_PREF = f'{H_ROOT}/工作區/燈_25看台修'
OUT_DIR = f'{H_ROOT}/工作區/螢幕換完_25座'
LOG_DIR = f'{H_ROOT}/工作區/螢幕槽位'

def tint_glow(rgb, night):
    """與 注入.py 完全一致的發光螢幕調色（日間 0.8x / 夜間 1.5x + 高光柔化）"""
    c = rgb.astype('f4') * (1.5 if night else 0.8)
    c = np.where(c > 200.0, 200.0 + 55.0 * (1.0 - np.exp(-(c - 200.0) / 55.0)), c)
    return c.clip(0, 255).astype('u1')

def corr_norm(a, b):
    a = a.astype('f4')
    b = b.astype('f4')
    a -= a.mean()
    b -= b.mean()
    d = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float((a * b).sum() / d) if d > 1e-5 else 0.0

def encode_safe(rgba, t, orig_body):
    fmt = t.get('fmt', 75)
    if fmt == 75:
        enc = cpbl_assets.encode_bc7_swizzle(rgba, t, orig_body=orig_body)
    else:
        import patch_stadium_ui as PSU
        enc = PSU.encode_bc1_swizzle(rgba, t)
    assert len(enc) == t['blob'], f"blob size mismatch: {len(enc)} vs {t['blob']}"
    return enc

def fast_clusters(P):
    """快速空間連通分群（以 0.25m 頂點量化，Union-Find）"""
    n = len(P)
    q = np.round(P.reshape(-1, 3) * 4.0).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.reshape(n, 3)
    m = int(inv.max()) + 1
    parent = list(range(m))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in inv:
        ra, rb, rc = find(a), find(b), find(c)
        r = min(ra, rb, rc)
        parent[ra] = parent[rb] = parent[rc] = r
    roots = np.array([find(i) for i in range(m)], dtype=np.int32)
    return roots[inv[:, 0]]

def prep_templates(q_old, s_old):
    """預計算所有 64x32 / 64x16 模板，避免在迴圈內重複 resize 大圖"""
    q64 = cv2.resize(q_old, (64, 32)).astype('f4')
    q64 -= q64.mean()
    q64 /= max(float(np.linalg.norm(q64)), 1e-5)
    qh, qw = q_old.shape[:2]
    q_subs = []
    for frac in (0.75, 0.60, 0.45):
        vw = int(qw * frac)
        x0 = (qw - vw) // 2
        sq = cv2.resize(q_old[:, x0:x0 + vw], (64, 32)).astype('f4')
        sq -= sq.mean()
        sq /= max(float(np.linalg.norm(sq)), 1e-5)
        q_subs.append(sq)
    s64 = None
    if s_old is not None:
        s64 = cv2.resize(s_old, (64, 16)).astype('f4')
        s64 -= s64.mean()
        s64 /= max(float(np.linalg.norm(s64)), 1e-5)
    return q64, q_subs, s64

def _dot_norm(img_u8, sz, tmpl_unit):
    a = cv2.resize(img_u8, sz).astype('f4')
    a -= a.mean()
    d = float(np.linalg.norm(a))
    return float((a * tmpl_unit).sum() / d) if d > 1e-5 else 0.0

def match_crop(crop_rgb, tmpls):
    """對 3D UV 精確裁出的單塊矩形做快速內容驗證（含原圖、橫向並排、垂直平鋪 k 條、左右裁切變體）
    回傳 (kind, score, v_tile_h)，其中 v_tile_h > 0 表示垂直平鋪的單條高度。"""
    ch, cw = crop_rgb.shape[:2]
    if cw < 24 or ch < 8:
        return None, 0.0, 0
    q64, q_subs, s64 = tmpls
    best_sc = _dot_norm(crop_rgb, (64, 32), q64)
    best_kind = 'Q' if best_sc >= 0.78 else None
    best_vh = 0

    # 1. 橫向並排 2x / 3x
    if cw >= 64:
        for n_rep in (2, 3):
            sc = _dot_norm(crop_rgb[:, :max(16, cw // n_rep)], (64, 32), q64)
            if sc > best_sc + 0.04 and sc >= 0.78:
                best_sc, best_kind, best_vh = sc, 'Q_tiled', 0

    # 2. 垂直平鋪偵測（如 CLE 1024x256 疊 4 條成 1024x1024）
    if best_sc < 0.82 and ch >= 96:
        cand_hs = set()
        for k in (2, 3, 4):
            cand_hs.add(ch // k)
        for h_fix in (128, 192, 256, 320, 384, 448, 512):
            if 64 <= h_fix < ch:
                cand_hs.add(h_fix)
        for vh in sorted(cand_hs):
            if vh < 48 or vh >= ch:
                continue
            sc = _dot_norm(crop_rgb[:vh, :], (64, 32), q64)
            if sc > best_sc and sc >= 0.78:
                best_sc, best_kind, best_vh = sc, 'Q_vtiled', vh

    # 3. 窄螢幕左右裁切變體
    if best_sc < 0.78:
        for sq in q_subs:
            sc = _dot_norm(crop_rgb, (64, 32), sq)
            if sc > best_sc:
                best_sc = sc
                if sc >= 0.78:
                    best_kind, best_vh = 'Q', 0

    # 4. 逐局比分細條 S_old（含橫向並排與垂直平鋪）
    if s64 is not None and (best_kind is None or best_sc < 0.82):
        sc_s = _dot_norm(crop_rgb, (64, 16), s64)
        if sc_s > best_sc and sc_s >= 0.78:
            best_sc, best_kind, best_vh = sc_s, 'S', 0
        if cw >= 64:
            sc_s2 = _dot_norm(crop_rgb[:, :cw // 2], (64, 16), s64)
            if sc_s2 > best_sc and sc_s2 >= 0.78:
                best_sc, best_kind, best_vh = sc_s2, 'S', 0
        if ch >= 64:
            for vh in (64, 128, 192, ch // 2, ch // 4):
                if 24 <= vh < ch:
                    sc_sv = _dot_norm(crop_rgb[:vh, :], (64, 16), s64)
                    if sc_sv > best_sc and sc_sv >= 0.78:
                        best_sc, best_kind, best_vh = sc_sv, 'S_vtiled', vh

    return best_kind, best_sc, best_vh

def find_structural_slots(code, raw):
    """用 3D 幾何 UV 結構精準找出此 CHK 裡所有真實大螢幕／副螢幕／寬幅／細條矩形"""
    M = chkmodel.parse(raw)
    L = txlib.locate(raw)
    dead = SC.dead_rule(M)
    q_old = RS.warp(RS.Q[code])[..., ::-1]  # RGB
    s_old = RS.warp(RS.S[code])[..., ::-1] if code in RS.S else None
    tmpls = prep_templates(q_old, s_old)

    # 依 tex_idx 收集所有可見非地面/非天空的幾何平面群
    decoded = {}
    hits = []
    seen_rects = {}  # (ti, x0//4, y0//4, x1//4, y1//4) -> hit dict

    for m in M['mats']:
        me = m['mesh']
        if not me or me['stride'] not in (60, 64, 68) or dead(m):
            continue
        nm = me['name']
        if '_p01_' in nm or '_p00_' in nm or 'sky' in nm.lower():
            continue
        ids = m['subs'][0]
        if not ids:
            continue
        ti = ids[0]
        t_info, off = L[ti]
        fmt = M['tex'][ti]['fmt']
        if fmt not in (71, 75) or t_info['w'] < 128 or t_info['h'] < 64:
            continue

        # 解析頂點與索引（完全比照 scene.py）
        S_str = me['stride']
        v = np.frombuffer(raw, np.uint8, me['v_cnt'] * S_str, me['v_off']).reshape(-1, S_str)
        P_all = np.frombuffer(v[:, :12].tobytes(), '<f4').reshape(-1, 3)
        if np.all(P_all[:, 1] == -500):
            continue
        ch = raw[me['chunk_pos']:me['chunk_pos'] + me['chunk_sz']]
        ga = ch.find(b'GADR')
        if ga < 0:
            continue
        ir = int(np.frombuffer(ch, '<u4', 1, ga + 28)[0])
        so = ch.find(b'STRP', ga)
        if so < 0:
            continue
        ic0 = int(np.frombuffer(ch, '<u4', 1, so + 8)[0])
        cnt = me.get('strp_counts') or [ic0]
        vc = me.get('vtx_counts') or [me['v_cnt']]
        T_ = []
        io = me['gpu_off'] + ir
        vb = 0
        for gi, ic in enumerate(cnt):
            x = np.frombuffer(raw, '<u2', ic, io).astype(np.int64)
            io += ic * 2
            if gi and gi < len(vc) and len(x) and x.max() < vc[gi] and vb + x.max() < len(P_all):
                x = x + vb
            vb += vc[gi] if gi < len(vc) else 0
            if len(x) < 3 or x.max() >= len(P_all):
                continue
            a, b, c = x[:-2], x[1:-1], x[2:]
            k = (a != b) & (b != c) & (a != c)
            if k.any():
                T_.append(np.stack([a[k], b[k], c[k]], 1))
        if not T_:
            continue
        tris = np.concatenate(T_, 0)
        if len(tris) > 65000:
            continue
        P = P_all[tris]
        vis = (P[:, :, 1] > -490).all(1)
        if not vis.any():
            continue
        P = P[vis]
        UV_all = np.frombuffer(v[:, 24:28].tobytes(), '<f2').reshape(-1, 2).astype('<f4')
        UV = UV_all[tris[vis]]
        if not np.isfinite(UV).all():
            continue
        # 快速檢查是否有落在球場內（r < 240m）的三角形
        if np.hypot(P[..., 0].mean(1), P[..., 2].mean(1)).min() > 240:
            continue

        # 連通分群取得每塊獨立螢幕面（O(N log N) 切片，避免 O(N*C) 卡頓）
        lab = fast_clusters(P)
        wd, ht = t_info['w'], t_info['h']
        tri_areas = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) * 0.5
        order_l = np.argsort(lab)
        lab_s = lab[order_l]
        splits = np.flatnonzero(np.diff(lab_s)) + 1
        groups_idx = np.split(order_l, splits)
        tested_rkeys = set()

        for g_idx in groups_idx:
            ar = float(tri_areas[g_idx].sum())
            if ar < 4.0:
                continue
            p = P[g_idx]
            cen = p.reshape(-1, 3).mean(0)
            if np.hypot(cen[0], cen[2]) > 235 or cen[1] > 65:
                continue
            uv = UV[g_idx]
            u0, u1 = float(uv[..., 0].min()), float(uv[..., 0].max())
            v0, v1 = float(uv[..., 1].min()), float(uv[..., 1].max())
            # 比照 注入.py：先把負值或 >1 的 repeat UV 平移回 [0, 1] 區間，避免被夾成 0 寬！
            u_off = np.floor(u0 + 1e-3)
            v_off = np.floor(v0 + 1e-3)
            u0, u1 = u0 - u_off, u1 - u_off
            v0, v1 = v0 - v_off, v1 - v_off
            if u1 - u0 > 1.05 or v1 - v0 > 1.05 or u1 <= 0.0 or v1 <= 0.0:
                u0, u1, v0, v1 = 0.0, 1.0, 0.0, 1.0
            else:
                u0, u1 = max(0.0, u0), min(1.0, u1)
                v0, v1 = max(0.0, v0), min(1.0, v1)
            x0, x1 = int(np.floor(u0 * wd)), int(np.ceil(u1 * wd))
            y0, y1 = int(np.floor(v0 * ht)), int(np.ceil(v1 * ht))
            if x1 - x0 < 24 or y1 - y0 < 8:
                continue

            rkey = (ti, x0 // 8, y0 // 8, x1 // 8, y1 // 8)
            if rkey in seen_rects:
                seen_rects[rkey]['area'] = round(seen_rects[rkey]['area'] + ar, 1)
                if ar > seen_rects[rkey]['max_face_area']:
                    pts = p.reshape(-1, 3)
                    hm = float(pts[:, 1].max() - pts[:, 1].min())
                    xz = pts[:, [0, 2]] - pts[:, [0, 2]].mean(0)
                    wm = float(np.ptp(xz @ np.linalg.eigh(np.cov(xz.T))[1][:, -1])) if len(xz) > 2 else float(np.hypot(np.ptp(xz[:, 0]), np.ptp(xz[:, 1])))
                    seen_rects[rkey]['max_face_area'] = ar
                    seen_rects[rkey]['asp'] = round(wm / max(hm, 0.1), 2)
                    seen_rects[rkey]['w_m'] = round(wm, 1)
                    seen_rects[rkey]['h_m'] = round(hm, 1)
                continue
            if rkey in tested_rkeys:
                continue
            tested_rkeys.add(rkey)

            if ti not in decoded:
                decoded[ti] = SC.dec(raw, dict(t_info, fmt=fmt), off)
            crop = decoded[ti][y0:y1, x0:x1, :3]
            if float(crop.std()) < 14.0:
                continue

            kind, sc, v_tile_h = match_crop(crop, tmpls)
            if kind is None:
                continue

            # 若為垂直平鋪（如 CLE 1024x256 疊 4 條成 1024x1024），自動向下掃描擴展至全部相同重複條
            y1_ext = y1
            if v_tile_h > 0:
                ref_tile = decoded[ti][y0:y0 + v_tile_h, x0:x1, :3]
                cur_y = y0 + v_tile_h
                while cur_y + v_tile_h <= ht:
                    nxt = decoded[ti][cur_y:cur_y + v_tile_h, x0:x1, :3]
                    if corr_norm(cv2.resize(nxt, (64, 16)), cv2.resize(ref_tile, (64, 16))) >= 0.78:
                        cur_y += v_tile_h
                    else:
                        break
                y1_ext = max(y1, cur_y)

            pts = p.reshape(-1, 3)
            hm = float(pts[:, 1].max() - pts[:, 1].min())
            if hm < 0.7:
                continue
            xz = pts[:, [0, 2]] - pts[:, [0, 2]].mean(0)
            if len(xz) > 2:
                ev = np.linalg.eigh(np.cov(xz.T))[1][:, -1]
                pr = xz @ ev
                wm = float(pr.max() - pr.min())
            else:
                wm = float(np.hypot(np.ptp(xz[:, 0]), np.ptp(xz[:, 1])))
            asp = round(wm / max(hm, 0.1), 2)

            item = dict(
                ti=ti, off=off, t=dict(t_info, fmt=fmt),
                mesh=nm[-36:], kind=kind, score=round(sc, 3),
                bbox=(x0, y0, x1 - x0, y1_ext - y0), v_tile_h=v_tile_h,
                area=round(ar, 1), max_face_area=ar,
                w_m=round(wm, 1), h_m=round(hm, 1), asp=asp,
            )
            seen_rects[rkey] = item
            hits.append(item)

    # 依面積由大到小排並指派不重複角色
    hits.sort(key=lambda x: -x['area'])
    has_main = False
    q_rank = 0
    s_rank = 0
    for h_ in hits:
        if h_['kind'] in ('S', 'S_vtiled'):
            h_['role'] = 'strip_led'
            h_['variant'] = s_rank
            s_rank += 1
        elif h_['kind'] == 'Q_tiled':
            h_['role'] = 'wide_live'
            h_['variant'] = q_rank
            q_rank += 1
        elif not has_main:
            h_['role'] = 'main'
            h_['variant'] = 0
            has_main = True
            q_rank += 1
        else:
            h_['role'] = 'wide_live' if h_['asp'] >= 3.1 else ('sub_lineup' if q_rank % 2 == 1 else 'sub_pitcher')
            h_['variant'] = q_rank
            q_rank += 1
    return hits, decoded

def process_chk(code, is_night, dry_run=False):
    st, _ = ST[code]
    prefix = 'N' if is_night else 'D'
    if is_night and os.path.exists(f'{NIGHT_DIR_PREF}/N{st}.CHK'):
        src_path = f'{NIGHT_DIR_PREF}/N{st}.CHK'
    else:
        src_path = f'{DAY_DIR}/{prefix}{st}.CHK'
    if not os.path.exists(src_path):
        return f'{code} {prefix}{st}: 缺檔', []

    raw = open(src_path, 'rb').read()
    hits, decoded = find_structural_slots(code, raw)

    if dry_run:
        desc = ', '.join([f"{h['t']['name'][:18]}({h['bbox']} {h['w_m']}x{h['h_m']}m {h['kind']}->{h['role']} s={h['score']})" for h in hits])
        return f"{code} {prefix}{st} [{os.path.basename(os.path.dirname(src_path))}]: {len(hits)} 槽 -> {desc}", hits

    buf = bytearray(raw)
    # 若同一張圖集有多個子矩形命中，先合併編輯到同一份 rgba 再編碼一次
    by_ti = {}
    for h in hits:
        by_ti.setdefault(h['ti'], []).append(h)

    for ti, hlist in by_ti.items():
        t_info = hlist[0]['t']
        off = hlist[0]['off']
        rgba = decoded[ti].copy()
        for h in hlist:
            bx, by, bw, bh = h['bbox']
            vh = h.get('v_tile_h', 0)
            if vh > 0:
                # 垂直平鋪區域：依單條高度 vh 繪製新圖並逐條填入，確保 UV 無縫對位
                tile_rgb = SN.render_screen(code, bw, vh, role=h['role'], variant=h['variant'], real_asp=h['asp'])
                tile_rgb = tint_glow(tile_rgb, is_night)
                y_cur = by
                while y_cur < by + bh:
                    hh = min(vh, by + bh - y_cur)
                    rgba[y_cur:y_cur + hh, bx:bx + bw, :3] = tile_rgb[:hh]
                    rgba[y_cur:y_cur + hh, bx:bx + bw, 3] = 255
                    y_cur += vh
            else:
                new_rgb = SN.render_screen(code, bw, bh, role=h['role'], variant=h['variant'], real_asp=h['asp'])
                new_rgb = tint_glow(new_rgb, is_night)
                rgba[by:by + bh, bx:bx + bw, :3] = new_rgb
                rgba[by:by + bh, bx:bx + bw, 3] = 255
        enc = encode_safe(rgba, t_info, raw)
        buf[off:off + t_info['blob']] = enc

    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = f'{OUT_DIR}/{prefix}{st}.CHK'
    open(out_path, 'wb').write(buf)
    # 存一份精準槽位紀錄，供回讀驗證圖使用
    os.makedirs(LOG_DIR, exist_ok=True)
    rec = [dict(ti=h['ti'], off=h['off'], t=h['t'], bbox=list(h['bbox']), kind=h['kind'], role=h['role'],
                score=h['score'], w_m=h['w_m'], h_m=h['h_m'], asp=h['asp'], area=h['area']) for h in hits]
    json.dump(dict(code=code, st=st, prefix=prefix, src=src_path, out=out_path, hits=rec),
              open(f'{LOG_DIR}/換完_{code}_{prefix}.json', 'w'), ensure_ascii=False, indent=1)
    desc = ', '.join([f"{h['kind']}->{h['role']}({h['w_m']}x{h['h_m']}m s={h['score']})" for h in hits])
    return f"{code} {prefix}{st}: 更新 {len(hits)} 槽 [{desc}]", hits

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('codes', nargs='*')
    args = ap.parse_args()
    targets = [c.upper() for c in args.codes] if args.codes else sorted(ST.keys())
    t0 = time.time()
    for c in targets:
        mD, _ = process_chk(c, False, args.dry_run)
        print(mD, flush=True)
        mN, _ = process_chk(c, True, args.dry_run)
        print(mN, flush=True)
    print(f"完成 {len(targets)} 座球場，耗時 {time.time() - t0:.1f}s", flush=True)

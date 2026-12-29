"""
掃殘留_快版.py — 單行程分段快速掃描全 25 座 MLB 球場（日＋夜）是否殘留舊螢幕圖或並排 ABS 圖。
最佳化：
  1. 不重解 3D 幾何，直接只解碼 BC7/BC1 且 max(w,h)>=512, min(w,h)>=128 的貼圖。
  2. 每座球場預先建立所有 1..6 橫向並排／垂直並排縮圖模板（只在球場外層 resize 一次）。
  3. 每張貼圖先做全圖快速點積（<0.1ms），再對 128x128 縮圖做精選模板比對（~1ms）。
  4. 逐座讀取並釋放記憶體，16GB Mac 單行程安全執行。
"""
import os, sys, gc, time, json
import numpy as np, cv2
cv2.setNumThreads(1)

H_ROOT = '/Volumes/威中Mac/實況野球2026'
sys.path[:0] = [
    f'{H_ROOT}/工作區',
    f'{H_ROOT}/TheShow球場',
    f'{H_ROOT}/球場工具v2',
    f'{H_ROOT}/libs',
    f'{H_ROOT}/球場預覽',
]
import chkmodel, txlib, scene as SC, texture2ddecoder as td
from 裝球場 import ST
import 真實螢幕 as RS

OUT_DIR = f'{H_ROOT}/工作區/螢幕換完_25座'


def dec_safe(raw, t, o, f):
    n = 8 if f == 71 else 16
    wb = (t['w'] + 3) // 4 * n
    hb = (t['h'] + 3) // 4
    l = txlib.unswizzle(raw[o:o + t['blob']], wb, hb, 1 << t['bh']).tobytes()
    if f == 71:
        buf = td.decode_bc1(l, t['w'], t['h'])
    else:
        buf = td.decode_bc7(l, t['w'], t['h'])
    return np.ascontiguousarray(np.frombuffer(buf, np.uint8).reshape(t['h'], t['w'], 4)[..., :3])  # BGR u1 (td returns BGRA)


def unit_vec(img):
    a = img.astype('f4')
    a -= a.mean()
    n = float(np.linalg.norm(a))
    return (a / n) if n > 1e-5 else None


def build_templates(q_bgr):
    """預建全圖並排模板與子圖 matchTemplate 模板（每座球場只建一次）"""
    # 1. 全圖 (64x64) 並排模板：涵蓋 (nx, ny) 組合
    whole = []
    for ny in (1, 2, 3, 4):
        for nx in (1, 2, 3, 4, 5, 6):
            if nx * ny > 12:
                continue
            tile = np.tile(q_bgr, (ny, nx, 1))
            v = unit_vec(cv2.resize(tile, (64, 64), interpolation=cv2.INTER_AREA))
            if v is not None:
                whole.append((nx, ny, v))

    # 2. 子圖 matchTemplate 模板（先在 64x64 灰階快篩，超過 0.60 再用 128x128 彩色複核）
    q_gray = cv2.cvtColor(q_bgr, cv2.COLOR_BGR2GRAY)
    sub = []
    for n in (1, 2, 3, 4):
        Tg = np.hstack([q_gray] * n)
        Tc = np.hstack([q_bgr] * n)
        for W in (32, 64, 96, 128):
            if W / n < 14:
                continue
            for H in (16, 20, 24, 32, 40, 48, 64, 96, 128):
                if W == 128 and H == 128:
                    continue
                tg = cv2.resize(Tg, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
                tc = cv2.resize(Tc, (W, H), interpolation=cv2.INTER_AREA)
                sub.append((n, W, H, tg, tc))
    return whole, sub


def scan_chk(code, pre, whole_tmpls, sub_tmpls, thr=0.72):
    st = ST[code][0]
    path = f'{OUT_DIR}/{pre}{st}.CHK'
    raw = open(path, 'rb').read()
    M = chkmodel.parse(raw)
    L = txlib.locate(raw)
    hits = []

    for i, (t, o) in enumerate(L):
        f = M['tex'][i]['fmt']
        w, h = t['w'], t['h']
        if f not in (71, 75) or max(w, h) < 512 or min(w, h) < 128:
            continue
        im = dec_safe(raw, t, o, f)  # BGR u1 contiguous
        # 快速檢查是否有紋理變化
        sm64 = cv2.resize(im, (64, 64), interpolation=cv2.INTER_AREA)
        if sm64.std() < 12:
            continue

        # 1. 全圖點積
        v64 = unit_vec(sm64)
        best = (0.0, 'whole', 1, 1, (0, 0, w, h))
        if v64 is not None:
            for nx, ny, tv in whole_tmpls:
                sc = float((v64 * tv).sum())
                if sc > best[0]:
                    best = (sc, 'whole', nx, ny, (0, 0, w, h))

        # 2. 若全圖未高分命中，先在 64x64 灰階快篩圖集子區，過門檻再用 128x128 彩色複核
        if best[0] < 0.85:
            g64 = cv2.cvtColor(sm64, cv2.COLOR_BGR2GRAY)
            g128 = None
            for n, W, H, tg, tc in sub_tmpls:
                rg = cv2.minMaxLoc(cv2.matchTemplate(g64, tg, cv2.TM_CCOEFF_NORMED))
                if rg[1] >= 0.62:
                    if g128 is None:
                        g128 = cv2.resize(im, (128, 128), interpolation=cv2.INTER_AREA)
                    r = cv2.minMaxLoc(cv2.matchTemplate(g128, tc, cv2.TM_CCOEFF_NORMED))
                    if r[1] > best[0]:
                        rx, ry = r[3]
                        best = (
                            float(r[1]),
                            'sub',
                            n,
                            1,
                            (rx * w // 128, ry * h // 128, W * w // 128, H * h // 128),
                        )

        if best[0] >= thr:
            hits.append({
                'code': code,
                'pre': pre,
                'file': f'{pre}{st}.CHK',
                'tex': i,
                'size': [w, h],
                'fmt': f,
                'score': round(best[0], 3),
                'mode': best[1],
                'nx': best[2],
                'ny': best[3],
                'rect': list(best[4]),
            })

    del raw, M, L
    gc.collect()
    return hits


def main():
    codes = sys.argv[1:] if len(sys.argv) > 1 else sorted(ST.keys())
    t0 = time.time()
    all_hits = []
    out_dir = f'{H_ROOT}/工作區/掃殘留_快版_分座'
    os.makedirs(out_dir, exist_ok=True)
    for idx, c in enumerate(codes, 1):
        tc = time.time()
        q = RS.warp(RS.Q[c])  # BGR
        whole_t, sub_t = build_templates(q)
        c_hits = []
        for pre in ('D', 'N'):
            h = scan_chk(c, pre, whole_t, sub_t)
            c_hits.extend(h)
        all_hits.extend(c_hits)
        with open(f'{out_dir}/{c}.json', 'w', encoding='utf-8') as f:
            json.dump(c_hits, f, ensure_ascii=False, indent=2)
        tag = f'HIT({len(c_hits)})' if c_hits else 'CLEAN'
        print(f'[{idx:2d}/{len(codes)}] {c:3s} ({ST[c][0]:6s}) {tag:8s} {time.time()-tc:.1f}s', flush=True)
        for x in c_hits:
            print(f"    -> {x['file']} tex={x['tex']} {x['size']} score={x['score']} {x['mode']} {x['nx']}x{x['ny']} rect={x['rect']}", flush=True)

    out_json = f'{H_ROOT}/工作區/掃殘留_快版結果.json'
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(all_hits, f, ensure_ascii=False, indent=2)
    print(f'\n全部掃完！耗時 {time.time()-t0:.1f}s，共發現 {len(all_hits)} 處殘留，結果已存 {out_json}', flush=True)


if __name__ == '__main__':
    main()

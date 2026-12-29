"""回讀螢幕_25座.py — 從 工作區/螢幕換完_25座/ 重新解碼全部 25 座實際寫入的 D*.CHK 螢幕貼圖，
拼出 5x5 回讀確認圖 工作區/大螢幕_25座CHK回讀確認.jpg，並印出每座日／夜寫入槽位總表。"""
import os, sys, json
import numpy as np, cv2

H_ROOT = '/Volumes/威中Mac/實況野球2026'
sys.path[:0] = [
    f'{H_ROOT}/工作區',
    f'{H_ROOT}/TheShow球場',
    f'{H_ROOT}/球場工具v2',
    f'{H_ROOT}/libs',
    f'{H_ROOT}/球場預覽',
]
import scene as SC
from 裝球場 import ST

LOG_DIR = f'{H_ROOT}/工作區/螢幕槽位'
OUT_IMG = f'{H_ROOT}/工作區/大螢幕_25座CHK回讀確認.jpg'

def main():
    codes = sorted(ST.keys())
    tiles = []
    ok_cnt = 0
    for c in codes:
        jp_d = f'{LOG_DIR}/換完_{c}_D.json'
        jp_n = f'{LOG_DIR}/換完_{c}_N.json'
        hd = json.load(open(jp_d))['hits'] if os.path.exists(jp_d) else []
        hn = json.load(open(jp_n))['hits'] if os.path.exists(jp_n) else []
        k = np.zeros((300, 460, 3), 'u1')
        if hd:
            ok_cnt += 1
            out_chk = json.load(open(jp_d))['out']
            raw = open(out_chk, 'rb').read()
            # 優先抓 role=='main'（若無則取第 0 槽）
            h0 = next((h for h in hd if h['role'] == 'main'), hd[0])
            im = SC.dec(raw, h0['t'], h0['off'])[..., :3]  # RGB
            bx, by, bw, bh = h0['bbox']
            vh = h0.get('v_tile_h', 0)
            crop = im[by:by + (vh if vh > 0 else bh), bx:bx + bw]
            # 還原日間 0.8x 調色方便預覽辨識
            crop = np.clip(crop.astype('f4') / 0.8, 0, 255).astype('u1')[..., ::-1]  # BGR
            z = min(460 / crop.shape[1], 260 / crop.shape[0])
            b = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC)
            k[:b.shape[0], :b.shape[1]] = b
            lbl = f"{c} D:{len(hd)} N:{len(hn)} [{h0['role']} {h0['w_m']}x{h0['h_m']}m s={h0['score']}]"
            col = (0, 255, 0) if len(hn) > 0 else (0, 220, 255)
        else:
            lbl = f"{c} MISSING (D:{len(hd)} N:{len(hn)})"
            col = (0, 0, 255)
        cv2.putText(k, lbl, (6, 290), cv2.FONT_HERSHEY_SIMPLEX, 0.48, col, 2)
        tiles.append(k)
        print(f"{c}: D={len(hd)}槽 N={len(hn)}槽 | " + ", ".join(f"{h['kind']}->{h['role']}({h['w_m']}x{h['h_m']}m)" for h in hd))

    grid = np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, 25, 5)])
    cv2.imwrite(OUT_IMG, grid, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"\n回讀確認圖已存：{OUT_IMG} ({ok_cnt}/25 座有命中)")

if __name__ == '__main__':
    main()

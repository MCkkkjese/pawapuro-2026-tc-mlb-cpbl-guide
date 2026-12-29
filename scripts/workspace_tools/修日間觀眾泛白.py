"""
修日間觀眾泛白.py — 壓暗日間 D*.CHK 向陽側過白泛白的靜態觀眾貼片（特別針對藍鳥 DKENAF、洛磯 DAZUMA 及其他偏亮日間球場）。
嚴格遵守規範：
  - 不碰 NYM (DSCHOOL)、KC (DRADISH)、BAL (DSHIMIN)，100% 保留 工作區/日/ 主場觀眾配色。
  - 不縮貼圖、不壓縮、不改看台形狀，只原地等長覆寫靜態觀眾貼片 BC7 上半部。
  - 採用 0.79x 柔和壓暗 + 高光柔壓（>160 壓縮斜率 0.58），消除陽光直射下白衣爆白成一片，同時維持彩衣飽和度。
"""
import os, sys, gc, time, numpy as np

H_ROOT = '/Volumes/威中Mac/實況野球2026'
os.chdir(f'{H_ROOT}/工作區')
sys.path[:0] = [
    f'{H_ROOT}/工作區',
    f'{H_ROOT}/TheShow球場',
    f'{H_ROOT}/球場工具v2',
    f'{H_ROOT}/libs',
    f'{H_ROOT}/球場預覽',
]
import 注入 as J
from 裝球場 import ST

OUT_DIR = f'{H_ROOT}/工作區/螢幕換完_25座'
SKIP_CODES = {'NYM', 'KC', 'BAL'}  # 保留 工作區/日/ 主場觀眾配色


def darken_crowd_top(im, gain=0.79):
    im2 = im.copy()
    hh = im.shape[0] // 2
    top = im2[:hh, :, :3].astype(np.float32)
    msk = im2[:hh, :, 3] > 40
    c = top[msk] * gain
    # 高光柔壓，避免白衣在日光直射下爆成 255 純白
    c = np.where(c > 160.0, 160.0 + (c - 160.0) * 0.58, c)
    top[msk] = np.clip(c, 0, 255)
    im2[:hh, :, :3] = top.astype(np.uint8)
    return im2


def fix_day_crowd(c):
    if c in SKIP_CODES:
        print(f'{c:3s} SKIP (preserve 工作區/日/ home crowd colors)', flush=True)
        return
    st = ST[c][0]
    path = f'{OUT_DIR}/D{st}.CHK'
    b = open(path, 'rb').read()
    B = J.Body(b)
    seen = set()
    patched = []

    for m in B.M['mats']:
        e = m['mesh']
        if not e or e['stride'] not in (60, 64, 68):
            continue
        if not ('_p06_' in e['name'] or '_p07_' in e['name']):
            continue
        t0 = B.tdict(B.ids(m)[0])
        tid = t0['idx']
        if t0['fmt'] != 75 or tid in seen:
            continue
        seen.add(tid)
        im = B.img(tid)
        hh = t0['h'] // 2
        if t0['w'] in (1024, 2048) and t0['w'] == t0['h'] and im[:hh:128, :, 3].mean() < 10 and im[:hh, :, 3].mean() > 50:
            msk = im[:hh, :, 3] > 40
            m_before = float(im[:hh, :, :3][msk].mean())
            if m_before < 110.0:
                continue
            # TOR/COL 特別明顯用 0.78，其餘偏亮日間球場用 0.80（BOS/ATL 原本較暗用 0.86）
            gain = 0.78 if c in ('TOR', 'COL') else (0.86 if c in ('BOS', 'ATL') else 0.80)
            im2 = darken_crowd_top(im, gain=gain)
            m_after = float(im2[:hh, :, :3][msk].mean())
            B.setimg(tid, im2)
            patched.append((tid, round(m_before, 1), round(m_after, 1), gain))

    if patched:
        out = B.done()
        assert len(out) == len(b), f'{c} size mismatch: {len(out)} vs {len(b)}'
        open(path + '.tmp', 'wb').write(out)
        os.replace(path + '.tmp', path)
        print(f'{c:3s} D{st:9s}: darkened {patched}', flush=True)
    else:
        print(f'{c:3s} D{st:9s}: no bright crowd tex', flush=True)

    del B, b
    gc.collect()


def main():
    t0 = time.time()
    codes = sys.argv[1:] if len(sys.argv) > 1 else sorted(ST.keys())
    for c in codes:
        fix_day_crowd(c)
    print(f'日間觀眾泛白壓暗完成！耗時 {time.time()-t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()

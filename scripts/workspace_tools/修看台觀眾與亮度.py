"""python 修看台觀眾與亮度.py [CODE...]
以 工作區/燈_25亮/N*.CHK（保留 @light-tower-renderer 25 座發光燈柱成果）為基礎，
輸出到 工作區/燈_25看台修/N*.CHK，進行三項精準修復：
  1. 補上 _p06_/_p07_ 靜態觀眾與看台網格缺失的 Z-Write 旗標 (0x10000)，徹底解決看台牆面蓋掉靜態觀眾（NYM/LAA/COL/BAL/SD/LAD/BOS/CHC/NYY）。
  2. 補打被 打光.py 漏掉的 lm_bench_1st/3rd_ngt（NYM 15,870 vtx、COL 444 vtx）與常數死黑看台網格（uv2=0.03）。
  3. 柔和提亮上層看台（Y>8m）與靜態觀眾貼片的夜間受光 UV2（絕不碰 stride==16、0x20000 或 uv2>=0.90 的發光燈柱）。
"""
import os, sys, struct, gc, numpy as np

Z = '/Volumes/威中Mac/實況野球2026/工作區'
H = '/Volumes/威中Mac/實況野球2026/TheShow球場'
SRC = Z + '/燈_25亮'
OUT = Z + '/燈_25看台修'
os.makedirs(OUT, exist_ok=True)

sys.path[:0] = [Z, H, H + '/../球場工具v2', H + '/../libs', H + '/../球場預覽']
os.chdir(Z)
exec(open(Z + '/解燈.py').read().split("\nif __name__")[0])
from 滿座 import vb as mz_vb

PK = Z + '/cz/色塊.npz'
LO, HI = 6.0, 236.0


def load_palette():
    z = np.load(PK)
    b6, v6, b4, v4 = z['b6'], z['v6'], z['b4'], z['v4']
    o = np.argsort(v6)
    return b6[o], v6[o], b4, v4


def fill(B, i, col):
    t = B.tdict(i)
    n = 16 if t['fmt'] == 73 else 8
    of = [x for x in struct.unpack_from('<16I', B.hdr, t['chunk'] + 0x98)]
    M_ = struct.unpack_from('<I', B.hdr, t['chunk'] + 0x48)[0]
    M_ = min(max(M_, 1), 12)
    out = bytearray(t['blob'])
    of = of[:M_]
    for k, o in enumerate(of):
        if k and o == 0:
            break
        w = max(t['w'] >> k, 1)
        hb = max((w + 3) // 4, 1)
        b = t['bh']
        while b > 0 and hb <= 8 * (1 << (b - 1)):
            b -= 1
        L = np.repeat(col(hb).reshape(1, -1), hb, 0)
        end = of[k + 1] if k + 1 < len(of) and of[k + 1] > o else t['blob']
        s = txlib.swizzle(L, hb * n, hb, 1 << b, max(end - o, (hb * n + 63) // 64 * 64 * ((hb + 7) // 8 * 8) * 2))
        out[o:end] = s[:end - o]
    B.gpu[t['slot']] = bytes(out)


def light_upper(p, n, LP):
    """對齊 打光.py 的受光計算，但對上層看台不做過度遠距衰減"""
    s = np.zeros(len(p))
    W = np.zeros(len(p))
    for c in LP:
        d = c - p
        r = np.linalg.norm(d, axis=1) + 1e-6
        w = 1.0 / (r * r + 45.0 ** 2)
        k = (n * d).sum(1) / r
        s += w * np.maximum(k, -0.45 * k)
        W += w
    s /= W
    R = np.hypot(p[:, 0], p[:, 2] + 40.0)
    v = 72.0 + 78.0 * np.clip(s / 0.75, 0.0, 1.0) ** 0.8
    v *= 1.0 - 0.14 * np.clip((R - 85.0) / 75.0, 0.0, 1.0)
    v = np.where(p[:, 1] < -0.05, np.minimum(v, 110.0), v)
    far = np.clip((R - 165.0) / 35.0, 0.0, 1.0)
    v = v * (1.0 - far) + 18.0 * far
    return v


def fix_stadium(c, b6, v6, b4, v4):
    stem = ST[c][0]
    src_path = f'{SRC}/N{stem}.CHK'
    b = open(src_path, 'rb').read()
    B = J.Body(b)
    LP = np.load(f'{H}/輸出/燈_{stem}.npy')[:, 0]
    if len(LP) < 4:
        LP = np.array([[sx * 55, 40, z] for sx in (-1, 1) for z in (10, -45, -110)], float)

    zwrite_fixed = 0
    bench_lm_fixed = 0
    unlit_meshes = 0
    crowd_boosted = 0
    upper_boosted = 0
    has_bench_mesh = False

    # First pass: check if any visible stand mesh uses lm_bench_*_dummy
    for m in B.M['mats']:
        e = m['mesh']
        if not e or e['stride'] not in (60, 64, 68):
            continue
        if any(w in e['name'] for w in ('_p00_', '_p01_', '_p05_')):
            continue
        v = mz_vb(B, e)
        p = v[:, :12].copy().view('<f4')
        if p[:, 1].max() < -50:
            continue
        q73 = [B.T[i]['name'] for i in B.ids(m) if B.tdict(i)['fmt'] == 73]
        if q73 and 'bench' in q73[0]:
            has_bench_mesh = True
            break

    # Fix 2a: Fill lm_bench_1st/3rd_ngt & ls_bench_1st/3rd_ngt if used by visible stand meshes
    if has_bench_mesh:
        for i, t in B.T.items():
            nm = t['name']
            if ('lm_bench_1st_ngt' in nm or 'lm_bench_3rd_ngt' in nm) and B.tdict(i)['fmt'] == 73:
                fill(B, i, lambda n: b6[np.clip(np.searchsorted(v6, LO + (HI - LO) * (np.arange(n) + 0.5) / n), 0, len(b6) - 1)])
                bench_lm_fixed += 1
            elif ('ls_bench_1st_ngt' in nm or 'ls_bench_3rd_ngt' in nm) and B.tdict(i)['fmt'] == 69:
                k = np.abs(v4 - 130).argmin()
                fill(B, i, lambda n: np.repeat(b4[k][None], n, 0))
                bench_lm_fixed += 1

    # Second pass: fix Z-Write flag, unlit bench/dark meshes, crowd strip & upper-deck UV2
    for m in B.M['mats']:
        e = m['mesh']
        if not e or e['stride'] not in (60, 64, 68):
            continue
        if any(w in e['name'] for w in ('_p00_', '_p01_', '_p05_')):
            continue
        v = mz_vb(B, e)
        p = v[:, :12].copy().view('<f4').astype(float)
        if p[:, 1].max() < -50:
            continue

        fl = struct.unpack_from('<I', B.hdr, m['off'])[0]
        # Never touch additive glowing halos (0x20000)
        if fl & 0x20000:
            continue

        # Fix 1: Z-Write (0x10000) for _p06_/_p07_ solid & static-crowd meshes
        if ('_p06_' in e['name'] or '_p07_' in e['name']) and not (fl & 0x10000):
            struct.pack_into('<I', B.hdr, m['off'], fl | 0x10000)
            zwrite_fixed += 1

        q73 = [B.T[i]['name'] for i in B.ids(m) if B.tdict(i)['fmt'] == 73]
        if not q73 or 'dummy' not in q73[0] or any(w in q73[0] for w in ('ground', 'stairs')):
            continue

        uv = v[:, 24:28].copy().view('<f2').astype(float)
        uv2 = v[:, 28:32].copy().view('<f2').astype(float)
        u2x = uv2[:, 0].copy()
        changed = False

        # Protect glowing light towers (uv2x >= 0.90)
        is_glow = u2x >= 0.90

        # Fix 2b: Unlit bench meshes or stuck-dark constant meshes (uv2x.std < 1e-4 and mean < 0.15)
        is_bench = 'bench' in q73[0]
        is_stuck_dark = (u2x.std() < 1e-4) and (u2x.mean() < 0.15) and (len(p) > 30) and (not is_glow.any())
        if is_bench or is_stuck_dark:
            nrm = v[:, 12:24].copy().view('<f4').astype(float)
            L = light_upper(p, nrm, LP)
            new_u = np.clip((L - LO) / (HI - LO), 0.34, 0.72)
            # Keep far exterior dark if soto
            R = np.hypot(p[:, 0], p[:, 2] + 40.0)
            if 'soto' in q73[0]:
                far = R > 150.0
                new_u = np.where(far, u2x, new_u)
            u2x = np.where(is_glow, u2x, new_u)
            unlit_meshes += 1
            changed = True

        # Fix 3a: Detect static crowd strip mesh and lift crowd strip UV2
        is_crowd_mesh = False
        if '_p06_' in e['name'] or '_p07_' in e['name']:
            t0 = B.tdict(B.ids(m)[0])
            if t0['fmt'] == 75 and t0['w'] in (1024, 2048) and t0['w'] == t0['h']:
                im = B.img(t0['idx'])
                if im[:t0['h'] // 2:128, :, 3].mean() < 10 and im[:t0['h'] // 2, :, 3].mean() > 50:
                    is_crowd_mesh = True
                    cs = (uv[:, 1] < 0.495) & (p[:, 1] > -5.0) & (~is_glow)
                    if cs.any():
                        u2x[cs] = np.clip(u2x[cs] + 0.10, 0.48, 0.72)
                        crowd_boosted += int(cs.sum())
                        changed = True

        # Fix 3b: Gently brighten upper-deck stands (Y > 8m, inside stadium R < 150m, non-glow)
        R = np.hypot(p[:, 0], p[:, 2] + 40.0)
        up = (p[:, 1] > 8.0) & (R < 150.0) & (~is_glow) & (u2x > 0.15) & (u2x < 0.70)
        if is_crowd_mesh:
            up &= ~(uv[:, 1] < 0.495)
        if up.any():
            boost = 0.08 * np.clip((p[up, 1] - 8.0) / 14.0, 0.0, 1.0)
            u2x[up] = np.clip(u2x[up] + boost, 0.36, 0.72)
            upper_boosted += int(up.sum())
            changed = True

        if changed:
            new_uv2 = np.stack([u2x, uv2[:, 1]], 1).astype('<f2')
            v[:, 28:32] = new_uv2.view(np.uint8).reshape(-1, 4)
            g = bytearray(B.gpu[e['slot_idx']])
            o_v = e['v_off'] - e['gpu_off']
            xb = v.tobytes()
            g[o_v:o_v + len(xb)] = xb
            B.gpu[e['slot_idx']] = bytes(g)

    out_bytes = B.done()
    assert len(out_bytes) == len(b), f'{c} size mismatch: {len(out_bytes)} vs {len(b)}'
    open(f'{OUT}/N{stem}.CHK', 'wb').write(out_bytes)
    print(f'{c:4s} N{stem:10s} | zwrite={zwrite_fixed:2d} bench_lm={bench_lm_fixed} unlit={unlit_meshes:2d} crowd_v={crowd_boosted:5d} upper_v={upper_boosted:6d}', flush=True)
    del B, b, out_bytes
    gc.collect()


if __name__ == '__main__':
    b6, v6, b4, v4 = load_palette()
    targets = sys.argv[1:] if len(sys.argv) > 1 else sorted(ST.keys())
    for c in targets:
        fix_stadium(c, b6, v6, b4, v4)

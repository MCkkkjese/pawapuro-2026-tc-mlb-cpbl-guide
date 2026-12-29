"""場地／看台地板：取代舊的 360° 全紅土裙邊。
  牆內＝紅土（與內野同色）；牆外看得到的地方＝水泥；被看台蓋住的地方＝黑；牆外模型本來是草＝草（芬威牛棚整塊草）。
  全部用同一張 256 貼圖的四格（土/草/水泥/黑），不多佔材質槽。"""
import math, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
PATCH = dict(dirt=(0, 0), grass=(1, 0), concrete=(0, 1), black=(1, 1))
NA = 360; RMAX = 190.0; CELL = 0.75; HALF = 220.0
Y_IN, Y_OUT, Y_OBJ = -0.02, 0.05, 0.10
FIELD = None   # inside(x,z)


def texture():
    a = np.zeros((256, 256, 4), np.uint8); a[..., 3] = 255
    def ref(fn, rgb):
        g = np.array(Image.open(os.path.join(HERE, "ref_tex", fn)).convert("RGB").resize((128, 128), Image.LANCZOS), np.float32)[..., 0]
        return np.clip(np.clip(g / g.mean(), .72, 1.28)[..., None] * np.array(rgb, np.float32), 0, 255)
    rng = np.random.default_rng(5)
    a[:128, :128, :3] = ref("hiroshima_dirt_1024.png", (44.6, 33.4, 23.2))
    a[:128, 128:, :3] = ref("koshien_grass_512.png", (35.5, 40.1, 21.5))
    a[128:, :128, :3] = np.clip(np.array([41, 41, 40]) + rng.integers(-2, 3, (128, 128, 1)), 0, 255)
    a[128:, 128:, :3] = 4
    return a


def patch_uv(kind, uv):
    c = np.array(PATCH[kind], np.float64)
    return (c * 128 + 8 + np.clip(uv, 0, 1) * 112) / 256.0


def _tri_n(P):
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1)
    return n / np.maximum(l, 1e-9)[:, None], l / 2


def _slice(P, y):
    """三角形與水平面 y 的交線段 (x0,z0,x1,z1)"""
    d = P[..., 1] - y; m = (d.min(1) < 0) & (d.max(1) > 0); P = P[m]; d = d[m]; pts = []; val = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        c = d[:, i] * d[:, j] < 0; t = d[:, i] / np.where(c, d[:, i] - d[:, j], 1)
        pts.append(P[:, i] + (P[:, j] - P[:, i]) * t[:, None]); val.append(c)
    val = np.array(val); pts = np.array(pts); k = val.sum(0) == 2
    if not k.any(): return np.zeros((0, 4))
    val = val[:, k]; pts = pts[:, k]; r = np.arange(k.sum())
    i0 = val.argmax(0); i1 = 2 - val[::-1].argmax(0)
    a, b = pts[i0, r], pts[i1, r]
    return np.stack([a[:, 0], a[:, 2], b[:, 0], b[:, 2]], 1)


def _star(seg, ox, oz, ang):
    out = np.full(len(ang), 230.0)
    A = seg[:, :2] - (ox, oz); D = seg[:, 2:] - seg[:, :2]
    for i, t in enumerate(ang):
        dx, dz = math.sin(t), -math.cos(t)
        den = dx * D[:, 1] - dz * D[:, 0]; den = np.where(abs(den) < 1e-9, 1e-9, den)
        r = (A[:, 0] * D[:, 1] - A[:, 1] * D[:, 0]) / den; s = (A[:, 0] * dz - A[:, 1] * dx) / den
        h = r[(r > 0.5) & (s >= -.002) & (s <= 1.002)]
        if len(h): out[i] = h.min()
    return out


def _med(r, k=2):
    return np.median(np.stack([np.roll(r, i) for i in range(-k, k + 1)]), 0)


def _raster_min(P):
    """每格最低的（可遮蔽）模型表面高度"""
    n = int(2 * HALF / CELL); H = np.full((n, n), 99.0, np.float32)
    e = np.linalg.norm(P[:, [1, 2, 0]] - P, axis=2).max(1); K = np.clip(np.ceil(e / 0.6), 1, 200).astype(int)
    for k in np.unique(K):
        Q = P[K == k]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); m = i + j <= k
        u = i[m] / k; v = j[m] / k
        for c in range(0, len(Q), 4000):
            q = Q[c:c + 4000]
            s = (q[:, None, 0] * (1 - u - v)[None, :, None] + q[:, None, 1] * u[None, :, None] + q[:, None, 2] * v[None, :, None]).reshape(-1, 3)
            ix = ((s[:, 0] + HALF) / CELL).astype(int); iz = ((s[:, 2] + HALF) / CELL).astype(int)
            ok = (ix >= 0) & (iz >= 0) & (ix < n) & (iz < n) & (s[:, 1] > 0.35)
            np.minimum.at(H, (iz[ok], ix[ok]), s[ok, 1])
    return H


def _hull(p):
    p = sorted(map(tuple, np.round(p, 2))); 
    def half(q):
        o = []
        for c in q:
            while len(o) > 1 and (o[-1][0]-o[-2][0])*(c[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(c[0]-o[-2][0]) <= 0: o.pop()
            o.append(c)
        return o
    a, b = half(p), half(p[::-1]); return np.array(a[:-1] + b[:-1])


def _in_poly(poly, x, z):
    r = np.zeros(np.shape(x), bool); j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi = poly[i]; xj, zj = poly[j]
        c = ((zi > z) != (zj > z)) & (x < (xj - xi) * (z - zi) / ((zj - zi) or 1e-9) + xi); r ^= c; j = i
    return r


def build(g, is_ground, name):
    global FIELD
    SKIP = ("pano", "sky", "tree", "foul_pole", "net", "chainlink_top", "boysandgirls")
    solid, ground = [], []
    for nm, d in g.items():
        l = nm.lower(); P = d["pos"].astype(np.float64)
        if any(k in l for k in SKIP): continue
        (ground if is_ground(nm, float(P[..., 1].mean())) else solid).append((l, P))
    S = np.concatenate([p for _, p in solid]); N, A = _tri_n(S)
    seg = np.concatenate([_slice(S, y) for y in (0.15, 0.3, 0.5, 0.9, 1.3, 1.8, 2.4)])
    seg = seg[(np.hypot(seg[:, 0] - seg[:, 2], seg[:, 1] - seg[:, 3]) > 1e-3)]
    # 打者、投手附近的零碎模型不是牆
    seg = seg[np.hypot(seg[:, 0], seg[:, 1] + 20) > 30]
    up = (abs(N[:, 1]) > .15) & (S[..., 1].max(1) > 0.6)
    H = _raster_min(S[up])
    gp = [(l, P) for l, P in ground]
    if gp:
        Gh = np.concatenate([p for _, p in gp]); Gh = Gh[Gh[..., 1].min(1) > 0.35]
        if len(Gh): H = np.minimum(H, _raster_min(Gh))
    ang = np.linspace(-math.pi, math.pi, NA + 1)[:-1]
    rs_ = np.arange(6.0, 200.0, 0.5)
    def cover(ox, oz, rr):
        """界外側：頭上 5m 內有看台蓋著（看台前緣懸空、沒有前牆）就到此為止"""
        rr = rr.copy()
        for i, t in enumerate(ang):
            x = ox + rs_ * math.sin(t); z = oz - rs_ * math.cos(t)
            ok = (abs(x) < HALF - 1) & (abs(z) < HALF - 1); h = np.full(len(rs_), 99.0)
            h[ok] = H[((z[ok] + HALF) / CELL).astype(int), ((x[ok] + HALF) / CELL).astype(int)]
            foul = (np.abs(np.degrees(np.arctan2(x, -z))) > 45.5) & (np.hypot(x, z) > 18)
            c = foul & (h < 6.5); c = c[:-3] & c[1:-2] & c[2:-1] & c[3:]
            if c.any(): rr[i] = min(rr[i], rs_[c.argmax()])
        return rr
    R0 = _med(cover(0, 0, _star(seg, 0, 0, ang)), 1)
    org = [(0, 0), (0, -30), (0, -75), (-35, -60), (35, -60), (-22, -30), (22, -30), (-50, -60), (50, -60)]
    stars = []
    for ox, oz in org:
        t = math.atan2(ox, -oz); rr = np.interp(t, ang, R0)
        if math.hypot(ox, oz) > rr - 4: continue
        stars.append((ox, oz, _med(cover(ox, oz, _star(seg, ox, oz, ang)), 1)))
    def inside(x, z, tol=0.0):
        x = np.asarray(x, float); z = np.asarray(z, float); o = np.zeros(x.shape, bool)
        for ox, oz, r in stars:
            t = np.arctan2(x - ox, -(z - oz)); k = np.interp(t, np.append(ang, math.pi), np.append(r, r[0]))
            o |= np.hypot(x - ox, z - oz) < np.minimum(k, 160) + tol
        return o
    FIELD = inside
    pen = None
    if name == "fenway":
        pts = [P.reshape(-1, 3) for l, P in ground + solid if ("sand_smooth" in l or "field_grass2" in l) and P[..., 1].max() < 1]
        pts = np.concatenate(pts); c = (pts[:, 0] > 12) & (pts[:, 2] < -70) & (abs(pts[:, 1]) < .3)
        c &= ~inside(pts[:, 0], pts[:, 2], -0.5)
        pen = _hull(pts[c][:, [0, 2]])
    pos, uv, cnt = [], [], {}
    def quad(a0, a1, r00, r01, r10, r11, y, kind, flip=0):
        f = lambda a, r: (r * math.sin(a), y, -r * math.cos(a))
        q = [f(a0, r00), f(a0, r01), f(a1, r11), f(a1, r10)]; w = np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float)
        if flip & 1: w[:, 0] = 1 - w[:, 0]
        if flip & 2: w[:, 1] = 1 - w[:, 1]
        w = patch_uv(kind, w)
        pos.append([q[0], q[2], q[1]]); uv.append([w[0], w[2], w[1]]); pos.append([q[0], q[3], q[2]]); uv.append([w[0], w[3], w[2]])
        cnt[kind] = cnt.get(kind, 0) + abs(a1 - a0) * (r01 ** 2 - r00 ** 2) / 2
    A2 = np.append(ang, math.pi)
    _rs = np.arange(18.0, RMAX, 0.1)
    def edge_r(a, near):
        """這條射線上離 near 最近的場內→場外交界"""
        k = inside(_rs * math.sin(a), -_rs * math.cos(a)); e = _rs[1:][k[:-1] & ~k[1:]]
        if not len(e): return near
        q = e[np.argmin(abs(e - near))]; return q if abs(q - near) < 5 else near
    for i in range(NA):
        a0, a1 = A2[i], A2[i + 1]; am = (a0 + a1) / 2
        # 牆內：紅土延伸到最遠的「場內」半徑再多 0.6m（藏在牆底）
        rs = np.arange(18.0, RMAX, 0.5); ins = np.zeros(len(rs), bool)
        for a in (a0, am, a1): ins |= inside(rs * math.sin(a), -rs * math.cos(a))
        rin = rs[ins].max() + 0.8 if ins.any() else 18.0
        rq = np.arange(18.25, 50, 0.5); fc = 0.0
        if abs(math.degrees(am)) > 46:   # 本壘兩側：看台／休息區屋頂蓋到之前都算場地
            hq = H[((-rq * math.cos(am) + HALF) / CELL).astype(int), ((rq * math.sin(am) + HALF) / CELL).astype(int)]
            if (hq < 6.5).any(): fc = float(rq[(hq < 6.5).argmax()])
            rin = max(rin, fc + .5)
        b = 18.0; k = 0
        while b < rin - .01:
            e = min(rin, 58.0 if b < 58 else b + 8.0)
            kd = "dirt"
            if name == "citizens" and abs(math.degrees(am)) > 46:   # 費城：休息區與其後方是走道，不是紅土
                gr = float(np.interp(abs(math.degrees(am)), [46, 52, 60, 68, 76, 84, 92, 100, 116, 132, 180], [97, 89.8, 68.4, 47.6, 32.9, 28.6, 24.8, 23.8, 20.9, 19.4, 17.1])) + .4
                if b < gr - .05: e = min(e, gr)
                elif b < 62: kd = "concrete"
            quad(a0, a1, b, e, b, e, Y_IN, kd, (i & 1) | ((k & 1) << 1)); b = e; k += 1
        # 牆外：依遮蔽決定水泥/黑，沿半徑合併
        rc = np.arange(18.25, RMAX, 0.5); x = rc * math.sin(am); z = -rc * math.cos(am)
        out = ~inside(x, z, 0.0)
        # 邊緣三條射線都在場外才鋪，避免水泥突出到場內
        for a in (a0, a1): out &= ~inside(rc * math.sin(a), -rc * math.cos(a), 0.0)
        h = H[((z + HALF) / CELL).astype(int), ((x + HALF) / CELL).astype(int)]
        cls = np.where(out, np.where(h < 4.5, 2, 1), 0)
        if fc: cls[rc < fc] = 0
        if pen is not None: cls = np.where(out & _in_poly(pen, x, z), 3, cls)
        if abs(math.degrees(am)) > 46: cls = np.where((cls == 2) & (rc < 48), 1, cls)   # 休息區一帶用水泥，不用黑
        # 去雜訊：短於 2m 的黑/水泥碎段併入前一段
        k_ = 0
        while k_ < len(cls):
            e = k_
            while e < len(cls) and cls[e] == cls[k_]: e += 1
            if cls[k_] in (1, 2) and e - k_ < 5 and k_ and cls[k_ - 1] in (1, 2): cls[k_:e] = cls[k_ - 1]
            k_ = e
        s = 0
        for j in range(1, len(rc) + 1):
            if j == len(rc) or cls[j] != cls[s]:
                if cls[s]:
                    r0 = r1 = rc[s] - .25; e_ = rc[j - 1] + .25
                    if s and cls[s - 1] == 0 and rc[s] > 50: r0, r1 = min(edge_r(a0, r0) + .12, e_), min(edge_r(a1, r1) + .12, e_)
                    quad(a0, a1, r0, e_, r1, e_, Y_OUT, {1: "concrete", 2: "black", 3: "grass"}[int(cls[s])])
                s = j
    pos = np.array(pos, np.float32); uv = np.array(uv)
    nq = len(pos); ex = []; exuv = []
    # 被當成「場地」略過的模型地面：場外的補回來（高處走道、屋頂＝水泥；牛棚草＝草）
    for l, P in ground:
        c = P.mean(1); n, a = _tri_n(P)
        keep = (~inside(c[:, 0], c[:, 2], 0.3) | (P[..., 1].min(1) > 3.0) | ((abs(n[:, 1]) < .6) & (P[..., 1].max(1) > .4))) & (a > 0.02) & (np.hypot(c[:, 0], c[:, 2]) > 30)
        low = P[..., 1].max(1) < 0.35
        kind = "grass" if any(k in l for k in ("grass", "turf")) and "paver" not in l else "concrete"
        if any(k in l for k in ("dirt", "clay", "sand", "crushed", "gravel")) and "sandstone" not in l: 
            kind = "concrete"; keep &= ~low      # 看台裡的紅土不要；低處交給上面的地板
        Q = P[keep].copy(); lo = low[keep]
        Q[lo, :, 1] = Y_OBJ
        q, _ = _tri_n(Q) if len(Q) else (np.zeros((0, 3)), 0)
        f = q[:, 1] < 0 if len(Q) else np.zeros(0, bool); Q[f] = Q[f][:, [0, 2, 1]]
        if len(Q):
            ex.append(Q); exuv.append(np.broadcast_to(patch_uv(kind, np.array([(0.1, 0.1), (.1, .9), (.9, .9)])), (len(Q), 3, 2)))
            cnt["補回" + kind] = cnt.get("補回" + kind, 0) + float(_tri_n(Q)[1].sum())
    if ex:
        X = np.concatenate(ex); U = np.concatenate(exuv)
        if len(X) > 6000:
            k = np.argsort(-_tri_n(X)[1])[:6000]; X = X[k]; U = U[k]
        pos = np.concatenate([pos, X.astype(np.float32)]); uv = np.concatenate([uv, U])
    n, _ = _tri_n(pos.astype(float)); assert n[:nq, 1].min() > 0
    print(f"  [stand_floor] {name}: {len(pos)} 面（地板 {nq}）", {k: round(v) for k, v in cnt.items()}, "㎡", "牛棚草" if pen is not None else "")
    return dict(pos=pos, norm=n.astype(np.float32)[:, None].repeat(3, 1), uv=uv.astype(np.float64), img=texture())

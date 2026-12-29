"""
螢幕新版.py — 25 座 MLB 球場真實比賽進行中大螢幕／副螢幕／寬幅／細條／LED 跑馬燈生成引擎
保留既有優化：四點透視拉正、Mac VideoToolbox 2x 超解析、LED 自發光亮部拉伸、小數據板 led() 點陣。
特色：完全免依賴 romfs.std，以 data_2026/mlb_stats_2026 真實 2026 數據生成副螢幕／寬幅／細條，徹底消除同場重複與並排複製。
"""
import os, sys, json, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

H_SHOW = '/Volumes/威中Mac/實況野球2026/TheShow球場'
sys.path.insert(0, H_SHOW)
import 真實螢幕 as RS
import 超解析 as SR

ORIG_DIR = f'{H_SHOW}/大螢幕照片/原圖'
STATS_DIR = '/Volumes/威中Mac/實況野球2026/data_2026/mlb_stats_2026'
DIN = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'

TEAM_ID = dict(
    LAA=108, ARZ=109, BAL=110, BOS=111, CHC=112, CIN=113, CLE=114, COL=115,
    DET=116, HOU=117, KC=118,  LAD=119, WSH=120, NYM=121, ATH=133, PIT=134,
    SD=135,  SEA=136, SF=137,  STL=138, TB=139,  TEX=140, TOR=141, MIN=142,
    PHI=143, ATL=144, CWS=145, MIA=146, NYY=147, MIL=158,
)
RIV = dict(
    NYY='BOS', BOS='NYY', LAD='SF',  SF='LAD',  CHC='STL', STL='CHC',
    ATL='NYM', NYM='PHI', PHI='ATL', SD='LAD',  SEA='HOU', HOU='TEX',
    TEX='HOU', LAA='SEA', BAL='NYY', COL='ARZ', ARZ='SD',  CLE='DET',
    DET='CLE', MIL='CHC', PIT='CIN', CIN='PIT', TOR='BAL', MIN='KC', KC='MIN',
)
TEAM_META = dict(
    ARZ=('ARIZONA DIAMONDBACKS', 'D-BACKS',   (167, 25, 48),  (227, 212, 173)),
    ATL=('ATLANTA BRAVES',       'BRAVES',    (19, 39, 79),   (206, 17, 65)),
    BAL=('BALTIMORE ORIOLES',    'ORIOLES',   (24, 24, 24),   (223, 70, 1)),
    BOS=('BOSTON RED SOX',       'RED SOX',   (14, 34, 64),   (189, 48, 57)),
    CHC=('CHICAGO CUBS',         'CUBS',      (14, 51, 134),  (204, 52, 51)),
    CIN=('CINCINNATI REDS',      'REDS',      (198, 1, 31),   (255, 255, 255)),
    CLE=('CLEVELAND GUARDIANS',  'GUARDIANS', (0, 56, 93),    (229, 0, 34)),
    COL=('COLORADO ROCKIES',     'ROCKIES',   (51, 0, 111),   (196, 206, 212)),
    DET=('DETROIT TIGERS',       'TIGERS',    (12, 35, 64),   (250, 70, 22)),
    HOU=('HOUSTON ASTROS',       'ASTROS',    (0, 45, 98),    (235, 110, 31)),
    KC =('KANSAS CITY ROYALS',   'ROYALS',    (0, 70, 135),   (189, 155, 96)),
    LAA=('LOS ANGELES ANGELS',   'ANGELS',    (186, 0, 33),   (255, 255, 255)),
    LAD=('LOS ANGELES DODGERS',  'DODGERS',   (0, 60, 130),   (255, 255, 255)),
    MIL=('MILWAUKEE BREWERS',    'BREWERS',   (18, 40, 75),   (255, 197, 47)),
    MIN=('MINNESOTA TWINS',      'TWINS',     (0, 43, 92),    (211, 17, 69)),
    NYM=('NEW YORK METS',        'METS',      (0, 45, 114),   (252, 89, 16)),
    NYY=('NEW YORK YANKEES',     'YANKEES',   (12, 35, 64),   (196, 206, 211)),
    PHI=('PHILADELPHIA PHILLIES','PHILLIES',  (150, 16, 40),  (255, 255, 255)),
    PIT=('PITTSBURGH PIRATES',   'PIRATES',   (39, 37, 31),   (253, 184, 39)),
    SD =('SAN DIEGO PADRES',     'PADRES',    (47, 36, 29),   (255, 196, 37)),
    SEA=('SEATTLE MARINERS',     'MARINERS',  (12, 44, 86),   (0, 150, 146)),
    SF =('SAN FRANCISCO GIANTS', 'GIANTS',    (28, 26, 24),   (253, 90, 30)),
    STL=('ST. LOUIS CARDINALS',  'CARDINALS', (150, 20, 42),  (254, 219, 0)),
    TEX=('TEXAS RANGERS',        'RANGERS',   (0, 50, 120),   (192, 17, 31)),
    TOR=('TORONTO BLUE JAYS',    'BLUE JAYS', (19, 74, 142),  (232, 41, 28)),
)

# 17 座新主圖（精調後的歸一化百分比四角座標：左上 右上 右下 左下）
NEW_QUADS = {
    'NYM': ('NYM_2',  23.5, 13.5, 76.2, 14.0, 76.5, 42.5, 22.8, 42.5),
    'STL': ('STL_2',   1.0,  0.5, 99.5,  0.5, 99.5, 42.0,  1.0, 42.5),
    'COL': ('COL_2',   6.8, 22.8, 91.8, 22.8, 91.8, 99.0,  6.8, 99.0),
    'SD':  ('SD_1',    0.5, 13.5, 94.5, 12.8, 93.8, 86.5,  0.5, 86.5),
    'BOS': ('BOS_4',  15.5, 24.5, 99.5, 24.5, 99.5, 71.0, 15.5, 71.0),
    'CLE': ('CLE_4',   4.2, 34.5, 85.2, 34.0, 85.8, 66.8,  4.8, 69.8),
    'SEA': ('SEA_4',  24.2, 29.5, 85.2, 53.5, 84.2, 71.0, 21.8, 52.8),
    'BAL': ('BAL_4',  48.2, 46.8, 92.8, 46.8, 92.8, 71.2, 48.2, 71.2),
    'MIN': ('MIN_4',  25.2, 25.0, 77.5, 31.8, 77.5, 84.5, 24.5, 83.5),
    'PHI': ('PHI_4',   9.8, 58.0, 93.0, 60.0, 93.0, 96.5, 10.4, 93.8),
    'LAD': ('LAD_4',  11.8, 39.2, 89.2, 39.2, 89.2, 76.5, 11.8, 76.5),
    'DET': ('DET_4',  31.0, 41.8, 91.8, 43.5, 91.8, 73.0, 31.0, 73.0),
    'HOU': ('HOU_4',  26.8, 19.2, 80.8, 21.4, 81.6, 54.3, 28.2, 55.6),
    'NYY': ('NYY_4',   5.5, 14.8, 92.2,  8.2, 91.5, 91.0,  4.5, 92.0),
    'TOR': ('TOR_4',   7.8, 17.5, 92.2, 17.5, 92.8, 59.5,  7.2, 60.5),
    'CHC': ('CHC_4',  22.8, 32.5, 74.8, 31.8, 74.8, 67.5, 23.2, 67.5),
    'KC':  ('KC_4',   10.8, 22.0, 91.5, 22.0, 91.5, 91.5, 10.8, 91.5),
}

# 副螢幕額外真實照片（例如 NYM_1 給花旗第二大螢幕）
SUB_QUADS = {
    'NYM': ('NYM_1',  28.5, 24.5, 77.2, 24.5, 77.2, 72.5, 28.5, 72.5),
}

@functools.lru_cache(32)
def warp_pct(rec):
    fname, x0, y0, x1, y1, x2, y2, x3, y3 = rec
    m = cv2.imdecode(np.fromfile(f'{ORIG_DIR}/{fname}', 'u1'), 1)
    h, w = m.shape[:2]
    p = np.array([[x0*w/100, y0*h/100], [x1*w/100, y1*h/100], [x2*w/100, y2*h/100], [x3*w/100, y3*h/100]], 'f4')
    l = lambda a, b: float(np.linalg.norm(p[a] - p[b]))
    W, T = int(round(max(l(0,1), l(3,2)))), int(round(max(l(0,3), l(1,2))))
    o = cv2.warpPerspective(
        m, cv2.getPerspectiveTransform(p, np.array([[0,0],[W,0],[W,T],[0,T]], 'f4')),
        (W, T), flags=cv2.INTER_AREA if W > 1400 else cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    if W < 1000:
        o = SR.up(np.ascontiguousarray(np.dstack([o, np.full(o.shape[:2], 255, 'u1')])), 2)[..., :3]
    o = o.astype('f4')
    lo, hi = np.percentile(o.max(2), (1, 99.3))
    o = np.clip((o - lo * 0.8) * min(1.9, 250 / max(hi - lo * 0.8, 1)), 0, 255).astype('u1')
    return o  # BGR

def main_photo_rgb(code):
    """取得該球場更新後的主大螢幕真實照片（RGB u1）"""
    bgr = warp_pct(NEW_QUADS[code]) if code in NEW_QUADS else RS.warp(RS.Q[code])
    return bgr[..., ::-1].copy()

def sub_photo_rgb(code):
    """若該球場有額外真實副螢幕照片則回傳 RGB，否則 None"""
    if code in SUB_QUADS:
        return warp_pct(SUB_QUADS[code])[..., ::-1].copy()
    return None

# ---------- 2026 真實 MLB 數據（免 romfs.std） ----------
@functools.lru_cache(4)
def _stats(kind):
    return json.load(open(f'{STATS_DIR}/{kind}.json', 'r', encoding='utf-8'))['stats'][0]['splits']

@functools.lru_cache(32)
def team_data(code):
    tid = TEAM_ID[code]
    hit = sorted([s for s in _stats('hitting') if s.get('team', {}).get('id') == tid],
                 key=lambda s: -int(s['stat'].get('plateAppearances', 0)))
    pit = sorted([s for s in _stats('pitching') if s.get('team', {}).get('id') == tid],
                 key=lambda s: (-int(s['stat'].get('gamesStarted', 0)), float(s['stat'].get('era', 9.99))))
    used, batters = [], []
    for s in hit:
        pos = s['position']['abbreviation']
        if pos in used: pos = 'DH'
        if pos in used or pos == 'P': continue
        used.append(pos)
        batters.append(dict(s, pos=pos))
        if len(batters) == 9: break
    ace = sorted(pit[:4], key=lambda s: float(s['stat'].get('era', 9.99)))[0]
    return batters, ace

# ---------- 高解析 MLB 轉播風程式繪製器 ----------
W_ = (255, 255, 255)
G_ = (182, 192, 204)
Y_ = (255, 208, 64)
OG = [('TB',3,'NYY',2,'F'),('CWS',1,'DET',4,'7'),('MIA',5,'WSH',3,'F'),('ATH',2,'SEA',6,'8'),
      ('MIL',4,'PIT',1,'F'),('SD',7,'COL',5,'5'),('CLE',0,'KC',2,'6'),('PHI',3,'NYM',3,'9'),
      ('TOR',2,'BAL',1,'F'),('HOU',5,'LAA',4,'7'),('ATL',6,'CIN',2,'F'),('CHC',3,'STL',1,'4')]

@functools.lru_cache(128)
def _font(sz):
    return ImageFont.truetype(DIN, max(8, int(sz)))

class Canvas:
    def __init__(self, w, h, primary, accent):
        y = np.linspace(0, 1, h)[:, None, None]
        x = np.linspace(0, 1, w)[None, :, None]
        bg = (np.array(primary, 'f4') * (0.52 - 0.30 * y) * (1.08 - 0.35 * np.abs(x - 0.5)) + 8).clip(0, 255).astype('u1')
        self.im = Image.fromarray(bg, 'RGB')
        self.d = ImageDraw.Draw(self.im)
        self.w, self.h = w, h
        self.p, self.a = primary, accent

    def rect(self, x0, y0, x1, y1, col, alpha=1.0):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        if x1 <= x0 or y1 <= y0: return
        ov = Image.new('RGB', (x1 - x0, y1 - y0), tuple(int(v) for v in col))
        self.im.paste(ov, (x0, y0), Image.new('L', (x1 - x0, y1 - y0), int(255 * alpha)))

    def text(self, x, y, txt, sz, col=W_, align='l', maxw=None):
        txt = str(txt)
        f = _font(sz)
        while maxw and sz > 8 and self.d.textlength(txt, font=f) > maxw:
            sz *= 0.93
            f = _font(sz)
        bb = self.d.textbbox((0, 0), 'H0', font=f)
        tw = self.d.textlength(txt, font=f)
        dx = tw / 2 if align == 'm' else (tw if align == 'r' else 0)
        self.d.text((x - dx, y - (bb[1] + bb[3]) / 2), txt, font=f, fill=tuple(col))

    def badge(self, x, y, w, h, code, col, accent):
        self.rect(x, y, x + w, y + h, col, 0.95)
        self.rect(x, y + h - max(2, h * 0.12), x + w, y + h, accent, 1.0)
        self.text(x + w / 2, y + h * 0.46, code, min(h * 0.72, w * 0.58), W_, 'm', w * 0.9)

    def diamond(self, cx, cy, r, bases=(1, 0, 1)):
        # 繪製一/二/三壘菱形壘包狀態
        pts = [(cx + r * 0.65, cy), (cx, cy - r * 0.65), (cx - r * 0.65, cy)]
        s = r * 0.34
        for (bx, by), on in zip(pts, bases):
            poly = [(bx, by - s), (bx + s, by), (bx, by + s), (bx - s, by)]
            self.d.polygon(poly, fill=Y_ if on else (48, 54, 64), outline=(220, 225, 235))

def led_effect(rgb, asp):
    """保留既有大螢幕.py 的 LED 點陣與光暈效果"""
    f = rgb.astype('f4')
    h, w = f.shape[:2]
    lum = f.max(2, keepdims=True)
    f = f * np.clip((lum - 55) / 65, 0.15, 1.0)
    n = max(44, min(96, int(round(w / max(asp, 1.0) / 8.5))))
    m = int(round(n * max(asp, 1.0)))
    m = min(m, w // 4)
    n = min(n, h // 4) if h // 4 >= 28 else n
    q = cv2.resize(f, (m, n), interpolation=cv2.INTER_AREA)
    q = np.clip(q * 1.32, 0, 255)
    k = max(4, int(np.ceil(max(w / m, h / n))))
    yy, xx = np.mgrid[0:k, 0:k] + 0.5
    d = np.hypot(xx - k / 2, yy - k / 2) / (k / 2)
    dot = np.clip((1.08 - d) * 2.1, 0.22, 1.0)
    b = np.repeat(np.repeat(q, k, 0), k, 1) * np.tile(dot, (n, m))[..., None]
    glow = cv2.GaussianBlur(cv2.resize(q, (m * k, n * k), interpolation=cv2.INTER_LINEAR), (0, 0), k * 0.55) * 0.26
    out = cv2.resize((b + glow + 5).clip(0, 255), (w, h), interpolation=cv2.INTER_AREA)
    return out.astype('u1')

def _draw_linescore(cv, code, opp, x, y, w, h):
    p_h, a_h = TEAM_META[code][2], TEAM_META[code][3]
    p_a, a_a = TEAM_META[opp][2], TEAM_META[opp][3]
    r = h / 3.0
    cv.rect(x, y, x + w, y + h, (8, 10, 14), 0.72)
    cw = w * 0.58 / 9.0
    x0 = x + w * 0.22
    for i in range(9):
        cv.text(x0 + cw * (i + 0.5), y + r * 0.5, i + 1, r * 0.68, G_, 'm')
    for i, ch in enumerate('RHE'):
        cv.text(x + w * (0.85 + 0.052 * i), y + r * 0.5, ch, r * 0.70, Y_, 'm')
    rows = ((opp, p_a, a_a, (0, 1, 0, 0, 1, 0, 0), (2, 6, 0)),
            (code, p_h, a_h, (1, 0, 2, 0, 0, 1, 0), (4, 9, 0)))
    for j, (tm, pc, ac, inn, rhe) in enumerate(rows):
        yy = y + r * (j + 1.5)
        cv.badge(x + 2, yy - r * 0.46, w * 0.19, r * 0.92, tm, pc, ac)
        for i, v in enumerate(inn):
            cv.text(x0 + cw * (i + 0.5), yy, v, r * 0.80, W_, 'm')
        for i, v in enumerate(rhe):
            cv.text(x + w * (0.85 + 0.052 * i), yy, v, r * 0.84, Y_ if i == 0 else W_, 'm')

def _draw_count(cv, x, y, w, h):
    spec = (('BALL', 2, 3, (70, 220, 95)), ('STRIKE', 2, 2, (255, 200, 45)), ('OUT', 1, 2, (245, 65, 55)))
    cw = w / 3.0
    for i, (lbl, val, mx, col) in enumerate(spec):
        X = x + cw * i
        cv.text(X + cw * 0.04, y + h / 2, lbl, min(h * 0.70, cw * 0.22), G_)
        d = min(h * 0.58, cw * 0.42 / mx * 0.82)
        for j in range(mx):
            qx = X + cw * 0.52 + j * (cw * 0.42 / mx)
            cv.d.ellipse((qx, y + h / 2 - d / 2, qx + d, y + h / 2 + d / 2), fill=col if j < val else (50, 54, 62))

def _draw_lineup_col(cv, code, batters, x, y, w, h, hi_idx=2):
    p, a = TEAM_META[code][2], TEAM_META[code][3]
    r = h / 10.6
    cv.rect(x, y, x + w, y + h, (8, 10, 14), 0.65)
    cv.badge(x, y, w, r * 1.45, f'{code}  LINEUP', p, a)
    for i, b in enumerate(batters[:9]):
        yy = y + r * (2.0 + i)
        if i == hi_idx:
            cv.rect(x, yy - r * 0.48, x + w, yy + r * 0.48, a if sum(a) < 550 else (200, 150, 30), 0.78)
        cv.text(x + w * 0.08, yy, b['pos'], r * 0.74, Y_ if i != hi_idx else W_, 'm')
        cv.text(x + w * 0.17, yy, b['player']['lastName'].upper(), r * 0.82, W_, 'l', w * 0.56)
        cv.text(x + w * 0.96, yy, b['stat']['avg'], r * 0.78, G_ if i != hi_idx else W_, 'r')

def _draw_batter_card(cv, code, batter, x, y, w, h):
    p, a = TEAM_META[code][2], TEAM_META[code][3]
    st = batter['stat']
    cv.rect(x, y, x + w, y + h, p, 0.75)
    cv.rect(x, y, x + w, y + max(4, h * 0.05), a, 1.0)
    cv.text(x + w * 0.05, y + h * 0.15, f"AT BAT  ·  {batter['pos']}  ·  {batter['player']['firstName'].upper()}", h * 0.12, G_, 'l', w * 0.9)
    cv.text(x + w * 0.05, y + h * 0.34, batter['player']['lastName'].upper(), h * 0.25, W_, 'l', w * 0.9)
    cv.rect(x + w * 0.05, y + h * 0.48, x + w * 0.95, y + h * 0.50, a if sum(a) > 200 else W_, 0.9)
    stats = (('AVG', st['avg']), ('HR', st['homeRuns']), ('RBI', st['rbi']), ('OPS', st['ops']))
    for i, (lbl, val) in enumerate(stats):
        cx = x + w * (0.14 + 0.24 * i)
        cv.text(cx, y + h * 0.62, lbl, h * 0.11, G_, 'm')
        cv.text(cx, y + h * 0.80, val, h * 0.20, Y_ if i == 0 else W_, 'm', w * 0.22)

def _draw_pitcher_card(cv, opp, pitcher, x, y, w, h):
    p, a = TEAM_META[opp][2], TEAM_META[opp][3]
    st = pitcher['stat']
    cv.rect(x, y, x + w, y + h, p, 0.75)
    cv.rect(x, y, x + w, y + max(4, h * 0.05), a, 1.0)
    cv.text(x + w * 0.05, y + h * 0.15, f"PITCHING  ·  {opp}", h * 0.13, G_, 'l', w * 0.9)
    cv.text(x + w * 0.05, y + h * 0.35, pitcher['player']['lastName'].upper(), h * 0.24, W_, 'l', w * 0.9)
    stats = (('W-L', f"{st['wins']}-{st['losses']}"), ('ERA', st['era']), ('SO', st['strikeOuts']), ('MPH', '97'))
    for i, (lbl, val) in enumerate(stats):
        cx = x + w * (0.14 + 0.24 * i)
        cv.text(cx, y + h * 0.62, lbl, h * 0.11, G_, 'm')
        cv.text(cx, y + h * 0.80, val, h * 0.20, Y_ if lbl == 'MPH' else W_, 'm', w * 0.22)

def render_screen(code, tw, th, role='main', variant=0, real_asp=None):
    """
    依槽位角色與實際長寬比產出對應 RGB (th, tw, 3) 貼圖：
      role='main'        -> 真實比賽大螢幕照片（必要時保持比例不重複並排）
      role='sub_lineup'  -> 副螢幕：雙方先發打線＋逐局比分（若有真實副照且 variant==0 如 NYM 則用副照）
      role='sub_pitcher' -> 副螢幕：先發投手對決＋打者數據＋壘包好壞球
      role='wide_live'   -> 寬幅三欄實況大板（打者卡＋9局比分壘包＋投手卡，絕不並排複製）
      role='strip_led'   -> 細長條 LED 數據板（輪替 line / bat / pit / oots）
      role='ribbon_led'  -> 環場跑馬燈 LED 賽事資訊條
    """
    asp = float(real_asp) if real_asp else (tw / max(th, 1))
    opp = RIV[code]
    full_name, nick, pri, acc = TEAM_META[code]
    bat_h, pit_h = team_data(code)
    bat_a, pit_a = team_data(opp)
    star = bat_h[variant % min(4, len(bat_h))]

    if role == 'main':
        img = main_photo_rgb(code)
        ih, iw = img.shape[:2]
        r_img = iw / ih
        # 若目標螢幕遠比照片寬（例如 >1.65x），不粗暴並排複製，改用寬幅實況三欄板！
        if asp > r_img * 1.65 and asp >= 3.2:
            return render_screen(code, tw, th, role='wide_live', variant=variant, real_asp=asp)
        # 輕微裁切維持自然比例，不拉伸變形
        if asp < r_img / 1.35:
            # 照片比螢幕寬很多：不裁掉左右的字，照片完整放（上下最多拉 1.25 倍），剩下的高度補隊名橫幅／實況板
            fr = min(1.0, asp / r_img * 1.25)
            ph = int(round(th * fr))
            rest = th - ph
            out = np.zeros((th, tw, 3), 'u1')
            hb = rest if rest < th * 0.30 else int(round(th * 0.13))
            cvh = Canvas(1600, max(60, int(1600 / asp * hb / th)), pri, acc)
            cvh.text(800, cvh.im.size[1] * 0.5, full_name.upper(), cvh.im.size[1] * 0.62, W_, 'm', 1500)
            y = 0
            if hb > 0:
                out[:hb] = np.array(cvh.im.convert('RGB').resize((tw, hb), Image.LANCZOS)); y = hb
            out[y:y + ph] = cv2.resize(img, (tw, ph), interpolation=cv2.INTER_AREA if iw > tw else cv2.INTER_CUBIC); y += ph
            if y < th:
                out[y:] = render_screen(code, tw, th - y, role='wide_live', variant=1, real_asp=asp * th / (th - y))
            return out
        return cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA if iw > tw else cv2.INTER_CUBIC)

    if role == 'sub_lineup' and variant == 0:
        subp = sub_photo_rgb(code)
        if subp is not None and 1.1 <= asp <= 2.6:
            return cv2.resize(subp, (tw, th), interpolation=cv2.INTER_AREA)

    # 先按實際長寬比在高解析畫布排版，最後縮放至 (tw, th)
    rw = min(2200, max(tw, int(round(th * np.clip(asp, 0.5, 16.0)))))
    rh = max(220, int(round(rw / np.clip(asp, 0.5, 16.0))))
    cv = Canvas(rw, rh, pri, acc)
    m = min(rw, rh) * 0.025

    if role == 'sub_lineup':
        _draw_linescore(cv, code, opp, m, m, rw - 2 * m, rh * 0.24)
        _draw_lineup_col(cv, opp, bat_a, m, rh * 0.27, rw * 0.48 - m, rh * 0.70, hi_idx=1)
        _draw_lineup_col(cv, code, bat_h, rw * 0.52, rh * 0.27, rw * 0.48 - m, rh * 0.70, hi_idx=2)
        out = np.array(cv.im.resize((tw, th), Image.LANCZOS))
        return out

    if role == 'sub_pitcher':
        _draw_batter_card(cv, code, star, m, m, rw * 0.48 - m, rh * 0.62)
        _draw_pitcher_card(cv, opp, pit_a, rw * 0.52, m, rw * 0.48 - m, rh * 0.62)
        _draw_linescore(cv, code, opp, m, rh * 0.66, rw * 0.72, rh * 0.31)
        cv.rect(rw * 0.75, rh * 0.66, rw - m, rh * 0.97, (8, 10, 14), 0.72)
        cv.diamond(rw * 0.87, rh * 0.78, min(rw * 0.08, rh * 0.14), (1, 0, 1))
        cv.text(rw * 0.87, rh * 0.92, 'BOT 7  ·  2-2  ·  1 OUT', rh * 0.06, Y_, 'm', rw * 0.22)
        return np.array(cv.im.resize((tw, th), Image.LANCZOS))

    if role == 'wide_live':
        # 三欄無接縫寬幅大板：左打者卡、中逐局比分+壘包好壞球、右投手卡
        lw = rw * 0.28
        _draw_batter_card(cv, code, star, m, m, lw, rh - 2 * m)
        _draw_pitcher_card(cv, opp, pit_a, rw - lw - m, m, lw, rh - 2 * m)
        mx = lw + 2 * m
        mw = rw - 2 * lw - 4 * m
        _draw_linescore(cv, code, opp, mx, m, mw, rh * 0.62)
        _draw_count(cv, mx, rh * 0.68, mw * 0.76, rh * 0.28)
        cv.diamond(mx + mw * 0.89, rh * 0.82, min(mw * 0.08, rh * 0.22), (1, 1, 0))
        return np.array(cv.im.resize((tw, th), Image.LANCZOS))

    if role == 'strip_led':
        mode = ('line', 'bat', 'pit', 'oots')[variant % 4]
        if mode == 'line':
            _draw_linescore(cv, code, opp, m, m, rw * 0.68, rh - 2 * m)
            _draw_count(cv, rw * 0.70, rh * 0.18, rw * 0.28, rh * 0.64)
        elif mode == 'bat':
            st = star['stat']
            cv.badge(m, m, rw * 0.10, rh - 2 * m, code, pri, acc)
            cv.text(rw * 0.13, rh * 0.30, f"AT BAT  ·  {star['pos']}", rh * 0.28, G_)
            cv.text(rw * 0.13, rh * 0.68, star['player']['lastName'].upper(), rh * 0.52, W_, 'l', rw * 0.32)
            for i, (lbl, val) in enumerate((('AVG', st['avg']), ('HR', st['homeRuns']), ('RBI', st['rbi']), ('OBP', st['obp']), ('OPS', st['ops']))):
                cx = rw * (0.52 + 0.095 * i)
                cv.text(cx, rh * 0.28, lbl, rh * 0.26, G_, 'm')
                cv.text(cx, rh * 0.68, val, rh * 0.50, Y_ if i == 0 else W_, 'm')
        elif mode == 'pit':
            st = pit_a['stat']
            cv.badge(m, m, rw * 0.10, rh - 2 * m, opp, TEAM_META[opp][2], TEAM_META[opp][3])
            cv.text(rw * 0.13, rh * 0.30, 'NOW PITCHING', rh * 0.28, G_)
            cv.text(rw * 0.13, rh * 0.68, pit_a['player']['lastName'].upper(), rh * 0.52, W_, 'l', rw * 0.30)
            for i, (lbl, val) in enumerate((('W-L', f"{st['wins']}-{st['losses']}"), ('ERA', st['era']), ('SO', st['strikeOuts']), ('PITCHES', '74'), ('MPH', '97'))):
                cx = rw * (0.50 + 0.10 * i)
                cv.text(cx, rh * 0.28, lbl, rh * 0.26, G_, 'm')
                cv.text(cx, rh * 0.68, val, rh * 0.50, Y_ if lbl == 'MPH' else W_, 'm')
        else:
            L = [g for g in OG if not {code, opp} & {g[0], g[2]}][:6]
            cw = rw / len(L)
            for i, (t1, s1, t2, s2, st_) in enumerate(L):
                x0 = cw * i
                cv.rect(x0 + 3, m, x0 + cw - 3, rh - m, (10, 12, 16), 0.78)
                cv.text(x0 + cw * 0.12, rh * 0.32, f'{t1}  {s1}', rh * 0.34, W_)
                cv.text(x0 + cw * 0.12, rh * 0.72, f'{t2}  {s2}', rh * 0.34, Y_)
                cv.text(x0 + cw * 0.84, rh * 0.52, st_, rh * 0.34, G_, 'm')
        out = np.array(cv.im.resize((tw, th), Image.LANCZOS))
        return led_effect(out, asp)

    # role == 'ribbon_led'
    cv.rect(0, 0, rw, rh, pri, 0.92)
    cv.rect(0, 0, rw, max(4, rh * 0.10), acc, 1.0)
    cv.rect(0, rh - max(4, rh * 0.10), rw, rh, acc, 1.0)
    msg = f"   {opp} 2  -  {code} 4   |   BOT 7   |   AT BAT: {star['player']['lastName'].upper()} ({star['stat']['avg']})   |   {full_name}   "
    cv.text(rw * 0.5, rh * 0.52, msg, rh * 0.56, W_, 'm', rw * 0.96)
    out = np.array(cv.im.resize((tw, th), Image.LANCZOS))
    return led_effect(out, max(asp, 8.0))

def make_full_preview(out_path='/Volumes/威中Mac/實況野球2026/工作區/大螢幕更新_25座預覽.jpg'):
    codes = sorted(TEAM_META.keys())
    tiles = []
    for c in codes:
        rgb = main_photo_rgb(c)
        ah, aw = rgb.shape[:2]
        k = np.zeros((310, 480, 3), 'u1')
        z = min(480 / aw, 276 / ah)
        b = cv2.resize(rgb[..., ::-1], None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC)
        k[:b.shape[0], :b.shape[1]] = b
        tag = f"NEW:{NEW_QUADS[c][0]}" if c in NEW_QUADS else f"KEEP:{RS.Q[c][0]}"
        col = (0, 255, 255) if c in NEW_QUADS else (0, 255, 0)
        cv2.putText(k, f"{c} [{tag}] {aw}x{ah} r={aw/ah:.2f}", (6, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.50, col, 2)
        tiles.append(k)
    grid = np.vstack([np.hstack(tiles[i:i+5]) for i in range(0, 25, 5)])

    # 底部加一條「副螢幕／寬幅螢幕／細長條 LED／環場跑馬燈」多形狀示範列（寬 2400）
    W = grid.shape[1]  # 2400
    demo_bar = np.zeros((340, W, 3), 'u1')
    d1 = render_screen('BOS', 560, 280, 'sub_lineup', 0, 2.0)[..., ::-1]
    d2 = render_screen('LAA', 880, 280, 'wide_live', 1, 3.2)[..., ::-1]
    d3 = render_screen('NYY', 880, 128, 'strip_led', 0, 8.0)[..., ::-1]
    d4 = render_screen('LAD', 880, 128, 'ribbon_led', 0, 12.0)[..., ::-1]
    demo_bar[10:290, 20:580] = d1
    demo_bar[10:290, 600:1480] = d2
    demo_bar[10:138, 1500:2380] = d3
    demo_bar[162:290, 1500:2380] = d4
    cv2.putText(demo_bar, "SUB SCREEN (Lineup / BOS)", (20, 325), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 220, 80), 2)
    cv2.putText(demo_bar, "WIDE SCREEN (3-Col Live / LAA - No Tiling!)", (600, 325), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 220, 80), 2)
    cv2.putText(demo_bar, "STRIP LED (NYY) & RIBBON LED (LAD)", (1500, 325), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 220, 80), 2)

    final = np.vstack([grid, demo_bar])
    cv2.imwrite(out_path, final, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("Saved full preview:", out_path, final.shape)

if __name__ == '__main__':
    make_full_preview()

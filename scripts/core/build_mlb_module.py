#!/usr/bin/env python3
"""
MLB 30-Team + Official Transparent Team Logo Builder for Pawapuro 2026-2027.
- Patches remaining 11 teams in SEN_SCS.CHK, 15 teams in SEN_OB.CHK, and 4 teams in SEN_JPN.CHK
  (leaving ALL 12 NPB teams, ALL 20 WBC teams, CPBL 6 teams, and 2023/2026 Japan 100% intact!).
- Renders crisp official transparent PNG logos into:
    * FLAG_SCSR.CHK (indices 0..5 = CPBL 6 fixed inside x=8..160 safe zone, 6..16 = MLB 11)
    * FLAG_ATB.CHK  (indices 0..14 = MLB 15)
    * FLAG_JPN.CHK  (indices 0..3 = MLB 4, keeping 2023/2026 Japan flags untouched)
- Returns patched CHKs + exefs/main team-name VA patches (for both pchtxt and final NSP merge).
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cpbl_assets
import mlb_rosters
import txlib

LOGO_DIR = os.path.join(HERE, "team_logos")
_BC_PATH = os.path.join(HERE, "mlb_birth_countries.json")
mlb_birth_countries = json.load(open(_BC_PATH, encoding="utf-8")) if os.path.exists(_BC_PATH) else {}
ASIAN_COUNTRIES = {"Japan", "South Korea", "Taiwan"}
BLACK_COUNTRIES = {"Bahamas", "Curacao", "Aruba", "Virgin Islands", "U.S. Virgin Islands", "Jamaica"}
LATIN_COUNTRIES = {
    "Dominican Republic", "Venezuela", "Puerto Rico", "Cuba",
    "Colombia", "Panama", "Mexico", "Nicaragua", "Honduras", "Brazil",
}

CPBL_LOGO_FILES = [
    ("cpbl_rakuten.png",  cpbl_assets.CPBL_VISUALS[0]),
    ("cpbl_fubon.png",    cpbl_assets.CPBL_VISUALS[1]),
    ("cpbl_unilions.png", cpbl_assets.CPBL_VISUALS[2]),
    ("cpbl_brothers.png", cpbl_assets.CPBL_VISUALS[3]),
    ("cpbl_dragons.png",  cpbl_assets.CPBL_VISUALS[4]),
    ("cpbl_tsg.png",      cpbl_assets.CPBL_VISUALS[5]),
]


def _load_valid_logo(path: str) -> Image.Image | None:
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        return None
    try:
        im = Image.open(path).convert("RGBA")
        if im.width < 32 or im.height < 32:
            return None
        # Crop tight to non-transparent bounding box
        bbox = im.getbbox()
        return im.crop(bbox) if bbox else im
    except Exception:
        return None


def _draw_fallback_crest(spec: dict, size: int = 256) -> Image.Image:
    """Clean transparent circular crest fallback (used only if a CPBL PNG download wasn't available)."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = max(4, size // 24)
    d.ellipse((pad, pad, size - pad, size - pad), fill=spec["primary"] + (255,),
              outline=spec["accent"] + (255,), width=max(4, size // 20))
    f = cpbl_assets.T.font(int(size * 0.44), "semibold")
    txt = spec.get("chest_letter", spec.get("cap_letter", "?"))
    bb = d.textbbox((0, 0), txt, font=f, stroke_width=4)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if tw > size * 0.72:
        f = cpbl_assets.T.font(int(size * 0.44 * (size * 0.72) / tw), "semibold")
        bb = d.textbbox((0, 0), txt, font=f, stroke_width=4)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((size - tw) // 2 - bb[0], (size - th) // 2 - bb[1]), txt, font=f,
           fill=spec["logo_fg"] + (255,), stroke_width=4, stroke_fill=spec["logo_st"] + (255,))
    return im


def render_logo_in_box(logo: Image.Image, w: int, h: int, box: tuple[int, int, int, int],
                       bg_primary: tuple[int, int, int] | None = None,
                       bg_secondary: tuple[int, int, int] | None = None) -> np.ndarray:
    """Place a transparent PNG logo cleanly centered inside `box=(x0, y0, x1, y1)` on a (w, h) canvas."""
    if bg_primary is None:
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    else:
        canvas = Image.new("RGBA", (w, h), bg_primary + (255,))
        if bg_secondary is not None:
            d = ImageDraw.Draw(canvas)
            d.polygon([(0, 0), (int(w * 0.16), 0), (int(w * 0.08), h), (0, h)], fill=bg_secondary + (255,))
            d.polygon([(int(w * 0.92), 0), (w, 0), (w, h), (int(w * 0.84), h)], fill=bg_secondary + (255,))
            bw = max(2, h // 32)
            d.rectangle((bw, bw, w - bw - 1, h - bw - 1), outline=(255, 255, 255, 210), width=bw)

    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / logo.width, bh / logo.height)
    nw, nh = max(1, int(round(logo.width * scale))), max(1, int(round(logo.height * scale)))
    resized = logo.resize((nw, nh), Image.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    canvas.alpha_composite(resized, (px, py))
    return np.array(canvas, dtype=np.uint8)


def build_all_flags(rdi) -> dict[str, bytes]:
    """Build FLAG_SCSR.CHK (CPBL 6 fixed safe-zone + MLB 11), FLAG_ATB.CHK (MLB 15), FLAG_JPN.CHK (MLB 4)."""
    out = {}

    # 1. FLAG_SCSR.CHK (34 textures: 0..16 large 256x128, 17..33 small 128x64; safe UV area is x=0..168, y=0..123!)
    _, fl_scs = rdi.read_chk("FLAG_SCSR.CHK")
    buf_scs = bytearray(fl_scs)
    loc_scs = txlib.locate(fl_scs)

    # CPBL 6 teams (indices 0..5)
    for idx, (fname, spec) in enumerate(CPBL_LOGO_FILES):
        logo = _load_valid_logo(os.path.join(LOGO_DIR, fname)) or _draw_fallback_crest(spec, 256)
        for tex_idx, box in ((idx, (10, 6, 158, 118)), (idx + 17, (5, 3, 79, 59))):
            t, off = loc_scs[tex_idx]
            arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=None)
            blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_scs)
            assert len(blob) == t["blob"]
            buf_scs[off : off + t["blob"]] = blob

    # MLB 11 teams in FLAG_SCSR.CHK (indices 6..16)
    for tm in mlb_rosters.MLB_TEAMS:
        if tm["flag_chk"] != "FLAG_SCSR.CHK":
            continue
        idx = tm["flag_idx"]
        logo = _load_valid_logo(os.path.join(LOGO_DIR, f"mlb_{tm['abbr']}.png"))
        assert logo is not None, f"Missing MLB logo: mlb_{tm['abbr']}.png"
        for tex_idx, box in ((idx, (10, 6, 158, 118)), (idx + 17, (5, 3, 79, 59))):
            t, off = loc_scs[tex_idx]
            arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=None)
            blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_scs)
            assert len(blob) == t["blob"]
            buf_scs[off : off + t["blob"]] = blob
    out["FLAG_SCSR.CHK"] = bytes(buf_scs)
    print("Patched FLAG_SCSR.CHK: CPBL 6 (safe-zone fixed!) + MLB 11 official logos", flush=True)

    # 2. FLAG_ATB.CHK (30 textures: 0..14 large 256x128, 15..29 small 128x64; full canvas)
    _, fl_atb = rdi.read_chk("FLAG_ATB.CHK")
    buf_atb = bytearray(fl_atb)
    loc_atb = txlib.locate(fl_atb)
    for tm in mlb_rosters.MLB_TEAMS:
        if tm["flag_chk"] != "FLAG_ATB.CHK":
            continue
        idx = tm["flag_idx"]
        logo = _load_valid_logo(os.path.join(LOGO_DIR, f"mlb_{tm['abbr']}.png"))
        assert logo is not None, f"Missing MLB logo: mlb_{tm['abbr']}.png"
        for tex_idx, box in ((idx, (48, 8, 208, 120)), (idx + 15, (24, 4, 104, 60))):
            t, off = loc_atb[tex_idx]
            arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=tm["primary"], bg_secondary=tm["secondary"])
            blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_atb)
            assert len(blob) == t["blob"]
            buf_atb[off : off + t["blob"]] = blob
    out["FLAG_ATB.CHK"] = bytes(buf_atb)
    print("Patched FLAG_ATB.CHK : MLB 15 official logos", flush=True)

    # 3. FLAG_JPN.CHK (12 textures: 0..3 large, 6..9 small -> MLB 4; keep 4,5,10,11 = 2023/2026 Japan untouched!)
    _, fl_jpn = rdi.read_chk("FLAG_JPN.CHK")
    buf_jpn = bytearray(fl_jpn)
    loc_jpn = txlib.locate(fl_jpn)
    for tm in mlb_rosters.MLB_TEAMS:
        if tm["flag_chk"] != "FLAG_JPN.CHK":
            continue
        idx = tm["flag_idx"]
        logo = _load_valid_logo(os.path.join(LOGO_DIR, f"mlb_{tm['abbr']}.png"))
        assert logo is not None, f"Missing MLB logo: mlb_{tm['abbr']}.png"
        for tex_idx, box in ((idx, (48, 8, 208, 120)), (idx + 6, (24, 4, 104, 60))):
            t, off = loc_jpn[tex_idx]
            arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=tm["primary"], bg_secondary=tm["secondary"])
            blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_jpn)
            assert len(blob) == t["blob"]
            buf_jpn[off : off + t["blob"]] = blob
    out["FLAG_JPN.CHK"] = bytes(buf_jpn)
    print("Patched FLAG_JPN.CHK : MLB 4 official logos (2023/2026 Japan preserved!)", flush=True)
    # 4. In-game Scoreboard HUD & Broadcast Logos (51 CHKs: G2D_TM_S_ROM_00..16, G2D_TM_ATB_00..14, ATB_LOGO_01..15, G2D_TM_REKI_00..03)
    patched_hud = 0
    def _patch_single_logo_chk(chk_name: str, logo_im: Image.Image, pad_frac: float = 0.06):
        nonlocal patched_hud
        if chk_name not in rdi.name_to_idx:
            return
        _, raw_b = rdi.read_chk(chk_name)
        buf = bytearray(raw_b)
        locs = txlib.locate(raw_b)
        for t, toff in locs:
            if t["fmt"] != 75:
                continue
            w, h = t["w"], t["h"]
            px = max(2, int(w * pad_frac))
            py = max(2, int(h * pad_frac))
            arr = render_logo_in_box(logo_im, w, h, (px, py, w - px, h - py), bg_primary=None)
            buf[toff : toff + t["blob"]] = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=raw_b)
        out[chk_name] = bytes(buf)
        patched_hud += 1

    # 4a. G2D_TM_S_ROM_00..05 + SCSR_LOGO_01..06 + SCS_LOGO_01..06 + G2D_TM_S_00..05 + L2D_SUC_CAP_LOGO_000..005 + PETMK174..179 (CPBL 6 全系列隊徽含開場 VS 512x512!)
    for idx, (fname, spec) in enumerate(CPBL_LOGO_FILES):
        logo = _load_valid_logo(os.path.join(LOGO_DIR, fname)) or _draw_fallback_crest(spec, 256)
        _patch_single_logo_chk(f"G2D_TM_S_ROM_{idx:02d}.CHK", logo)
        _patch_single_logo_chk(f"SCSR_LOGO_{idx + 1:02d}.CHK", logo)
        _patch_single_logo_chk(f"SCS_LOGO_{idx + 1:02d}.CHK", logo)
        _patch_single_logo_chk(f"G2D_TM_S_{idx:02d}.CHK", logo)
        _patch_single_logo_chk(f"L2D_SUC_CAP_LOGO_{idx:03d}.CHK", logo)
        _patch_single_logo_chk(f"PETMK{174 + idx}.CHK", logo)

    # 4b. MLB 30 HUD & Pre-Game VS Broadcast Logos (含 PETMK180..205 & PETMK301..304 開場 VS 512x512!)
    for tm in mlb_rosters.MLB_TEAMS:
        logo = _load_valid_logo(os.path.join(LOGO_DIR, f"mlb_{tm['abbr']}.png"))
        assert logo is not None, f"Missing MLB logo: mlb_{tm['abbr']}.png"
        idx = tm["flag_idx"]
        if tm["flag_chk"] == "FLAG_SCSR.CHK":
            _patch_single_logo_chk(f"G2D_TM_S_ROM_{idx:02d}.CHK", logo)
            _patch_single_logo_chk(f"SCSR_LOGO_{idx + 1:02d}.CHK", logo)
            _patch_single_logo_chk(f"SCS_LOGO_{idx + 1:02d}.CHK", logo)
            _patch_single_logo_chk(f"G2D_TM_S_{idx:02d}.CHK", logo)
            _patch_single_logo_chk(f"L2D_SUC_CAP_LOGO_{idx:03d}.CHK", logo)
            _patch_single_logo_chk(f"PETMK{174 + idx}.CHK", logo)
        elif tm["flag_chk"] == "FLAG_ATB.CHK":
            _patch_single_logo_chk(f"G2D_TM_ATB_{idx:02d}.CHK", logo)
            _patch_single_logo_chk(f"ATB_LOGO_{idx + 1:02d}.CHK", logo)
            _patch_single_logo_chk(f"PETMK{191 + idx}.CHK", logo)
        elif tm["flag_chk"] == "FLAG_JPN.CHK":
            _patch_single_logo_chk(f"G2D_TM_REKI_{idx:02d}.CHK", logo)
            _patch_single_logo_chk(f"REKIDAI_LOGO_{idx:02d}.CHK", logo)
            _patch_single_logo_chk(f"PETMK{301 + idx}.CHK", logo)

    # 4c. FLAG_SCS.CHK (146 textures: 0..72 large 256x128, 73..145 small 128x64 -> 前 17 隊一併覆蓋 CPBL 6 + MLB 11!)
    if "FLAG_SCS.CHK" in rdi.name_to_idx:
        _, fl_scs = rdi.read_chk("FLAG_SCS.CHK")
        buf_scs = bytearray(fl_scs)
        loc_scs = txlib.locate(fl_scs)
        half_n = len(loc_scs) // 2
        for idx, (fname, spec) in enumerate(CPBL_LOGO_FILES):
            logo = _load_valid_logo(os.path.join(LOGO_DIR, fname)) or _draw_fallback_crest(spec, 256)
            for tex_idx, box in ((idx, (48, 8, 208, 120)), (idx + half_n, (24, 4, 104, 60))):
                t, toff = loc_scs[tex_idx]
                arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=spec["primary"], bg_secondary=spec["secondary"])
                buf_scs[toff : toff + t["blob"]] = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_scs)
        for tm in mlb_rosters.MLB_TEAMS:
            if tm["flag_chk"] != "FLAG_SCSR.CHK":
                continue
            idx = tm["flag_idx"]
            logo = _load_valid_logo(os.path.join(LOGO_DIR, f"mlb_{tm['abbr']}.png"))
            for tex_idx, box in ((idx, (48, 8, 208, 120)), (idx + half_n, (24, 4, 104, 60))):
                t, toff = loc_scs[tex_idx]
                arr = render_logo_in_box(logo, t["w"], t["h"], box, bg_primary=tm["primary"], bg_secondary=tm["secondary"])
                buf_scs[toff : toff + t["blob"]] = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=fl_scs)
        out["FLAG_SCS.CHK"] = bytes(buf_scs)
        patched_hud += 1

    print(f"Patched ALL {patched_hud} in-game Scoreboard HUD + Pre-Game VS + Cap + SCS Flag CHKs (CPBL 6 + MLB 30)!", flush=True)
    return out


# Skin tone classification for non-WBC MLB players (+0x11E high nibble: 0=Asian, 1=White, 2/3=Tan/Latin, 4/5=Black)
BLACK_MLB_PLAYERS = {
    "Betts", "T.Hernandez", "Tatis Jr.", "Acuna Jr.", "Acuna", "De La Cruz", "Guerrero Jr.",
    "Buxton", "Robert Jr.", "Chisholm", "Arozarena", "Mullins", "Harris II", "Ozuna", "Alvarez",
    "Santander", "Cruz", "Rafaela", "Siri", "Chapman", "Clase", "Bautista", "Diaz", "Alcantara",
    "Severino", "Castillo", "Valdez", "Peralta", "Greene", "McCutchen", "Stanton", "Dominguez",
    "Edwards", "Butler", "Bello", "Pena", "Ramirez", "Albies", "Rooker", "Adell", "Soler",
    "Moncada", "Cabrera", "Morel", "Caminero", "Abreu", "Devers", "Soto", "Bogaerts", "Polanco",
    "Robles", "Suarez", "Ramos", "Grisham", "Heyward", "Marte", "Semien", "Garcia", "Taveras",
    "Crawford", "Thomas", "Noel", "Chourio", "Mitchell", "Perkins", "Vargas", "Castro", "Blanco",
    "Meadows", "Sweeney", "Baez", "Adames", "Matos", "Taj Bradley", "Uceta", "Benson", "Winn",
    "Walker", "Scott II", "Pham", "Jones", "Soriano", "Perez", "Wood", "Abrams", "Bleday",
    "Andujar", "Doyle", "Toglia", "Tovar", "Vientos", "Mauricio", "Rojas", "Mateo", "Laureano",
    "K.Hernandez", "Kopech", "Graterol", "Rodon", "Gil", "Stroman", "Williams", "Montas",
    "Alvarado", "Lopez", "Duran", "Estevez", "Jansen", "Doval", "Faucher", "Bender", "Gore",
    "Leclerc", "Otañez", "Chivilli", "Colas",
}
ASIAN_MLB_NAMES = {
    "Kwan", "Nootbaar", "Higashioka", "Maeda", "Kim Ha-Seong", "Yoshida", "Bae",
}
# Latin American / Hispanic MLB players (+0x11E skin=3: 偏黑/古銅拉丁美洲裔)
LATIN_MLB_PLAYERS = {
    "Altuve", "Correa", "Machado", "Lindor", "Contreras", "R.Suarez", "Suarez",
    "Hernandez", "Rodriguez", "Martinez", "Gonzalez", "Sanchez", "Perez", "Torres",
    "Ramos", "Castro", "Duran", "Moreno", "Vargas", "Estrada", "Urquidy", "Berrios",
    "Lugo", "Lopez", "Arenado", "Gomez", "Rojas", "Sosa", "Polanco", "Paredes",
    "Arraez", "Arias", "Gimenez", "Bogaerts", "Narvaez", "Caratini", "Dubon",
    "Munoz", "Iglesias", "Cortes", "Cabrera", "Peraza", "Escarra", "Reyes", "Amaya",
    "Castellanos", "Marchan", "Arcia", "Tromp", "Campusano", "Maldonado", "Tirso",
    "Morejon", "Vasquez", "Peralta", "Cano", "Urias", "Basallo", "Monasterio",
    "Oviedo", "Moran", "Pages", "Bichette", "Santana", "Rosario", "Rivera", "Romero",
    "Ruiz", "Herrera", "Jimenez", "Medina", "Mendez", "Mejia", "Morales", "Nunez",
    "Ortiz", "Palacios", "Tapia", "Taveras", "Vazquez", "Velazquez", "Verdugo",
    "Flores", "Garcia", "Naylor", "Gurriel", "Morel", "Rocchio", "Brito", "Valera",
    "Encarnacion", "Perdomo", "Lourdes", "Tovar", "Quero", "Gonzales", "Triolo",
    "Kiner-Falefa", "Dezenzo", "Salazar", "Arrighetti", "Luzardo", "Alvarez",
}

# Real-life signature pitch arsenals for major MLB pitchers not already matched in SEN_WBC.CHK
MLB_PITCH_ARSENALS = {
    "Cole":      [(0x154, 6, 4), (0x156, 11, 5), (0x158, 18, 4), (0x162, 5, 4)],
    "Fried":     [(0x154, 5, 4), (0x156, 8, 5), (0x158, 18, 4), (0x160, 2, 0)],
    "Snell":     [(0x154, 5, 5), (0x156, 11, 5), (0x158, 18, 5)],
    "Glasnow":   [(0x154, 5, 5), (0x156, 11, 5), (0x160, 2, 0)],
    "Kershaw":   [(0x154, 5, 5), (0x156, 12, 5)],
    "山本由伸":  [(0x154, 6, 4), (0x156, 11, 5), (0x158, 17, 6)],
    "佐佐木朗希": [(0x154, 5, 4), (0x158, 14, 6)],
    "今永昇太":  [(0x154, 5, 4), (0x156, 8, 3), (0x158, 17, 5)],
    "千賀滉大":  [(0x154, 6, 4), (0x158, 14, 6), (0x162, 5, 3)],
    "達比修有":  [(0x154, 7, 5), (0x156, 12, 4), (0x158, 17, 4), (0x15A, 32, 4), (0x160, 2, 0)],
    "Crochet":   [(0x154, 6, 5), (0x158, 18, 4), (0x162, 7, 5)],
    "Valdez":    [(0x156, 11, 5), (0x158, 18, 4), (0x15A, 32, 5)],
    "Cease":     [(0x154, 7, 6), (0x156, 11, 4), (0x158, 18, 3)],
    "Wheeler":   [(0x154, 7, 5), (0x156, 8, 4), (0x158, 17, 4), (0x160, 2, 0)],
    "Nola":      [(0x156, 11, 6), (0x158, 18, 4), (0x15A, 32, 4)],
    "Sale":      [(0x154, 7, 6), (0x158, 18, 4), (0x160, 2, 0)],
    "Strider":   [(0x154, 7, 6), (0x158, 18, 4)],
    "Burnes":    [(0x154, 6, 6), (0x156, 11, 5), (0x158, 18, 4), (0x15A, 32, 4)],
    "Gallen":    [(0x154, 6, 4), (0x156, 11, 5), (0x158, 18, 5)],
    "Gilbert":   [(0x154, 5, 5), (0x156, 8, 4), (0x158, 17, 5)],
    "Kirby":     [(0x154, 5, 4), (0x156, 11, 4), (0x158, 17, 4), (0x160, 2, 0)],
    "Castillo":  [(0x154, 5, 5), (0x158, 19, 6), (0x160, 2, 0)],
    "Gausman":   [(0x154, 5, 4), (0x158, 17, 6)],
    "Bibee":     [(0x154, 6, 4), (0x156, 8, 4), (0x158, 18, 5)],
    "Bieber":    [(0x154, 6, 5), (0x156, 11, 5), (0x158, 18, 4)],
    "Peralta":   [(0x154, 5, 5), (0x156, 8, 4), (0x158, 18, 4)],
    "deGrom":    [(0x154, 7, 6), (0x156, 8, 4), (0x158, 18, 5)],
    "Skubal":    [(0x154, 5, 5), (0x158, 18, 6), (0x15A, 32, 4)],
    "Webb":      [(0x154, 5, 4), (0x158, 18, 5), (0x15A, 32, 5)],
    "Alcantara": [(0x154, 5, 5), (0x158, 18, 5), (0x15A, 32, 5)],
    "Hader":     [(0x154, 7, 6), (0x15A, 32, 4)],
    "Clase":     [(0x154, 6, 7), (0x154, 6, 7), (0x162, 7, 5)],
    "Williams":  [(0x154, 6, 4), (0x158, 19, 6)],
    "Bautista":  [(0x154, 5, 4), (0x158, 17, 6)],
    "Helsley":   [(0x154, 7, 5), (0x156, 8, 4)],
    "Jansen":    [(0x154, 6, 6), (0x154, 6, 6), (0x15A, 32, 3)],
}


POS_CODE = {
    "SP": 1, "RP": 1, "CP": 1, "P": 1,
    "C": 2,
    "1B": 3, "DH": 3,
    "2B": 4,
    "3B": 5,
    "SS": 6,
    "OF": 7, "LF": 7, "CF": 7, "RF": 7,
}


def set_position(rec: bytearray, role: str, donor_pc: int | None = None):
    """Set exact main position (bits 44..47) + position proficiency (3-bit per pos, bits 48..68)
    inside rec[0x12E:0x137], plus SP/RP/CP pitcher aptitude in rec[0x137] low 7 bits.
    If donor_pc differs from pcode (rare roster count mismatch), also grant secondary proficiency=6
    at donor_pc so the CPU never scrambles/swaps fielders mid-game!"""
    pcode = POS_CODE.get(role, 7)
    v72 = int.from_bytes(rec[0x12E:0x137], "little")
    keep = v72 & (((1 << 44) - 1) | (0x7 << 69))
    pos_bits = (pcode & 0xF) << 44
    pos_bits |= 7 << (48 + (pcode - 1) * 3)
    if donor_pc in (2, 3, 4, 5, 6, 7) and pcode != 1 and donor_pc != pcode:
        pos_bits |= 6 << (48 + (donor_pc - 1) * 3)
    elif role == "DH":
        pos_bits |= 5 << (48 + (7 - 1) * 3)
    v72 = keep | pos_bits
    rec[0x12E:0x137] = v72.to_bytes(9, "little")

    if role == "SP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x09  # 先發◎
    elif role == "RP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x21  # 中繼◎
    elif role == "CP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x41  # 救援◎
    else:
        rec[0x137] = (rec[0x137] & 0x80) | 0x01  # 野手


def assign_players_by_position(slots: list[int], buf: bytes, players: list, get_role, rec_hdr: int = 0x20, rec_sz: int = 524):
    """Match players to donor slots by EXACT original main position (P/C/1B/2B/3B/SS/OF)
    so both the pre-game default lineup AND in-game defense are 100% aligned from second 0!"""
    slot_info = []
    for s in slots:
        off = rec_hdr + s * rec_sz
        rec = buf[off : off + rec_sz]
        orig_pc = (int.from_bytes(rec[0x12E:0x137], "little") >> 44) & 0xF
        if orig_pc not in (1, 2, 3, 4, 5, 6, 7):
            orig_vel = (int.from_bytes(rec[0x137:0x13B], "little") >> 7) & 0xFF
            orig_pc = 1 if orig_vel > 90 else 7
        is_sp_slot = (orig_pc == 1) and bool(rec[0x137] & 0x08)
        slot_info.append((s, orig_pc, is_sp_slot))

    # Group players by POS_CODE (1..7)
    avail = list(range(len(players)))
    assigned = {}

    def pop_player(pred):
        for idx in avail:
            if pred(players[idx]):
                avail.remove(idx)
                return players[idx]
        return None

    # Pass 1: Exact SP -> SP slot, RP/CP -> RP/CP slot, exact fielder pos -> exact fielder slot
    for s, pc, is_sp_slot in slot_info:
        if pc == 1:
            pl = pop_player(lambda p: (get_role(p) == "SP") if is_sp_slot else (get_role(p) in ("RP", "CP")))
        else:
            pl = pop_player(lambda p: POS_CODE.get(get_role(p), 7) == pc)
        if pl is not None:
            assigned[s] = (pl, pc)

    # Pass 2: Any remaining pitcher -> pitcher slot; remaining fielders -> closest fielder slot (IF<->IF, OF/DH<->OF/1B)
    INFIELD = {3, 4, 5, 6}
    for s, pc, _ in slot_info:
        if s in assigned:
            continue
        if pc == 1:
            pl = pop_player(lambda p: get_role(p) in ("SP", "RP", "CP"))
        elif pc in INFIELD:
            pl = pop_player(lambda p: POS_CODE.get(get_role(p), 7) in INFIELD) or pop_player(lambda p: get_role(p) not in ("SP", "RP", "CP"))
        else:
            pl = pop_player(lambda p: get_role(p) not in ("SP", "RP", "CP"))
        if pl is not None:
            assigned[s] = (pl, pc)

    # Pass 3: Any leftover slot (rare roster count mismatch)
    for s, pc, _ in slot_info:
        if s not in assigned:
            pl = pop_player(lambda p: True) or players[0]
            assigned[s] = (pl, pc)

    return [(s, assigned[s][0], assigned[s][1]) for s, _, _ in slot_info]


def _apply_mlb_stats(rec: bytearray, name: str, role: str, tier: str, flags: str, seed: int,
                     set_batter_stats, set_pitcher_stats, set_pitch_arsenal, ohtani_rec: bytes):
    lvl = {"S": 3, "A": 2, "B": 1, "C": 0}.get(tier, 1)
    jitter = (seed % 7) - 3

    if "2W" in flags:
        # Shohei Ohtani on Dodgers: true MLB two-way superstar!
        rec[0x124:0x126] = ohtani_rec[0x124:0x126]
        rec[0x136] = ohtani_rec[0x136]
        rec[0x13B:0x154] = ohtani_rec[0x13B:0x154]
        set_batter_stats(rec, traj=3, con=90, pwr=99, spd=88, arm=84, fld=70, cat=68)
        set_pitcher_stats(rec, vel_kmh=166, ctrl=78, stam=86)
        rec[0x137] = (rec[0x137] & 0x80) | 0x49
        rec[0x154:0x1C0] = ohtani_rec[0x154:0x1C0]
        return

    if role in ("SP", "RP", "CP"):
        # MLB tier: clearly stronger than NPB 12 teams!
        base_vel = [151, 155, 159, 163][lvl] + (2 if role in ("RP", "CP") else 0) + (jitter // 2)
        base_ctrl = [58, 66, 76, 86][lvl] + jitter
        base_stam = ([60, 70, 80, 90][lvl] if role == "SP" else [42, 48, 56, 64][lvl]) + jitter
        if "F" in flags:
            base_vel = min(168, base_vel + 4)
        if "C" in flags:
            base_ctrl = min(96, base_ctrl + 8)
        set_pitcher_stats(rec, max(146, min(168, base_vel)), max(48, min(96, base_ctrl)), max(38, min(96, base_stam)))
        if name in MLB_PITCH_ARSENALS:
            set_pitch_arsenal(rec, MLB_PITCH_ARSENALS[name])
        else:
            lv1 = [3, 4, 5, 6][lvl]
            lv2 = [2, 3, 4, 5][lvl]
            sl_id = (5, 6, 7)[seed % 3]
            cb_id = (8, 11, 28)[(seed >> 1) % 3]
            fk_id = (14, 17, 18, 19)[(seed >> 2) % 4]
            sk_id = (23, 32)[(seed >> 3) % 2]
            if role == "SP":
                set_pitch_arsenal(rec, [(0x154, sl_id, lv1), (0x156, cb_id, lv2), (0x158, fk_id, lv1), (0x160, 2, 0)])
            else:
                set_pitch_arsenal(rec, [(0x154, sl_id, lv1), (0x15A if (seed % 2) else 0x158, sk_id if (seed % 2) else fk_id, lv1)])
    else:
        traj = 3 if lvl >= 3 else (2 if lvl >= 1 else 1)
        con = [58, 68, 78, 88][lvl] + jitter
        pwr = [56, 68, 80, 90][lvl] + jitter
        spd = [56, 64, 72, 80][lvl] + jitter
        arm = [60, 68, 76, 84][lvl] + jitter
        fld = [58, 66, 74, 82][lvl] + jitter
        cat = [56, 64, 72, 80][lvl] + jitter
        if "P" in flags:
            traj = 3
            pwr = min(99, pwr + 12)
        if "S" in flags:
            spd = min(98, spd + 14)
            con = min(96, con + 4)
        if "G" in flags:
            fld = min(96, fld + 12)
            cat = min(94, cat + 10)
            arm = min(94, arm + 8)
        set_batter_stats(rec, traj=traj, con=min(99, con), pwr=min(99, pwr), spd=min(99, spd), arm=min(99, arm), fld=min(99, fld), cat=min(99, cat))


def patch_mlb_30_teams(rdi, scs: bytearray, wbc_raw: bytes, remap: dict[str, str],
                       encode_name, set_handedness, set_batter_stats, set_pitcher_stats, set_pitch_arsenal) -> tuple[bytes, bytes]:
    """Patch all 30 MLB teams safely in-place into scs (11 teams), SEN_OB.CHK (15 teams), SEN_JPN.CHK (4 teams),
    with accurate Black/White/Asian skin tones (+0x11E high nibble), exact WBC MLB stats/pitches/faces for matched stars,
    proper switch-hitter handedness, and full names everywhere!"""
    REC_HDR = 0x20
    REC_SZ = 524
    _, ob_raw = rdi.read_chk("SEN_OB.CHK")
    _, jpn_raw = rdi.read_chk("SEN_JPN.CHK")
    ob = bytearray(ob_raw)
    jpn = bytearray(jpn_raw)

    ohtani_rec = wbc_raw[REC_HDR + 957 * REC_SZ : REC_HDR + 958 * REC_SZ]

    # Build skin-matched WBC face pools + exact WBC MLB player lookup (stats, pitches, skin, face, handedness!)
    white_faces, black_faces, asian_faces = [], [], []
    wbc_exact = {}
    for i in range((len(wbc_raw) - REC_HDR) // REC_SZ):
        r = wbc_raw[REC_HDR + i * REC_SZ : REC_HDR + (i + 1) * REC_SZ]
        tid = struct.unpack_from("<H", r, 0x11A)[0]
        skin = (r[0x11E] >> 4) & 0x0F
        n1 = r[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n2 = r[0x54:0xA8].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n3 = r[0xA8:0xFC].split(b"\x00")[0].decode("utf-8", "replace").strip()
        for k in (n1, n3, n3 + n2):
            if k:
                kl = k.lower().replace(" jr.", "").strip()
                if kl not in wbc_exact:
                    wbc_exact[kl] = bytes(r)
        if r[0x1C0:0x1C2] != b"\x00\x00":
            continue
        face20 = bytes(r[0x1C0:0x1D4])
        if tid in (2064, 2066, 2082) and skin == 0:
            asian_faces.append(face20)
        elif skin >= 2:
            black_faces.append(face20)
        elif skin == 1 and tid in (2102, 2090, 2094, 2096, 2084, 2098):
            white_faces.append(face20)

    chk_bufs = {"SEN_SCS.CHK": scs, "SEN_OB.CHK": ob, "SEN_JPN.CHK": jpn}
    w_cur = b_cur = a_cur = 0
    total_mlb = wbc_matched = 0

    for tm in mlb_rosters.MLB_TEAMS:
        buf = chk_bufs[tm["chk"]]
        tid = tm["tid"]
        n_rec = (len(buf) - REC_HDR) // REC_SZ
        slots = []
        for i in range(n_rec):
            if tm["chk"] == "SEN_SCS.CHK" and i < 718:
                continue
            r_tid = struct.unpack_from("<H", buf, REC_HDR + i * REC_SZ + 0x11A)[0]
            if r_tid == tid:
                slots.append(i)

        all_pl = tm["pitchers"] + tm["fielders"]
        for slot, pl, orig_pc in assign_players_by_position(slots, buf, all_pl, lambda p: p[2], REC_HDR, REC_SZ):
            off = REC_HDR + slot * REC_SZ
            rec = bytearray(buf[off : off + REC_SZ])
            is_orig_p = (orig_pc == 1)

            nm, num, role, tb, tier, flags = pl
            eff_role = role if (is_orig_p == (role in ("SP", "RP", "CP"))) else ("RP" if is_orig_p else "OF")
            seed = sum(ord(c) for c in nm) + slot
            kl = nm.lower().replace(" jr.", "").strip()

            # Check if this exact MLB player exists in Konami's official SEN_WBC.CHK (matching pitcher/fielder role!)
            wr = wbc_exact.get(kl)
            if wr is not None and "2W" not in flags:
                wr_is_p = ((int.from_bytes(wr[0x137:0x13B], "little") >> 7) & 0xFF) > 90
                if wr_is_p != is_orig_p:
                    wr = None

            if wr is not None:
                # Copy official Konami WBC stats, pitch arsenal, handedness, skin tone, and face!
                rec[0x12E:0x137] = wr[0x12E:0x137]
                if is_orig_p:
                    rec[0x137:0x13B] = wr[0x137:0x13B]
                    rec[0x154:0x164] = wr[0x154:0x164]
                else:
                    # Ensure WBC copy's position matches our donor slot so CPU never swaps them mid-game!
                    wr_pc = (int.from_bytes(rec[0x12E:0x137], "little") >> 44) & 0xF
                    if wr_pc != orig_pc:
                        set_position(rec, eff_role, donor_pc=orig_pc)
                rec[0x11E] = wr[0x11E]  # Official Konami skin tone + handedness!
                if wr[0x1C0:0x1C2] == b"\x00\x00":
                    rec[0x1C0:0x1D4] = wr[0x1C0:0x1D4]
                wbc_matched += 1
            else:
                _apply_mlb_stats(rec, nm, eff_role, tier, flags, seed,
                                 set_batter_stats, set_pitcher_stats, set_pitch_arsenal, ohtani_rec)
                if "2W" not in flags:
                    set_position(rec, eff_role, donor_pc=orig_pc)
                # Konami SEN_WBC.CHK 實測正確 4 層膚色: 0=亞裔, 1=歐美白人, 3=拉丁美洲裔偏深色(Soto), 2=黑人(Arozarena)!
                bc = mlb_birth_countries.get(nm, "")
                is_asian = any(ord(c) >= 0x4E00 for c in nm) or (nm in ASIAN_MLB_NAMES) or (bc in ASIAN_COUNTRIES)
                is_black = ((nm in BLACK_MLB_PLAYERS) or (bc in BLACK_COUNTRIES)) and not is_asian
                is_latin = (not is_asian) and (not is_black) and ((nm in LATIN_MLB_PLAYERS) or (bc in LATIN_COUNTRIES))
                skin = 0 if is_asian else (2 if is_black else (3 if is_latin else 1))
                set_handedness(rec, tb, skin=skin)
                if is_asian and asian_faces:
                    rec[0x1C0:0x1D4] = asian_faces[a_cur % len(asian_faces)]; a_cur += 1
                elif (is_black or is_latin) and black_faces:
                    rec[0x1C0:0x1D4] = black_faces[b_cur % len(black_faces)]; b_cur += 1
                elif white_faces:
                    rec[0x1C0:0x1D4] = white_faces[w_cur % len(white_faces)]; w_cur += 1

            # Full name everywhere (guaranteed >=2 chars, no single-char surname truncation!) + wooden bat
            rec[0x00:0x54] = encode_name(nm, remap)
            rec[0x54:0xA8] = encode_name("", remap)
            rec[0xA8:0xFC] = encode_name(nm, remap)
            rec[0x118] = num & 0xFF
            rec[0x11F] = 0x00

            buf[off : off + REC_SZ] = rec
            total_mlb += 1

    print(f"Patched ALL 30 MLB teams ({total_mlb} players, {wbc_matched} exact Konami WBC MLB stats/faces/pitches + accurate Black/White/Asian skin tones!)", flush=True)
    return bytes(ob), bytes(jpn)


def get_mlb_main_name_patches() -> list[tuple[int, int, str]]:
    """Return (va, max_bytes, new_tc_name) for all 30 MLB teams so exefs/main displays crisp TC MLB names."""
    patches = []
    for tm in mlb_rosters.MLB_TEAMS:
        # Use full TC name if it fits in max_bytes, otherwise crisp short TC name (always fits!)
        zh = tm["zh"]
        if len(zh.encode("utf-8")) <= tm["name_max"]:
            out_nm = zh
        else:
            out_nm = tm["short"]
        assert len(out_nm.encode("utf-8")) <= tm["name_max"], f"{out_nm} > {tm['name_max']}B"
        patches.append((tm["name_va"], tm["name_max"], out_nm))
    return patches


def get_all_team_display_and_stadium_patches() -> tuple[list[tuple[int, int, str]], list[tuple[int, bytes]]]:
    """
    1) 從原版 exefs/main 0x5aca562 (stride 0x70) 讀取全部 36 隊 (中職6 + MLB30) 的選隊/計分板/VS畫面顯示名稱 VA，
       全面覆寫全名 (+0x00)、簡稱 (+0x08)、比分名 (+0x28)、加油呼喊 (+0x48)、英文名 (-0x08)，
       同時跳過與日職 12 隊共用的短名稱 VA，確保日職 12 隊 100% 不受影響！
    2) 將 0x51bf79a..0x51bf99a (17 支 SEN_SCS 隊伍: 中職6 + MLB11) 的預設主場 ID (entry + 4) 全數改綁定真實日職頂級球場！
    """
    with open("/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/exefs/main", "rb") as f:
        jp = f.read()

    RO_DELTA = 0x7B6
    DATA_DELTA = 84217856 - 84215642  # 0x8A6
    BASE = 0x5ACA562

    def str_cap(va: int) -> int:
        fo = va - RO_DELTA
        end = jp.find(b"\x00", fo, fo + 120)
        return (end - fo) if end != -1 else 0

    def fit_str(candidates: list[str], cap: int) -> str | None:
        for s in candidates:
            if len(s.encode("utf-8")) <= cap:
                return s
        return None

    # 對應 0x5aca562 的隊伍索引 -> (full, short, eng, patch_short_and_eng)
    cpbl_specs = {
        0: ("樂天桃猿", "樂天", "RAKUTEN", True),
        1: ("富邦悍將", "富邦", "FUBON", True),
        2: ("統一獅",   "統一", "UNI", True),
        3: ("中信兄弟", "兄弟", "BROTHERS", True),
        4: ("味全龍",   "味全龍", "DRAGONS", True),
        5: ("台鋼雄鷹", "台鋼", "TSG", True),
    }

    team_specs = dict(cpbl_specs)
    for tm in mlb_rosters.MLB_TEAMS:
        idx = tm["flag_idx"]
        if tm["flag_chk"] == "FLAG_SCSR.CHK":
            t_idx = idx  # 6..16
            team_specs[t_idx] = (tm["zh"], tm["short"], tm["abbr"].upper(), True)
        elif tm["flag_chk"] == "FLAG_ATB.CHK":
            t_idx = 17 + idx  # 17..31 (注意: 17..31 的 short/eng 與日職共用，只改 full & shout!)
            team_specs[t_idx] = (tm["zh"], tm["short"], tm["abbr"].upper(), False)
        elif tm["flag_chk"] == "FLAG_JPN.CHK":
            t_idx = 55 + idx  # 55..58 (日本2006..2017)
            team_specs[t_idx] = (tm["zh"], tm["short"], tm["abbr"].upper(), True)

    str_patches = []
    seen_va = set()

    def add_str(va: int, cands: list[str]):
        if va in seen_va:
            return
        cap = str_cap(va)
        if cap <= 0:
            return
        val = fit_str(cands, cap)
        if val is not None:
            str_patches.append((va, cap, val))
            seen_va.add(va)

    for t_idx, (full, short, eng, allow_short) in team_specs.items():
        off = BASE + t_idx * 0x70
        va_full   = struct.unpack_from("<Q", jp, off + 0x00)[0]
        va_short  = struct.unpack_from("<Q", jp, off + 0x08)[0]
        va_spaced = struct.unpack_from("<Q", jp, off + 0x28)[0]
        va_shout  = struct.unpack_from("<Q", jp, off + 0x48)[0]
        va_eng    = struct.unpack_from("<Q", jp, off - 0x08)[0]

        add_str(va_full, [full, short])
        add_str(va_shout, [f"{short}！", f"{short}!", short])
        if allow_short:
            add_str(va_short, [short, full[:2]])
            add_str(va_spaced, [short, full[:2]])
            add_str(va_eng, [eng, eng[:3]])

    # 順手修正內建 WBC 中華台北加油呼喊（「中國台北！」->「中華台北！」）
    for ct_idx in (34, 54):
        va_shout = struct.unpack_from("<Q", jp, BASE + ct_idx * 0x70 + 0x48)[0]
        add_str(va_shout, ["中華台北！"])

    # 2) 預設主場球場 ID (0x51bf79a..0x51bf99a, stride 0x20, entry+4 = uint32 stadium_id)
    # 真實日職球場 ID:
    #   0x00=明治神宮, 0x01=馬自達, 0x02=東京巨蛋, 0x03=橫濱, 0x04=名古屋巨蛋, 0x05=甲子園,
    #   0x07=ZOZO海洋, 0x08=西武巨蛋, 0x09=福岡PayPay巨蛋, 0x0a=京瓷巨蛋, 0x0c=樂天生命球場宮城, 0x25=Es Con Field北海道
    SCS_NPB_STADIUMS = [
        0x0C,  # [ 0] 樂天桃猿     -> 樂天生命球場宮城
        0x03,  # [ 1] 富邦悍將     -> 橫濱球場
        0x08,  # [ 2] 統一獅       -> 西武巨蛋 (Belluna Dome)
        0x05,  # [ 3] 中信兄弟     -> 阪神甲子園球場
        0x02,  # [ 4] 味全龍       -> 東京巨蛋
        0x09,  # [ 5] 台鋼雄鷹     -> 福岡 PayPay 巨蛋
        0x1A,  # [ 6] 洛杉磯道奇   -> 道奇球場 (MATSUYAMA)
        0x19,  # [ 7] 紐約洋基     -> 洋基球場 (KURASHIKI)
        0x06,  # [ 8] 波士頓紅襪   -> 芬威球場 (KOBE)
        0x17,  # [ 9] 休士頓太空人 -> 大金/美粒果球場 (MALL)
        0x10,  # [10] 聖地牙哥教士 -> 沛可球場 (KASENJIKI)
        0x11,  # [11] 紐約大都會   -> 花旗球場 (SCHOOL)
        0x1D,  # [12] 費城費城人   -> 市民銀行球場 (PFONE2)
        0x1C,  # [13] 亞特蘭大勇士 -> 儲億球場 (PFONE1)
        0x0D,  # [14] 巴爾的摩金鶯 -> 金鶯公園 (SHIMIN)
        0x23,  # [15] 芝加哥小熊   -> 瑞格利球場 (IRIS)
        0x0A,  # [16] 德州遊騎兵   -> 京瓷巨蛋大阪
    ]
    raw_patches = []
    for i, stad_id in enumerate(SCS_NPB_STADIUMS):
        fo = 0x51BF79A + i * 0x20 + 4
        va = fo + DATA_DELTA
        raw_patches.append((va, struct.pack("<I", stad_id)))

    return str_patches, raw_patches

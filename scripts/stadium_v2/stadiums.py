# -*- coding: utf-8 -*-
"""每座 MLB 球場的參數。用法：STADIUM=yankee python inject_v2.py build
新增球場：複製一筆，改 stem（遊戲槽代碼，見 mlb_slot_map.txt）、spect（SPECT 檔名）、src（OOTP 模型資料夾）。"""
import os

MODELS = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models"

CFG = {
    "fenway": dict(
        stem="KOBE", spect="SPECTKB",
        dir="Fenway", obj="fenway_game.obj",
        src=os.path.join(MODELS, "Fenway_Park", "Fenway_Park_2003"),
        hd_tex="hd_tex",
        solid={"default_material": (132, 190, 152), "material8": (196, 196, 190), "color_e01": (235, 205, 40)},
        wall_ads=True,
        bg_color=(95, 165, 225),
    ),
    "yankee": dict(
        stem="KURASHIKI", spect="SPECTKR",
        dir="Yankee", obj="yankee_game.obj",
        src=os.path.join(MODELS, "Yankee_Stadium", "Yankee_Stadium_II_2009"),
        hd_tex="hd_tex_yankee",
        solid={"default_material": (40, 62, 98), "color_e01": (235, 205, 40)},   # 洋基外野牆深藍
        wall_ads=False,     # OOTP 洋基模型本身已有外野牆廣告貼圖
    ),
    "coors": dict(
        stem="AZUMA", spect="SPECTAZ",
        dir="Coors", obj="coors_game.obj",
        src=os.path.join(MODELS, "Coors_Field", "Coors Field_2018"),
        tex="Coors_Field_2020_Textures",   # 貼圖資料夾名稱和模型資料夾不同
        hd_tex="hd_tex_coors",
        solid={"default_material": (40, 70, 52), "color_e01": (235, 205, 40)},   # 庫爾斯外野牆深綠
        wall_ads=False,
    ),
}

import json as _json
_ex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stadiums_extra.json")
if os.path.exists(_ex):   # prep_stadium.py 自動產生的球場
    for _k, _v in _json.load(open(_ex)).items():
        _v["solid"] = {a: tuple(b) for a, b in _v["solid"].items()}
        CFG.setdefault(_k, _v)

NAME = os.environ.get("STADIUM", "fenway")
S = CFG[NAME]


def sky_dir(kind="day"):
    return os.path.join(S.get("sky_src") or S["src"], "sky_box_" + kind)


def tex_dirs():
    base = S.get("tex") or os.path.basename(S["src"]) + "_Textures"
    return [os.path.join(S["src"], base), os.path.join(MODELS, "attendance")]

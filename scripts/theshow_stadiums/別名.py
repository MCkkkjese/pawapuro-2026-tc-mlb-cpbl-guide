"""底檔別名：這些球場格改用另一座原廠球場的整套檔案（D/N/M/T/C/GDS）當骨架，日夜齊全、格式一致。
讀「原廠檔」時 name() 會換成骨架的檔名；輸出、安裝仍用自己的檔名。"""
import re
DONOR='PFONE2'
SLOT={'BOCCYAN':'YAMANOTE'}   # 模型檔名 → GDS 檔名（只有山之手不同）
FULL=('UNIV','DECK','MALL','PFONE4','BOCCYAN','AQUA','PFONE3','HEATH','KENAF','ERICA','NUTMEG','CROWN','SALVIA','RADISH')   # 整套換骨架
# 換骨架的格子，光照圖（SCN）也要指到骨架那組：見 libs/patch_stadium_unlock.py
def name(n):
    b=n[:-4] if n.endswith('.CHK') else n;x=n[len(b):]
    m=re.fullmatch(r'(D|N|C|GDS)(%s)([MT]?)'%'|'.join(FULL),b);return m[1]+DONOR+m[3]+x if m else n
def gdsfile(stem):return SLOT.get(stem,stem)

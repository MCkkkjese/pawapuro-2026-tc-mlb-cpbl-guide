import sys,re
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化',R+'/TheShow球場']
import 圖檔 as G,flcard as F,空位 as K
W=['澤村','沢村','長嶋','長島','決賽ス','ステージ','中央聯盟','太平洋','日本大賽','日本シリ','高潮','洋聯','央聯']
for e in K.rdi(F.D+'/RES00.RDI')[2]:
  n=e[0]
  if not re.match(r'(PEN_|REC_|SEN_|COM_|D2)',n):continue
  try:b=G.read(F.D,n)
  except Exception:continue
  for enc in('utf8','utf-16le'):
    r={}
    for w in W:
      c=b.count(w.encode(enc))
      if c:r[w]=c
    if r:print(n,len(b),enc,r)

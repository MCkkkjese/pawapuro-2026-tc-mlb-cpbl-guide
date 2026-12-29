import struct
from asm import asm
# 學校球場（現為花旗）：略過「按季節把 sch_seasons_*_replace 貼圖換成樹葉」，這些格子已改放新球場的草皮、天空、看台
TXT={0x2fbedfb:('%d央洋交流賽開幕！','%d跨盟交流賽開幕！'),0x3593ace:('%d央洋交流戰','%d跨盟交流賽'),0x3023a45:('央洋交流戰MVP紀念','跨盟交流賽MVP紀念'),0x305ff9c:('今天起央洋交流賽開打。','今天起跨盟交流賽開打。'),
 0x33061d8:('央洋交流戰的全部賽程於今日結束。','跨盟交流賽的全部賽程於今日結束。'),0x345c79a:('央洋交流賽能力提升','跨盟交流賽能力提升'),0x350b6e4:('央%s×洋%s','%s×%s'),0x350b6f1:('洋%s×央%s','%s×%s'),
 0x350b6c2:('央・%s×洋・%s　巔峰對決','%s×%s　巔峰對決'),0x3221901:('%d%s・聯盟例行賽','%d例行賽'),0x3221930:('今天決定日本第一！','今天決定總冠軍！'),0x350b68a:('贏球就聽牌挺進ＣＳ決勝輪！?','贏球就聽牌挺進決勝輪！'),0x372a255:('CS決勝輪　第%d戰','決勝輪　第%d戰')}
def txt():
  r=[]
  for a,(o,n) in TXT.items():
    o,n=o.encode(),n.encode();assert len(n)<=len(o);r.append((a,n+bytes(len(o)-len(n)+1)))
  return r
def patches():return txt()+[(0x2aef4b4,asm(0x2aef4b4,'nop')),(0x2aef4cc,asm(0x2aef4cc,'nop')),
  (0x2defd78,struct.pack('<2I',0x90000009|((0x301f-0x2def)>>2)<<5|((0x301f-0x2def)&3)<<29,0x911c4529)),   # 藍鳥主場簡稱 TOR → 藍鳥球場
  (0x52dba40,(0x31c5bb7).to_bytes(8,'little'))]   # 生涯設施「學校」（原字串被花旗球場借用）

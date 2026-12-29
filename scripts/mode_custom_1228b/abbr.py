# 大聯盟 30 隊的英文名與縮寫（隊伍資料表原本留著日職範本的字：巨／De／GIANTS…）
import struct
SRC='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
S0=0x3ede80;S1=0x3ee020  # 字串放在 TLS 伺服器端程式（不會執行）的尾段
N={0xfb:('LAD','DODGERS'),0xfc:('NYY','YANKEES'),0xfd:('BOS','RED SOX'),0xfe:('HOU','ASTROS'),0xff:('SD','PADRES'),0x100:('NYM','METS'),0x101:('PHI','PHILLIES'),0x102:('ATL','BRAVES'),0x103:('BAL','ORIOLES'),0x104:('CHC','CUBS'),0x105:('TEX','RANGERS'),
0x112:('SEA','MARINERS'),0x113:('TOR','BLUE JAYS'),0x114:('CLE','GUARDIANS'),0x115:('MIL','BREWERS'),0x116:('ARI','D-BACKS'),0x117:('MIN','TWINS'),0x118:('KC','ROYALS'),0x119:('DET','TIGERS'),0x11a:('SF','GIANTS'),0x11b:('TB','RAYS'),0x11c:('CIN','REDS'),0x11d:('STL','CARDINALS'),0x11e:('PIT','PIRATES'),0x11f:('LAA','ANGELS'),0x120:('MIA','MARLINS'),
0x121:('WSH','NATIONALS'),0x122:('OAK','ATHLETICS'),0x123:('COL','ROCKIES'),0x124:('CWS','WHITE SOX')}
def patches():
  import mmap;f=open(SRC,'rb');D=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
  buf=bytearray();P={}
  def st(s):
    if s not in P:P[s]=S0+len(buf);buf.extend(s.encode()+b'\0')
    return P[s]
  r=[]
  for t,(ab,en) in N.items():
    q=0x5acb0d8+(t-0xfb)*0x70 if t<=0x105 else 0x5acb5a8+(t-0x112)*0x70 if t<=0x120 else 0x5acc648+(t-0x121)*0x70
    fw=chr(ord(ab[0])+0xfee0)
    r+=[(q-0x38,struct.pack('<Q',st(en))),(q,struct.pack('<3Q',st(ab),st(ab),st(fw)))]
    if 0x112<=t:r.append((q-0x10,D[q-8:q]))
  # 登錄畫面的空位格原本顯示角色名「安藝」（同一條字串）：角色名改用新的一份，格子改「空位」
  assert D[0x3165741:0x3165748]=='安藝'.encode()+b'\0';r+=[(0x52828f8,struct.pack('<Q',st('安藝'))),(0x3165741,'空位'.encode())]
  assert S0+len(buf)<=S1,len(buf)
  return [(S0,bytes(buf))]+r

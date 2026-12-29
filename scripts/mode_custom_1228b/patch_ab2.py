# 賽後計分表用的第二份隊伍資料（0x3d～0x9x 號）與中職六隊：一字簡稱改成正確縮寫
import struct,abbr
SRC=abbr.SRC
CP={'樂天':('樂','R','Ｒ'),'富邦':('富','G','Ｇ'),'統一':('統','L','Ｌ'),'兄弟':('兄','B','Ｂ'),'味全龍':('味','D','Ｄ'),'台鋼':('台','H','Ｈ')}
ZH=dict(道奇='LAD',洋基='NYY',紅襪='BOS',太空人='HOU',教士='SD',大都會='NYM',費城人='PHI',勇士='ATL',金鶯='BAL',小熊='CHC',遊騎兵='TEX',水手='SEA',藍鳥='TOR',守護者='CLE',釀酒人='MIL',響尾蛇='ARI',雙城='MIN',皇家='KC',老虎='DET',巨人='SF',光芒='TB',紅人='CIN',紅雀='STL',海盜='PIT',天使='LAA',馬林魚='MIA',國民='WSH',運動家='OAK',洛磯='COL',白襪='CWS')
def patches(show=0):
  b=open(SRC,'rb').read();r=[];N={}
  def s(p):return b[p:b.find(b'\0',p)].decode('utf8','replace') if 0x2ed0000<=p<0x4400000 else None
  A=abbr.patches();T={}
  for a,c in A:
    if len(c)==24:
      p=struct.unpack('<3Q',c);buf=A[0][1];g=lambda x:buf[x-A[0][0]:buf.find(b'\0',x-A[0][0])].decode();T[g(p[0])]=c
  lit={}
  def st(t):
    if t in lit:return lit[t]
    k=b.find(b'\0'+t.encode()+b'\0',0x2ed0000,0x4400000);assert k>0,t;lit[t]=k+1;return k+1
  q=0x5acae08+0x30
  while True:   # 往前走到表頭
    v=struct.unpack_from('<Q',b,q-0x40-0x70)[0]
    if not 0<v<0x200:break
    q-=0x70
  while q<0x5acae08+61*0x70:
    i=struct.unpack_from('<Q',b,q-0x40)[0]&0xffff;f=s(struct.unpack_from('<Q',b,q-0x30)[0]);z=s(struct.unpack_from('<Q',b,q-0x20)[0])
    if i<=0xfa and not f.endswith(('大學','高中')):
      if z in CP and f not in('東北樂天金鷲','東北樂天') and '金鷲' not in f:r.append((q,struct.pack('<3Q',*map(st,CP[z]))));N[i]=(f,CP[z][0])
      elif i<0xf5 and i>=0x3d and z in ZH and '讀賣' not in f:r.append((q,T[ZH[z]]));N[i]=(f,ZH[z])
    q+=0x70
  if show:print(len(N),N)
  return r
if __name__=='__main__':patches(1)

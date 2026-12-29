import sys;sys.path[:0]=['.','t30']
import st,mem,struct
U=lambda a:struct.unpack("<H",mem.rd(a,2))[0]
S,T,X=st.get();o=st.OFF['ex']+14*st.EX+0x3480+34;b=mem.rd(X+o,2+2+12+24+24);al=mem.u8(X+7)
N='洋基 紅襪 太空 金鶯 遊騎 水手 藍鳥 守護 雙城 皇家 老虎 光芒 天使 運動 白襪 道奇 教士 大都 費城 勇士 小熊 釀酒 響尾 巨人 紅人 紅雀 海盜 馬林 國民 洛磯'.split()
n=lambda t:N[t] if t<30 else '--'
print('日',U(S+0x69ff18),'al',al,'ph',list(b[:2]),'hf',list(b[2:4]))
for l in(0,1):
  print('聯盟',l,'種子',[n(t) for t in b[4+l*6:10+l*6]])
  print('  另',[(n(b[16+l*12+i*4]),n(b[17+l*12+i*4]),b[18+l*12+i*4],b[19+l*12+i*4]) for i in range(3)],' 主',[(n(b[40+l*12+i*4]),n(b[41+l*12+i*4]),b[42+l*12+i*4],b[43+l*12+i*4]) for i in range(3)])
  print('  CS',mem.rd(S+0xaf575c+l*0x2c,0x2c).hex(' ',1))
gm=mem.rd(S+0x6a2fb8,2500*24)
for d in range(U(S+0x69ff18)-1,U(S+0x69ff18)+45):
  q=[g for g in struct.unpack('<17H',mem.rd(S+0x69ff1a+d*34,34))[1:] if g!=0xffff]
  if q:print(d,[(g,gm[g*24+4],gm[g*24+5],hex(struct.unpack_from('<I',gm,g*24)[0]),list(gm[g*24+6:g*24+8])) for g in q][:4])

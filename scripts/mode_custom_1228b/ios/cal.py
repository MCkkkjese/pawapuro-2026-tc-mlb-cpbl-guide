import sys;sys.path[:0]=['.','t30']
import st,mem,struct,collections,datetime
S,T,X=st.get()[:3];G=mem.rd(S+0x6a2fb8,2500*24);D=mem.rd(S+0x69ff1a,366*34);today=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
R=collections.defaultdict(list)
for d in range(366):
  for g in struct.unpack_from('<17H',D,d*34)[1:]:
    if g<2500:R[struct.unpack_from('<I',G,g*24)[0]&~1&0xfff].append(d)
print('today',today);b=datetime.date(2026,3,27)-datetime.timedelta(today)
for f,v in sorted(R.items()):print(hex(f),len(v),b+datetime.timedelta(min(v)),b+datetime.timedelta(max(v)))

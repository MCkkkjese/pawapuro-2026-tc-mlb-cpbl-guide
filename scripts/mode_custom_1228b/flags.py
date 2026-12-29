import sys;sys.path[:0]=['t30','.']
import st,mem,struct,json,collections
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);R=set(json.load(open('rook.json')))
n=k=bad=0;age=collections.Counter()
for i in range(1363):
  e=pool[i*0x1278:][:0x1278]
  if not struct.unpack_from('<I',e,0xc54)[0]:continue
  d=struct.unpack_from('<I',e,0x10c)[0]
  if not(39647<=d<40853 or 55000<=d<55900):continue
  n+=1;f=e[0x123]>>4&1;k+=f;bad+=f!=(d in R);age[e[0x128]]+=1
print('大聯盟球員',n,'新人資格',k,'不符',bad);print('+128 分布',sorted(age.items()))

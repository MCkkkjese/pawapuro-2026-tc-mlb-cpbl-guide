# jp.py：列出測試版目前賽季 30 隊裡名字含日文／中文的球員（含場外隊）
import sys;sys.path[:0]=['.']
import numpy as np,struct,re,os
LIVE=len(sys.argv)>1
if LIVE:import snap
pool=np.load('pool27.npy');x=open('x27.bin','rb').read();tm=open('tm27.bin','rb').read();mp=tm[16*0x7a98:]
EX=0x7a98+0x120+0x30+0x18+0x3bb8;E0=14384
P={int.from_bytes(pool[i,0xc54:0xc58].tobytes(),'little'):i for i in range(1363)};P.pop(0,None)
def nm(i):
  b=pool[i].tobytes();b=(x[13016+i:13017+i] if b[0]==0xfe else b[:1])+b[1:];return [b[o:o+0x54].split(b'\0')[0].decode('utf8','replace') for o in(0,0x54,0xa8)]
T='NYY BOS HOU BAL TEX SEA TOR CLE MIN KC DET TB LAA OAK CWS LAD SD NYM PHI ATL CHC MIL ARI SF CIN STL PIT MIA WSH COL'.split()
used=set();J={};n=0
for t in range(30):
  w=x[39+t];b=tm[mp[w]*0x7a98:] if w<0x80 else x[E0+(w&15)*EX:]
  for q in range(70):
    k=struct.unpack_from('<I',b,0xc+12*q)[0]
    if k in P:
      i=P[k];n+=1;used.add(i);s=nm(i)
      if re.search('[\u3040-\u9fff]',s[2] or s[0]):J.setdefault(T[t],[]).append((s,hex(k)))
print('30 隊共',n,'人，日/中文名',sum(map(len,J.values())))
for t,v in J.items():print(t,len(v),[('/'.join(s),k) for s,k in v][:12])
R=[('/'.join(nm(i)),hex(k)) for k,i in P.items() if i not in used];print('不在隊上',len(R),R[:30])

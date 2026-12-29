import mem,sea,struct,numpy as np
from collections import Counter
def rec():
  S=sea.S();G=np.frombuffer(mem.rd(S+0x6a2fb8,2500*24),np.uint8).reshape(2500,24)
  W=Counter();L=Counter();T=Counter();post=[]
  for g in G:
    if not g[0]&1:continue
    f=int.from_bytes(g[:4].tobytes(),'little')&~1
    h,a,p,q=map(int,g[4:8])
    if f not in(8,16):
      if f!=2048:post.append((hex(f),h,a,p,q))
      continue
    k='L' if f==8 else 'I'
    if p==q:T[h,k]+=1;T[a,k]+=1
    else:
      w,l=(h,a) if p>q else(a,h);W[w,k]+=1;L[l,k]+=1
  return S,W,L,T,post
if __name__=='__main__':
  S,W,L,T,post=rec();n=len([i for i in mem.rd(S+0x69fe6a,18) if i])
  for t in range(1,17):
    if W[t,'L']+L[t,'L']+W[t,'I']+L[t,'I']:print(t,'聯盟',W[t,'L'],L[t,'L'],T[t,'L'],'交流',W[t,'I'],L[t,'I'],T[t,'I'],'合計',W[t,'L']+W[t,'I'],L[t,'L']+L[t,'I'],T[t,'L']+T[t,'I'])
  print(post)

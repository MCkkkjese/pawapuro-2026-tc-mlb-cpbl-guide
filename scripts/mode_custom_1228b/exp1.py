# 統計：球隊陣列位址常數、隊號對照表的使用形式
import numpy as np
from collections import Counter
from sfun import w,st
n=len(w);mv=lambda x,op:(x&0xffe00000)==op
W=w.astype(np.int64);rd=W&31;im=(W>>5)&0xffff
mz=mv(w,0x52800000);mk=mv(w,0x72a00000);mz64=mv(w,0xd2800000);mk64=mv(w,0xf2a00000)
al=(w&0xffc00000)==0x91400000;ai=(w>>10)&0xfff
print('movk #0xef',int((mk&(im==0xef)).sum()),int((mk64&(im==0xef)).sum()),'add #0xef8,lsl12',int((al&(ai==0xef8)).sum()))
# movk hi 0x62..0x69 對應的 movz
res=Counter();un=[]
for i in np.flatnonzero((mk|mk64)&(im>=0x62)&(im<=0x69)):
  r=rd[i];lo=None
  for j in range(i-1,max(i-40,0),-1):
    if (mz[j]|mz64[j]) and rd[j]==r:lo=int(im[j]);break
    if (mk[j]|mk64[j]) and rd[j]==r:break
  if lo is None:un.append(hex(i*4));continue
  v=int(im[i])<<16|lo
  if 0x6254e8<=v<0x69fe68:res[v]+=1
print('movz/movk 指向球隊陣列',sum(res.values()),'種',len(res),'找不到低位',len(un),un[:5])
print([(hex(v),c,hex((v-0x6254e8)%0x7a98),(v-0x6254e8)//0x7a98) for v,c in res.most_common(70)])
k=np.flatnonzero(al&(ai>=0x625)&(ai<=0x69f));print('add lsl12',len(k),Counter(hex(int(x)) for x in ai[k]).most_common(40))

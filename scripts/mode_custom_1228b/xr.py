import sys
from xa import *
import numpy as np
def refs(lo,hi):
  out=[]
  for p in range(lo>>12,(hi>>12)+1):
    for i in ad[pg==p]:
      i=int(i);rd=int(w[i])&31
      for j in range(i+1,min(i+16,len(w))):
        y=int(w[j])
        if (y>>5)&31==rd:
          if (y&0xffc00000)==0x91000000:o=(y>>10)&0xfff
          elif (y&0x3b000000)==0x39000000:o=((y>>10)&0xfff)<<(y>>30)
          else:continue
          t=(p<<12)+o
          if lo<=t<hi:out.append((hex(t),hex(j*4),f(j)))
          break
        if y&31==rd and (y&0x1f000000) in(0x10000000,0x11000000):break
  return out
if __name__=='__main__':
  for a in sys.argv[1:]:
    lo,hi=[int(x,16) for x in a.split('-')];print(a);[print('  ',*r) for r in refs(lo,hi)]

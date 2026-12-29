import sys,numpy as np
B='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
w=np.fromfile(B,'<u4',12193232);st=np.fromfile('st.i4','<i4');raw=np.fromfile(B,'<u8')
f=lambda i:hex(int(st[np.searchsorted(st,i,'right')-1])*4)
ad=np.flatnonzero((w&0x9f000000)==0x90000000);x=w[ad].astype(np.int64);im=((x>>5)&0x7ffff)<<2|(x>>29)&3;im=np.where(im>>20,im-(1<<21),im);pg=(ad*4>>12)+im
def xref(t):
  o=[]
  for i in ad[pg==t>>12]:
    rd=int(w[i])&31
    for j in range(i+1,i+14):
      y=int(w[j])
      if (y>>5)&31==rd and (((y&0xffc00000)==0x91000000 and (y>>10)&0xfff==t&0xfff) or ((y&0xffc00000)==0xf9400000 and ((y>>10)&0xfff)*8==t&0xfff)):o.append((hex(j*4),f(j)));break
  return o
if __name__=='__main__':
  for a in sys.argv[1:]:
    t=int(a,16);print(a,xref(t),'指標',[hex(int(i)*8) for i in np.flatnonzero(raw==t)])

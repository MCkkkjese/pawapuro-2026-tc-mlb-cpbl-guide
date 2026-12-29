#include "h.h"
void dump(u8*S,struct X*x){u8*R=REC(S);
  for(int k=0;k<2;k++)for(int i=0;i<256;i++){int a=R[i>>4],b=R[i&15];if(a==b||!a||!b||a>16||b>16)continue;
    *(u32*)x->m[k][x->st[a]][x->st[b]]=*(u32*)(R+0x1510+k*0x400+i*4);}
}

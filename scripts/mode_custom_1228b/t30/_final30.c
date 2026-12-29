#include "h.h"
extern void role(u8*,u8*);
void final30(void*o,u8*S,int a,void*b){struct X*x=X30();
  if(x){u8*R=REC(S),*L=S+0x6bf544;for(int j=0;j<14;j++){struct EX*e=&x->ex[j];
      mcpy(e->rec,R+0x10,0x120);mcpy(e->rs,R+0x1210,0x30);mcpy(e->sel,L+0x10,0x12);mcpy(e->book,S+0xa7c7dc,0x3bb8);}
    load(S,x);arrange(S,x);}
  for(int i=0;i<30;i++){u8*t=i<16?TEAM(S,i):x?x->ex[i-16].team:0;if(!t)break;u32 r=*(u32*)(t+4);if((i>15||*t)&&((r>=0xf5&&r<0x106)||(r>=0x112&&r<0x125)))role(S,t);}
  rook(S);rank_all(o,S,a,b);}

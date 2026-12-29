#include "h.h"
// 3/1 開季前編隊：場外 14 隊補跑
void mar30(u8*S,int f,int g){struct X*x=X30();
  if(x){bal30(S,x);flip(S,x);for(int i=0;i<16;i++){int k=*TEAM(S,i);if(!k||k==x->u||k==x->p)continue;
    F_reg(S,k);F_ord(S,k,0);F_line1(S,k,1,0);F_camp(S,k,0,1,3);}flip(S,x);}
  F_mar(S,f,g);}

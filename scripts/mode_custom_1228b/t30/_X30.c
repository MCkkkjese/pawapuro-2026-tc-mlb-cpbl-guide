#include "h.h"
// 30 隊資料：放在生涯成績陣列第 1248～1362 列（球員最多用到 1247）。
// 1227c 的存檔放在第 1100 列，讀到就搬過來
struct X*X30(void){u8*T=T_of();if(!T)return 0;struct X*x=(struct X*)(T+XROW*0x1774);
  if(x->magic==MAGIC)return x;
  u8*o=T+1100*0x1774;if(*(u32*)o!=MAGIC)return 0;
  mcpy(x,o,__builtin_offsetof(struct X,tmp));mset(x->tmp,0,sizeof *x-__builtin_offsetof(struct X,tmp));mset(o,0,sizeof *x);
  // 舊存檔也改用大聯盟規則：雙聯盟 DH、延長第 10 局起二壘跑者、最多 15 局
  u8*S=SEASON(),*p=OPT();if(p)*(u32*)(p+0x54)=0x1010101;if(S){S+=0x69fe84;S[0]=2;S[1]=1;S[0x1e]=2;}return x;}

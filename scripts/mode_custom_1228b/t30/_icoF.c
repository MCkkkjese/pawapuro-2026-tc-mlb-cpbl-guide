#include "h.h"
// 快轉日程的隊徽：畫之前把該編號的球隊換成現在在場的那隊
void icoF(u8*e,int i){struct X*x=X30();if(!x||!e)return;u8*S=SEASON();
  u8*t=(u32)(i-1)<16?TEAM(S,MAP(S)[i]):(u32)(i-0x15)<14?x->ex[i-0x15].team:0;
  if(t)*(u16*)e=*(u32*)(t+4);}

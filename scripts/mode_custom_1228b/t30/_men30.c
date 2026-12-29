#include "h.h"
// 回主選單：恢復當天的球隊配置
void men30(void){struct X*x=X30();if(!x||!x->rv)return;u8*S=SEASON();
  if(x->page)flip(S,x);x->rv=0;arrange(S,x);rk(S);}

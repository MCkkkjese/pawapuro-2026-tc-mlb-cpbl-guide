#include "h.h"
// 進紀錄室：奇數次＝各聯盟前 8 名在場，偶數次＝其餘球隊
void rec30(void){struct X*x=X30();if(!x||x->page)return;u8*S=SEASON();
  x->rv=1;arrange(S,x);if(!(++x->cnt&1))flip(S,x);rk(S);}

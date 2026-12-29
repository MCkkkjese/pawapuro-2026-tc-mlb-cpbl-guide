#include "h.h"
// 頒獎、紀錄室用編號 0x15 起的隊伍資料認不在場的隊：把真正的隊伍編號和隊名抄過去
void stub(u8*S,struct X*x){for(int j=0;j<14;j++){u8*d=S+0xbce520+j*0x7a98,*s=x->ex[j].team;*(u32*)(d+4)=*(u32*)(s+4);d[0xa]=0;mcpy(d+0x1158,s+0x1158,0xd2);}}

#include "h.h"
// 歷年頭銜／獎項紀錄裡的球隊編號：a、b 對調（球隊換場時跟著改）；一年 69 筆、共 30 年
void ren(u8*S,int a,int b){
  for(int y=0;y<30;y++)for(int i=0;i<69;i++){u8*q=S+0x931d8c+y*0x3598+(i<24?4+i*0x188:i<31?0x24c4+(i-24)*0x74:0x27f0+(i-31)*0x5c);
    if(!*(u32*)q)continue;if(q[0x59]==a)q[0x59]=b;else if(q[0x59]==b)q[0x59]=a;}
}

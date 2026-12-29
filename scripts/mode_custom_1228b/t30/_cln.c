#include "h.h"
// 大聯盟／中職球季：清掉原版「旅外選手」（達比修、大谷…共 26 筆，編號 1000～5999），他們會在 12 月以歸國選手身分冒出來
extern int lgk(void);
void cln(u8*S){if(!lgk())return;struct X*x=X30();u8*T=T_of();
  for(int i=0;i<1247;i++){u8*e=S+i*0x1278;u32 k=*(u32*)(e+0xc54);if(!k||*(u32*)(e+0x10c)-1000u>=5000)continue;
    int f=0;for(int t=0;t<30;t++){u8*b=t<16?TEAM(S,t):x?x->ex[t-16].team:0;if(!b)break;
      for(int j=0;j<70;j++){if(*(u32*)(b+0xc+j*12)==k)f=1;BAR;}}
    if(!f){mcpy(e,S+1247*0x1278,0x1278);if(T)mcpy(T+i*0x1774,T+1247*0x1774,0x1774);}}}

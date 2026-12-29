#include "h.h"
// 中職單一聯盟季後賽：第二、三名 5 戰 3 勝挑戰賽，勝者與第一名打台灣大賽（借用聯盟 1 的欄位放第一名）
extern int lgk(void);extern void hist(u8*,int);extern int over(u8*,int); // over：剩餘場數為 0（只有打比賽的日子才會被呼叫，不能等隔天）
void cs6(u8*S,int l){if(lgk()!=1){orig_cs(S,l);return;}
  u8*c=CS(S,0),*d=CS(S,1);if(l||!(over(S,0)&1))return;
  if(c[0]){if(F_s2(c)<2)orig_cs(S,0);return;}
  rk(S);u8*R=S+0x6b3ca4;
  for(int i=0;i<3;i++){d[i]=R[i*14];c[i]=R[i*14+14];}
  for(int i=3;i<33;i++){BAR;d[i]=c[i]=0;}
  c[3]=c[6]=d[3]=d[6]=d[12]=3;c[4]=c[7]=d[4]=d[7]=d[13]=1;
  for(int i=12;i<27;i+=3){BAR;c[i]=1;}
  c[0x21]=5<<2;d[0x21]=1<<2;hist(S,1);sch(S,0,1,5);EVT(0x80000);}

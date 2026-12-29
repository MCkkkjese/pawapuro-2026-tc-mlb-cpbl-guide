#include "h.h"
// 年度評選：場外 14 隊的球員暫時併進同聯盟在場球隊的空位（on=1），選完還原並把得獎者的球隊編號改正（on=0）
void mrg(u8*S,struct X*x,int on){
  u16*at=(u16*)x->tmp;u8*Y=F_year(S+0x931d8c,YR());
  for(int j=0;j<14;j++)for(int r=0;r<70;r++,at++){
    u8*e=x->ex[j].team+0xc+r*12;
    if(on){*at=0xffff;if(!*(u32*)e)continue;
      for(int k=1;k<17;k++){if((x->st[k]<15)!=(x->xt[j]<15))continue;
        u8*t=TEAM(S,MAP(S)[k])+0xc;
        for(int q=0;q<70;q++)if(!*(u32*)(t+q*12)){swp(t+q*12,e,12);*at=k*70+q;goto ok;}}
      ok:;
    }else if(*at!=0xffff){int k=*at/70;swp(TEAM(S,MAP(S)[k])+0xc+(*at-k*70)*12,e,12);
      for(int i=0;i<69;i++){u8*q=Y+(i<24?4+i*0x188:i<31?0x24c4+(i-24)*0x74:0x27f0+(i-31)*0x5c);if(*(u32*)q==*(u32*)e)q[0x59]=0x15+j;}}
  }
}

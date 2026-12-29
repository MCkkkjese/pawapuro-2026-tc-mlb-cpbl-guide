#include "h.h"
// 選秀前（10/16～10/22）釋出二軍老將，讓球員總數不超過 1020，替新人留位子；玩家的隊不動
void trim(u8*S,struct X*x){int d=TODAY(S);if(d<288||d>294)return;
  int n=0;for(int i=0;i<1247;i++){if(*(u32*)(S+i*0x1278+0xc54))n++;BAR;}
  u8*TT=T_of();
  for(;n>1020;n--){u8*hi=0;int mx=0;
    for(int i=0;i<30;i++){u8*t=i<16?TEAM(S,i):x->ex[i-16].team;if(i<16&&(!*t||*t==x->u))continue;
      int c=0,f=0;for(int k=0;k<70;k++){u8*e=t+0xc+k*12;if(*(u32*)e){c++;if(e[4]==2)f++;}}
      if(f&&c>mx)mx=c,hi=t;}
    if(!hi)return;
    int b=-1,bi=0,by=0xffff,z=69;while(!*(u32*)(hi+0xc+z*12))z--;
    for(int k=0;k<=z;k++){u8*e=hi+0xc+k*12;if(!*(u32*)e||e[4]!=2)continue;
      for(int i=0;i<1247;i++){u8*p=S+i*0x1278;if(*(u32*)(p+0xc54)!=*(u32*)e)continue;int y=*(u16*)(p+0x128);if(y<by)by=y,b=k,bi=i;break;}}
    if(b<0)return;
    mcpy(S+bi*0x1278,S+1247*0x1278,0x1278);mcpy(TT+bi*0x1774,TT+1247*0x1774,0x1774);
    u8*e=hi+0xc+b*12;if(b!=z)mcpy(e,hi+0xc+z*12,12);mset(hi+0xc+z*12,0,12);}
}

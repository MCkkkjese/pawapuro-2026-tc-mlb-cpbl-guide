#include "h.h"
// 中職賽程：每隊 135 場減為 120 場（每組對戰主客各 12 場，均勻抽掉多的），並拿掉明星賽與用不到的季後賽場次
extern int lgk(void);
void cp6(struct obj*o){if(lgk()!=1)return;u8*S=o->S;  struct G*G=GM(S);u8 n[17][17],k[17][17];
  mset(n,0,sizeof n);mset(k,0,sizeof k);
  for(int i=0;i<2500;i++)if(G[i].f&0x18)n[G[i].h&15][G[i].a&15]++;
  for(int i=0;i<2500;i++){u32 f=G[i].f;int del=!!(f&0x2e0);
    if(f&0x18){int h=G[i].h&15,a=G[i].a&15,z=n[h][a],e=z-12,q=k[h][a]++;if(e>0)del=(q+1)*e/z!=q*e/z;}
    if(!del)continue;
    for(int d=0;d<366;d++)for(int j=1;j<17;j++)if(DAY(S,d)[j]==i)DAY(S,d)[j]=0xffff;
    mset(&G[i],0,24);}}

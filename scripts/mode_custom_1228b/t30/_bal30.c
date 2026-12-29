#include "h.h"
// 開季前把人數拉平：選秀／補強只有在場 16 隊有份，多出來的二軍新人分給人少的球隊（玩家的隊不動）
void bal30(u8*S,struct X*x){hal(S,x,0);
  for(int n=0;n<200;n++){u8*hi=0,*lo=0;int mx=0,mn=99;
    for(int i=0;i<30;i++){u8*t=i<16?TEAM(S,i):x->ex[i-16].team;if(i<16&&(!*t||*t==x->u))continue;
      int c=0,f=0;for(int k=0;k<70;k++){u8*e=t+0xc+k*12;if(*(u32*)e){c++;if(e[4]==2)f=1;}}
      if(f&&c>mx)mx=c,hi=t;if(c<mn)mn=c,lo=t;}
    if(!hi||!lo||mx-mn<2)break;
    int a=69,b=0,z=69;while(!*(u32*)(hi+0xc+z*12))z--;while(a&&!(*(u32*)(hi+0xc+a*12)&&hi[0x10+a*12]==2))a--;while(*(u32*)(lo+0xc+b*12))b++;
    swp(hi+0xc+a*12,lo+0xc+b*12,12);if(a!=z)swp(hi+0xc+a*12,hi+0xc+z*12,12);}
  hal(S,x,1);}

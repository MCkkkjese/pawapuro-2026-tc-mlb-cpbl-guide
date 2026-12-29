#include "h.h"
// 賽後結算右側的聯盟名次表：列真正的聯盟前 8 名（自己排在 8 名外就放最後一列）
void resQ(u8*w,u8*S){struct X*x=X30();u8*r=w+0x530;int k=w[0x524];if(!x||!*r||(u32)(k-1)>15)return;
  int me=x->st[k],b=me<15?0:15,wl[3],R=rnk(x,me,wl);
  for(int i=0;i<15;i++){int t=b+i,p=rnk(x,t,wl),q=x->wh[t];
    if(t==me?p>8:p>8||(p==8&&R>8))continue;
    int s=q&0x80?0x15+(q&15):q;u8*e=r+((p>8?8:p)-1)*10,*T=s<0x15?TEAM(S,MAP(S)[s]):x->ex[s-0x15].team;
    e[0]=s;*(u16*)(e+2)=*(u16*)(T+4);e[4]=p;*(u16*)(e+6)=wl[2];e[8]=0;e[9]=(u32)(T[8]-3)<4;}}

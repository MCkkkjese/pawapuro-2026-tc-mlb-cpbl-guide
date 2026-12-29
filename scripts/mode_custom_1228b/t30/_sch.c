#include "h.h"
// 排季後賽：st 0 外卡(3 戰全在高種子主場) 1 分區系列賽(2-2-1) 2 聯盟冠軍賽(2-3-2)
void sch(u8*S,int l,int st,int n){
  u8*c=CS(S,l);u32 f=(st?0x100u:0x40u)<<l;struct G*G=GM(S);int L=last30(S,l),d=TODAY(S)+1,g=0;
  for(int i=0;i<2500;i++)if((G[i].f&f)&&!(G[i].f&1)){
    for(int e=0;e<366;e++)for(int k=1;k<17;k++)if(DAY(S,e)[k]==i)DAY(S,e)[k]=0xffff;
    mset(&G[i],0,24);}
  int z=L+(st==0?2:st==1?6:13);if(d<z)d=z;
  for(int i=0;i<n;i++,d++){
    while(G[g].f||G[g].z)g++;
    if(st==2&&(i==2||i==5))d++;
    int aw=st==1?(i>>1)==1:st==2&&i>1&&i<5,H=st?c[0]:c[1],A=st?(F_s1(c)==1?c[2]:c[1]):c[2];if(aw){int t=H;H=A;A=t;}
    struct G*q=&G[g];q->f=f;q->h=H;q->a=A;int p=TEAM(S,MAP(S)[H])[0x122e];q->park=p>0x2c?0xd:p;q->night=1;
    DAY(S,d)[0]|=1;DAY(S,d)[1+l*3]=g++;}}

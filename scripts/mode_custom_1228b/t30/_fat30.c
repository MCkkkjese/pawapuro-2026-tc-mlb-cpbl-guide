#include "h.h"
// 每日疲勞恢復：場外 14 隊補跑；電腦隊名單只有 30 人上下，全員留在一軍（上限 29），投手才輪得過來。
// 大聯盟賽程沒有週一休息，額外恢復：後援三天兩次、先發兩天一次（給太多會變成主力天天投）
static __attribute__((noinline)) void up(u8*S,struct X*x,int rest){
  int d=TODAY(S);u32 sv[70];
  for(int i=0;i<16;i++){u8*t=TEAM(S,i);if(!*t||(rest&&*t==x->p))continue;
    if(*t!=x->u){int n=29;for(u8*e=t+0xc;e<t+0xc+70*12;e+=12)if(*(u32*)e){e[4]=n>0?1:2;e[6]=0;n--;}}
    if(rest)F_rest(S,*t,0);
    for(int k=0;k<70;k++){u8*e=t+0xc+k*12;sv[k]=*(u32*)e;if(e[7]==1?d&1:!(d%3))*(u32*)e=0;}
    F_rest(S,*t,1);
    for(int k=0;k<70;k++){*(u32*)(t+0xc+k*12)=sv[k];BAR;}}}
// 玩家的隊沒有電腦幫忙輪休，賽程又沒休息日 → 野手疲勞設上限（約等於電腦隊平均），投手只擋極端值
static __attribute__((noinline)) void clamp(u8*S,struct X*x){
  u8*t=TEAM(S,MAP(S)[x->u])+0xc;
  for(int i=0;i<1363;i++){u8*p=S+i*0x1278;u32 id=*(u32*)(p+0xc54);if(!id)continue;
    for(int k=0;k<70;k++)if(*(u32*)(t+k*12)==id){int z=*(u64*)(p+0x12c)>>60==1,a=z?6000:2500,b=z?1500:600;u16*f=(u16*)(p+0xc5c);if(f[0]>a)f[0]=a;if(f[1]>b)f[1]=b;break;}}}
void fat30(u8*S){struct X*x=X30();F_fat(S);if(!x)return;up(S,x,0);flip(S,x);up(S,x,1);flip(S,x);clamp(S,x);}

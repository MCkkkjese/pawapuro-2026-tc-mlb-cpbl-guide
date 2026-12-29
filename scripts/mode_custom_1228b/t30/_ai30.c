#include "h.h"
// 每日電腦球隊調度與排陣：場外 14 隊補跑。
// 原版每天把投過球的投手降二軍 10 天，大聯盟沒有二軍可補，牛棚會空掉、拿先發頂 → 跑完把名單與投手分工還原
static __attribute__((noinline)) void keep(u8*S,struct X*x,int back){
  for(int i=0;i<16;i++){u8*t=TEAM(S,i),*o=x->tmp+i*0x348;if(!back){mcpy(o,t+0xc,0x348);continue;}
    if(!*t||*t==x->u)continue;
    for(u8*e=t+0xc;e<t+0x354;e+=12)if(*(u32*)e)for(u8*q=o;q<o+0x348;q+=12)if(*(u32*)q==*(u32*)e){
      e[4]=q[4];e[6]=q[6];if(q[7])*(u16*)(e+7)=*(u16*)(q+7);break;}}}
void ai30(u8*S,int f,int g){struct X*x=X30();if(x)keep(S,x,0);F_ai(S,f,g);if(!x)return;keep(S,x,1);
  flip(S,x);u8*a=TEAM(S,MAP(S)[x->u]),*b=TEAM(S,MAP(S)[x->p]);*a=0;*b=0;keep(S,x,0);
  F_line(S,f,g);F_ai(S,f,g);F_role(S);keep(S,x,1);
  *a=x->u;*b=x->p;flip(S,x);}

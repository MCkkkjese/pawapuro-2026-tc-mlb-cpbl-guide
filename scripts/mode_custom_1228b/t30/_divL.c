#include "h.h"
// 主選單第一頁名次表：大聯盟改列自己分區的五隊（含不在場的球隊）
u8*divL(u8*o,int k){struct X*x=X30();if(!x)return 0;if(k>=0)return x->dsc[k];
  u8*S=SEASON();int us=x->u,ut=x->st[us],A=ut<15?0:15,q[3],n=0,tw=0,tl=0;if(o[0x4e7]!=us)return 0;
  u8*ud=o+0x2b8+(us-1)*32;u64 df=*(u64*)(ud+0x18)-(u64)TEAM(S,us);
  for(int r=1;r<16&&n<5;r++)for(int t=A;t<A+15;t++){if(dv(t)!=dv(ut)||rnk(x,t,q)!=r)continue;
    if(!n){tw=q[0];tl=q[1];}
    u8*p=o+0x506+n*8,*d=x->dsc[n];p[0]=t==ut?us:0x40;p[2]=n+1;*(short*)(p+4)=(tw-tl)-(q[0]-q[1]);p[6]=0xff;
    int s=0;for(int j=1;j<17;j++)if(x->st[j]==t)s=j;
    u8*T=s?TEAM(S,s):0;if(!s)for(int j=0;j<14;j++)if(x->xt[j]==t)T=x->ex[j].team;
    p[1]=T2R(t);mcpy(d,ud,32);*(u16*)d=T2R(t);*(u64*)(d+0x18)=(u64)T+df;n++;}
  o[0x4e9]=5;return 0;}

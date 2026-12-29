#include "h.h"
void load(u8*S,struct X*x){u8*R=REC(S);u8 ps[32];struct G*g=GM(S);
  for(int i=0;i<16;i++){int s=TEAM(S,i)[0];R[i]=s;ps[s&31]=i;}
  // 每場的主客隊編號與剩餘場數
  u8*M=(u8*)x+__builtin_offsetof(struct X,m);for(int i=0;i<1800;i++){M[i*4+3]=0;BAR;}
  for(int i=0;i<2500;i++){int h=x->gt[i][0],a=x->gt[i][1];if(h>=30)continue;
    int wh=x->wh[h],wa=x->wh[a];g[i].h=wh<0x80?wh:wh-0x80+0x15;g[i].a=wa<0x80?wa:wa-0x80+0x15;
    if(!(g[i].f&1)){int k=(g[i].f>>4)&1;x->m[k][h][a][3]++;x->m[k][a][h][3]++;}}
  for(int k=0;k<2;k++)for(int i=0;i<16;i++){int s=R[i];u32*c=(u32*)(R+0x1510+k*0x400+i*64);u32 d=0;
    int t=x->st[s];
    for(int y=0;y<16;y++){c[y]=0;BAR;}
    for(int b=0;b<30;b++){int w=x->wh[b];u32 v=*(u32*)x->m[k][t][b];if(w<0x80)c[ps[w]]=v;else d+=v;}
    c[i]=d;}
}

#include "h.h"
void swap1(u8*S,struct X*x,int k,int j){
  struct EX*e=&x->ex[j];int i=MAP(S)[k],p=0,q=0;u8*t=TEAM(S,i),*R=REC(S),*L=S+0x6bf544;
  while(p<15&&R[p]!=k)p++;while(q<15&&L[q]!=k)q++;
  hide(S,x,t,1);hide(S,x,e->team,0);
  swp(t,e->team,0x7a98);t[0]=k;e->team[0]=0;
  swp(R+0x10+p*0x120,e->rec,0x120);swp(R+0x1210+p*0x30,e->rs,0x30);
  swp(L+0x10+q*0x12,e->sel,0x12);swp(S+0xa7c7dc+q*0x3bb8,e->book,0x3bb8);
  int a=x->st[k],b=x->xt[j];x->st[k]=b;x->xt[j]=a;x->wh[b]=k;x->wh[a]=0x80|j;ren(S,k,0x15+j);stub(S,x);
}

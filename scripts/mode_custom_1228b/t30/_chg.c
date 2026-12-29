#include "h.h"
// 年底「變更遊玩球隊」後，重新決定哪兩個編號固定在場（只在前半頁時呼叫）
void chg(u8*S,struct X*x){int n=S[0x69fea4],o=x->u,p=x->p,r=o;if(!n||n==o||n>16)return;
  if(n!=p){int a=0,b=0;for(int i=0;i<8;i++){if(LST(S,0)[i]==n)a=1;if(LST(S,0)[i]==p)b=1;}
    if(a==b)r=p,x->p=o;
    for(int j=0;j<14;j++)if(x->pk[j]==n)x->pk[j]=r;}
  else x->p=o;
  x->u=n;}

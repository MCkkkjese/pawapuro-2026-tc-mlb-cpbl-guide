#include "h.h"
void camp30(u8*S,int k,int a,int b,int c){F_camp(S,k,a,b,c);struct X*x=X30();
  if(!x||(k&255)!=*TEAM(S,15))return;
  flip(S,x);for(int i=0;i<16;i++){int q=*TEAM(S,i);if(q&&q!=x->u&&q!=x->p)F_camp(S,q,a,b,c);}flip(S,x);}

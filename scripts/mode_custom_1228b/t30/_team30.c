#include "h.h"
void team30(void**o,int w){struct X*x=X30();if(x&&x->page)flip(o[1],x);orig_team(o,w);
  if(x&&!x->page){u8*S=o[1];flip(S,x);u8*a=TEAM(S,MAP(S)[x->u]),*b=TEAM(S,MAP(S)[x->p]);*a=0;*b=0;orig_team(o,w);*a=x->u;*b=x->p;flip(S,x);}}

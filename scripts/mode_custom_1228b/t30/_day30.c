#include "h.h"
void day30(void**o){struct X*x=X30();u8*S=o[1];if(x&&x->page)flip(S,x);
  if(x)hal(S,x,0);
  orig_day(o);
  if(x){hal(S,x,1);arrange(S,x);rk(S);}}

#include "h.h"
void daily30(void**o,void*d){struct X*x=X30();u8*S=o[1];if(x){if(x->page)flip(S,x);chg(S,x);}
  orig_daily(o,d);
  if(x){arrange(S,x);rk(S);if(TODAY(S)>last30(S,0))for(int l=0;l<2;l++)cs30(S,l);trim(S,x);}else js6(S);}

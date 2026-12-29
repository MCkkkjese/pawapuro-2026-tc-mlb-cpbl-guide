#include "h.h"
void flip(u8*S,struct X*x){dump(S,x);for(int j=0;j<14;j++)swap1(S,x,x->pk[j],j);x->page^=1;load(S,x);}

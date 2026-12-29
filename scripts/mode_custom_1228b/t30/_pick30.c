#include "h.h"
struct G*pick30(u8*S,struct G*g,int ab){struct X*x=X30();if(!x)return g;
  int b=0;if(g&&!ab&&(g->f&0x18)&&(g->h>16||g->a>16))b=1;else if((!g||ab)&&x->page)b=2;
  if(b){flip(S,x);if(b==2){rk(S);}}
  return g;}

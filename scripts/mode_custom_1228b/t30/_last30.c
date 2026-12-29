#include "h.h"
// 例行賽最後一天（原版只看同聯盟比賽，賽程最後是跨聯盟系列時會提早一天結算）
int last30(u8*S,int l){struct X*x=X30();if(!x){int r=orig_last(S,l);return r||l>1||lgk()!=1?r:orig_last(S,1-l);}
  int d=365;while(d&&(short)x->g0[d]<0)d--;return d;}

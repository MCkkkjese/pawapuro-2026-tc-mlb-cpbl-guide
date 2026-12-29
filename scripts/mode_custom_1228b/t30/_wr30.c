#include "h.h"
// 寫入季後賽單場比分：主客輪替時把比分換回「高種子在前」；分區系列賽打完不觸發聯盟冠軍劇情
void wr30(u8*S,struct G*g){struct X*x=X30();int l=g->f&0x140?0:g->f&0x280?1:-1;
  int q=x?x->ph[l>0]:lgk()==1?4:0;
  if(l<0||!(g->f&0x300)||q<2||q>4||(x&&q>3)){orig_wr(S,g);return;}
  u8*c=CS(S,l);int w=g->h!=c[0],t=g->p[0];
  if(w){g->p[0]=g->p[1];g->p[1]=t;}
  if(q==2)c[0x21]=7<<2;
  orig_wr(S,g);
  if(q==2)c[0x21]=5<<2;
  if(w){t=g->p[0];g->p[0]=g->p[1];g->p[1]=t;}}

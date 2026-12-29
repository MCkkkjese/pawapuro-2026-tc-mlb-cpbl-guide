#include "h.h"
// 日程表格子底色：另外 14 隊（編號 0x15 起）也要認得聯盟
extern int orig_lgC(u8*S,int s);
int lgC(u8*S,int s){struct X*x=X30();u32 j=(s&0xff)-0x15;if(x&&j<14)return x->xt[j]<15?x->al:1-x->al;return orig_lgC(S,s);}

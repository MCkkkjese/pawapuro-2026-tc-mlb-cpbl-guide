#include "h.h"
// 日程表：上／下切換當天第 1～8 場與第 9～15 場
extern void sndp(u32);extern void redr(u8*);
void pgK(u8*v,u32 d){if(!(d&0x50)||!X30()||v[0x35c])return;v[0x35f]^=1;sndp(0x6b8c2f42);redr(v);}

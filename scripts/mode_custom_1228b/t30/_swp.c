#include "h.h"
void swp(u8*a,u8*b,u32 n){for(u32 i=0;i<n;i+=2){u16 t=*(u16*)(a+i);*(u16*)(a+i)=*(u16*)(b+i);*(u16*)(b+i)=t;BAR;}}

#include "h.h"
// 隊名短稱
extern u8*TBL(void);
u8*NAME(int id){u8*r=TBL();for(int i=0;i<61;i++,r+=0x70)if(*(int*)(r-0x10)==id)return *(u8**)(r+0x10);return r;}

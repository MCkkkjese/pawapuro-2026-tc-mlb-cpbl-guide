#include "h.h"
// 聯盟新秀資料：[-532] 遮罩、[0] 人數、[4] 起每人 536 位元組
extern int lgk(void);extern u8*DFN(int);
u8*hdr(void){int g=lgk();return g?DFN(0)+(g==2?4800*268:2400*268+257*536)+532:0;}

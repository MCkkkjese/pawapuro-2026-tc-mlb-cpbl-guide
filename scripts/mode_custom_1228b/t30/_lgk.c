#include "h.h"
// 本季是哪國聯盟：0 日職（或以日職為主的自由組隊）、1 中職、2 大聯盟
int lgk(void){u8*S=SEASON();if(!S)return 0;u32 r=*(u32*)(TEAM(S,0)+4);return r-0xf5>0x2f?0:r<0xfb?1:2;}

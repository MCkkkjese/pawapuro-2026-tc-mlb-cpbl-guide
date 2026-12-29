#include "h.h"
// 聯盟第一場例行賽日：中職只有一個聯盟，空的那個照另一個算（原版回 0，日程表會從 1 月開始而整頁空白）
extern int orig_first(u8*,int);
int first30(u8*S,int l){int r=orig_first(S,l);if(!r&&l<2&&lgk()==1)r=orig_first(S,1-l);return r;}

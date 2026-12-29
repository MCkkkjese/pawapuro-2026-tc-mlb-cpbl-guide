#include "h.h"
// 畫面上顯示的名次：15 隊真正名次（列內存的是在場 8 隊的相對名次）
int tru(u8*row,int r){u64 d=row-(SEASON()+0x6b3ca4);return d<224?tri(row[0],r):r;}

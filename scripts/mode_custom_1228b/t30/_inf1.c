#include "h.h"
// 主選單資訊欄：中職沒有交流賽，隱藏交流賽那幾行（原版會查不到成績而閃退）
extern int lgk(void);
void inf1(u8*v){if(lgk()!=1)return;for(int i=6;i<11;i++){BAR;if(v[0x808+i]){v[0x808+i]=0;--*(int*)(v+0x804);}}}

#include "h.h"
// 國民、運動家、洛磯、白襪：遊戲原本當成歷代日本代表，套了日本球衣與隊徽。清回一般球隊
static void one(u8*t){u32 id=*(u32*)(t+4);if(id-0x121>3||t[8]!=3)return;t[8]=1;t[9]=0xff;
  for(int i=0x1158;i<0x122d;i++)t[i]=0;BAR;t[0x1281]=0;t[0x12b5]=0;t[0x12b6]=0;t[0x12b7]=0;}
void unj(void){u8*S=SEASON();if(!S)return;for(int i=0;i<16;i++)one(TEAM(S,i));struct X*x=X30();if(x)for(int j=0;j<14;j++)one(x->ex[j].team);}

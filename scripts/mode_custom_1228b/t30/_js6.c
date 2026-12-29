#include "h.h"
// 中職台灣大賽主場優勢給例行賽第一名（原版依年份輪流給兩聯盟）；開打前每天檢查，換過就不再動
extern int lgk(void);
void js6(u8*S){u8*J=S+0xaf57b4;u8 w=CS(S,1)[0],o=J[0];if(lgk()!=1||!w||J[1]!=w||J[2]&2)return;
  J[0]=w;J[1]=o;struct G*G=GM(S);
  for(int i=0;i<2500;i++)if(G[i].f&0x400){u8 h=G[i].a;G[i].a=G[i].h;G[i].h=h;G[i].park=TEAM(S,MAP(S)[h])[0x122e];}}

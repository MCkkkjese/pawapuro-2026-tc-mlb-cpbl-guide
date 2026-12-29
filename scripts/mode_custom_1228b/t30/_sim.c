#include "h.h"
// 場外系列賽：依例行賽勝率抽籤（a 為主場優勢方），n 戰制；o=a隊 b隊 a勝 b勝；回傳勝隊
int sim(u8*S,struct X*x,int a,int b,int n,u8*o){
  int q[3],p[3];rnk(x,a,q);rnk(x,b,p);u32 A=q[0]*p[1]+1,B=p[0]*q[1]+1,h=A*1000u/(A+B)+30,w[2]={0,0};
  u32 r=TODAY(S)*40503u+a*977+b*131+q[0]*7+*(u16*)(REC(S)+0x10);
  while((int)w[0]<=n/2&&(int)w[1]<=n/2){r=r*1103515245u+12345;w[(r>>12)%1000u>=h]++;}
  o[0]=a;o[1]=b;o[2]=w[0];o[3]=w[1];return w[0]>w[1]?a:b;}

#include "h.h"
// 季後賽種子：分區冠軍依戰績 1～3、外卡 4～6；A=0 美聯 15 國聯；s 放隊伍編號
void seed(struct X*x,int A,u8*s){
  u8 o[16];int q[3];for(int t=A;t<A+15;t++){o[rnk(x,t,q)]=t;}
  int g=0,a=0,b=3;for(int r=1;r<16;r++){int t=o[r],d=1<<dv(t);if(!(g&d)){g|=d;s[a++]=t;}else if(b<6)s[b++]=t;}}

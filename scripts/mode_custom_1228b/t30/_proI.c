#include "h.h"
// 選秀真實新秀：名冊前 n 筆是真人（依梯次、排名），照守位配額挑還沒用過的
extern u8*DFN(int);extern u8*hdr(void);
int proI(u8*t,int*q,int ty,int ro){
  int o=*q;u8*H=hdr();if(!H)return o;
  u8*N=DFN(0),*S=*(u8**)(t+8),*V=H+4;int n=*(int*)H;
  for(int j=0;j<n;j++,V+=536,N+=268){
    if(V[524]!=ty||V[525]!=(ro>0)||V[526]>*(int*)(S+0x69ff08)+(TODAY(S)>280))continue;
    for(int*p=(int*)(t+0x11ea0);p<q;p++)if(*p==j)goto nx;
    for(u8*e=S,*z=S+1363*0x1278;e<z;e+=0x1278)if(*(u64*)e==*(u64*)N&&*(u64*)(e+8)==*(u64*)(N+8))goto nx;
    return *q=j;nx:;}
  if(o<n)*q=o=2399-o;return o;}

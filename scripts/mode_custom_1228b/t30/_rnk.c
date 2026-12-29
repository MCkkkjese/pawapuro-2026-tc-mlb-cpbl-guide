#include "h.h"
// 名次（同聯盟 15 隊；1 起算）；wl[0]=勝 wl[1]=敗；wl[2]=距首位*2
int rnk(struct X*x,int t,int*wl){
  u8*M=(u8*)x+__builtin_offsetof(struct X,m);int b=t<15?0:15,w[15],l[15],r=1,top=-999;
  for(int i=0;i<15;i++){w[i]=l[i]=0;for(int c=0;c<60;c++){u8*q=M+((c>=30?900:0)+(b+i)*30+c%30)*4;w[i]+=q[0];l[i]+=q[1];}
    if(w[i]-l[i]>top)top=w[i]-l[i];}
  int me=t-b;for(int i=0;i<15;i++){if(i==me)continue;int A=w[i]*(w[me]+l[me]),B=w[me]*(w[i]+l[i]);
    if(!(w[i]+l[i])){A=1;B=w[me]+l[me]?2*w[me]>=w[me]+l[me]?2:0:1;}else if(!(w[me]+l[me])){A=2*w[i];B=w[i]+l[i];}
    if(A>B||(A==B&&i<me))r++;}
  wl[0]=w[me];wl[1]=l[me];wl[2]=top-(w[me]-l[me]);return r;}

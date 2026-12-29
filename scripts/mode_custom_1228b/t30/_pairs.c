#include "h.h"
// 第 r 輪（0..52）的 15 組對戰：P[i*2],P[i*2+1]；前 8 組為「在場」組，ut=使用者球隊
int pairs(int r,int ut,u8*P){
  u8 q[30];int n=0,pure=r%7==3||r%7==5;
  if(pure){int i=r/7*2+(r%7==5);for(int a=0;a<15;a++){q[a*2]=a;q[a*2+1]=15+(a+i)%15;BAR;}n=15;}
  else{int c=r/7*5+(r%7)-(r%7>3)-(r%7>5),b=c%15,y=c/15,b2=(b+4+y*5)%15;
    for(int l=0;l<2;l++)for(int k=1;k<8;k++){int z=l?b2:b;q[n*2]=l*15+(z+k)%15;q[n*2+1]=l*15+(z+15-k)%15;n++;}
    q[28]=b;q[29]=15+b2;n=15;
    if(b==ut||15+b2==ut){int z=13-y*4,t=q[z];q[z]=q[z+14];q[z+14]=t;}   // 使用者打跨聯盟時，另外兩組也改成跨聯盟（在場人數才會平均）
  }
  // 分組：在場組要 8 支美聯＋8 支國聯並含使用者
  int A=0,B=8,na=0,nn=0;
  for(int s=0;s<3;s++)for(int i=0;i<15;i++){int a=q[i*2],b=q[i*2+1];if(a==255)continue;
    int me=a==ut||b==ut,ia=(a<15)+(b<15),in=2-ia,ok;
    if(s==0)ok=me;else if(s==1)ok=(na+nn)<16&&(na&1)&&ia==1;else ok=na+ia<=8&&nn+in<=8&&(pure||ia!=1);
    if(s<2&&!ok)continue;
    int z=ok?A++:B++;if(ok){na+=ia;nn+=in;}
    P[z*2]=a;P[z*2+1]=b;q[i*2]=255;}
  return A;}

#include "h.h"
// 設定畫面文字的共用入口：把原廠寫死在指令裡的日文句子換成中文。沒有假名就原樣放行
extern const u8*jtb(void);
const u8*jtx(const u8*s,u8*B){
  if(!s)return s;const u8*p=s;for(;*p;p++)if(*p==0xe3&&p[1]>=0x81&&p[1]<=0x83&&!(p[1]==0x83&&p[2]>=0xbb))break;
  if(!*p||p-s>300)return s;
  const u8*T=jtb();u8*o=B;int hit=0;
  for(p=s;*p&&o<B+400;){const u8*t=T;
    while(*t){const u8*a=t,*q=p;while(*a>2&&*a==*q)a++,q++;
      if(*a==1){a++;while(*a>2)*o++=*a++;p=q;hit=1;goto n;}
      while(*t!=2)t++;t++;}
    *o++=*p++;n:;}
  *o=0;return hit?B:s;}

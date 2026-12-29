#include "h.h"
// 開季時只讓真正的 2026 新人保留新人王資格（大聯盟／中職名單沒有年資，原本人人都算新人）
// 原版「旅外選手」（達比修、大谷…編號 1000～5999）在大聯盟／中職球季直接清掉，免得 12 月以歸國選手身分冒出來
extern int lgk(void);
void rook(u8*S){const u16*T=RTB();int g=lgk();for(u8*e=S;e<S+1363*0x1278;e+=0x1278){u32 d=*(u32*)(e+0x10c);if(g&&d-1000<5000){mcpy(e,S+1247*0x1278,0x1278);continue;}
  if(!(d-39647<1206||d-55000<900))continue;
  int k=0;while(T[k]&&T[k]!=d)k++;if(!T[k])e[0x123]&=0xef;}}

#include "h.h"
// 把真人的能力、守位、球種、投打、長相、出生年蓋上去
extern u8*DFN(int);extern u8*hdr(void);
void proP(u32**sl,u8*rec){u8*H=hdr();if(!H)return;int j=(int)(rec-DFN(0))/268;if(j>=*(int*)H)return;
  u32*M=(u32*)(H-532),*r=sl[0];for(int i=0;i<131;i++){BAR;r[i]=r[i]&~M[i]|M[i+134*(j+1)];}((u8*)sl)[8]=H[4+536*j+527]-1;}

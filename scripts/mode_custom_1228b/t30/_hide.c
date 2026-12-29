#include "h.h"
void hide(u8*S,struct X*x,u8*t,int on){
  for(int r=0;r<70;r++){u32 id=*(u32*)(t+0xc+r*12);if(!id)continue;
    for(int i=0;i<1363;i++){u8*q=S+i*0x1278;if(*(u32*)(q+0xc54)!=id)continue;
      if(on){if(*q!=0xfe){x->nm[i]=*q;*q=0xfe;}}else if(*q==0xfe)*q=x->nm[i];
      break;}}
}

#include "h.h"
int T2R(int t){int a=0,b=15;for(int i=0;i<30;i++){int k=(0x29173d0eu>>i)&1?a++:b++;if(k==t)return i<11?0xfb+i:0x112+i-11;}return 0x127;}

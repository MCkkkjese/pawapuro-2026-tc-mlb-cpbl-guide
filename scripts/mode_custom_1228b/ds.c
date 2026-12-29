#include <CoreGraphics/CoreGraphics.h>
#include <stdio.h>
int main(){CGDirectDisplayID d[8];uint32_t n;CGGetOnlineDisplayList(8,d,&n);for(int i=0;i<n;i++)printf("%u asleep=%d active=%d\n",d[i],CGDisplayIsAsleep(d[i]),CGDisplayIsActive(d[i]));}

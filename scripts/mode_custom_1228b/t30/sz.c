#include <stdio.h>
#include "h.h"
int main(){printf("X %lu EX %lu tmp@%lu ex@%lu ; %f 筆\n",sizeof(struct X),sizeof(struct EX),__builtin_offsetof(struct X,tmp),__builtin_offsetof(struct X,ex),sizeof(struct X)/6004.);printf("總 %f\n",0x8aadf8/6004.);}

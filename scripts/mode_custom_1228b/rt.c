#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define role role1
#include "bak/role_v1.c"
#undef role
#undef SET
#define h16 h16_
#define u8 u8_
#define u32 u32_
#define u64 u64_
#define role role2
#include "menu/role.c"
static unsigned char S1[1363*0x1278],t1[0x7a98],t2[0x7a98];
int main(){int bad=0;for(int s=0;s<3000;s++){srand(s);memset(S1,0,sizeof S1);memset(t1,0,sizeof t1);int n=20+rand()%30;
 for(int k=0;k<n;k++){unsigned char*p=S1+k*0x1278;*(unsigned*)(p+0xc54)=1000+k;*(unsigned long*)(p+0x12c)=(unsigned long)(rand()%3?1:3)<<60;unsigned v=(rand()<<12)^rand();v=(v&~0x7f)|(rand()%4?0x21:rand()%2?9:0x41);if(rand()%3==0)v|=8;memcpy(p+0x137,&v,4);
  /* 0x137 落在 0x12c+8 之後，不影響 */ *(unsigned*)(t1+0xc+k*12)=1000+k;t1[0xc+k*12+4]=k<26?1:2;}
 memcpy(t2,t1,sizeof t1);role1(S1,t1);role2(S1,t2);if(memcmp(t1,t2,0x1608))bad++;
 unsigned*w=(unsigned*)(t2+0x1608);int z=0;for(int a=0;a<6;a++){if(!w[a]){z++;continue;}if(z)bad++;unsigned char*e=t2+0xc+(w[a]-1000)*12;if(e[7]!=1||e[4]==2)bad++;if((a==0)!=(e[8]==3))bad++;}
 if(s<4)printf("%u %u %u %u %u %u\n",w[0],w[1],w[2],w[3],w[4],w[5]);}
 printf("不一致 %d\n",bad);}

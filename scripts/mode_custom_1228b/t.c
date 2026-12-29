#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <sys/mman.h>
#include <libkern/OSCacheControl.h>
static uint8_t*B;static void*gm;static int gw=-1,gn;
static void rec(void*m,int w){gm=m;gw=w&1;gn++;}
static void jmp(size_t a,void*f){uint32_t*p=(uint32_t*)(B+a);p[0]=0x58000050;p[1]=0xd61f0200;*(void**)(p+2)=f;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");size_t N=0x2f00000;B=mmap(0,N,3,MAP_ANON|MAP_PRIVATE,-1,0);fread(B,1,N,f);
 jmp(0x2914390,rec);
 uint32_t rA[]={0xfc4407ea,0xd65f03c0};memcpy(B+0x2c5e67c,rA,8); // ldr d10,[sp],#0x40; ret
 uint32_t rB[]={0xd65f03c0};memcpy(B+0x2c67670,rB,4);
 uint32_t rD[]={0x910303ff,0xd65f03c0};memcpy(B+0x283e664,rD,8);
 if(mprotect(B,N,5)){perror("mp");return 1;}sys_icache_invalidate(B,N);
 static uint8_t cam[0x700],*g=0,sc[0x200],md[0x300];g=calloc(1,0x6000);*(void**)(cam+8)=g;*(void**)(g+0x4e48)=sc;*(void**)(sc+0x88)=md;
 void*(*A)(void*)=(void*)(B+0x2c5e678),*(*Bf)(void*)=(void*)(B+0x2c67cc4),*(*D)(void*)=(void*)(B+0x283e660);
 for(int k=0;k<3;k++){printf("%c 收的編號:",'A'+(k==2?3:k));for(int i=0;i<46;i++){*(int*)(md+0x230)=i;gw=-1;gm=0;*(float*)(cam+0x94)=350;*(float*)(cam+0x98)=200;*(float*)(cam+0xa8)=-300;void*r=(k==0?A:k==1?Bf:D)(cam);if(r!=cam)printf("[x0壞]");if(gw==0&&gm==md)printf(" %x",i);else if(gw!=-1)printf("?");}puts("");}
 *(int*)(md+0x230)=6;float T[][3]={{70,-500,-184},{350,500,-100},{50,200,-100},{50,0,-300},{120,-200,-900},{70,-1000,0},{70,-1000,-950},{350,-1000,0}};
 for(int i=0;i<8;i++){gw=-1;*(float*)(cam+0x94)=T[i][0];*(float*)(cam+0x98)=T[i][1];*(float*)(cam+0xa8)=T[i][2];D(cam);printf("D 高%.0f z%.0f 看%.0f → %s\n",T[i][0]/10,T[i][1]/10,T[i][2]/10,gw<0?"不動":gw?"放回":"收");}
 *(void**)(g+0x4e48)=0;gw=-1;A(cam);printf("空場景 %d\n",gw);return 0;}

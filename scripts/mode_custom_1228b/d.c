#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/mman.h>
#include <libkern/OSCacheControl.h>
#define N 0x4400000
static uint8_t*ld(const char*p){uint8_t*B=mmap(0,N,3,MAP_ANON|MAP_PRIVATE,-1,0);FILE*f=fopen(p,"rb");fread(B,1,N,f);fclose(f);*(uint32_t*)(B+0x27f4328)=0xd65f03c0;*(uint32_t*)(B+0x2afe790)=0xd65f03c0;mprotect(B,N,5);sys_icache_invalidate(B,N);return B;}
static void anc(uint8_t*B,int id,float*o){register uint64_t a asm("x19")=(uint64_t)o,b asm("x21")=id,c asm("x20")=0,d asm("x22")=0;register void*f asm("x16")=B+0x27f3ef0;asm volatile("mov x8,#0\n blr x16":"+r"(a),"+r"(b),"+r"(c),"+r"(d),"+r"(f)::"x0","x1","x8","x9","x10","x30","v0","memory","cc");}
static uint8_t*ben(uint8_t*B,int id){static uint8_t ob[0x100];*(int*)(ob+0x38)=id;register uint64_t r asm("x8")=(uint64_t)ob;register void*f asm("x16")=B+0x2afe760;asm volatile("sub sp,sp,#0x60\n mov w9,#0\n blr x16\n add sp,sp,#0x60":"+r"(r),"+r"(f)::"x0","x1","x9","x10","x30","memory","cc");return(uint8_t*)r;}
int main(int c,char**v){uint8_t*O=ld(v[1]),*W=ld(v[2]);int ours[]={6,0xd,0xe,0xf,0x10,0x11,0x12,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,0x20,0x22,0x23,0x24,0x28,0x29,0x2a};int same=0,bad=0;
 for(int i=0;i<47;i++){float a[8]={0},b[8]={0};anc(O,i,a);anc(W,i,b);uint8_t*p=ben(O,i),*q=ben(W,i);int m=0;for(int k=0;k<25;k++)m|=ours[k]==i;int eq=!memcmp(a+1,b+1,24)&&!memcmp(p,q,396);
  if(!m){if(eq)same++;else{bad++;printf("!!! %x 被改到\n",i);}}else{float*x=(float*)q;printf("%02x 一壘(%.1f,%.1f) 三壘(%.1f,%.1f) 原(%.1f,%.1f) 板凳0 (%.1f,%.2f,%.1f)∠%.0f 旗標%s\n",i,b[1]/10,b[3]/10,b[4]/10,b[6]/10,a[1]/10,a[3]/10,x[0]/10,x[1]/10,x[2]/10,x[3],memcmp(p+32,q+32,4)?"變":"同");if(eq){bad++;puts("沒改到");}}}
 printf("沒動到的編號 %d 個完全相同，異常 %d\n",same,bad);}

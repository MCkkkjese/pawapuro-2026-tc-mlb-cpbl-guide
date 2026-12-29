// 測試副本專用：UNIX socket 記憶體讀寫伺服器（注入自己開的測試行程）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <libkern/OSCacheControl.h>
static int rd(int f,void*b,size_t n){char*p=b;while(n){ssize_t k=read(f,p,n);if(k<=0)return -1;p+=k;n-=k;}return 0;}
static void wr(int f,const void*b,size_t n){const char*p=b;while(n){ssize_t k=write(f,p,n);if(k<=0)return;p+=k;n-=k;}}
struct h{uint32_t op;uint32_t pad;uint64_t a,n;};
static void*callit(void*x){struct{uint64_t f,v[8],r;}*k=x;k->r=((uint64_t(*)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t))k->f)(k->v[0],k->v[1],k->v[2],k->v[3],k->v[4],k->v[5],k->v[6],k->v[7]);return 0;}
struct job{uint64_t f,v[8],r;_Atomic int st;};static struct job*_Atomic pend;static uint64_t orig;
static uint64_t hook(void){struct job*k=pend;if(k){pend=0;k->r=((uint64_t(*)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t))k->f)(k->v[0],k->v[1],k->v[2],k->v[3],k->v[4],k->v[5],k->v[6],k->v[7]);k->st=1;}return((uint64_t(*)(void))orig)();}
#include <signal.h>
#include <sys/ucontext.h>
#include <sys/mman.h>
static uint64_t wp,wlo,whi;static volatile int won,wneed,wpr=1;static struct{uint64_t a,pc,lr,fp[13];}wl[256];static _Atomic int wn;static struct sigaction ob,os_;
static void wh(int sg,siginfo_t*si,void*u){uint64_t a=(uint64_t)si->si_addr;if(won&&(a&~0x3fffull)==wp){ucontext_t*c=u;
 if(a>=wlo&&a<whi){int i=wn++;if(i<256){uint64_t*f=(uint64_t*)__darwin_arm_thread_state64_get_fp(c->uc_mcontext->__ss);wl[i].a=a;wl[i].pc=__darwin_arm_thread_state64_get_pc(c->uc_mcontext->__ss);wl[i].lr=__darwin_arm_thread_state64_get_lr(c->uc_mcontext->__ss);for(int k=0;k<13;k++){wl[i].fp[k]=f?f[1]:0;f=f&&f[0]>(uint64_t)f?(uint64_t*)f[0]:0;}}}
 mprotect((void*)wp,0x4000,3);wneed=1;return;}
 struct sigaction*o=sg==SIGBUS?&ob:&os_;if(o->sa_flags&SA_SIGINFO)o->sa_sigaction(sg,si,u);else if(o->sa_handler!=SIG_DFL&&o->sa_handler!=SIG_IGN)o->sa_handler(sg);else{signal(sg,SIG_DFL);}}
static void arm(void){struct sigaction n={0},c;sigaction(SIGBUS,0,&c);if((void*)c.sa_sigaction!=(void*)wh){n.sa_sigaction=wh;n.sa_flags=SA_SIGINFO|SA_ONSTACK;ob=c;sigaction(SIGBUS,&n,0);fprintf(stderr,"[w] arm BUS\n");}
 sigaction(SIGSEGV,0,&c);if((void*)c.sa_sigaction!=(void*)wh){n.sa_sigaction=wh;n.sa_flags=SA_SIGINFO|SA_ONSTACK;os_=c;sigaction(SIGSEGV,&n,0);}}
static void*wt(void*x){for(;;){if(won)arm();if(won==1&&wneed){wneed=0;for(volatile int i=0;i<3000;i++);mprotect((void*)wp,0x4000,wpr);}else usleep(won?20:5000);}return 0;}
static void*srv(void*x){int s=socket(AF_UNIX,SOCK_STREAM,0);struct sockaddr_un u={.sun_family=AF_UNIX};strncpy(u.sun_path,(char*)x,100);unlink(u.sun_path);
 if(bind(s,(void*)&u,sizeof u)||listen(s,4))return 0;mach_port_t me=mach_task_self();
 for(;;){int c=accept(s,0,0);if(c<0)continue;struct h q;while(!rd(c,&q,sizeof q)){
  if(q.op==1){char*b=malloc(q.n);memset(b,0,q.n);uint64_t ok=1;for(uint64_t o=0;o<q.n;){uint64_t k=0x4000-((q.a+o)&0x3fff);if(k>q.n-o)k=q.n-o;mach_vm_size_t g=0;if(mach_vm_read_overwrite(me,q.a+o,k,(mach_vm_address_t)(b+o),&g))ok=0;o+=k;}wr(c,&ok,8);wr(c,b,q.n);free(b);}
  else if(q.op==2){char*b=malloc(q.n);if(rd(c,b,q.n)){free(b);break;}uint64_t r=mach_vm_write(me,q.a,(vm_offset_t)b,(mach_msg_type_number_t)q.n);wr(c,&r,8);free(b);}
  else if(q.op==3){// regions: list addr,size,prot
   uint64_t a=q.a;for(;;){mach_vm_size_t z=0;vm_region_basic_info_data_64_t i;mach_msg_type_number_t n=VM_REGION_BASIC_INFO_COUNT_64;mach_port_t o;if(mach_vm_region(me,&a,&z,VM_REGION_BASIC_INFO_64,(void*)&i,&n,&o))break;uint64_t v[3]={a,z,i.protection};wr(c,v,24);a+=z;}uint64_t v[3]={0,0,0};wr(c,v,24);}
  else if(q.op==4){// call: a=func, n=nargs(<=8) then args
   uint64_t v[8]={0};if(rd(c,v,8*q.n))break;struct job*k=calloc(1,sizeof *k);k->f=q.a;memcpy(k->v,v,64);pend=k;while(!k->st)usleep(300);wr(c,&k->r,8);free(k);}
  else if(q.op==7){orig=q.a;uint64_t r=(uint64_t)hook;wr(c,&r,8);}
  else if(q.op==8){// watch a..a+n (n=0 off) ; returns log
   static int inst;if(q.n){if(!inst){inst=1;pthread_t t;pthread_create(&t,0,wt,0);}arm();wlo=q.a;whi=q.a+q.n;wp=q.a&~0x3fffull;wn=0;wpr=q.pad;won=1;mprotect((void*)wp,0x4000,wpr);}
   else if(q.a){won=2;usleep(3000);mprotect((void*)wp,0x4000,3);usleep(1000);mprotect((void*)wp,0x4000,3);won=0;}
   uint64_t m=wn>256?256:wn;wr(c,&m,8);wr(c,wl,m*128);}
  else if(q.op==5){uint64_t r=(uint64_t)calloc(1,q.n);wr(c,&r,8);}
  else if(q.op==6){// code write
   char*b=malloc(q.n);if(rd(c,b,q.n))break;uint64_t p=q.a&~0x3fffull,e=(q.a+q.n+0x3fff)&~0x3fffull;uint64_t r=mach_vm_protect(me,p,e-p,0,VM_PROT_READ|VM_PROT_WRITE|VM_PROT_COPY);if(!r){memcpy((void*)q.a,b,q.n);r=mach_vm_protect(me,p,e-p,0,VM_PROT_READ|VM_PROT_EXECUTE);sys_icache_invalidate((void*)q.a,q.n);}wr(c,&r,8);free(b);}
 }close(c);}}
__attribute__((constructor))static void init(void){const char*p=getenv("MEMSRV");if(!p)return;unsetenv("DYLD_INSERT_LIBRARIES");pthread_t t;pthread_create(&t,0,srv,strdup(p));}

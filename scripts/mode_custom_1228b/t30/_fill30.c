#include "h.h"

static inline int rid(int i){return i<11?0xfb+i:0x112+i-11;}
#define ALB 0x29173d0eu
extern u32*FLG(void);
static void fill30_(u8**c);
void fill30(u8**c){fill30_(c);*FLG()=0;}
static void fill30_(u8**c){
  u8*S=c[1],*sel=c[2];u32*id=(u32*)(sel+4);u8*T=T_of();
  if(!T){orig_fill(c);return;}
  struct X*x=(struct X*)(T+XROW*0x1774);
  int ul=*(u32*)(sel+0x84),ui=*(u32*)(sel+0x88),ur=0;
  if(ul>1||ui>7){orig_fill(c);return;}
  for(int i=0;i<16;i++){u32 r=id[i];int k=r>=0xfb&&r<0x106?r-0xfb:r>=0x112&&r<0x125?r-0x112+11:-1;if(k<0||*(u32*)(sel+0x44+i*4)!=0x4d){orig_fill(c);return;}if(i==ul*8+ui)ur=k;}
  mset(x,0,sizeof *x);*FLG()=0x30303330;
  int ua=(ALB>>ur)&1,al=ua?ul:!ul;
  u32 A[16];int n[2]={0,0};u8 tg[30];int nt[2]={0,15};
  for(int i=0;i<30;i++){int l=((ALB>>i)&1)?al:!al,z=((ALB>>i)&1)?0:1;tg[i]=nt[z]++;
    if(i==ur){A[ul*8+ui]=rid(i);continue;}
    int m=n[l]++,cap=l==ul?7:8;
    if(m<cap){int s=m;if(l==ul&&s>=ui)s++;A[l*8+s]=rid(i);}
    else id[l*8+m-cap]=rid(i);}
  id[7]=id[15]=0x127;*(u32*)(sel+0x88)=0;
  u8 L[0x50];mcpy(L,S+0x69fe68,0x50);u8 M[17];mcpy(M,MAP(S),17);
  u8*tm=T;mcpy(tm,TEAM(S,0),0x7a980);   // 開局時生涯成績前段還是空的，借來暫放
  orig_fill(c);
  for(int j=0;j<14;j++){u8*t=TEAM(S,MAP(S)[LST(S,j/7)[j%7]]);mcpy(x->ex[j].team,t,0x7a98);x->ex[j].team[0]=0;}
  mcpy(TEAM(S,0),tm,0x7a980);mcpy(MAP(S),M,17);mcpy(S+0x69fe68,L,0x50);mset(tm,0,0x7a980);
  hal(S,x,1);
  for(int i=0;i<16;i++)id[i]=A[i];*(u32*)(sel+0x88)=ui;
  orig_fill(c);
  x->al=al;x->u=LST(S,ul)[ui];x->p=LST(S,!ul)[7];
  for(int k=0;k<30;k++){u32 r=k<16?*(u32*)(TEAM(S,MAP(S)[LST(S,k>>3)[k&7]])+4):*(u32*)(x->ex[k-16].team+4);
    int t=tg[r<0x106?r-0xfb:r-0x112+11];if(k<16){int s=LST(S,k>>3)[k&7];x->st[s]=t;x->wh[t]=s;}else{x->xt[k-16]=t;x->wh[t]=0x80|(k-16);}}
  for(int j=0,q[2]={0,0};j<14;j++){int l=(x->xt[j]<15)==(al==0)?0:1;int s;do s=LST(S,l)[q[l]++];while(s==x->u||s==x->p);x->pk[j]=s;}
  x->magic=MAGIC;
}

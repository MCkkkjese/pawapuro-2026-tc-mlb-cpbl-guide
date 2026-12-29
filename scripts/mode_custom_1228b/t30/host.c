#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "h.h"
static struct X*XX;struct X*X30(void){return XX;}
void*mcpy(void*a,const void*b,u64 n){return memcpy(a,b,n);}void*mset(void*a,int c,u64 n){return memset(a,c,n);}
u32 F_start(struct obj*o,int a){return 85;}
static int nrank,mis[6];void orig_rank(void*o){}void rank_all(void*o,u8*S,int a,void*b){nrank++;void*q[2]={0,S};rank30(q);}
void orig_team(void*o,int w){}void orig_day(void*o){}static u8*TT,*SS;u8*SEASON(void){return SS;}u8*T_of(void){return TT;}
void fat30(u8*),pool30(u8*),ai30(u8*,int,int),mar30(u8*,int,int),camp30(u8*,int,int,int,int),daily30(void**,void*);static int cv[6][30],cbad;static void mk(int q,u8*S,int k){if(k<1||k>16){cbad++;return;}cv[q][XX->st[k]]++;}
#define ALL(q) for(int i=0;i<16;i++)if(*TEAM(S,i))mk(q,S,*TEAM(S,i))
void F_fat(u8*S){ALL(0);}void F_rest(u8*S,int k,int n){mk(0,S,k);}void*F_game(u8*S,int k,int d,int z){return 0;}
void F_ai(u8*S,int a,int b){ALL(1);}void F_line(u8*S,int a,int b){ALL(2);}void F_role(u8*S){ALL(3);}
void F_pool(u8*S){for(int i=0;i<1363;i++)if(*(u32*)(S+i*0x1278+0xc54)&&S[i*0x1278]==0xfe)cbad++;}
void F_reg(u8*S,int k){mk(4,S,k);}void F_ord(u8*S,int k,int a){}void F_line1(u8*S,int k,int a,int b){}void F_camp(u8*S,int k,int a,int b,int c){mk(5,S,k);}void F_mar(u8*S,int a,int b){}
void orig_daily(void*o,void*d){u8*S=((u8**)o)[1];if(XX->page)cbad++;memset(cv,0,sizeof cv);
  fat30(S);pool30(S);F_line(S,1,0);ai30(S,1,0);F_role(S);
  ALL(4);for(int i=0;i<16;i++){int k=*TEAM(S,i);F_camp(S,k,0,1,3);}mar30(S,1,0);for(int i=0;i<30;i++){if(cv[4][i]!=1||cv[5][i]!=1)cbad++;cv[5][i]=0;}
  for(int i=0;i<16;i++)camp30(S,*TEAM(S,i),1,0,3);
  for(int q=0;q<6;q++)for(int i=0;i<30;i++)if(q?cv[q][i]!=1:!cv[q][i])cbad++,mis[q]++;if(XX->page)cbad++;}
static u32 pid=100;static int slot;
void orig_fill(void*cc){u8**c=cc;u8*S=c[1],*sel=c[2];static int used[2000];slot=0;
  for(int l=0;l<2;l++)for(int i=0;i<8;i++){u32 r=*(u32*)(sel+4+l*32+i*4);if(r==0x127)continue;int s=++slot;u8*t=TEAM(S,s-1);if(*t)printf("槽不空!\n");
    t[0]=s;*(u32*)(t+4)=r;t[8]=6;t[0x122e]=r&31;LST(S,l)[i]=s;MAP(S)[s]=s-1;
    for(int k=0;k<29;k++){int q=0;while(*(u32*)(S+q*0x1278+0xc54))q++;*(u32*)(S+q*0x1278+0xc54)=++pid;S[q*0x1278]='A'+k;*(u32*)(S+q*0x1278+0x11c)=r;*(u32*)(t+0xc+k*12)=pid;}}
}
// ---- POST：照反組譯重寫的原版季後賽引擎（替身）
int F_s1(u8*c){int a=0,b=0,t=0,n=0;for(int i=3;i<12;i+=3)if(c[i]&2){n++;if(c[i+1]>c[i+2])a++;else if(c[i+1]<c[i+2])b++;else t++;}if(a>=2)return 0;if(b>=2)return 1;if(n==3)return b>a?1:0;return 2;}
int F_s2(u8*c){int n=(c[0x21]>>2)&7,a=c[0x21]&3,b=0,t=0,k=0;for(int i=12;i<33;i+=3)if(c[i]&2){k++;if(c[i+1]>c[i+2])a++;else if(c[i+1]<c[i+2])b++;else t++;}int m=n/2+1;if(a>=m)return 0;if(b>=m)return 1;if(k>=n)return b>a?1:0;return 2;}
static u32 flg;u32*FLG(void){return &flg;}void bal30(u8*S,struct X*x){}void rook(u8*S){}
u32 ev;void EVT(u32 v){ev|=v;}
int orig_last(u8*S,int l){return 0;}
static int champ[2];
void orig_cs(u8*S,int l){u8*c=CS(S,l);if(!c[0])printf("原版自己填對戰表!\n"),cbad++;
  struct G*G=GM(S);if(!(c[12]&1)&&F_s1(c)<2){for(int i=3;i<12;i+=3)if(!(c[i]&2))c[i]=0;for(int i=12;i<33;i+=3)c[i]=1;c[0x21]=1|6<<2;
    for(int d=0;d<366;d++)for(int k=1;k<17;k++){int g=DAY(S,d)[k];if(g<2500&&G[g].f==(0x40u<<l))memset(&G[g],0,24),DAY(S,d)[k]=0xffff;}}
  else if(F_s2(c)<2&&!champ[l]){champ[l]=F_s2(c)?c[1]:c[0];for(int d=0;d<366;d++)for(int k=1;k<17;k++){int g=DAY(S,d)[k];if(g<2500&&G[g].f==(0x100u<<l))memset(&G[g],0,24),DAY(S,d)[k]=0xffff;}}}
void orig_wr(u8*S,struct G*g){int l=g->f&0x140?0:1;u8*c=CS(S,l);int st=g->f&0x300?12:3,e=st==3?12:33;for(int i=st;i<e;i+=3)if((c[i]&3)==1){c[i]|=2;c[i+1]=g->p[0];c[i+2]=g->p[1];return;}printf("沒有空格寫比分\n");cbad++;}
u8*NAME(int id){static u8 b[8];sprintf((char*)b,"%x",id);return b;}
const u8*TX(int i){static const char*T[]={"美聯","國聯","東區","中區","西區","外卡排名","外卡系列賽","分區系列賽","聯盟冠軍賽","－"};return(const u8*)T[i];}
int YR(void){return 2026;}u8*F_year(u8*a,int y){return a;}
void role(u8*a,u8*b){}
#include "all.h"
#include "stub.c"
#include "ren.c"
#include "chg.c"
#include "dv.c"
#include "seed.c"
#include "sim.c"
#include "sch.c"
#include "cs30.c"
#include "wr30.c"
#include "T2R.c"
#include "last30.c"
#include "inf30.c"
static void info(u8*S){u8 b[64];for(int i=0;i<10;i++){inf30(b,i);printf("  | %s\n",b);if(strlen((char*)b)>62)cbad++;}}
int bad;
void chk(u8*S,const char*w){struct X*x=XX;int seen[30]={0};
  for(int k=1;k<17;k++){int t=x->st[k];seen[t]++;if(TEAM(S,MAP(S)[k])[0]!=k||x->wh[t]!=k)bad++,printf("%s 槽%d 壞\n",w,k);
    for(int r=0;r<29;r++){u32 id=*(u32*)(TEAM(S,MAP(S)[k])+0xc+r*12);int f=0;for(int i=0;i<1363;i++)if(*(u32*)(S+i*0x1278+0xc54)==id)f=S[i*0x1278]=='A'+r;if(!f){bad++;printf("%s 球員名壞\n",w);break;}}}
  for(int j=0;j<14;j++){int t=x->xt[j];seen[t]++;if(x->wh[t]!=(0x80|j))bad++;
    for(int r=0;r<29;r++){u32 id=*(u32*)(x->ex[j].team+0xc+r*12);int f=0;for(int i=0;i<1363;i++)if(*(u32*)(S+i*0x1278+0xc54)==id)f=S[i*0x1278]==0xfe;if(!f){bad++;printf("%s 未藏\n",w);break;}}}
  for(int i=0;i<30;i++)if(seen[i]!=1)bad++,printf("%s 隊%d 出現%d\n",w,i,seen[i]);}
int main(int ac,char**av){
  int U=atoi(av[1]);srand(U+7);u8*S=calloc(1,0xef8420);TT=calloc(1,0x8aadf8);u8 sel[0xa0]={0};u8*c[5]={0,S,sel};SS=S;for(int i=0;i<16;i++)S[0x6b3ca4+i*14]=i+1;
  u32 all[30];for(int i=0;i<30;i++)all[i]=i<11?0xfb+i:0x112+i-11;for(int i=29;i;i--){int j=rand()%(i+1);u32 t=all[i];all[i]=all[j];all[j]=t;}
  for(int i=0;i<16;i++){*(u32*)(sel+4+i*4)=all[i];*(u32*)(sel+0x44+i*4)=0x4d;}
  int ul=rand()%2,ui=rand()%8;*(u32*)(sel+0x84)=ul;*(u32*)(sel+0x88)=ui;u32 ur=all[ul*8+ui];
  for(int d=0;d<366;d++)memset(DAY(S,d)+1,0xff,32);XX=0;fill30(c);XX=(void*)(TT+XROW*0x1774);if(XX->magic!=MAGIC){printf("沒觸發\n");return 1;}
  struct X*x=XX;if(*(u32*)(TEAM(S,MAP(S)[x->u])+4)!=ur||*(u32*)(sel+4+ul*32+ui*4)!=ur)printf("使用者球隊錯\n"),bad++;
  chk(S,"建立");
  struct obj o={0,S,0,2026};u8*R=REC(S);for(int i=0;i<16;i++)R[i]=S[0x6bf544+i]=i+1;
  gen30(&o,x);
  // 賽程檢查
  struct G*G=GM(S);int gp[30]={0},hm[30]={0},vs[30][30]={{0}},ng=0,days=0;
  for(int d=0;d<366;d++){u16*D=DAY(S,d);int s[30]={0},n=0;for(int i=0;i<16;i++){int q=D[1+i];if(d<85||x->g0[d]==0xffff)break;if(q>=2500||x->gt[q][0]>=30)continue;int h=x->gt[q][0],a=x->gt[q][1];s[h]++;s[a]++;gp[h]++;gp[a]++;hm[h]++;vs[h][a]++;ng++;n++;
      if((G[q].f==8)!=((h<15)==(a<15)))bad++;}
    if(n){days++;for(int i=0;i<30;i++)if(s[i]!=1)bad++,printf("第%d天 隊%d 出賽%d\n",d,i,s[i]);if(n!=15)bad++;
      int ut=x->st[x->u],ok=0;for(int i=0;i<8;i++)if(x->gt[D[1+i]][0]==ut||x->gt[D[1+i]][1]==ut)ok=1;if(!ok)bad++,printf("使用者不在前8\n");
      int al=0;for(int i=0;i<8;i++)al+=(x->gt[D[1+i]][0]<15)+(x->gt[D[1+i]][1]<15);if(al!=8)bad++,printf("第%d天在場美聯%d\n",d,al);}}
  int mn=999,mx=0,h0=999,h1=0,v0=999,v1=0,i0=999,i1=0;for(int i=0;i<30;i++){if(gp[i]<mn)mn=gp[i];if(gp[i]>mx)mx=gp[i];if(hm[i]<h0)h0=hm[i];if(hm[i]>h1)h1=hm[i];
    for(int j=0;j<30;j++)if(i!=j){int v=vs[i][j]+vs[j][i];if((i<15)==(j<15)){if(v<v0)v0=v;if(v>v1)v1=v;}else{if(v<i0)i0=v;if(v>i1)i1=v;}}}
  int tot=0;for(int i=0;i<2500;i++)if(G[i].f)tot++;
  printf("比賽日%d 場次%d 總%d 每隊%d~%d 主場%d~%d 同聯盟對戰%d~%d 跨聯盟%d~%d\n",days,ng,tot,mn,mx,h0,h1,v0,v1,i0,i1);
  final30(0,S,0,0);chk(S,"開幕");
  // 模擬整季
  int W[30]={0},L[30]={0},nd=0;
  for(int d=0;d<366;d++){TODAY(S)=d;
    for(int guard=0;guard<40;guard++){struct G*g=0;for(int i=0;i<16;i++){int q=DAY(S,d)[1+i];if(d<85||q>=2500)continue;if(!(G[q].f&1)&&G[q].f&0x18){g=&G[q];break;}}
      if(!g&&rand()%2)break;struct G*r=pick30(S,g,0);if(!r)break;
      if(r->h>16||r->a>16||!r->h||!r->a){bad++;printf("第%d天 場 %ld 球隊不在場\n",d,r-G);break;}
      int th=x->st[r->h],ta=x->st[r->a];int q=r-G;if(x->gt[q][0]!=th||x->gt[q][1]!=ta)bad++;
      int hw=rand()%100<50+(ta-th)/2;W[hw?th:ta]++;L[hw?ta:th]++;
      int ph=0,pa=0;while(R[ph]!=r->h)ph++;while(R[pa]!=r->a)pa++;u8*m=R+0x1510+((r->f&16)?0x400:0);
      int k=!hw;m[ph*64+pa*4+k]++;m[pa*64+ph*4+(1-k)]++;r->f|=1;nd++;}
    
    void*q[2]={0,S};TODAY(S)=d+1;daily30(q,0);
    if(rand()%3==0){static u8 s0[0x7a980+0x1d10+16];memcpy(s0,TEAM(S,0),0x7a980);u8 w0[30];memcpy(w0,x->wh,30);int nv=1+rand()%3;
      for(int v=0;v<nv;v++){rec30();chk(S,"紀錄室");int seen[30]={0},q3[3];
        for(int i=0;i<16;i++){u8*r=S+0x6b3ca4+i*14;int t=x->st[r[0]],T=tru(r,r[1]);if(T!=rnk(x,t,q3))bad++,printf("名次顯示錯\n");seen[t]=1;
          int c=0;for(int k=i&8;k<(i&8)+8;k++)c+=S[0x6b3ca4+k*14+1]==r[1];if(c!=1||r[1]<1||r[1]>8)bad++,printf("相對名次重複\n");}
        int ut=x->st[x->u];for(int t=0;t<30;t++){int R1=rnk(x,t,q3);if(x->cnt&1){if(R1<=7&&!seen[t]&&d<last30(S,0))bad++,printf("前段 隊%d 名次%d 不在\n",t,R1);}else if(R1>8&&!seen[t]&&d<last30(S,0))bad++,printf("後段 隊%d 名次%d 不在\n",t,R1);}
        men30();chk(S,"離開");if(memcmp(w0,x->wh,30)&&0)bad++;if(x->page||x->rv)bad++;}}}
  chk(S,"季末");dump(S,x);
  // 季後賽：從例行賽結束隔天逐日打
  int last=last30(S,0);if(getenv("V"))info(S);int cnt[2][5]={{0}};
  for(int d=last+1;d<366;d++){TODAY(S)=d;
    for(int k=1;k<17;k++){int gi=DAY(S,d)[k];if(gi>=2500||!(G[gi].f&0x3c0)||G[gi].f&1)continue;struct G*g=&G[gi];int l=g->f&0x140?0:1;u8*c=CS(S,l);
      if(!g->h||g->h>16||!g->a||g->a>16||g->h==g->a){bad++;printf("第%d天 季後賽對戰 %d-%d\n",d,g->h,g->a);continue;}
      if((x->st[g->h]<15)!=(l==x->al)){bad++;printf("聯盟錯\n");}
      int st=x->ph[l];cnt[l][st]++;if(getenv("V"))printf("第%d天 %s 階段%d 主%d(%d) 客%d(%d)\n",d-last,l==x->al?"美":"國",st,x->st[g->h],g->h,x->st[g->a],g->a);
      g->p[0]=rand()%9;do g->p[1]=rand()%9;while(g->p[1]==g->p[0]);g->f|=1;wr30(S,g);cs30(S,l);
      if(rand()%4==0){rec30();men30();chk(S,"季後賽紀錄室");}}
    void*q[2]={0,S};TODAY(S)=d+1;daily30(q,0);if(getenv("V")&&x->ph[0]!=9){static int pp;int z=x->ph[0]*10+x->ph[1];if(z!=pp){pp=z;info(S);}}}
  for(int l=0;l<2;l++){u8*sd=x->sd[l];int A=l==x->al?0:15,dd=0,q3[3];for(int i=0;i<3;i++)dd|=1<<dv(sd[i]);if(dd!=7)bad++,printf("分區冠軍錯\n");
    for(int i=0;i<3;i++){for(int t=A;t<A+15;t++)if(dv(t)==dv(sd[i])&&rnk(x,t,q3)<rnk(x,sd[i],q3))bad++,printf("分區第一錯\n");}
    for(int t=A;t<A+15;t++){int in=0;for(int i=0;i<6;i++)in|=sd[i]==t;if(!in&&rnk(x,t,q3)<rnk(x,sd[5],q3))bad++,printf("外卡錯\n");}
    if(x->ph[l]!=4||!champ[l])bad++,printf("聯盟%d 沒打完 階段%d\n",l,x->ph[l]);
    int ut=x->st[x->u];for(int i=0;i<6;i++)if(sd[i]==ut&&i>1&&x->fe[l][0][0]!=ut&&x->fe[l][0][1]!=ut)bad++,printf("使用者的外卡賽沒打\n");
    u8*o[5]={x->fe[l][0],x->ot[l][0],x->fe[l][1],x->ot[l][1],x->fe[l][2]};int nn[5]={2,2,3,3,4};for(int i=0;i<5;i++){int w=o[i][2]>o[i][3]?o[i][2]:o[i][3],z=o[i][2]+o[i][3]-w;if(w!=nn[i]||z>=w)bad++,printf("系列賽%d 比數 %d-%d\n",i,o[i][2],o[i][3]);}
    if(cnt[l][1]!=x->fe[l][0][2]+x->fe[l][0][3]||cnt[l][2]!=x->fe[l][1][2]+x->fe[l][1][3]||cnt[l][3]!=x->fe[l][2][2]+x->fe[l][2][3])bad++,printf("場數不符\n");}

  int q[3];for(int i=0;i<30;i++){rnk(x,i,q);if(q[0]!=W[i]||q[1]!=L[i])bad++,printf("隊%d 戰績 %d-%d 應 %d-%d\n",i,q[0],q[1],W[i],L[i]);
    int r=1,b=i<15?0:15;for(int j=b;j<b+15;j++)if(W[j]>W[i]||(W[j]==W[i]&&j<i))r++;int z=rnk(x,i,q);if(z!=r)bad++,printf("名次 %d 應 %d\n",z,r);
    if(r<=1&&x->wh[i]>=0x80)bad++,printf("季末前7 不在場 %d\n",i);}
  bad+=cbad;printf("[%d %d %d %d %d %d] ",mis[0],mis[1],mis[2],mis[3],mis[4],mis[5]);printf("使用者%d 場次%d 每日漏隊 %d 錯誤 %d\n",x->st[x->u],nd,cbad,bad);return bad!=0;}

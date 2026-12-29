#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "h.h"
static struct X*XX;struct X*X30(void){return XX;}
void*mcpy(void*a,const void*b,u64 n){return memcpy(a,b,n);}void*mset(void*a,int c,u64 n){return memset(a,c,n);}
u32 F_start(struct obj*o,int a){return 85;}
static int nrank;void orig_rank(void*o){}void rank_all(void*o,u8*S,int a,void*b){nrank++;void*q[2]={0,S};rank30(q);}
void orig_team(void*o,int w){}void orig_day(void*o){}static u8*TT,*SS;u8*SEASON(void){return SS;}u8*T_of(void){return TT;}
static u32 pid=100;static int slot;
void orig_fill(void*cc){u8**c=cc;u8*S=c[1],*sel=c[2];static int used[2000];slot=0;
  for(int l=0;l<2;l++)for(int i=0;i<8;i++){u32 r=*(u32*)(sel+4+l*32+i*4);if(r==0x127)continue;int s=++slot;u8*t=TEAM(S,s-1);if(*t)printf("槽不空!\n");
    t[0]=s;*(u32*)(t+4)=r;t[8]=6;t[0x122e]=r&31;LST(S,l)[i]=s;MAP(S)[s]=s-1;
    for(int k=0;k<29;k++){int q=0;while(*(u32*)(S+q*0x1278+0xc54))q++;*(u32*)(S+q*0x1278+0xc54)=++pid;S[q*0x1278]='A'+k;*(u32*)(S+q*0x1278+0x11c)=r;*(u32*)(t+0xc+k*12)=pid;}}
}
#include "all.h"
int bad;
void chk(u8*S,const char*w){struct X*x=XX;int seen[30]={0};
  for(int k=1;k<17;k++){int t=x->st[k];seen[t]++;if(TEAM(S,MAP(S)[k])[0]!=k||x->wh[t]!=k)bad++,printf("%s 槽%d 壞\n",w,k);
    for(int r=0;r<29;r++){u32 id=*(u32*)(TEAM(S,MAP(S)[k])+0xc+r*12);int f=0;for(int i=0;i<1100;i++)if(*(u32*)(S+i*0x1278+0xc54)==id)f=S[i*0x1278]=='A'+r;if(!f){bad++;printf("%s 球員名壞\n",w);break;}}}
  for(int j=0;j<14;j++){int t=x->xt[j];seen[t]++;if(x->wh[t]!=(0x80|j))bad++;
    for(int r=0;r<29;r++){u32 id=*(u32*)(x->ex[j].team+0xc+r*12);int f=0;for(int i=0;i<1100;i++)if(*(u32*)(S+i*0x1278+0xc54)==id)f=S[i*0x1278]==0xfe;if(!f){bad++;printf("%s 未藏\n",w);break;}}}
  for(int i=0;i<30;i++)if(seen[i]!=1)bad++,printf("%s 隊%d 出現%d\n",w,i,seen[i]);}
int main(int ac,char**av){
  int U=atoi(av[1]);srand(U+7);u8*S=calloc(1,0xef8420);TT=calloc(1,0x8aadf8);u8 sel[0xa0]={0};u8*c[5]={0,S,sel};SS=S;for(int i=0;i<16;i++)S[0x6b3ca4+i*14]=i+1;
  u32 all[30];for(int i=0;i<30;i++)all[i]=i<11?0xfb+i:0x112+i-11;for(int i=29;i;i--){int j=rand()%(i+1);u32 t=all[i];all[i]=all[j];all[j]=t;}
  for(int i=0;i<16;i++){*(u32*)(sel+4+i*4)=all[i];*(u32*)(sel+0x44+i*4)=0x4d;}
  int ul=rand()%2,ui=rand()%8;*(u32*)(sel+0x84)=ul;*(u32*)(sel+0x88)=ui;u32 ur=all[ul*8+ui];
  for(int d=0;d<366;d++)memset(DAY(S,d)+1,0xff,32);XX=0;fill30(c);XX=(void*)(TT+1100*0x1774);if(XX->magic!=MAGIC){printf("沒觸發\n");return 1;}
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
      struct G*r=pick30(S,g,0);if(!r)break;
      if(r->h>16||r->a>16||!r->h||!r->a){bad++;printf("第%d天 場 %ld 球隊不在場\n",d,r-G);break;}
      int th=x->st[r->h],ta=x->st[r->a];int q=r-G;if(x->gt[q][0]!=th||x->gt[q][1]!=ta)bad++;
      int hw=rand()%100<50+(ta-th)/2;W[hw?th:ta]++;L[hw?ta:th]++;
      int ph=0,pa=0;while(R[ph]!=r->h)ph++;while(R[pa]!=r->a)pa++;u8*m=R+0x1510+((r->f&16)?0x400:0);
      int k=!hw;m[ph*64+pa*4+k]++;m[pa*64+ph*4+(1-k)]++;r->f|=1;nd++;}
    if(x->page)bad++,printf("第%d天結束仍在第二組\n",d);
    void*q[2]={0,S};TODAY(S)=d+1;team30(q,1);day30(q);
    if(rand()%3==0){static u8 s0[0x7a980+0x1d10+16];memcpy(s0,TEAM(S,0),0x7a980);u8 w0[30];memcpy(w0,x->wh,30);int nv=1+rand()%3;
      for(int v=0;v<nv;v++){rec30();chk(S,"紀錄室");int seen[30]={0},q3[3];
        for(int i=0;i<16;i++){u8*r=S+0x6b3ca4+i*14;int t=x->st[r[0]],T=tru(r,r[1]);if(T!=rnk(x,t,q3))bad++,printf("名次顯示錯\n");seen[t]=1;
          int c=0;for(int k=i&8;k<(i&8)+8;k++)c+=S[0x6b3ca4+k*14+1]==r[1];if(c!=1||r[1]<1||r[1]>8)bad++,printf("相對名次重複\n");}
        int ut=x->st[x->u];for(int t=0;t<30;t++){int R1=rnk(x,t,q3);if(x->cnt&1){if(R1<=7&&!seen[t])bad++,printf("前段 隊%d 名次%d 不在\n",t,R1);}else if(R1>8&&!seen[t])bad++,printf("後段 隊%d 名次%d 不在\n",t,R1);}
        men30();chk(S,"離開");if(memcmp(w0,x->wh,30)&&0)bad++;if(x->page||x->rv)bad++;}}}
  chk(S,"季末");dump(S,x);
  int q[3];for(int i=0;i<30;i++){rnk(x,i,q);if(q[0]!=W[i]||q[1]!=L[i])bad++,printf("隊%d 戰績 %d-%d 應 %d-%d\n",i,q[0],q[1],W[i],L[i]);
    int r=1,b=i<15?0:15;for(int j=b;j<b+15;j++)if(W[j]>W[i]||(W[j]==W[i]&&j<i))r++;int z=rnk(x,i,q);if(z!=r)bad++,printf("名次 %d 應 %d\n",z,r);
    if(r<=7&&x->wh[i]>=0x80)bad++,printf("季末前7 不在場 %d\n",i);}
  printf("使用者%d 場次%d 錯誤 %d\n",x->st[x->u],nd,bad);return bad!=0;}

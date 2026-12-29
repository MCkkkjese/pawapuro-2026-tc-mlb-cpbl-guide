#include "h.h"
void gen30(struct obj*o,struct X*x){
  u8*S=o->S;struct G*G=GM(S);u8 last[30][30],P[30];signed char bal[30];int s=F_start(o,1)&0xffff,g=0;
  mset(last,2,900);mset(bal,0,30);mset(x->g0,0xff,sizeof x->g0);mset(x->gt,0xff,sizeof x->gt);mset(x->m,0,sizeof x->m);
  for(int d=0;d<221;d++)if(s+d<366)*DAY(S,s+d)|=1;
  mset(CS(S,0),0,0x58);mset(x->ph,0,(u8*)(x+1)-x->ph);
  int ut=x->st[x->u],r=0;
  for(int t=0;t<54;t++){if(t==33)continue;
    int off=(t>>1)*7+(t&1)*4;
    pairs(r,ut,P);
    for(int i=0;i<15;i++){int a=P[i*2],b=P[i*2+1],z=last[a][b];int v=bal[a]-bal[b],sw=v>1?1:v<-1?0:z<2?z:v?v>0:i+r&1;
      // last[a][b]=1：上次 a 主場
      if(sw){int c=a;a=b;b=c;P[i*2]=a;P[i*2+1]=b;}
      last[a][b]=1;last[b][a]=0;bal[a]++;bal[b]--;}
    int ne=(t==20||t==28||t==40)?4:3;
    for(int e=0;e<ne;e++){int d=s+off+e;x->g0[d]=g;
      for(int i=0;i<15;i++){int h=P[i*2],a=P[i*2+1],w=x->wh[h];struct G*q=&G[g];
        mset(q,0,24);q->f=(h<15)==(a<15)?8:16;x->gt[g][0]=h;x->gt[g][1]=a;
        int pk=(w<0x80?TEAM(S,MAP(S)[w]):x->ex[w&15].team)[0x122e];q->park=pk>0x2c?0xd:pk;q->night=e==2?t&1:1;
        DAY(S,d)[1+i]=g++;}}
    r++;}
  for(int d=116;d<220;d++){
    unsigned f=0;int two=0;
    if(d<118)f=0x20;else if(d>=190&&d<193)f=0x40,two=1;else if(d>=194&&d<199)f=0x100,two=1;
    else if(d>=211&&d!=213&&d!=217)f=0x400;
    if(!f)continue;
    for(int e=0;e<=two;e++){struct G*q=&G[g];mset(q,0,24);q->f=f<<e;if(f==0x20){q->h=17+(d&1);q->a=18-(d&1);q->park=G[0].park;}else q->park=0x2e;
      q->night=1;DAY(S,s+d)[1+e*3]=g++;}
  }
  load(S,x);
}

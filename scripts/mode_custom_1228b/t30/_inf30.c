#include "h.h"
// 主選單資訊欄：第 i 行。例行賽＝自己分區五隊＋外卡前三；季後賽＝本聯盟對戰表
static u8*cat(u8*d,const u8*s){while(*s)*d++=*s++;*d=0;return d;}
static u8*num(u8*d,int v){if(v>99)*d++=48+v/100;if(v>9)*d++=48+v/10%10;*d++=48+v%10;*d=0;return d;}
static u8*nm(u8*d,int t){extern int T2R(int);return cat(d,NAME(T2R(t)));}
extern const u8*TX(int);
static u8*row(u8*d,struct X*x,int n,int t,int tw,int tl){int q[3];rnk(x,t,q);d=num(d,n);*d++=' ';d=nm(d,t);*d++=' ';d=num(d,q[0]);*d++='-';d=num(d,q[1]);*d++=' ';
  int g=tw-tl-q[0]+q[1];if(!g)return cat(d,TX(9));if(g<0){*d++='+';g=-g;}d=num(d,g>>1);if(g&1){*d++='.';*d++='5';}*d=0;return d;}
void inf30(u8*d,int i){struct X*x=X30();u8*S=SEASON();if(!x)return;*d=0;int ut=x->st[x->u],A=ut<15?0:15,l=A==0?x->al:!x->al,q[3];
  int p=x->ph[l];
  if(p==0||p==9){u8 o[16],D[6],W[13];int n=0,m=0,lead=0;for(int t=A;t<A+15;t++)o[rnk(x,t,q)]=t;
    for(int r=1;r<16;r++){int t=o[r],e=dv(t);if(e==dv(ut))D[n++]=t;if(!(lead>>e&1))lead|=1<<e;else W[m++]=t;}
    if(i==0){d=cat(d,TX(A?1:0));cat(d,TX(2+dv(ut)));return;}
    if(i<6){rnk(x,D[0],q);row(d,x,i,D[i-1],q[0],q[1]);return;}
    if(i==6){cat(d,TX(5));return;}
    rnk(x,W[2],q);row(d,x,i-6,W[i-7],q[0],q[1]);return;}
  // 對戰表：自己聯盟在上、另一聯盟在下；世界大賽另列
  int L=l,k;if(p>3){if(i==0){cat(d,TX(10));return;}
      if(i==1){int a=0,b=0,A0=0,B0=0;struct G*g=GM(S);for(int j=2400;j<2500;j++)if(g[j].f&0x400&&g[j].h){if(!A0){A0=g[j].h;B0=g[j].a;}if(g[j].f&1&&g[j].p[0]!=g[j].p[1]){if((g[j].p[0]>g[j].p[1])==(g[j].h==A0))a++;else b++;}}
        if(A0){d=nm(d,x->st[A0]);*d++=' ';d=num(d,a);*d++='-';d=num(d,b);*d++=' ';nm(d,x->st[B0]);}return;}
      i-=2;p=3;}
  {int w=p==3?2:3;if(i>=2*w)return;if(i>=w){L=!l;i-=w;}k=i;
    if(!k){d=cat(d,TX(AT(x,L)?1:0));cat(d,TX(5+p));return;}
    k--;int q0=x->ph[L];u8*o=(k?x->ot:x->fe)[L][p-1];if(q0<p||q0==9)return;
    int a=o[0],b=o[1],m=o[2],n=o[3];
    if(q0==p&&!k){u8*c=CS(S,L);int f=p==1?3:12,e=p==1?12:33;a=p==1?c[1]:c[0];b=p==1?c[2]:F_s1(c)==1?c[2]:c[1];a=x->st[a];b=x->st[b];m=n=0;
      for(int j=f;j<e;j+=3)if(c[j]&2){m+=c[j+1]>c[j+2];n+=c[j+1]<c[j+2];}}
    if(q0==p&&k){int h=x->hf[L];u8*s=x->sd[L],*y=x->ot[L][0];if(p==2){a=s[!h];b=y[2]>y[3]?y[0]:y[1];}d=nm(d,a);d=cat(d,TX(9));nm(d,b);return;}
    d=nm(d,a);*d++=' ';d=num(d,m);*d++='-';d=num(d,n);*d++=' ';nm(d,b);}}

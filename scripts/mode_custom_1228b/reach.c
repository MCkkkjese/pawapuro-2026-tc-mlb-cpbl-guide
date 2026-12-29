#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned u;typedef long long L;
u*W;int n;unsigned char*R;int*Q;int qn;int*S;int ns;
static void push(L a){if(a>=0&&a<n&&!R[a]){R[a]=1;Q[qn++]=a;}}
int fn(int a){int l=0,h=ns;while(l<h){int m=(l+h)/2;if(S[m]<=a)l=m+1;else h=m;}return l-1;}
int main(int c,char**v){ // img size, text words, starts
 FILE*f=fopen(v[1],"rb");fseek(f,0,2);L sz=ftell(f);rewind(f);W=malloc(sz+8);fread(W,1,sz,f);n=atoi(v[2]);
 f=fopen(v[3],"rb");fseek(f,0,2);ns=ftell(f)/4;rewind(f);S=malloc(ns*4);fread(S,4,ns,f);
 R=calloc(n,1);Q=malloc(4L*n);char*F=calloc(ns,1);
 for(L k=n/2;k<sz/8;k++){unsigned long long x=((unsigned long long*)W)[k];if(!(x&3)&&x>=0x100&&x<4LL*n)push(x/4);} // 資料指標
 L data=qn;push(0);
 while(qn){int a=Q[--qn];
  for(;;){u i=W[a];int stop=0;L t=-1;
   if((i>>26)==5||(i>>26)==0x25){L m=i&0x3ffffff;if(m>>25)m-=1<<26;t=a+m;stop=(i>>26)==5;}
   else if((i&0xff000010)==0x54000000||(i&0x7e000000)==0x34000000){L m=(i>>5)&0x7ffff;if(m>>18)m-=1<<19;t=a+m;}
   else if((i&0x7e000000)==0x36000000){L m=(i>>5)&0x3fff;if(m>>13)m-=1<<14;t=a+m;}
   else if((i&0xfffffc1f)==0xd65f0000)stop=1;
   else if((i&0xfffffc1f)==0xd61f0000){stop=1;int k=fn(a);if(k>=0&&!F[k]){F[k]=1;int e=k+1<ns?S[k+1]:n;for(int b=S[k];b<e;b++)push(b);}}
   else if((i&0x9f000000)==0x10000000){L m=(((i>>5)&0x7ffff)<<2)|((i>>29)&3);if(m>>20)m-=1<<21;if(!(m&3))push(a+m/4);}
   else if((i&0x9f000000)==0x90000000){L m=(((i>>5)&0x7ffff)<<2)|((i>>29)&3);if(m>>20)m-=1<<21;L pg=((4LL*a)>>12)+m;u d=i&31;
     for(int j=1;j<12&&a+j<n;j++){u q=W[a+j];if((q&0xffc00000)==0x91000000&&((q>>5)&31)==d){L z=(pg<<12)+((q>>10)&0xfff);if(!(z&3))push(z/4);}}}
   if(t>=0&&t<n)push(t);else if((i>>26)==5){stop=0;int k=fn(a);if(k>=0&&!F[k]){F[k]=1;int e=k+1<ns?S[k+1]:n;for(int b=S[k];b<e;b++)push(b);}}
   if(stop||a+1>=n)break;a++;if(R[a])break;R[a]=1;}
 }
 L rc=0;for(int a=0;a<n;a++)rc+=R[a];fprintf(stderr,"%lld roots %lld / %d\n",data,rc,n);
 fwrite(R,1,n,stdout);}

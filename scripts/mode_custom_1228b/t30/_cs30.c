#include "h.h"
// 大聯盟季後賽：外卡系列賽 3 戰 2 勝 → 分區系列賽 5 戰 3 勝 → 聯盟冠軍賽 7 戰 4 勝。
// 原版每聯盟只有一條對戰線（1 對 2/3 勝者），這裡讓它跑「使用者所在的半邊」，另一半依勝率抽籤，冠軍賽再合起來。
void cs30(u8*S,int l){struct X*x=X30();
  if(!x){cs6(S,l);return;}
  if(x->page||l>1)return;u8*c=CS(S,l);
  if(x->ph[l]==0){if(TODAY(S)<=last30(S,l))return;if(c[0]){x->ph[l]=9;}}
  int A=AT(x,l),p=x->ph[l];u8*sd=x->sd[l];
  if(p==0){
    seed(x,A,sd);int ut=x->st[x->u],k=0;for(int i=0;i<6;i++)if(sd[i]==ut)k=i;
    int h=x->hf[l]=k==1||k==2||k==5;
    mset(c,0,0x22);c[0]=x->wh[sd[h]];c[1]=x->wh[sd[h?2:3]];c[2]=x->wh[sd[h?5:4]];c[3]=c[6]=c[9]=1;
    sim(S,x,sd[h?3:2],sd[h?4:5],3,x->ot[l][0]);sch(S,l,0,3);x->ph[l]=1;EVT(0x80000);return;}
  if(p==1){int r=F_s1(c);if(r>1)return;
    u8*o=x->fe[l][0];o[0]=x->st[c[1]];o[1]=x->st[c[2]];o[2]=o[3]=0;for(int i=3;i<12;i+=3)if(c[i]&2){o[2]+=c[i+1]>c[i+2];o[3]+=c[i+1]<c[i+2];}
    orig_cs(S,l);for(int i=0;i<7;i++){c[12+i*3]=i<5;c[13+i*3]=c[14+i*3]=0;}
    c[0x21]=5<<2;sch(S,l,1,5);x->ph[l]=2;return;}
  if(p==2||p==3){int r=F_s2(c);if(r>1)return;
    int w=r==0?c[0]:F_s1(c)==1?c[2]:c[1],z=r?c[0]:F_s1(c)==1?c[2]:c[1];
    u8*o=x->fe[l][p-1];o[0]=x->st[w];o[1]=x->st[z];o[2]=o[3]=0;for(int i=12;i<33;i+=3)if(c[i]&2){int v=c[i+1]>c[i+2];if(r)v=c[i+1]<c[i+2];if(v)o[2]++;else o[3]++;}
    if(p==3){x->ph[l]=4;orig_cs(S,l);return;}
    int h=x->hf[l];u8*q=x->ot[l][0];int b=sim(S,x,sd[!h],q[2]>q[3]?q[0]:q[1],5,x->ot[l][1]);
    int a=x->st[w],i=0,j=0;while(sd[i]!=a)i++;while(sd[j]!=b)j++;if(i>j){int t=a;a=b;b=t;}
    mset(c,0,0x22);c[0]=x->wh[a];c[1]=x->wh[b];c[2]=z;c[3]=c[6]=3;c[4]=c[7]=1;for(int k=12;k<33;k+=3)c[k]=1;
    c[0x21]=7<<2;sch(S,l,2,7);x->ph[l]=3;return;}
  orig_cs(S,l);}

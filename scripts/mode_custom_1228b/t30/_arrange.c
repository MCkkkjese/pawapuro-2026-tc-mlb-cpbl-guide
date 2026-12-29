#include "h.h"
void arrange(u8*S,struct X*x){
  u8 w[30];int d=TODAY(S),n=-1;for(int i=0;i<30;i++){w[i]=0;BAR;}
  for(;d<366;d++){int g=x->g0[d];if(g<2500&&!(GM(S)[g].f&1)){n=g;break;}}
  dump(S,x);
  if(n>=0&&x->rv){int q[3],ut=x->st[x->u],ur=rnk(x,ut,q);for(int t=0;t<30;t++){int r=rnk(x,t,q),m=(t<15)==(ut<15)&&ur>8?7:8;w[t]=r<=m||t==ut;}}
  else if(n>=0){for(int i=0;i<8;i++)w[x->gt[n+i][0]]=w[x->gt[n+i][1]]=1;}
  else{int q[3],ut=x->st[x->u];w[ut]=1;   // 季後賽種子 6 隊＋戰績補滿 8 隊（一定含使用者）
    for(int A=0;A<30;A+=15){u8 s[6];int c=(ut<15)==!A;seed(x,A,s);for(int i=0;i<6;i++)if(!w[s[i]]){w[s[i]]=1;c++;}
      for(int r=1;r<16&&c<8;r++)for(int t=A;t<A+15;t++)if(!w[t]&&rnk(x,t,q)==r){w[t]=1;c++;break;}}}
  for(int k=1;k<17;k++){int t=x->st[k];if(w[t])continue;
    for(int j=0;j<14;j++){int o=x->xt[j];if(w[o]&&(o<15)==(t<15)){swap1(S,x,k,j);break;}}}
  load(S,x);stub(S,x);
}

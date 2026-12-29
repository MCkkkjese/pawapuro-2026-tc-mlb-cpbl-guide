// 選秀真實新秀：名冊前 n 筆是真人（依排名），照守位配額挑還沒用過的
extern int lgk(void);extern u8*DFN(int);
#define HD(g) (DFN(0)+(g==2?4800:2400)*268)
int proI(u8*t,int*q,int ty,int ro){
  int g=lgk(),o=*q;if(!g)return o;
  u8*H=HD(g),*N=DFN(0),*S=*(u8**)(t+8);int n=H[g];H+=1072+(g==2?0:256*536)+524;
  for(int j=0;j<n;j++){u8*V=H+j*536;u64 a=*(u64*)(N+j*268),b=*(u64*)(N+j*268+8);
    if(V[0]!=ty||V[1]!=(ro>0))continue;
    for(int*p=(int*)(t+0x11ea0);p<q;p++)if(*p==j)goto nx;
    for(u8*e=S;e<S+1363*0x1278;e+=0x1278)if(*(u64*)e==a&&*(u64*)(e+8)==b)goto nx;
    return *q=j;nx:;}
  if(o<n)*q=o=2399-o;return o;}

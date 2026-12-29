typedef unsigned char u8;typedef unsigned short u16;typedef unsigned u32;typedef unsigned long u64;
struct rec{u32 f;u8 h,a,p[10];u8 night,park;u8 q[6];};
struct obj{void*v;u8*S;void*p;int year;};
extern u32 F_start(struct obj*,int);
extern void F_rec(struct obj*,struct rec*,int h,int a,int k,int month,int day,int z);
void season(struct obj*o){
  u8*S=o->S;u8*id=S+0x69fe6a;u16*day=(u16*)(S+0x69ff1a);struct rec*G=(struct rec*)(S+0x6a2fb8);
  int n[2],R[2],need[2],done[2]={0,0};
  for(int l=0;l<2;l++){int c=0;while(c<8&&id[l*10+c])c++;n[l]=c;}
  int s=F_start(o,1)&0xffff,g=0;
  for(int d=0;d<221;d++)if(s+d<366)day[(s+d)*17]|=1;
  int lo=n[0]>n[1],a=n[lo],b=n[!lo],cp=a==3&&b==3,m=cp?8:b<5?2:1,il=a?b*m:0,st=cp||b-a>2?2:1,s0=cp?4:16,av=53-il;
  for(int l=0;l<2;l++){int N=(n[l]+1)&~1;R[l]=N-1;if(n[l]<2){need[l]=0;continue;}
    int c=av/R[l],k=(144-(il?n[!l]*m*3:0))/(3*(n[l]-1));if(k<c)c=k;need[l]=cp?24:c*R[l];}
  int j=0,q=0;
  for(int t=0;t<54;t++){
    int off=(t>>1)*7+(t&1)*4;
if(t==33)continue;
    int isil=q<il&&t>=s0&&!((t-s0)%st);
    for(int i=0;i<16;i++){
      int h=0,w=0,sl=i,f=8;
      if(isil){
        if(i<a){int y=(i+q)%b;h=id[lo*10+i];w=id[(!lo)*10+y];f=cp?8:16;if((i+y+q/b)&1){int x=h;h=w;w=x;}}
      }else if(i<8){
        int l=i>>2,k=i&3;
        if(done[l]<need[l]&&done[l]*av<=j*need[l]){
          int r=done[l]%R[l],c=done[l]/R[l],x,y,fl=c&1;
          if(!k){x=R[l];y=r;fl^=r&1;}else{x=(r+k)%R[l];y=(r-k+R[l])%R[l];fl^=k&1;}
          if(k<=R[l]>>1&&x<n[l]&&y<n[l]){h=id[l*10+(fl?x:y)];w=id[l*10+(fl?y:x)];}
        }
      }
      if(h&&w)for(int e=0;e<3;e++){int d=s+off+e;F_rec(o,&G[g],h,w,e,d>180&&d<243?7:5,e?!(t&1):0,0);G[g].f=f;*(u16*)&G[g].q=0;day[d*17+1+sl]=g++;}
    }
    if(isil)q++;else{for(int l=0;l<2;l++)if(done[l]<need[l]&&done[l]*av<=j*need[l])done[l]++;j++;}
  }
  // 明星賽、CS、日本系列（對戰者由遊戲自己之後填入）
  for(int d=116;d<220;d++){
    unsigned f=0;int two=0;
    if(d<118)f=0x20;else if(d>=197&&d<200)f=0x40,two=1;else if(d>=201&&d<207)f=0x100,two=1;
    else if(d>=211&&d!=213&&d!=217)f=0x400;
    if(!f)continue;
    for(int e=0;e<=two;e++){struct rec*r=&G[g];r->f=f<<e;if(f==0x20){r->h=17+(d&1);r->a=18-(d&1);r->park=G[0].park;}else{r->h=r->a=0;r->park=0x2e;}
      r->night=1;day[(s+d)*17+1+e*3]=g++;}
  }
}

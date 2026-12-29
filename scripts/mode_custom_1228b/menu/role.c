typedef unsigned char u8;typedef unsigned u32;typedef unsigned long u64;typedef unsigned short __attribute__((aligned(1))) h16;
#define SET(x,y) *(h16*)(e+7)=(x)|(y)<<8
// 投手分工：依球員資料的定位（先發／中繼／終結）排，不照名單順序
void role(u8*S,u8*t){
  u8*E[40];int K[40],B[40],n=0;
  for(int k=0;k<70&&n<40;k++){u8*e=t+0xc+k*12;u32 id=*(u32*)e;if(!id)continue;
    for(int i=0;i<1363;i++){u8*p=S+i*0x1278;if(*(u32*)(p+0xc54)!=id)continue;
      if(*(u64*)(p+0x12c)>>60==1){u32 v;__builtin_memcpy(&v,p+0x137,4);
        int st=(v>>22)&127,q=((v>>15)&127)+((v>>7)&255)/2;
        E[n]=e;B[n]=(v&8?1:0)|(v&0x40?2:0);K[n]=q+(v&8?1000+st:0);if(e[4]==2){SET(v&8?1:2,v&8?5:0xb);}else n++;}
      break;}}
  int s=0;for(int i=0;i<n;i++)s+=B[i]&1;
  {for(int c=5-s;c>0;c--){int b=-1;for(int i=0;i<n;i++)if(!(B[i]&3)&&(b<0||K[i]>K[b]))b=i;if(b<0)break;B[b]|=1;K[b]+=1000;}}
  // 依強弱排
  for(int i=1;i<n;i++)for(int j=i;j&&K[j]>K[j-1];j--){int a=K[j];K[j]=K[j-1];K[j-1]=a;a=B[j];B[j]=B[j-1];B[j-1]=a;u8*e=E[j];E[j]=E[j-1];E[j-1]=e;}
  int c=-1,f=0;for(int i=n;i--;)if(!(B[i]&1)&&B[i]>=f){f=B[i];c=i;}
  u32*w=(u32*)(t+0x1608);w[5]=0;int a=0,r=0;for(int i=0;i<n;i++){u8*e=E[i];
    if(i==c){SET(4,6);}
    else if((B[i]&1)&&a<6){SET(1,a?2:3);w[a++]=*(u32*)e;}
    else{SET(2,r<6?8+r/2:0xb);r++;}}
}

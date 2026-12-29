typedef unsigned char u8;typedef unsigned u32;typedef unsigned long u64;
extern u8*LG(int); // 0 主程式基址 1 清單 2 可寫區
extern u8*orig(void*);
static u8*conv(u8*d,const u8*s,u8*t,u8*nm,int k){
      while(*s){int x=-1,n=0;
        if(s[0]==0xe5&&s[1]==0xa4&&s[2]==0xaa&&s[3]==0xe5&&s[4]==0xb9){x=0;n=9;if(s[9]==0xe8&&s[10]==0x81)n=15;}
        else if(s[0]==0xe4&&s[1]==0xb8&&s[2]==0xad&&s[3]==0xe5&&s[4]==0xa4&&s[5]==0xae&&s[6]==0xe8){x=1;n=12;}
        else if(s[3]==0xe8&&s[4]==0x81&&s[5]==0xaf){if(s[0]==0xe6&&s[1]==0xb4&&s[2]==0x8b){x=2;n=6;}else if(s[0]==0xe5&&s[1]==0xa4&&s[2]==0xae){x=3;n=6;}}
        else if(s[0]==0xe6&&s[1]==0xbe&&s[2]==0xa4&&s[3]==0xe6&&s[4]==0x9d){x=4;n=9;}
        else if(s[0]==0xe9&&s[1]==0x95&&s[2]==0xb7&&s[3]==0xe5&&s[4]==0xb6&&s[5]==0x8b){x=5;n=9;}
        if(x>=0&&k>1){const u8*z=t+*(unsigned short*)(nm+x*2);while(*z)*d++=*z++;s+=n;}else *d++=*s++;}
      *d++=0;return d;}
static inline int mode(u8*b){u8*g=*(u8**)(b+0xc5340f8);if(!g)return 0;u8*S=*(u8**)g;if(!S)return 0;int n=0,p=0,m=0,c=0;
  for(int l=0;l<2;l++)for(int i=0;i<8;i++){u8 s=S[0x69fe6a+l*10+i];if(!s)break;if(s>16)return 0;u32 t=*(u32*)(S+0x6254e8+(s-1)*0x7a98+4);
    n++;if(t<12)p++;else if(t>=0xf5&&t<=0xfa)c++;else if((t>=0xfb&&t<=0x105)||(t>=0x112&&t<=0x124))m++;__asm__("");}
  return !n||p==n?1:m==n?2:c==n?3:4;}
u8*tick(void*r){u8*b=LG(0),*w=LG(2);int k=mode(b);if(!k)k=*w;if(!k)k=1;   // 比賽中讀不到季賽資料：保持原聯盟；回主選單（alt.c 記號 0x4c470000）才重設
  if(*(u32*)w!=(u32)(0x4c470000|k)){*(u32*)w=0x4c470000|k;
    u8*t=LG(1),*nm=t+(k-1)*8*2;u32*e=(u32*)(t+128);u8*d=w+16;
    while(*e){const u8*s=b+(*e++&0x7fffffff);u8*o=d;
      d=conv(d,s,t,nm,k);
      while(*e&&!(*e>>31)){*(u8**)(b+*e++)=o;}
    }
    for(u32*f=(u32*)LG(3);*f;f+=2)conv(w+f[1],b+f[0],t,nm,k);
    {u8*q=LG(4);for(unsigned short*p=(unsigned short*)q;*p;p+=5)if(p[k])*(u8**)(b+0x592af00+*p*8u)=q+p[k];}}  // 各聯盟自己的說明文字
  return orig(r);}

typedef unsigned char u8;typedef unsigned short u16;typedef unsigned u32;
// 依實際賽程算每對球隊的剩餘場數。S=季賽資料
void rem(u8*S){
  u8*T=S+0x6b3e64;u8*D=S+0x69ff1a;u8*G=S+0x6a2fb8;int seen=0;
  for(int d=0;d<366;d++)for(int k=0;k<8;k++){
    u16 q=*(u16*)(D+d*34+2+k*2);if(q>=2500)continue;
    u32*g=(u32*)(G+q*24);u32 f=*g;u8 h=((u8*)g)[4],a=((u8*)g)[5];
    if(!(f&0x18)||!h||!a)continue;
    if(!seen){seen=1;for(int i=0;i<512;i++){T[0x1513+i*4]=0;__asm__("");}}
    if(f&1)continue;
    int x=16,y=16;for(int i=0;i<16;i++){if(T[i]==h)x=i;if(T[i]==a)y=i;__asm__("");}
    if((x|y)>15)continue;
    u8*M=T+((f&16)?0x1913:0x1513);M[x*64+y*4]++;M[y*64+x*4]++;
  }
}

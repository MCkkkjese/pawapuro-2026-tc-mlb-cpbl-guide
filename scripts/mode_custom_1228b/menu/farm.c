typedef unsigned char u8;typedef unsigned u32;
extern u32 orig(void*,u32);extern u8*rec(u32,u32);extern void add(void*,u32,u8*,u32,u32);extern u8*LG(int);extern void*mcpy(void*,const void*,unsigned long);
extern void role(u8*,u8*);extern u32 wipe(u8*,u8*,u32);
u32 farm(u8**x,u32 id){
  u32 k=orig(x,id);u8*S=x[1];
  if(!((id>=0xf5&&id<=0x105)||(id>=0x112&&id<=0x124)))return k;
    u8 m=S[0xef840c+(k&0xff)];if(m>15)return k;
  u8*t=S+0x6254e8+m*0x7a98;
  u8*p=rec(0xf5,0);if(!p)return k;
  p+=(1080-(*(u32*)(p+0x114)&0xfff))*524;
  u32 u=*(u32*)(LG(0)+id*4),n=0,cap=*(u32*)LG(1)==0x30303330?11:28,used=wipe(S,t,id),s=0;cap+=used&255;used>>=8;
  u8 b[524];
  for(u32 i=0;i<FARMN&&n<cap&&used<1226;i++,p+=524){
    if(*(u32*)(p+0x10c)!=61000+i)break;
    if(*(unsigned short*)(p+0x11a)!=u)continue;
    while(s<70&&*(u32*)(t+0xc+s*12))s++;
    if(s>=70)break;
    mcpy(b,p,524);add(x,k,b,s,0);n++;used++;
  }
  role(S,t);
  return k;}

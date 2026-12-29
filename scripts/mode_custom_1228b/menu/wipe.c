typedef unsigned char u8;typedef unsigned u32;extern void*mcpy(void*,const void*,unsigned long);
// 大聯盟隊裡姓名是中日文的（原版虛構角色）整筆清掉，空位由二軍球員補上；回傳清掉幾人＋總人數×256
u32 wipe(u8*S,u8*t,u32 id){u32 n=0;
  for(u8*e=S;e<S+1362*0x1278;e+=0x1278){u32 q=*(u32*)(e+0xc54);if(!q)continue;n+=256;if(id<=0xfa||e[0xa8]<=0xe2)continue;
    for(u32*r=(u32*)(t+0xc);r<(u32*)(t+0xc)+210;r+=3)if(*r==q){*r=0;r[1]=0;r[2]=0;mcpy(e,S+1362*0x1278,0x1278);n++;break;}}
  return n;}

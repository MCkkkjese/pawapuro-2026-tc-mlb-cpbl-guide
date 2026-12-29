typedef unsigned char u8;typedef unsigned u32;
extern const u32*AN(void); // 目前球場的休息室座標（遊戲載入球場時填）
extern const u32*TA(void); // 44 座球場的座標表，每筆 6 個值
extern int alt(void*o,const u8*n,void*a,void*b,void*c,void*d,void*e,const u8**out);
extern int orig(void*o,const u8*n,void*a,void*b,void*c,void*d,void*e,const u8**out);
// 演出檔 DI*.CHK：字首加上 '0'+球場編號的版本存在就用它（只有大聯盟球場有做）
int scene(void*o,const u8*s,void*a,void*b,void*c,void*d,void*e,const u8**out){
  if(s[0]=='D'&&s[1]=='I'){const u32*g=AN(),*t=TA();
    for(int i=0;i<44;i++,t+=6)if(t[0]==g[0]&&t[2]==g[2]&&t[3]==g[3]&&t[5]==g[5]){
      u8 q[40];q[0]='0'+i;for(int j=0;j<38&&(q[j+1]=s[j]);j++)__asm__("");q[39]=0;
      *out=(const u8*)1;if(orig(o,q,a,b,c,d,e,out)&1)return 1;*out=0;break;}}
  return alt(o,s,a,b,c,d,e,out);}

typedef unsigned char u8;typedef unsigned u32;
extern u8*AD(void); // 模式字組
extern int orig(void*o,const u8*n,void*a,void*b,void*c,void*d,void*e,const u8**out);
int alt(void*o,const u8*s,void*a,void*b,void*c,void*d,void*e,const u8**out){
  if((s[0]=='T'&&s[1]=='E')||(s[0]=='G'&&s[2]=='D'&&s[4]=='T')||(s[0]=='P'&&s[1]=='E')||(s[0]=='D'&&s[1]=='2')||(s[0]=='R'&&s[1]=='E')){   // PEN_、D2D_、REC_
    u32 k=*(u32*)AD();
    if(k-0x4c470002<3){u8 q[40];q[0]=k==0x4c470002?'M':k==0x4c470003?'C':'F';for(int i=0;i<38&&(q[i+1]=s[i]);i++)__asm__("");q[39]=0;
        *out=(const u8*)1;if(orig(o,q,a,b,c,d,e,out)&1)return 1;*out=0;}
  }
  return orig(o,s,a,b,c,d,e,out);}

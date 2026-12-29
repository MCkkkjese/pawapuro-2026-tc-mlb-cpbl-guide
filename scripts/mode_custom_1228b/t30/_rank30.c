#include "h.h"
void rank30(u8**o){struct X*x=X30();if(x&&x->page&&!x->rv)return;
  orig_rank(o);if(!x)return;
  u8*S=o[1],*R=S+0x6b3ca4;dump(S,x);int q[3];
  for(int t=0;t<30;t++)x->tr[t]=rnk(x,t,q);
  for(int i=0;i<16;i++){u8*r=R+i*14;int s=r[0],n=1;if(!s||s>16)continue;
    int me=x->tr[x->st[s]];for(int k=i&8;k<(i&8)+8;k++){int z=R[k*14];if(z&&z<17&&x->tr[x->st[z]]<me)n++;}
    r[1]=n;rnk(x,x->st[s],q);*(u16*)(r+6)=q[2];
    *(u16*)(r+8)=0xff;*(u16*)(r+10)=0xff;}
  // 列照名次排
  for(int l=0;l<16;l+=8)for(int n=0;n<7;n++)for(int i=l;i<l+7;i++){u8*a=R+i*14;if(a[14]&&(!a[0]||a[15]<a[1]))swp(a,a+14,14);}
}

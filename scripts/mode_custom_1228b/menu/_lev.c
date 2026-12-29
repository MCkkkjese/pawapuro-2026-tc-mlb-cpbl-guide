typedef unsigned char u8;typedef unsigned short u16;typedef unsigned u32;typedef unsigned long u64;
#define P(a,o) (*(u8**)((u8*)(a)+(o)))
#define W(a,o) (*(u32*)((u8*)(a)+(o)))
#define B(a,o) (*((u8*)(a)+(o)))
#define VT(a,o) (*(void**)(*(u8**)(a)+(o)))
#define SHOW(a,v) ((void(*)(void*,int))VT(a,0x10))(a,v)
#define TEXT(a,s) ((void(*)(void*,const u8*))VT(a,0x58))(a,s)
#define KID(a,k,i) ((u8*(*)(void*,int,int))VT(a,0x108))(a,k,i)
#define BX 516
#define BY 150
#define BD 170
#define PY 262
#define NY 921
extern u8*G(int);          // 0:手把 1:季賽全域 2:顯示環境 3:資料表 4:空閒表 5:決定鍵 6:返回鍵
extern u8*alloc(u32);
extern void task_del(u8*);extern void view_new(u8*);extern void sel_build(u8*,u8*,int);
extern void grid_new(u8*,u8*,int,void*,int,int,int);extern void grid_init(u8*);extern void grid_cell(u8*,int,int,void*);
extern void node1(u8*,u8*),node2(u8*,u8*);extern void pos(u8*,int,int);extern u8*tname(int,void*,int);extern void anim(u8*);
extern void snd(u32);extern u8*chk(u8*,const u8*,int),*win(void*,u8*,const u8*,int,void*,void*,int,int);extern int upd(u8*,int,u32,int);
// 資料表：0..29 球隊、32.. 字串位移
static inline const u8*STR(int i){u8*t=G(3);return t+*(u16*)(t+32+i*2);}
static u8*cat(u8*d,const u8*s){while(*s)*d++=*s++;*d=0;return d;}
static void lnk(u8*h,u8*c){u8*a=P(c,0x10),*b=P(c,0x18);P(b,0x10)=a;P(a,0x18)=b;P(c,0x10)=c;P(c,0x18)=c;
  u8*t=P(h,0x18);P(c,0x10)=h;P(c,0x18)=t;P(P(h,0x18),0x10)=c;P(h,0x18)=c;}
static void attach(u8*p,u8*c){u8*x=P(p,0x20);if(x){node1(x,c);node2(c,x);}
  {u8*n=c;u8*a=P(n,0x10),*b=P(n,0x18);P(b,0x10)=a;a=P(n,0x10);b=P(n,0x18);P(a,0x18)=b;P(n,0x10)=n;P(n,0x18)=n;
   P(n,0x10)=p+0x38;P(n,0x18)=P(p,0x50);P(P(p,0x50),0x10)=n;P(p,0x50)=n;}
  {u8*n=c+0x58;u8*a=P(n,0x10),*b=P(n,0x18);P(b,0x10)=a;a=P(n,0x10);b=P(n,0x18);P(a,0x18)=b;P(n,0x10)=n;P(n,0x18)=n;
   P(n,0x10)=p+0x98;P(n,0x18)=P(p,0xb0);P(P(p,0xb0),0x10)=n;P(p,0xb0)=n;}}
static void del(u8*w){((void(*)(void*))VT(w,8))(w);}
extern void kill2(u8*);static inline void kill2_(u8*sc){u8*v=P(sc,0x50);if(!v)return;for(int o=0x328;o<0x348;o+=8){u8*w=P(v,o);__asm__("");if(w){P(v,o)=0;del(w);}}}
static void dlg_kill(u8*sc){u8*d=P(sc,0x60);if(d){if(W(d,0xc)!=3){if(W(d,0xc)==1)((void(*)(void*))VT(d,0x10))(d);
  u8*x=P(d,0x20);W(d,0xc)=3;if(x)task_del(x);u8*f=G(4);u32 n=W(f,0x808);if(n<256){P(f,8+n*8)=d;W(f,0x808)=n+1;}}P(sc,0x60)=0;}}
static __attribute__((noinline)) void lab(u8*n,const u8*t){u8*k=KID(n,1,0);((u8*(*)(void*))VT(k,0x68))(k);k=((u8*(*)(void*))VT(k,0x70))(k);TEXT(k,t);SHOW(n,1);}
static void put(u8*v,u8*g,int a,int b){u8*l=P(g,0xe8);TEXT(KID(l,2,0),STR(a));TEXT(KID(l,2,1),STR(b));}
static int rid(int c,int r){u8*t=G(3);int i=(r>>1)*15+(r&1)*8+c;return ((r&1)&&c>6)?-1:t[i]+0xfb;}
static void cells(u8*g,int top){u64 e[5];for(int r=0;r<2;r++)for(int c=0;c<8;c++){for(int i=0;i<5;i++)e[i]=0;int k=rid(c,top+r);
  W(e,8)=k<0?-1:1;*(u16*)e=k<0?0:k;if(k<0){B(e,0xd)=1;B(e,0xf)=1;}grid_cell(g,r,c,e);}}
// 游標移到第 r 列第 c 格，並把 t 寫到下方文字列
static __attribute__((noinline)) void mark(u8*v,int c,int r,const u8*t){
  u8*a=P(P(v,0x2f8),0x1a0),*b=P(P(v,0x328),0x1a0),*o=r>1?b:a;SHOW(r>1?a:b,0);pos(o,256+c*176,(r>1?567:162)+(r&1)*200);SHOW(o,1);
  lab(P(v,0x2f0),t);}
static void cursor(u8*v,u8*D){int c=D[0x5d5],r=D[0x5d6],i=(r&1)*8+c;u8 t[200],*d=cat(t,tname(rid(c,r),0,0));
  d=cat(d,STR(23+(r>>1)));cat(d,STR(25+(i>4)+(i>9)));mark(v,c,r,t);}
// 選聯盟畫面：四顆大按鈕直排，下方一行說明；不放隊徽
static void modes(u8*v,u8*D){int m=D[0x5d3];for(int r=0;r<4;r++){u8*w=P(v,0x328+r*8);B(w,0x1330)=r==m;__asm__("");}
  lab(P(v,0x2f0),STR(8+m));}
static void btns(u8*v,u8*D){u8*h=chk(G(7),G(8),1);
  for(int r=0;r<4;r++){u8*w=win(G(2),h,G(9),0,0,0,0x1a,0);P(v,0x328+r*8)=w;attach(P(v,0x2d8),w);pos(w,BX,BY+r*BD);lab(w,STR(3+r));}
  SHOW(P(v,0x2f8),0);TEXT(P(P(v,0x10),0x18),STR(0));modes(v,D);}
static void rebuild(u8*sc,int phase){u8*D=P(sc,0x58),*s=P(D,0x4c8);int m=D[0x5d3];
  int keep=phase==4;if(keep)phase=2;  // 4＝從「變更參賽隊伍」回來，隊伍照舊
  D[0x5d2]=phase;kill2(sc);
  if(phase>1&&m!=3&&!keep){for(int i=0;i<16;i++){int k=0x127;
      if(m==0){k=rid(i&7,i<8);if(k<0)k=0x127;}
      else if(m==1){if((i&7)<6)k=G(3)[96+(i&7)+(i>>3)*6];}
      else if(i<6)k=0xf5+i;
      W(s,4+i*4)=k;W(s,0x44+i*4)=0x4d;}
    W(s,0x84)=m!=2;W(s,0x88)=0;for(int i=0x4d0;i<0x5d0;i+=8)*(volatile u64*)(D+i)=0;sel_build(D,s,4);}
  u8*v=P(sc,0x50);P(sc,0x50)=0;if(v)((void(*)(void*))VT(v,8))(v);
  view_new(sc);v=P(sc,0x50);W(sc,0x68)=0;B(sc,0x6f)=0;
  if(phase>1&&m==2)put(v,P(v,0x2f8),16,17);
  if(phase>1&&m)return;
  if(phase<2){SHOW(P(v,0x2e8),0);pos(P(v,0x2e0),0,PY);pos(P(v,0x2f0),418,NY);TEXT(P(P(v,0x10),0x10),STR(1));btns(v,D);return;}
  u8*g1=P(v,0x2f8),*g=alloc(0x5b0);grid_new(g,G(2),0,0,0,0,1);grid_init(g);P(v,0x328)=g;attach(P(v,0x2d8),g);
  pos(g1,228,98);pos(g,228,503);cells(g1,0);cells(g,2);put(v,g1,18,19);put(v,g,20,21);
  SHOW(P(v,0x2e8),0);pos(P(v,0x2e0),0,262);pos(P(v,0x2f0),418,921);TEXT(P(P(v,0x10),0x10),STR(22));
  D[0x5d5]=0;D[0x5d6]=0;cursor(v,D);}
static inline int menu_(u8*sc){
  u8*D=P(sc,0x58);if(!D)return 0;int ph=D[0x5d2],st=W(sc,0x68);if(st!=2)return 0;
  u8*p=G(0);u32 hit=p?W(p,8):0,dir=p?W(p,0x10):0;
  if(ph==2){if((hit&W(G(5),0))&&B(sc,0x6f))*G(10)=D[0x5d3]+1;if(!(hit&W(G(6),0)))return 0;snd(0xf8be9d67);rebuild(sc,1);return 1;}
  if(!ph){u8*f=G(10);int k=*f;*f=0;D[0x5d3]=k?k-1:0;D[0x5d4]=1;rebuild(sc,k?4:1);return 1;}
  if(ph==1){u8*v=P(sc,0x50);if(!v)return 0;int m=D[0x5d3];
    for(int r=0;r<4;r++)upd(P(v,0x328+r*8),0,0,1);
    if(dir&0x10)m=(m+3)&3;if(dir&0x40)m=(m+1)&3;
    if(m!=D[0x5d3]){D[0x5d3]=m;snd(0x6b8c2f42);modes(v,D);return 1;}
    if(hit&W(G(6),0)){snd(0xf8be9d67);D[0x4c0]=0;B(sc,0x49)=1;D[0x5d2]=0;W(sc,0x68)=9;return 1;}
    if(hit&W(G(5),0)){snd(0xa5b0a849);rebuild(sc,m?2:3);}
    return 1;}
  u8*v=P(sc,0x50);if(!v)return 0;dlg_kill(sc);
  {u8*c=P(P(v,D[0x5d6]>1?0x328:0x2f8),0x1a0);if(P(c,0x188))anim(P(c,0x188));}
  int c=D[0x5d5],r=D[0x5d6];
  if(dir&0x10)r=(r+3)&3;if(dir&0x40)r=(r+1)&3;int n=(r&1)?7:8;if(dir&0x20)c=c+1>=n?0:c+1;if(dir&0x80)c=c?c-1:n-1;if(c>=n)c=n-1;
  if(c!=D[0x5d5]||r!=D[0x5d6]){D[0x5d5]=c;D[0x5d6]=r;snd(0x6b8c2f42);cursor(v,D);return 1;}
  if(hit&W(G(6),0)){snd(0xf8be9d67);rebuild(sc,1);return 1;}
  if(hit&W(G(5),0)){snd(0xa5b0a849);u8*s=P(D,0x4c8);int u=rid(c,r),l=r<2,j=0;
    for(int i=0;i<16;i++){if(i==l*8){W(s,4+i*4)=u;}else{int k;do{k=j<11?0xfb+j:0x112+j-11;j++;}while(k==u);W(s,4+i*4)=k;}W(s,0x44+i*4)=0x4d;}
    W(s,0x84)=l;W(s,0x88)=0;for(int i=0x4d0;i<0x5d0;i+=8)*(volatile u64*)(D+i)=0;sel_build(D,s,4);D[0x4c0]=1;B(sc,0x6d)=0;B(sc,0x6e)=0;W(sc,0x68)=7;}
  return 1;}
void lev(u8*sc){u8*D=P(sc,0x58),*g=G(1);if(!g)return;u8*S=P(g,0),*o=P(g,0x10);if(!S||!o)return;
  if(D[0x5d2]<2)return;int l=D[0x5d4],u=*(S+0x69fea4);
  W(o,0x44)=l*0x1010101;if(D[0x5d3]!=1){W(o,0x54)=0x1010101;S+=0x69fe84;S[0]=2;S[1]=1;S[0x1e]=2;}
  for(int t=0;t<17;t++)if(t!=u)for(int i=0;i<4;i++){u8*e=o+0x2b8+t*0x10c;e[0xa+i]=l;W(e,0x10+i*4)=2+3*l;}}

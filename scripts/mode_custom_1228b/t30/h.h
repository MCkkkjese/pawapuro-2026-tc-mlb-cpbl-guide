typedef unsigned char u8;typedef unsigned short u16;typedef unsigned u32;typedef unsigned long u64;
#define XROW 1248
#define MAGIC 0x30334d4c
struct EX{u8 team[0x7a98],rec[0x120],rs[0x30],sel[0x18],book[0x3bb8];};
struct X{u32 magic;u8 page,u,p,al,st[17],xt[14],wh[30],pk[14];u8 pad;u16 g0[366];u8 gt[2500][2],m[2][30][30][4],nm[1368];struct EX ex[14];u8 tmp[0x3480];u8 tr[32],rv,cnt,ph[2],hf[2],sd[2][6],ot[2][3][4],fe[2][3][4],dsc[5][32];};
struct G{u32 f;u8 h,a,p[10];u8 night,park,q[2];u32 z;};
struct obj{void*v;u8*S;void*p;int year;};
#define TEAM(S,i) ((S)+0x6254e8+(i)*0x7a98)
#define MAP(S) ((S)+0xef840c)
#define LST(S,l) ((S)+0x69fe6a+(l)*10)
#define GM(S) ((struct G*)((S)+0x6a2fb8))
#define DAY(S,d) ((u16*)((S)+0x69ff1a+(d)*34))
#define REC(S) ((S)+0x6b3e64)
#define TODAY(S) (*(u16*)((S)+0x69ff18))
#define BAR __asm__("")
extern struct X*X30(void);
extern void*mcpy(void*,const void*,u64);extern void*mset(void*,int,u64);
extern void swp(u8*,u8*,u32);
extern void hide(u8*S,struct X*,u8*team,int on);
extern void swap1(u8*S,struct X*,int k,int j);
extern void dump(u8*S,struct X*);
extern void load(u8*S,struct X*);
extern void flip(u8*S,struct X*);
extern void arrange(u8*S,struct X*);
extern int rnk(struct X*,int t,int*wl);
extern int pairs(int r,int ut,u8*P);
extern void orig_fill(void*);
extern void orig_rank(void*);
extern void rank_all(void*o,u8*S,int,void*);
extern void rank30(u8**o);
extern void rec30(void);extern void men30(void);extern int tri(int s,int r);extern int tru(u8*row,int r);
extern void orig_team(void*,int);extern void orig_day(void*);
extern u32 F_start(struct obj*,int);
extern u8*OPT(void);extern u8*T_of(void);extern u8*SEASON(void);
extern void orig_cs(u8*,int),F_fat(u8*),F_rest(u8*,int,int),F_pool(u8*),F_ai(u8*,int,int),F_line(u8*,int,int),F_role(u8*),orig_daily(void*,void*);
extern void*F_game(u8*,int,int,int);
extern void F_reg(u8*,int),F_ord(u8*,int,int),F_line1(u8*,int,int,int),F_camp(u8*,int,int,int,int),F_mar(u8*,int,int);
extern void res30(void);extern void rk(u8*S);
extern void F_tit(u8*,int,int),F_tit2(u8*);
extern void chg(u8*,struct X*);
extern void stub(u8*,struct X*),rook(u8*);extern const u16*RTB(void);
extern void bal30(u8*,struct X*);
extern int orig_last(u8*,int);
extern void ren(u8*S,int a,int b);extern void mrg(u8*S,struct X*,int on);extern int YR(void);extern u8*F_year(u8*,int);
extern void hal(u8*S,struct X*,int on);

#define CS(S,l) ((S)+0xaf575c+(l)*0x2c)
extern int dv(int t);extern void seed(struct X*,int A,u8*s);extern int F_s1(u8*),F_s2(u8*);extern void EVT(u32);
extern void sch(u8*S,int l,int st,int n);extern int sim(u8*S,struct X*,int a,int b,int n,u8*o);
extern void orig_wr(u8*,struct G*);extern u8*NAME(int id);
extern int last30(u8*,int);
#define AT(x,l) ((l)==(x)->al?0:15)
extern int T2R(int);
extern void cs30(u8*,int);extern void inf30(u8*,int);
extern void trim(u8*,struct X*);

extern void cln(u8*);
extern void cs6(u8*,int);extern int lgk(void);
extern void js6(u8*);

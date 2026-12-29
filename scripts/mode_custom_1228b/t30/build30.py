import sys,os,re,struct;Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';sys.path.insert(0,Z);os.chdir(Z)
import cc,asm
CAVES=[(0x4bc1e8,0x828),(0x2653830,0x66c),(0x95d4c8,0x568),(0x2a4944,0x450),(0x367630,0x2e0),(0x4bd170,0x2d0),(0x530bec,0x2c0),(0x4ccae4,0x2bc),(0x4eb4ec,0x294),(0x95db30,0x1f0),(0x3ed3f0,0xa90),(0x3ee020,0x400),(0x3ee4e0,0xb20),(0x3d1f10,0x260),(0x3f1244,0xcc),(0x3f1670,0x500),(0x3f4430,0x460),(0x3f57e0,0x87c),(0x3f7ce0,0x100),(0x3f82d0,0xf0),(0x3ef0c0,0x40),(0x3ef194,0x2c),(0x3ed3b8,0x38),(0x3ed200,0xf8),(0x1f2abd0,0x90),(0x3f01f0,0xe8),(0x1c84628,0x30),(0x1c880cc,60),(0x1c84b60,52),(0x1c84b00,52),(0x1c87fb4,48),(0x1c8730c,48),(0x1c84084,48),(0x151eafc,32),(0x151eac8,32),(0x151ea94,32)] # 最後一塊＝TLS 伺服器端交握（遊戲只當用戶端，永遠不會執行）
EXT=dict(DFN=0xc30d50,RND=0x2ad01f0,orig_lgC=0x2160f10,sndp=0x2e83e24,redr=0x1bf0060,role=0x3f605c,F_s1=0x1a07b00,F_s2=0x1a07c00,orig_cs=0x1ff38c8,over=0x2134400,mcpy=0x2e821c0,mset=0x2e821d0,F_start=0x1f2f5ac,orig_fill=0x1f00f10,orig_rank=0x1f15810,rank_all=0x1f1547c,F_fat=0x2147250,F_rest=0x2146e20,F_pool=0x20a7100,F_ai=0x1ff19c4,F_line=0x1fe7040,F_role=0x209a9d0,F_game=0x2133520,F_reg=0x2166e48,F_ord=0x1febbe0,F_line1=0x1fc4f80,F_camp=0x209b084,F_mar=0x1f99f10,F_year=0x1a78840,F_tit=0x216c6cc,F_tit2=0x2171720)
def adrp(pc,t,rd):
  d=(t>>12)-(pc>>12);d&=(1<<21)-1;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
def A(addr,txt):
  # ADRP xN,目標 → 自行編碼
  out=[];pc=addr
  for l in txt.strip().splitlines():
    for q in l.split('//')[0].split(';'):
      q=q.strip()
      if not q:continue
      m=re.match(r'ADRP x(\d+),(0x[0-9a-f]+)$',q)
      if m:q='.word %#x'%adrp(pc,int(m[2],16),int(m[1]))
      out.append(q);pc+=4
  return asm.asm(addr,'\n'.join(out))
TS=['美聯','國聯','東區','中區','西區','外卡排名','外卡系列賽','分區系列賽','冠軍賽','－','世界大賽']
def _txs():
  o=[];off=0;b=b''
  for t in TS:o.append(len(b));b+=t.encode()+b'\0'
  b+=b'\0'*(-len(b)%4);h=bytes(o)+b'\0'*(-len(o)%4)
  w=struct.unpack('<%dI'%((len(h)+len(b))//4),h+b)
  # adr x8,表；ldrb w9,[x8,w0,uxtw]；add x0,x8,#len(h)；add x0,x0,x9；ret
  return 'adr x8,L9;ldrb w9,[x8,w0,uxtw];add x0,x8,#%d;add x0,x0,x9;ret;L9: '%len(h)+';'.join('.word %#x'%v for v in w)
txs=_txs()
def _str(t):
  b=t.encode()+b'\0';b+=b'\0'*(-len(b)%4);return ';'.join('.word %#x'%v for v in struct.unpack('<%dI'%(len(b)//4),b))
JT=[l.split('|') for l in """の誕生日です。|的生日。
引退試合です。|引退賽。
給料日です。|發薪日。
奥居と|與奧居
彼女|女友
子供|孩子
あなた|你
合コンをしました|聯誼了
合コンの約束をしています|約好聯誼
で売却しますか|賣出嗎
このアイテムを使いますか|要使用這個道具嗎
効果がありませんでした|沒有效果
を使うと|使用後
が消えます|會消失
の成長タイプが|的成長類型變為
のケガ日数が|的受傷天數變為
の蓄積疲労が|的累積疲勞變為
のチーム愛が|的球隊愛
上がりました|提升了
の投球体力が|的投球體力
回復しました|恢復了
がスランプから脱出しました|擺脫低潮了
がノリノリ状態になりました|進入絕佳狀態了
になりました|
のＦＡ宣言がブロックされました|的ＦＡ宣告被阻止了
を習得しますか|要學會嗎
のパラメータを変更します|的能力值將變更
終了まで早送り中|結束前快轉中
まで早送り中|前快轉中""".split('\n')]
JTB=b''.join(a.encode()+b'\1'+b.encode()+b'\2' for a,b in JT)+b'\0'
JTB+=b'\0'*(-len(JTB)%4)
SM={ # 小段組合語言
 'jtb':'ADRP x0,0x53137a0;add x0,x0,#0x7a0;ret',
 'jtt':'sub sp,sp,#0x120;b 0x276ab34',
 'jth':'stp x29,x30,[sp,#-0x30]!;stp x0,x2,[sp,#0x10];str x3,[sp,#0x20];sub sp,sp,#0x200;mov x0,x1;mov x1,sp;bl {jtx};mov x1,x0;add x29,sp,#0x200;ldp x0,x2,[x29,#0x10];ldr x3,[x29,#0x20];bl {jtt};add sp,sp,#0x200;ldp x29,x30,[sp],#0x30;ret',
 'hlp':_str('可確認本季賽程。大聯盟模式按上下可看其他比賽。'),
 'alc':'stp x29,x30,[sp,#-0x20]!;str x8,[sp,#0x10];bl {X30};ldr x8,[sp,#0x10];mov w13,#0x553;cbz x0,L1;mov w13,#0x4df;L1: mov w9,#1;ldp x29,x30,[sp],#0x20;b 0x1a13d8c',
 'TBL':'ADRP x0,0x5acae08;add x0,x0,#0xe08;ret',
 'EVT':'ADRP x8,0xc5340f0;ldr x8,[x8,#0xf0];ldr x8,[x8];ldr w9,[x8];orr w9,w9,w0;str w9,[x8];ret',
 'hist':'b 0x1ff4390',
 'orig_wr':'cbz x0,L1;b 0x1ff30cc;L1: ret',
 'infA':'stp x29,x30,[sp,#-0x10]!;bl {X30};cbz x0,L1;mov x8,#0x0101010101010101;str x8,[x19,#0x808];str xzr,[x19,#0x810];strh w8,[x19,#0x810];strh wzr,[x19,#0x818];mov w8,#10;str w8,[x19,#0x804];b L2;L1: mov x0,x19;bl {inf1};L2: mov w0,#0xe0;ldp x29,x30,[sp],#0x10;ret',
 # 資訊欄：大聯盟模式整段不查原版名次；其他模式查不到交流戰名次就留空（查空表會閃退）
 'infC':'str x30,[sp,#-0x10]!;adr x30,L1;str x30,[sp,#-0xa0]!;bl {sv};bl {X30};str x0,[sp,#0x90];b {rs};L1: ldr x30,[sp],#0x10;cbnz x16,L2;cbnz x10,L3;sub w16,w24,#6;cmp w16,#4;b.ls L2;L3: cmp w24,#0x11;ret;L2: mov w16,#0x12;cmp w16,#0x11;ret',
 'infB':'stp x29,x30,[sp,#-0x10]!;add x0,sp,#0x68;mov w1,w20;bl {inf30};ldr x8,[x23];ldp x29,x30,[sp],#0x10;ret',
 'dvA':'stp x29,x30,[sp,#-0x30]!;str x0,[sp,#0x10];stp x1,x2,[sp,#0x18];str w3,[sp,#0x28];bl {unj};ldr x0,[sp,#0x10];ldp x1,x2,[sp,#0x18];ldr w3,[sp,#0x28];bl 0x1ba3200;ldr x0,[sp,#0x10];mov w1,#-1;bl {divL};ldp x29,x30,[sp],#0x30;ret',
 'dvB':'stp x29,x30,[sp,#-0x20]!;stp x0,x1,[sp,#0x10];mov x0,xzr;mov w1,w24;bl {divL};mov x8,x0;ldp x0,x1,[sp,#0x10];cmp x8,#0;csel x1,x1,x8,eq;ldp x29,x30,[sp],#0x20;b 0x2798350',
 'jpS':'sub w8,w19,#4;cmp w8,#1;b.hi L1;b 0x1f0d028;L1: b 0x1f0d098',
 'TX':txs,
 'sv':'stp x0,x1,[sp,#0x10];stp x2,x3,[sp,#0x20];stp x4,x5,[sp,#0x30];stp x6,x7,[sp,#0x40];stp x8,x9,[sp,#0x50];stp x10,x11,[sp,#0x60];stp x12,x13,[sp,#0x70];stp x14,x15,[sp,#0x80];stp x16,x17,[sp,#0x90];ret',
 'rs':'ldp x0,x1,[sp,#0x10];ldp x2,x3,[sp,#0x20];ldp x4,x5,[sp,#0x30];ldp x6,x7,[sp,#0x40];ldp x8,x9,[sp,#0x50];ldp x10,x11,[sp,#0x60];ldp x12,x13,[sp,#0x70];ldp x14,x15,[sp,#0x80];ldp x16,x17,[sp,#0x90];ldr x30,[sp],#0xa0;ret',
 'tr0':'ldrb w0,[x8];ldrb w1,[x8,#1];b {tri}',
 'T_of':'ADRP x8,0x5453b90;ldr x8,[x8,#0xb90];ldr x8,[x8];cbz x8,L0;ldr x9,[x8,#8];cbz x9,L0;ldr x10,[x9,#8];cbnz x10,L0;ldr x0,[x9];ret;L0: mov x0,xzr;ret',
 'FLG':'ADRP x0,0x11333eb8;add x0,x0,#0xeb8;ret',
 'SEASON':'ADRP x8,0x5453b90;ldr x8,[x8,#0xb90];ldr x8,[x8];ldr x0,[x8];ret',
 'OPT':'ADRP x8,0x5453b90;ldr x8,[x8,#0xb90];ldr x8,[x8];ldr x0,[x8,#0x10];ret',
 'RTB':'ADRP x0,0x5313000;add x0,x0,#0xc10;ret',
 'YR':'ADRP x8,0x5453b90;ldr x8,[x8,#0xb90];ldr x8,[x8];mov w0,wzr;ldr x9,[x8,#0x10];cbz x9,L0;ldrh w0,[x9,#0x14c2];L0: ldr x8,[x8];mov w9,#0xff08;movk w9,#0x69,lsl #16;ldr w9,[x8,x9];add w0,w0,w9;ret',
 'mgA':'stp x29,x30,[sp,#-0x10]!;bl {X30};cbz x0,L1;mov x1,x0;ldr x0,[x19,#8];mov w2,#1;bl {mrg};L1: ldr x0,[x19,#8];ldp x29,x30,[sp],#0x10;ret',
 'mgB':'stp x29,x30,[sp,#-0x10]!;bl {X30};cbz x0,L1;mov x1,x0;ldr x0,[x19,#8];mov w2,wzr;bl {mrg};L1: ldr x0,[x19,#8];ldp x29,x30,[sp],#0x10;ret',
 'recA':'stp x29,x30,[sp,#-0x10]!;bl {rec30};ldp x29,x30,[sp],#0x10;b 0x1d08f80',
 'menA':'stp x29,x30,[sp,#-0x20]!;stp x0,x1,[sp,#0x10];bl {men30};ldp x0,x1,[sp,#0x10];ldp x29,x30,[sp],#0x20;b 0x1e9a224',
 'trA':'stp x29,x30,[sp,#-0x10]!;sub x0,x24,#4;mov w1,w20;bl {tru};mov w1,w0;ldp x29,x30,[sp],#0x10;ret',
 # 日程表：一天只畫在場組的 8 場
 'schN':'stp x0,x30,[sp,#-0x30]!;stp x8,x9,[sp,#0x10];str x10,[sp,#0x20];bl {X30};mov w9,#16;cbz x0,L1;mov w9,#8;L1: cmp x25,x9;ldr x10,[sp,#0x20];ldp x8,x9,[sp,#0x10];ldp x0,x30,[sp],#0x30;ret',
 # 隊徽表第二段（編號 0x15 起）改放不在場 14 隊
 'schP':'ldrh w24,[x8,#2];ldrb w9,[x19,#0x35f];cbz w9,L1;ldrh w10,[x13,#18];cmp w10,w27;b.eq L1;ldrh w24,[x8,#18];L1: ret',
 'celN':'str x30,[sp,#-0xa0]!;bl {sv};mov w0,#1;str x0,[sp,#0x18];bl {X30};cbz x0,L1;str x25,[sp,#0x70];L1: b {rs}',
 'pgB':'str x30,[sp,#-0xa0]!;bl {sv};ldr x0,[x19,#0x68];mov w1,w20;bl {pgK};mov w21,#8;b {rs}',
 'pgA':'str x30,[sp,#-0xa0]!;bl {sv};mov w0,#0x580;str x0,[sp,#0x50];ldr x0,[x19,#0x68];mov w1,w20;bl {pgK};b {rs}',
 'icoA':'str x30,[sp,#-0xa0]!;bl {sv};ldr w0,[x9];str w0,[sp,#0x78];mov x0,x8;bl {exrid};cbz w0,L2;str w0,[sp,#0x78];L2: b {rs}',
 'icoB':'str x30,[sp,#-0xa0]!;add w13,w10,#1;add w14,w8,#1;sub w16,w10,#0x14;sub x17,x11,#0x528;cmp w16,#21;csel x17,x17,xzr,lo;cmp w10,#16;csel x10,x11,x17,lo;sub w16,w8,#0x14;sub x17,x9,#0x528;cmp w16,#21;csel x17,x17,xzr,lo;cmp w8,#16;csel x8,x9,x17,lo;bl {sv};mov x0,x10;mov w1,w13;bl {icoF};ldr x0,[sp,#0x50];ldr w1,[sp,#0x80];bl {icoF};b {rs}',
 # 日程表右側名次
 'trF':'str x30,[sp,#-0xa0]!;bl {sv};bl {tr0};mov w24,w0;b {rs}',
 'trF2':'str x30,[sp,#-0xa0]!;bl {sv};bl {tr0};mov w23,w0;b {rs}',
 'trH':'and w8,w23,#0xff;mov w16,#8;cmp w8,w16;csel w8,w8,w16,ls;add w8,w8,#6;ret',
 'trG':'and w16,w23,#0xff;sub w17,w16,#9;cmp w17,#6;b.hi L1;mov w17,#386;mov w1,#218;cmp w16,#9;b.eq L2;sub w16,w16,#10;mov w17,#418;mov w1,#178;cmp w16,#3;b.lo L3;sub w16,w16,#3;mov w1,#218;L3: add w17,w17,w16,lsl #5;L2: scvtf s0,w17;add w17,w17,#28;scvtf s2,w17;scvtf s1,w1;add w1,w1,#34;scvtf s3,w1;mov w1,wzr;L1: br x8',
 # 日程表：不在場球隊依聯盟分欄
 'colL':'str x30,[sp,#-0xa0]!;bl {sv};mov w0,w8;bl {exlg};cbz w0,L1;ldr x0,[sp];sub x0,x0,#0x1fc;str x0,[sp];b {rs};L1: ldr w8,[sp,#0x50];cmp w8,#0x15;b {rs}',
 # 30 隊季賽不排二軍賽（會蓋掉每天第 9 場以後）
 'rain':'stp x0,x30,[sp,#-0x10]!;bl {X30};mov x16,x0;ldp x0,x30,[sp],#0x10;cbz x16,L1;ret;L1: b 0x1a8cad0',
 'farm':'stp x0,x30,[sp,#-0x10]!;bl {X30};mov x16,x0;ldp x0,x30,[sp],#0x10;cbz x16,L1;ret;L1: sub sp,sp,#0x140;b 0x1f34664',
 # 賽後結算畫面：只列在場組 8 場；每欄 4 場，滿了放另一欄
 'resE':'stp x29,x30,[sp,#-0x30]!;stp x0,x1,[sp,#0x10];str x2,[sp,#0x20];bl {res30};ldp x0,x1,[sp,#0x10];ldr x2,[sp,#0x20];ldp x29,x30,[sp],#0x30;b 0x1b6c400',
 'resN':'stp x29,x30,[sp,#-0x10]!;bl {X30};mov w8,#32;cbz x0,L1;mov w8,#16;L1: cmp x25,x8;ldp x29,x30,[sp],#0x10;ret',
 'resB':'ldrb w8,[x19,#0x519];ldrb w21,[x19,#0x518];cmp w8,#4;ccmp w21,#4,#2,hs;b.hs L1;b 0x1b6d170;L1: b 0x1b6cd84',
 'resX':'ldrb w21,[x19,#0x518];ldrb w8,[x19,#0x519];cmp w21,#4;ccmp w8,#4,#2,hs;ret',
 'nwA':'cbz x13,L1;cbz x2,L1;ldrb w17,[x13,#1];b #0x2045f30;L1: b #0x2046288',
 'proA':'mov x0,x19;add x1,x19,x24;mov w2,w23;mov w3,w20;b {proI}',
 'proB':'stp x29,x30,[sp,#-0x20]!;stp x1,x2,[sp,#0x10];bl 0x200d514;ldp x0,x1,[sp,#0x10];ldp x29,x30,[sp],#0x20;b {proP}',
 'dfA':'stp x29,x30,[sp,#-0x10]!;bl {dfN};ldp x29,x30,[sp],#0x10;sub sp,sp,#0x40;b #0xc30d64',
 'yrA':'b.ne L1;ldr w9,[sp,#4];tbz w9,#0,L1;str wzr,[x21,#0x1d4];str xzr,[x21,#0x1d8];L1: ret',
 'resP':'str x30,[sp,#-0xa0]!;bl {sv};mov x0,x19;mov x1,x20;bl {resQ};ldur x8,[x29,#-0x38];str x8,[sp,#0x50];b {rs}',
 'resI':'cmp w10,#0x10;b.hs L1;add x1,x8,#0x2b8;ret;L1: sub x1,x8,#0x270;cmp w10,#0x14;csel x1,xzr,x1,lo;cmp w10,#0x22;csel x1,x1,xzr,lo;ret',
 'resC':'bl {resX};b.hs L1;b 0x1b6cd84;L1: b 0x1b6d170',
 'resD':'bl {resX};b.hs L1;b 0x1b6cd84;L1: b 0x1b6cb0c',
 # 對戰畫面「第幾位」、下方文字、賽後結算頁：真名次
 'rkS':'stp x29,x30,[sp,#-0x20]!;str w1,[sp,#0x10];bl 0x21170fc;mov w1,w0;ldr w0,[sp,#0x10];bl {tri};ldp x29,x30,[sp],#0x20;ret',
 'rkR':'str x30,[sp,#-0xa0]!;bl {sv};mov x8,x21;bl {tr0};str w0,[sp,#0x28];b {rs}',
 'rkT':'str x30,[sp,#-0xa0]!;bl {sv};mov x8,x4;bl {tr0};str w0,[sp,#0x38];b {rs}',
 'pgW':'stp x0,x30,[sp,#-0x10]!;bl {X30};cbz x0,L1;ldrb w8,[x0,#4];cbz w8,L1;ldp x0,x30,[sp],#0x10;ret;L1: ldp x0,x30,[sp],#0x10;sub sp,sp,#0x70;b 0x1bf3b04',
 'gbA':'ldrh w8,[x24,#2];orr w8,w8,w28;tst w8,#0xffff;ret',
 'orig_first':'str x19,[sp,#-0x10]!;b 0x2135124','orig_daily':'sub sp,sp,#0x1c0;b 0x1ed98a8','orig_last':'str x19,[sp,#-0x10]!;b 0x2134984','orig_team':'sub sp,sp,#0x60;b 0x1edbae8','orig_day':'sub sp,sp,#0x60;b 0x1edbd8c',
 'pickA':'''stp x29,x30,[sp,#-0x20]!; stp x0,x1,[sp,#0x10]; blr x8; mov x1,x0; ldr x9,[sp,#0x10]; ldrb w2,[x9,#0xb5]; cbz w2,L1
  ADRP x8,0x544b650;ldr x8,[x8,#0x650];ldr x8,[x8];ldr x8,[x8];ldrb w8,[x8,#1];ubfx w8,w8,#4,#1;eor w2,w8,#1
  L1: ldr x0,[sp,#0x18];bl {pick30};ldp x29,x30,[sp],#0x20;ret''',
 'genA':'''stp x29,x30,[sp,#-0x20]!;str x0,[sp,#0x10];bl {X30};cbz x0,L1;mov x1,x0;ldr x0,[sp,#0x10];bl {gen30};ldp x29,x30,[sp],#0x20;ret
  L1: ldr x0,[sp,#0x10];bl 0x2e83740;ldr x0,[sp,#0x10];bl {cp6};ldp x29,x30,[sp],#0x20;ret''',
 'remA':'''stp x29,x30,[sp,#-0x20]!;str x0,[sp,#0x10];bl {X30};cbnz x0,L1;ldr x0,[sp,#0x10];bl 0x3f1100;L1: ldp x29,x30,[sp],#0x20;ret''',
}
CS=['jtx','swp','hide','swap1','dump','load','flip','rnk','arrange','pairs','gen30','fill30','final30','rank30','pick30','team30','day30','tru','tri','rec30','men30','exrid','exlg','fat30','pool30','ai30','daily30','mar30','camp30','res30','resQ','rk','hal','cs30','ren','mrg','tit30','icoF','last30','stub','rook','chg','bal30','dv','seed','sim','sch','wr30','inf30','T2R','NAME','X30','divL','unj','trim','lgk','cs6','cp6','first30','inf1','js6','rl','proI','proP','hdr','rzA','rzB','dfN','pgK','lgC']
def code(n,addr,sy):
  if n in SM:return A(addr,re.sub(r'\{(\w+)\}',lambda m:'%#x'%sy.get(m[1],addr),SM[n]))
  open('t30/_%s.c'%n,'w').write('#include "h.h"\n'+open('t30/%s.c'%n).read())
  return cc.build('t30/_%s.c'%n,addr,{k:v for k,v in sy.items() if k!=n})
def build():
  N=list(SM)+CS;sy={**{k:0x1000000 for k in N},**EXT}
  sz={n:len(code(n,0x1000000,sy)) for n in N};free=[list(c) for c in CAVES];pl={}
  for n in sorted(N,key=lambda n:-sz[n]):
    for c in sorted(free,key=lambda c:c[1]):
      if c[1]>=sz[n]:pl[n]=c[0];c[0]+=sz[n];c[1]-=sz[n];break
    else:raise SystemExit('放不下 %s %d 剩 %s'%(n,sz[n],[c[1] for c in free]))
  sy={**pl,**EXT};r=[]
  import json;q=json.load(open(Z+'/rook.json'));r.append((0x5313c10,struct.pack('<%dH'%(len(q)+1),*q,0)));assert len(r[0][1])<0x1f0;assert len(JTB)<=0x470;r.append((0x53137a0,JTB))
  for n in N:
    c=code(n,pl[n],sy);assert len(c)==sz[n],n;r.append((pl[n],c))
  H=lambda a,s:r.append((a,asm.asm(a,s)))
  H(0x1effa10,'bl %#x'%pl['fill30']);H(0x1f00bd4,'bl %#x'%pl['final30']);H(0x1f1559c,'bl %#x'%pl['rank30'])
  H(0x1eb55f8,'bl %#x'%pl['pickA']);H(0x1edbae4,'b %#x'%pl['team30']);H(0x1edbd88,'b %#x'%pl['day30'])
  H(0x1f28978,'bl %#x'%pl['genA']);H(0x1effdf0,'bl %#x'%pl['remA']);H(0x2098ffc,'bl %#x'%pl['remA'])
  H(0x1d8875c,'bl %#x'%pl['trA']);H(0x1b94748,'ldrb w1,[x8,#0x508]');H(0x1b94754,'blr x8');H(0x1b94858,'ldrb w10,[x9,#0x508]');H(0x1f0d024,'b %#x'%pl['jpS']);H(0x1e9a80c,'bl %#x'%pl['dvA']);H(0x1b946a8,'bl %#x'%pl['dvB']);H(0x1d889b0,'bl %#x'%pl['gbA']);H(0x1ec39b4,'bl %#x'%pl['recA']);H(0x1eacde4,'bl %#x'%pl['menA'])
  H(0x1bf0684,'bl %#x'%pl['schN']);H(0x2073cb0,'bl %#x'%pl['icoA']);H(0x1bf178c,'bl %#x'%pl['icoB']);H(0x1bf1790,'nop');H(0x1bf1794,'nop')
  H(0x1bf3c74,'bl %#x'%pl['trF']);H(0x1bf3db8,'bl %#x'%pl['trF2']);H(0x1e664ec,'bl %#x'%pl['trH']);H(0x1e664f0,'nop');H(0x1e66538,'bl %#x'%pl['trG'])
  H(0x1bf0690,'bl %#x'%pl['schP']);H(0x1bf175c,'bl %#x'%pl['celN']);H(0x1bf1c54,'bl %#x'%pl['lgC']);H(0x1bf1c6c,'bl %#x'%pl['lgC']);H(0x1bf8728,'bl %#x'%pl['pgA']);H(0x1bf7258,'bl %#x'%pl['pgB'])
  H(0x276ab30,'b %#x'%pl['jth'])
  H(0x1bf171c,'bl %#x'%pl['colL'])
  H(0x1a13d88,'b %#x'%pl['alc']);H(0x1a13da0,'cmp x9,x13');H(0x1ed98a4,'b %#x'%pl['daily30']);H(0x1ed9a4c,'bl %#x'%pl['rain']);H(0x1ed9a6c,'bl %#x'%pl['fat30']);H(0x1ed9a7c,'bl %#x'%pl['pool30']);H(0x1edb2bc,'bl %#x'%pl['ai30']);H(0x1eda8a4,'bl %#x'%pl['mar30'])
  for a in(0x1eda940,0x1eda9ec,0x1edaa98):H(a,'bl %#x'%pl['camp30'])
  for a in(0x1e92f3c,0x1e9a974):H(a,'bl %#x'%pl['resE'])
  H(0x1b6c858,'bl %#x'%pl['resN']);H(0x1b6cd80,'b %#x'%pl['resB']);H(0x1b6d16c,'b %#x'%pl['resC']);H(0x1b6cb08,'b %#x'%pl['resD'])
  for a in(0x1ba38dc,0x1ba38ec,0x1b975c0,0x1b97888,0x1e0e2fc):H(a,'bl %#x'%pl['rkS'])
  for a in(0x1b97918,0x1b97b08,0x1b97b30):H(a,'bl %#x'%pl['rkR'])
  for a in(0x1f67028,0x1f6705c):H(a,'bl %#x'%pl['cs30'])
  H(0x20243c8,'bl %#x'%pl['rzA']);H(0x20243dc,'bl %#x'%pl['rzB'])
  for a in(0x1f49aa4,0x1f4a754,0x1f46414,0x1f46e24):H(a,'bl %#x'%pl['rl'])
  H(0x1f67004,'bl %#x'%pl['wr30']);H(0x1b96e28,'bl %#x'%pl['infA']);H(0x1b97c94,'bl %#x'%pl['infB']);H(0x1b97510,'bl %#x'%pl['infC'])
  H(0x1ed9640,'bl %#x'%pl['tit30']);H(0x1ed9648,'nop');H(0x1edbdc0,'bl %#x'%pl['mgA']);H(0x1edbe8c,'bl %#x'%pl['mgB'])
  H(0x2134980,'b %#x'%pl['last30']);H(0x2135120,'b %#x'%pl['first30'])
  for q in(0x1bf59e0,0x1bf83a8,0x1bf8fbc,0x1bf9460,0x1bfa258):r.append((q,struct.pack('<I',adrp(q,pl['hlp'],1))));H(q+4,'add x1,x1,#%#x'%(pl['hlp']&0xfff))
  H(0x1bf3b00,'b %#x'%pl['pgW'])
  H(0x1b6d314,'bl %#x'%pl['rkT']);H(0x1b6d490,'bl %#x'%pl['resP']);H(0x1b6b0b8,'bl %#x'%pl['resI']);H(0x1b6b0bc,'nop');H(0x1b6b0c0,'nop');H(0x1e65018,'b 0x1e650c4');H(0x21845c4,'bl %#x'%pl['yrA']);H(0x1ab3130,'nop');H(0x2045f2c,'b %#x'%pl['nwA']);H(0x2117700,'nop');H(0xc30d60,'b %#x'%pl['dfA']);H(0x1ef3998,'bl %#x'%pl['proA']);H(0x1ef3a0c,'b %#x'%pl['proB'])
  H(0x1f34660,'b %#x'%pl['farm'])
  H(0x1f010d0,'cmp w8,#0x12')
  for a in (0x1a59840,0x1a59ba0,0x1a59f00,0x1a5a260):H(a,'nop')
  return r,pl,sz
def patches():return build()[0]
if __name__=='__main__':
  r,pl,sz=build();print({k:(hex(pl[k]),v) for k,v in sz.items()},sum(sz.values()))

# 大聯盟主場／客場觀眾配色：遊戲內建配色檔，依球隊編號查表（0x4b872f3）
B='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
ID=dict(lad=0xfb,nyy=0xfc,bos=0xfd,hou=0xfe,sd=0xff,nym=0x100,phi=0x101,atl=0x102,bal=0x103,chc=0x104,tex=0x105,sea=0x112,tor=0x113,cle=0x114,mil=0x115,ari=0x116,min=0x117,kc=0x118,det=0x119,sf=0x11a,tb=0x11b,cin=0x11c,stl=0x11d,pit=0x11e,laa=0x11f,mia=0x120,wsh=0x121,oak=0x122,col=0x123,chw=0x124)
C=dict(WHT=15,BLK=16,RED=17,PNK=18,PPL=19,BLU=20,AQU=21,GRN=22,GYL=23,YEL=24,ORN=25)
T=dict(lad='BLU',nyy='BLU',bos='RED',hou='ORN',sd='YEL',nym='BLU',phi='RED',atl='RED',bal='ORN',chc='BLU',tex='BLU',sea='AQU',tor='BLU',cle='RED',mil='BLU',ari='RED',min='RED',kc='BLU',det='BLU',sf='ORN',tb='AQU',cin='RED',stl='RED',pit='YEL',laa='RED',mia='AQU',wsh='RED',oak='GRN',col='PPL',chw='BLK')
def patches():
  # 季賽裡球隊結構 +0x31c 是被取代那支日職隊的觀眾色：編號 0xf5~0x124 一律不用它，走編號表
  from asm import asm
  H=0x2e68d04;hk=[(H,asm(H,'cbz x3,L1\nsub w8,w2,#0xf5\ncmp w8,#0x2f\nb.hi L2\nL1:\nb 0x2b71420\nL2:\nb 0x2b713f4')),(0x2b713f0,asm(0x2b713f0,'b %#x'%H))]
  b=open(B,'rb').read(0x4b87500)
  return hk+[(0x4b872f3+ID[k],bytes([b[0x4b872d9+C[c]]-11])) for k,c in T.items()]
if __name__=='__main__':print(patches()[:3],len(patches()))

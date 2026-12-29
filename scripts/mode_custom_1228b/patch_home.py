import struct
# 主場：中職與沒有自己球場的大聯盟隊，依代表色配日職球場（執行期表＋顯示表一起改；只改綁定，不動球場檔）
# 0 神宮 1 馬自達 2 東京巨蛋 3 橫濱 5 甲子園 7 ZOZO 8 西武巨蛋 0xc 樂天宮城
H={0xf5:0xc,0xf6:3,0xf7:2,0xf8:5,0xf9:1,0xfa:0, 0x124:7,0x122:0,0x11b:8,0x121:1}
RT=[(0x51BFE60,0x112,15),(0x51C0040,0xf5,17),(0x51C0728,0x121,6)]
def row(t):return t-0xf5 if t<0x106 else t-0x112+17 if t<0x121 else t-0x121+55
def patches():
  r=[]
  for t,s in H.items():
    v=struct.pack('<I',s);n=0
    for T,a,k in RT:
      if a<=t<a+k:r.append((T+32*(t-a)+4,v));n+=1
    assert n==1;r.append((0x5ACAE08+row(t)*0x70+0x58,v))
  return r

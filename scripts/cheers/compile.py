# 譜（json）→ vpad 指令。起點：應援曲清單畫面，游標在要寫入的空白欄位上。
import json, sys
ROWS = ['A5','G#5','G5','F#5','F5','E5','D#5','D5','C#5','C5','B4','A#4','A4','G#4','G4','F#4','F4',
        'E4','D#4','D4','C#4','C4','B3','A#3','A3','G#3','G3','F#3','F3']
song = json.load(open(sys.argv[1], encoding="utf-8"))
upto = int(sys.argv[2]) if len(sys.argv) > 2 else song["bars"]
since = int(sys.argv[3]) if len(sys.argv) > 3 else 0   # 續打：前 since 個音符已在編輯器裡、游標停在最後一個後面
out = []
def tap(k, n=1):
    if n > 0: out.append(f"tap {k} {n}")
def wait(ms): out.append(f"wait {ms}")
col = row = 0
done = song["notes"][:since]
if done: col, row = done[-1][0] + done[-1][1], ROWS.index(done[-1][2])

if not since:
    tap("A"); wait(3000)                      # 開新曲
    tap("DOWN"); wait(300)                    # 到速度標記
    tap("X"); wait(600)                       # 上方選單（落在「存檔」）
    tap("RIGHT", 7); wait(300)                # 音符模式鈕
    tap("A"); wait(500); tap("A"); wait(500)  # 維持 16 分音符
    tap("RIGHT"); wait(300); tap("A"); wait(800)   # 速度選項（停在「普通」）
    if song["tempo"] == "fast":
        tap("DOWN"); wait(300); tap("A"); wait(1200)   # 預設「快」
    else:
        tap("DOWN", 2); tap("A"); wait(1000)      # 自訂
        tempo = song["tempo"]
        tap("UP" if tempo > 190 else "DOWN", abs(tempo - 190)); wait(300)
        tap("A"); wait(1000)                      # OK
    tap("DOWN"); wait(300); tap("DOWN", 2); wait(300)   # 進格線最上列、第 1 格
for start, length, pitch in song["notes"][since:]:
    if start >= upto * 16: break
    r = ROWS.index(pitch)
    tap("DOWN" if r > row else "UP", abs(r - row)); row = r
    tap("RIGHT", start - col)
    if length == 1: tap("A")
    else:
        out.append("down A"); tap("RIGHT", length - 1); out.append("up A")
    col = start + length
wait(800)
print("\n".join(out))

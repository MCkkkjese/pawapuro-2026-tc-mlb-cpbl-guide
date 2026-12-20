# 把逐小節判讀結果（每小節 16 格，可看到下一小節前 6 格）合併成整首譜
import json, sys
RAW = {1:"0:2:D#5 2:2:D5 4:2:D#5 6:2:D5 8:6:C5 14:4:D#5",
2:"0:2:D#5 2:2:D5 4:2:D#5 6:2:D5 8:6:C5 16:4:D5",
3:"0:4:D5 4:2:D5 6:2:D#5 8:2:F5 10:4:D5 14:2:C5 16:6:A#4",
4:"0:10:A#4",
5:"0:2:D#5 2:2:D5 4:2:D#5 6:2:D5 8:6:C5 14:4:D#5",
6:"0:2:D#5 2:2:D5 4:2:D#5 6:2:D5 8:6:C5 16:4:D5",
7:"0:4:D5 4:2:D5 6:2:D#5 8:2:F5 10:2:D#5 12:2:F5 14:8:G5",
8:"0:12:G5",
9:"0:4:C5 4:2:C5 6:2:D#5 8:2:D5 10:4:A#4 14:4:C5 18:4:C5",
10:"0:2:C5 2:4:C5 6:2:D#5 8:4:D5 12:4:A#4",
11:"0:4:C5 4:2:C5 6:2:D5 8:2:D#5 10:4:F5 14:8:G5",
12:"0:12:G5",
13:"0:4:F5 4:2:F5 6:2:F5 8:2:D#5 10:4:D5 14:4:D#5 18:4:D#5",
14:"0:2:D#5 2:4:D#5 6:2:D#5 8:4:D5 12:4:C5",
15:"0:4:D5 4:2:D5 6:2:D#5 8:3:F5 11:3:D5 14:2:A#4 16:6:C5",
16:"0:12:C5"}
notes, end = [], 0
for bar in range(1, 21):
    for tok in RAW.get(bar, "").split():
        s, n, p = tok.split(":"); s, n = int(s), int(n)
        if s >= 16: continue
        a = (bar - 1) * 16 + s
        if a < end:            # 上一小節跨過來的尾巴
            if a + n > end:    # 上一小節只看得到 6 格，尾巴比看到的長
                assert notes[-1][2] == p, (bar, tok, end)
                end = a + n; notes[-1][1] = end - notes[-1][0]
            continue
        notes.append([a, n, p]); end = a + n
json.dump({"name": "陳傑憲", "tempo": 200, "bars": 20, "source": "youtube aMknkR9DJBM 12:18", "notes": notes},
          open("chen_chieh_hsien.json", "w"), ensure_ascii=False)
from collections import Counter
print(len(notes), "notes; lengths", sorted(Counter(n for _, n, _ in notes).items()), "end", end)

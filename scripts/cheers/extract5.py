import json, glob, os, re
from extract_common import ROWS, strings
pool = []
for path in glob.glob(os.path.expanduser("~/.claude/projects/-Applications/ae888967*.jsonl")):
    for line in open(path, encoding="utf-8"):
        if "SONG3|" in line:
            for s in strings(json.loads(line)): pool += re.findall(r'SONG3\|20\|[0-9,;]+', s)
def get(head):
    hit = [m for m in pool if m.startswith("SONG3|20|" + head)]
    assert hit, head
    return [list(map(int, x.split(","))) for x in hit[-1].split("|")[2].split(";")]
# 開頭「從哪裡播放」對話框造成的重複小節要拿掉
bro = [[a - 16 if a >= 32 else a, l, r] for a, l, r in get("0,4,0;10,2,8") if not 16 <= a < 32]
war = [[a + 16, l, r] for a, l, r in get("72,24,10;96,8,12")]
canon = get("0,10,4;10,2,2")
for slot, name, tempo, d in [(33, "我的兄弟", 190, bro), (34, "勝利卡農", 160, canon), (35, "兄弟戰歌", "fast", war)]:
    notes = [[a, l, ROWS[r]] for a, l, r in d]
    for p, q in zip(notes, notes[1:]): assert p[0] + p[1] <= q[0], (name, p, q)
    bars = (notes[-1][0] // 16) + 1
    json.dump({"name": name, "slot": slot, "tempo": tempo, "bars": bars, "notes": notes}, open(f"songs/{slot}_{name}.json", "w"), ensure_ascii=False)
    print(slot, name, tempo, bars, "bars", len(notes), "notes", notes[:4], notes[-2:])

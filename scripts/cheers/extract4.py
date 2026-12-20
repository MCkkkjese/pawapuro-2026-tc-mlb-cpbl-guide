import json, glob, os, re
from extract_common import ROWS, strings
pool = []
for path in glob.glob(os.path.expanduser("~/.claude/projects/-Applications/ae888967*.jsonl")):
    for line in open(path, encoding="utf-8"):
        if "SONG3|" in line:
            for s in strings(json.loads(line)): pool += re.findall(r'SONG3\|20\|[0-9,;]+', s)
def get(head, must=""):
    hit = [m for m in pool if m.startswith("SONG3|20|" + head) and must in m]
    assert hit, head
    return [list(map(int, x.split(","))) for x in hit[-1].split("|")[2].split(";")]
bars = ["0:4:7 4:2:5 6:4:4 10:2:5 12:4:7"]*3 + [""] + ["0:4:7 4:2:5 6:4:4 10:2:5 12:4:7"]*3 + [""] + """0:6:7 6:10:12
0:4:12 4:4:14 8:4:9 12:2:11 14:2:9
0:6:11 6:10:12
0:16:12
0:6:7 6:10:12
0:4:12 4:2:12 6:2:12 8:2:7 10:4:8 14:2:7
0:16:5
0:16:5
0:4:7 4:2:5 6:10:4
0:16:4
0:4:5 4:2:7 6:10:11
0:12:11 12:2:11 14:2:12
0:6:14 6:6:11 12:4:7
0:8:8 8:4:7 12:4:5
0:6:5 6:10:7
0:16:7""".split("\n")
manual = []
for i, b in enumerate(bars):
    for t in b.split():
        a, l, r = map(int, t.split(":")); a += i*16
        p = manual[-1] if manual else None
        if l == 16 and a % 16 == 0 and p and p[2] == r and p[0] + p[1] == a: p[1] += l   # 跨小節長音
        else: manual.append([a, l, r])
again = get("12,2,12;14,2,12;16,4,12")
j = again.index([128, 1, 0]); assert again[j+1] == [129, 15, 0]; again[j:j+2] = [[128, 16, 0]]
songs = [(26, "制霸天下", 175, get("16,2,8;18,4,3")), (27, "誰與爭鋒", 190, get("0,4,9;4,4,11;8,4,9;12,4,6;16,4,9;20,4,11;24,4,9;32,4,9", "96,12,9;271,2,2")),
         (28, "登峰造極", 170, get("8,2,15;10,4,15")), (29, "猛象出擊", 165, get("6,4,15;10,2,13")), (30, "黃潮再起", 180, again),
         (31, "兄弟精神", 190, get("2,20,7;23,3,5")), (32, "黃潮來襲", 190, manual), (33, "藍色狂潮", 165, get("0,2,10;2,2,10;4,2,10", "160,4,3;164,4,3"))]
for slot, name, tempo, d in songs:
    notes = [[a, l, ROWS[r]] for a, l, r in d]
    for p, q in zip(notes, notes[1:]): assert p[0] + p[1] <= q[0], (name, p, q)
    json.dump({"name": name, "slot": slot, "tempo": tempo, "bars": 20, "notes": notes}, open(f"songs/{slot}_{name}.json", "w"), ensure_ascii=False)
    print(slot, name, tempo, len(notes), "notes, last", notes[-1])

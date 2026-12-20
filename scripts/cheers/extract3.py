import json, glob, os, re
from extract_common import ROWS, strings
want = {23: ("龍之怒吼", 163, "|20|0,2,16;2,1,16"), 24: ("藍色風暴", 155, "|20|0,3,8;4,3,8")}
pool = []
for path in glob.glob(os.path.expanduser("~/.claude/projects/-Applications/ae888967*.jsonl")):
    for line in open(path, encoding="utf-8"):
        if "|20|0," in line: pool += [s for s in strings(json.loads(line)) if "|20|0," in s]
for slot, (name, tempo, head) in want.items():
    for s in pool:
        m = re.search(re.escape(head) + r'[0-9,;]*(?=")', s)
        if m: break
    else: raise SystemExit("not found " + name)
    data = m.group(0).split("|")[2]
    notes = [[int(a), int(l), ROWS[int(r)]] for a, l, r in (x.split(",") for x in data.split(";"))]
    for p, q in zip(notes, notes[1:]): assert p[0] + p[1] <= q[0]
    json.dump({"name": name, "slot": slot, "tempo": tempo, "bars": 20, "notes": notes}, open(f"songs/{slot}_{name}.json", "w"), ensure_ascii=False)
    print(slot, name, tempo, len(notes), "notes, last", notes[-1])

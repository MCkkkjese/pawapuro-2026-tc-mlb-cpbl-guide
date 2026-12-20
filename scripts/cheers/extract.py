import json, glob, os
ROWS = ['A5','G#5','G5','F#5','F5','E5','D#5','D5','C#5','C5','B4','A#4','A4','G#4','G4','F#4','F4','E4','D#4','D4','C#4','C4','B3','A#3','A3','G#3','G3','F#3','F3']
TEMPO = {'吉力吉撈':150,'林家正':150,'蔣少宏':185,'鄭宗哲':160,'林子偉':100,'張育成':120,'吳念庭':190,'江坤宇':200,'林安可':183,'陳晨威':155,'張政禹':178,'宋晟睿':190,'台灣尚勇':177}
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
found = None
for path in glob.glob(os.path.expanduser("~/.claude/projects/-Applications/ae888967*.jsonl")):
    for line in open(path, encoding="utf-8"):
        if "|bad" not in line: continue
        for s in strings(json.loads(line)):
            for cand in (s, s.split("\n\n(captured")[0]):
                c = cand.strip()
                if c.startswith('"'):
                    try: c = json.JSONDecoder().raw_decode(c)[0]
                    except ValueError: continue
                if c.startswith("吉力吉撈|16|"): found = c
assert found, "not found"
os.makedirs("songs", exist_ok=True)
for i, name in enumerate(TEMPO, start=2):
    row = next(l for l in found.split("\n") if l.startswith(name + "|"))
    _, bars, _, data = row.split("|")
    notes = [[int(a), int(l), ROWS[int(r)]] for a, l, r in (x.split(",") for x in data.split(";"))]
    for p, q in zip(notes, notes[1:]): assert p[0] + p[1] <= q[0], (name, p, q)
    json.dump({"name": name, "slot": i, "tempo": TEMPO[name], "bars": int(bars), "notes": notes},
              open(f"songs/{i:02d}_{name}.json", "w"), ensure_ascii=False)
    print(i, name, TEMPO[name], bars, "bars", len(notes), "notes")

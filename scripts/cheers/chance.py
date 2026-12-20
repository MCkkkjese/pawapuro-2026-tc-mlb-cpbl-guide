import sys
plans = {1: [["DOWN"], ["RIGHT","UP","UP"], ["LEFT"]+["DOWN"]*6],
         2: [["UP","UP"], ["DOWN"], ["UP"]*4+["RIGHT"]],
         3: [["UP","UP"], ["LEFT"]+["DOWN"]*8, ["UP"]*5+["RIGHT"]]}
g = int(sys.argv[1]); out = ["wait 1500"]
for i, m in enumerate(plans[g]):
    if not (g == 1 and i == 0): out += ["tap DOWN", "wait 500", "tap A", "wait 1500"]
    for k in m: out += [f"tap {k}", "wait 200"]
    out += ["wait 400", "tap A", "wait 1500"]
print("\n".join(out))

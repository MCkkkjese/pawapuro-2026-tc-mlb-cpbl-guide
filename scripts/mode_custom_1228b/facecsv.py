import json,csv
H='姓名,膚色,髮型,髮色,鬍子,生日,可信度'.split(',');G={}
for l in open('/Users/wayne/.claude/projects/-Applications/ae888967-c092-4d49-9fa5-999dfac76151.jsonl',encoding='utf8'):
  if 'tool_result' not in l or 'gemini.google.com' not in l or '鬍子,生日' not in l and '2006-' not in l:continue
  c=json.loads(l).get('message',{}).get('content')
  if not isinstance(c,list):continue
  for q in c:
    if q.get('type')!='tool_result':continue
    for t in (q['content'] if isinstance(q['content'],list) else [{'text':q['content']}]):
      x=t.get('text','')
      if x[:1]!='"':continue
      for r in csv.reader(json.JSONDecoder().raw_decode(x)[0].split('\n')):
        if len(r)!=7 or r[0].endswith('全名'):continue
        o=G.get(r[0]);G[r[0]]=[b or a for a,b in zip(o,r)] if o else r
w=csv.writer(open('/Volumes/威中Mac/實況野球2026/data_2026/選秀新秀_美職長相_gemini.csv','w',newline=''));w.writerow(H);w.writerows(G.values());print(len(G),'有長相',sum(bool(r[1]) for r in G.values()))

# 用法: 救回.py 我_53251 <第一句原樣> <保留到的定位點> <上傳檔> <前500或後500>  從對話紀錄取回被擋的一批，去掉後面放錯的定位點再存
import json,sys,subprocess
n,first,keep,p,half=sys.argv[1:6];t=None
for l in open('/Users/wayne/.claude/projects/-Applications/ae888967-c092-4d49-9fa5-999dfac76151.jsonl'):
    if n+' <<' not in l:continue
    try:c=json.loads(l).get('message',{}).get('content')
    except Exception:continue
    for b in c if isinstance(c,list) else []:
        s=(b.get('input')or{}).get('command','') if b.get('type')=='tool_use' else ''
        if f"{n} <<'E'\n@{n[2:]}\n{first}\n" in s:t=s
t=[x for x in t.split(f"{n} <<'E'\n")[1].split('\nE\n')[0].split('\n') if not(x[:1]=='@' and int(x[1:])>int(keep))]
z=[x for x in t if x[:1]!='@']
j=[x.split('\t') for x in open(f'上傳/{p}.txt').read().split('===資料===\n')[1].split('\n') if x]
j=j[:500] if half=='前' else j[500:]
print(len(z),len(j));assert len(z)==len(j)==500
k=int(keep)-int(n[2:])
for i in list(range(k,min(k+14,500)))+list(range(k+14,500,12)):print(j[i][0],j[i][2],'→',z[i])
print(subprocess.run(['python3','存我翻的.py',n],input='\n'.join(t)+'\n',capture_output=True,text=True))

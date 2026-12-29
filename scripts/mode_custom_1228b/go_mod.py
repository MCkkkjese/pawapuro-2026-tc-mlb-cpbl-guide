import json,os,subprocess,sys,time,glob
Z=os.getcwd();T='/Volumes/威中Mac/實況野球2026/模式測試'
d=json.load(open('launch.json'));e=d['env'];L='/Volumes/威中Mac/本地switch/games/2026-2027'
for k,v in list(e.items()):
  if v.startswith(L+'/'):
    e[k]=v.replace(L+'/image/mac',T+'/mac').replace(L,T)
e.update(S2A_NS2_SOCKET=Z+'/qt.cmd.sock',S2A_DOCS=T+'/run',S2A_FOCUS_PAUSE='0',S2A_FRONT_NO_ACTIVATE='1',S2A_UNATTENDED='1',S2A_RES_SCALE='1',S2A_AUDIO_VOLUME='0',
 S2A_PROGRESS=T+'/run/progress.tsv',S2A_RETURN_MARKER=T+'/run/ret.flag',S2A_JOB_TMP=T+'/run',S2A_USER_SHCACHE=T+'/run/sh',S2A_GAME_COVER=T+'/cover.jpg',
 DYLD_INSERT_LIBRARIES=Z+'/memsrv.dylib:'+Z+'/ghost.dylib',MEMSRV=Z+'/mem.sock')
e.pop('S2A_XBOX_GIP_SOCKET',None);e.pop('S2A_LAUNCH_CTX',None)
for a in sys.argv[1:]:
  k,v=a.split('=',1);e[k]=v
os.system("pkill -f scratchpad/vpadt; rm -f qt.cmd*")
subprocess.Popen([Z+'/vpadt','run',Z+'/qt.cmd'],stdout=open('vpadt.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
time.sleep(.3)
p=subprocess.Popen([d['argv'][0],T+'/mac'],executable=d['exe'],env=e,stdout=open('host.log','w'),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,cwd=T,start_new_session=True)
open('host.pid','w').write(str(p.pid));print(p.pid)

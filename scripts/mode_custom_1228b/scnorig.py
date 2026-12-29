import sys;sys.path[:0]=['/Volumes/威中Mac/實況野球2026/libs']
import rdblib;ri=rdblib.RdiIndex()
for n in sys.argv[1:]:open('scn/'+n+'.CHK','wb').write(ri.read_chk(n+'.CHK')[1]);print(n+'.CHK=scn/'+n+'.CHK')

import json,subprocess,os
from tr import tr
_p='人名漢字.json';_d=json.load(open(_p)) if os.path.exists(_p) else {}
def c(s):return _d.get(s,s)

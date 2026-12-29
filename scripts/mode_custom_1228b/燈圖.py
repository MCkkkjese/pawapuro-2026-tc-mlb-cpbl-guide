import sys;_c=sys.argv[1:];sys.argv=['x']
src=open('燈修.py').read().split("if __name__")[0];exec(src.replace("os.path.dirname(os.path.abspath(__file__))","'/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b'"));os.chdir(Z)
def SB(f):return J.Body(open(f,'rb').read())
if __name__=='__main__':
    B=SB(_c[0]);
    for i,t in B.T.items():
        if not t['name'].startswith('EM'):
            d=B.tdict(i);print(i,{k:d[k] for k in d if k in('name','w','h','fmt','slot','mips','blob')})

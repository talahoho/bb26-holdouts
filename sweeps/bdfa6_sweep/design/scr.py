import sys,subprocess,resource,time
from concurrent.futures import ThreadPoolExecutor
L=[l for l in open(sys.argv[1]).read().split('\n') if l]
def run(part,v):
    return subprocess.run(['./bdfa6','v_%s.txt'%v],input='\n'.join(part)+'\n',capture_output=True,text=True).stdout
for v in sys.argv[2:]:
    a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    with ThreadPoolExecutor(2) as ex: out=''.join(ex.map(lambda p:run(p,v),[L[i::20] for i in range(20)]))
    open('out_%s.txt'%v,'w').write(out)
    n=sum(l[0]=='P' for l in out.split('\n') if l); c=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a
    print(v,'proofs',n,'of',len(L),'cpu %.0fs'%c,'per core-h %.0f'%(n/max(c,1)*3600),flush=True)

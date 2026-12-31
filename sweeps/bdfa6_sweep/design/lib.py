import subprocess,random,time,sys
from concurrent.futures import ThreadPoolExecutor
def kv(l): return dict(t.split('=') for t in l.split())
def S(d): return ' '.join('%s=%s'%x for x in d.items())
def evaluate(rungs,machines,tag,nsplit=40):
    """hits[rung] = set of ids; secs[rung] = total engine seconds."""
    f='tmp_%s.txt'%tag
    open(f,'w').write('\n'.join(rungs)+'\n')
    def run(part): 
        return subprocess.run(['/home/claude/bb26-holdouts/sweeps/bdfa6_sweep/bdfa6',f,'--all'],input='\n'.join(part)+'\n',capture_output=True,text=True).stdout
    hits=[set() for _ in rungs]; secs=[0.0]*len(rungs)
    with ThreadPoolExecutor(2) as ex:
        for out in ex.map(run,[machines[i::nsplit] for i in range(nsplit)]):
            for l in out.split('\n'):
                if l.startswith('R '):
                    _,i,k,res,us,a,b=l.split(); k=int(k); secs[k]+=float(us)/1e6
                    if res=='1': hits[k].add(i)
    return hits,secs
def load(p): return [l for l in open(p).read().split('\n') if l and l[0]!='#']

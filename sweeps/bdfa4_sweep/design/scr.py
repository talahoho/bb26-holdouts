import subprocess,sys,hashlib,time,json,os
from concurrent.futures import ThreadPoolExecutor
L=[l for l in open('/home/claude/bb26-holdouts/sweeps/bdfa3_sweep/ladder.txt').read().split('\n') if l]
def P(r): return dict(t.split('=') for t in r.split())
def S(d): return ' '.join('%s=%s'%kv for kv in d.items())
def run(r,pool='p4k',binary='./bdfa4'):
    n='/dev/shm/r'+hashlib.md5((r+pool).encode()).hexdigest()[:12]; open(n,'w').write(r+'\n'); t=time.time()
    p=subprocess.run([binary,n],stdin=open(pool),capture_output=True,text=True); os.unlink(n)
    assert p.returncode==0,(r,p.stderr)
    return set(l.split()[1] for l in p.stdout.split('\n') if l.startswith('P ')), time.time()-t
def family(name,mods,bases,pool='p4k'):
    jobs=[S(dict(P(L[b]),**{k:str(v) for k,v in mods(P(L[b])).items()})) for b in bases]
    with ThreadPoolExecutor(2) as ex: res=list(ex.map(lambda r:run(r,pool),jobs))
    u=set().union(*[x for x,t in res]); t=sum(t for x,t in res)
    print('%-28s proofs %4d  time %.1fs'%(name,len(u),t),flush=True); return u

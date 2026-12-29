import subprocess,time,random,json,os,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
def P(r): return {k:int(v) for k,v in (t.split('=') for t in r.split())}
def S(d): return ' '.join('%s=%d'%kv for kv in d.items())
def ev(r,pool,binary='./bdfa3',limit=300):
    name='/dev/shm/r%d_%s'%(os.getpid(),hashlib.md5(r.encode()).hexdigest()[:10])
    open(name,'w').write(r+'\n'); t=time.time()
    try: p=subprocess.run([binary,name],stdin=open(pool),capture_output=True,text=True,timeout=limit)
    except subprocess.TimeoutExpired: os.unlink(name); return dict(r=r,p=[],t=1e9,rc=-9)
    os.unlink(name)
    return dict(r=r,p=[l.split()[1] for l in p.stdout.split('\n') if l.startswith('P ')],t=time.time()-t,rc=p.returncode)
L=open('/home/claude/bb26-holdouts/sweeps/bdfa2_sweep/ladder.txt').read().split('\n')[:-1]

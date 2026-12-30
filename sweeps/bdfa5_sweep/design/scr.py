import subprocess,sys,hashlib,time,json,os
from concurrent.futures import ThreadPoolExecutor
def lad(k): return [l for l in open('/home/claude/bb26-holdouts/sweeps/%s_sweep/ladder.txt'%k).read().split('\n') if l and l[0]!='#']
L=lad('bdfa4')
def P(r): return dict(t.split('=') for t in r.split())
def S(d): return ' '.join('%s=%s'%kv for kv in d.items())
def ev(r,pool='D',binary='./bdfa5'):
    n='/dev/shm/r'+hashlib.md5((r+pool+str(os.getpid())).encode()).hexdigest()[:14]; open(n,'w').write(r+'\n')
    p=subprocess.run([binary,n,'--all'],stdin=open(pool),capture_output=True,text=True); os.unlink(n)
    if p.returncode: return {'r':r,'bad':p.stderr[:200],'w':{},'t':99}
    R=[l.split() for l in p.stdout.split('\n') if l.startswith('R ')]
    return {'r':r,'t':sum(int(x[4]) for x in R)/1e6,'w':{x[1]:[int(x[4]),int(x[5]),int(x[6])] for x in R if x[3]=='1'}}
def many(rs,pool='D'):
    with ThreadPoolExecutor(2) as ex: return list(ex.map(lambda r:ev(r,pool),rs))
def fam(name,mods,bases):
    res=many([S(dict(P(L[b]),**{k:str(v) for k,v in mods(P(L[b]),i).items()})) for i,b in enumerate(bases)])
    u=set().union(*[set(d['w']) for d in res]); t=sum(d['t'] for d in res)
    bad=[d['bad'] for d in res if 'bad' in d]
    print('%-24s proofs %4d  time %.1fs %s'%(name,len(u),t,bad[:1]),flush=True); return u

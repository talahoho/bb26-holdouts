import json,subprocess,time,os
from concurrent.futures import ThreadPoolExecutor
pick=json.load(open('more.json'))
pool=open('e12').read()
def one(a):
    i,r,S_,T=a
    b=dict(t.split('=') for t in r.split() if t.split('=')[0] not in('pds','Rn','Rm','Ra','Rz','pc','pcR','cg','cgm'))
    b.update(S=str(S_),T=str(T)); r2=' '.join('%s=%s'%x for x in b.items())
    f='/dev/shm/mo%d_%d'%(i,T); open(f,'w').write(r2+'\n')
    p=subprocess.run(['./bdfa4c',f,'--all'],input=pool,capture_output=True,text=True,check=True).stdout
    R=[x.split() for x in p.split('\n') if x.startswith('R ')]
    d={'r':r2,'i':i+100,'T':T,'t':sum(int(x[4]) for x in R)/1e6,'w':{x[1]:[int(x[4]),int(x[5]),int(x[6])] for x in R if x[3]=='1'}}
    open('lo.jsonl','a').write(json.dumps(d)+'\n')
jobs=[(i,r,S_,T) for S_,T in ((2000,30000),(1200,15000)) for i,r in enumerate(pick)]
with ThreadPoolExecutor(2) as ex: list(ex.map(one,jobs))
print('done')
pick=json.load(open('greedy.json'))[:12]; jobs=[(i,r,800,8000) for i,r in enumerate(pick)]
with ThreadPoolExecutor(2) as ex: list(ex.map(one,jobs))
print('done2')

import sys,subprocess,json,time,random
sys.path.insert(0,'/home/claude/bb26-holdouts/tools/deciders')
import blockdfa_pds_check as C
from lib import load
def cert(m,mid,rung):
    open('/tmp/w/one.rung','w').write(rung+'\n')
    out=subprocess.run(['/tmp/w/bdfa6','/tmp/w/one.rung','--cert'],input='%s %s\n'%(mid,m),capture_output=True,text=True).stdout
    for l in out.split('\n'):
        if l.startswith('CERT '): return json.loads(l.split(' ',2)[2])
if __name__=='__main__':
    M=dict(l.split() for l in load('nb.txt'))
    E=[json.loads(l) for l in open('evals.jsonl')]
    random.seed(int(sys.argv[2]))
    pairs=[(r,i) for r in E for i in r['h']]
    bad=0;t=time.time()
    for r,i in random.sample(pairs,min(int(sys.argv[1]),len(pairs))):
        c=cert(M[i],i,r['r'])
        ok,msg,st=C.check(M[i],c) if c else (False,'none',0)
        if not ok: bad+=1; print(i,msg,r['r'])
    print('checked',min(int(sys.argv[1]),len(pairs)),'bad',bad,time.time()-t)

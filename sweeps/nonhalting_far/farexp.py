import sys,time,json,random,os
from multiprocessing import Pool
import os as _os
_R=_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
sys.path.insert(0,_os.environ.get('FAR_DIR',_os.path.join(_R,'tools','deciders')));sys.path.insert(0,_os.path.join(_R,'tools'))
import far
CFG={}
for d in (2,3,4,5,6,7,8):
    for sh in (0,1):
        for det in (0,1):
            for c in (300,1500,6000,24000,100000):
                CFG['d%d%s%s_c%d'%(d,'s' if sh else '','D' if det else '',c)]=(d,bool(sh),bool(det),c)
def work(a):
    s,name=a;d,sh,det,c=CFG[name];t=time.time();r=far.decide(s,d,sh,det,c)
    return (s,name,r['result'],round(time.time()-t,4))
if __name__=='__main__':
    names=sys.argv[1].split(',');n=int(sys.argv[2]);out=sys.argv[3]
    random.seed(11);L=[l.split('\t')[1] for l in open(os.environ['SURV'])] if os.environ.get('SURV') else [l.split()[0] for l in __import__('gzip').open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'data','holdouts_389503.txt.gz'),'rt') if l.strip()]
    S=random.sample(L,min(len(L),max(n,1000)))[:n]
    done=set()
    if os.path.exists(out):
        for l in open(out):
            x=json.loads(l);done.add((x[0],x[1]))
    jobs=[(s,nm) for nm in names for s in S if (s,nm) not in done]
    with Pool(2) as p, open(out,'a') as f:
        for r in p.imap_unordered(work,jobs,chunksize=20): f.write(json.dumps(r)+'\n');f.flush()

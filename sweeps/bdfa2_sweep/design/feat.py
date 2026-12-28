import subprocess,random,time,json,sys,os
from concurrent.futures import ThreadPoolExecutor
import itertools
CNT=itertools.count()
def P(s): return {k:int(v) for k,v in (t.split('=') for t in s.split())}
def S(d): return ' '.join(f'{k}={v}' for k,v in d.items())
def ev(r,pool):
    f=f'/tmp/p/rg_{next(CNT)}_{os.getpid()}'; open(f,'w').write(r+'\n'); t=time.time()
    o=subprocess.run(['/tmp/p/bdfa4',f],stdin=open(pool),capture_output=True,text=True); os.remove(f)
    if o.returncode: print('ERR',r,o.stderr,o.returncode)
    return {'r':r,'t':time.time()-t,'p':[l.split()[1] for l in o.stdout.split('\n') if l.startswith('P ')]}
def valid(d):
    d.setdefault('off',0)
    d['off']=d['off']%d['b']
    return d
def mutate(d,feat,g):
    d=dict(d)
    if feat=='base':
        k=g.choice(['b','Ln','Lm','La','Lz','Rn','Rm','Ra','Rz','pm'])
        lim={'b':(1,6),'Ln':(1,6),'Rn':(1,6),'Lm':(1,4),'Rm':(1,4),'La':(1,5),'Ra':(1,5),'Lz':(0,3),'Rz':(0,3),'pm':(0,4)}[k]
        d[k]=g.choice([x for x in range(lim[0],lim[1]+1) if x!=d.get(k,0)])
    elif feat.startswith('ex'): d['ex']=int(feat[2:])
    elif feat.startswith('ev'): d['ev']=int(feat[2:]); d['vm']=max(d['vm'],2) if d['vm']>1 else g.choice([2,3])
    elif feat=='keep': d['keep']=1
    elif feat.startswith('rg'): d['rg']=int(feat[2:])
    elif feat.startswith('deep'): d['deep']=int(feat[4]); d['cs']=int(feat[6])
    elif feat.startswith('bag'): d['bag']=int(feat[3:])
    elif feat.startswith('pmw'): d['pmw']=int(feat[3:]); d['pm']=d['pm'] if d['pm']>1 else g.choice([2,3])
    elif feat=='off': d['b']=max(d['b'],2); d['off']=g.randrange(1,d['b'])
    elif feat=='cap': d['S']=4000; d['T']=60000
    elif feat=='mir': d['mir']=1-d['mir']
    return valid(d)

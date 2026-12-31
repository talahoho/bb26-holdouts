import sys,json,collections,random,time
sys.path.insert(0,'/home/claude/bb26-holdouts/tools/deciders')
import blockdfa_pds_check as C
from vf import cert
from lib import load
M=dict(l.split() for l in load('nb.txt')+load('rand.txt'))
H=collections.defaultdict(set)
for f in ('evals.jsonl','rand_evals.jsonl'):
    for l in open(f):
        e=json.loads(l); H[e['r']]|=set(e['h'])
bad=ok=0; t=time.time(); none=0
for k,r in enumerate(load('/home/claude/bb26-holdouts/sweeps/bdfa6_sweep/ladder.txt')):
    C.parse_rung(r); ids=sorted(H[r]); 
    if not ids: none+=1
    for i in random.Random(k).sample(ids,min(3,len(ids))):
        c=cert(M[i],i,r); good,msg,_=C.check(M[i],c) if c else (False,'none',0)
        ok+=good; bad+=not good
        if not good: print(k,i,msg)
print('ok',ok,'bad',bad,'rungs without hit',none,time.time()-t)

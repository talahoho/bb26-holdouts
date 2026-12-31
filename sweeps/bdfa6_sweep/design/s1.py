from lib import *
import json,random
nb=load('nb.txt')
rungs=[]
for l in load('l5.txt')+load('l4.txt'):
    d=kv(l); d['S']=str(min(int(d.get('S',800)),1200)); d['T']=str(min(int(d.get('T',12000)),15000))
    for st in (2000,20000):
        e=dict(d,st=str(st))
        if S(e) not in rungs: rungs.append(S(e))
random.Random(3).shuffle(rungs)
done=open('evals.jsonl','a')
for i in range(0,len(rungs),29):
    t=time.time()
    h,s=evaluate(rungs[i:i+29],nb,'s1')
    for r,hh,ss in zip(rungs[i:i+29],h,s): done.write(json.dumps({'r':r,'h':sorted(hh),'s':ss,'set':'nb'})+'\n')
    done.flush(); print(i+29,len(rungs),time.time()-t,len(set().union(*h)),flush=True)

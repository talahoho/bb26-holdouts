from lib import *
import json
R=load('rand.txt')[12000:20000]; rungs=load('cand.txt')
for i in range(0,8000,1000):
    t=time.time(); h,s=evaluate(rungs,R[i:i+1000],'r2')
    with open('rand_evals.jsonl','a') as f:
        for r,hh,ss in zip(rungs,h,s): f.write(json.dumps({'r':r,'h':sorted(hh),'s':ss,'chunk':i})+'\n')
    print(i+1000,len(set().union(*h)),int(sum(s)),int(time.time()-t),flush=True)

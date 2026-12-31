import json,collections
rungs=[l for l in open('cand.txt').read().split('\n') if l]
rand=collections.defaultdict(set); secs=collections.defaultdict(float); n=collections.defaultdict(int); nb=collections.defaultdict(set)
for l in open('rand_evals.jsonl'):
    e=json.loads(l); r=e['r']; rand[r]|=set(e['h']); secs[r]+=e['s']; n[r]+=1000
for l in open('evals.jsonl'):
    e=json.loads(l)
    if e['set']=='rand' and e['chunk'] in range(0,10500,1500): rand[e['r']]|=set(e['h'])
    if e['set']=='nb': nb[e['r']]|=set(e['h'])
cost={r:secs[r]/n[r] for r in rungs}
cr=set(); cn=set(); left=list(rungs); order=[]; T=0
while left:
    best=max(left,key=lambda r:(len(rand[r]-cr)+0.12*len(nb[r]-cn)+0.02)/(cost[r]+.0003))
    gr=len(rand[best]-cr); gn=len(nb[best]-cn); cr|=rand[best]; cn|=nb[best]; left.remove(best); order.append(best); T+=cost[best]
    if len(order)%5==0 or not left: print(len(order),'rand',len(cr),'nb',len(cn),'ms/machine',round(T*1000,1),'sweep core-h',round(T*272482/3600,1))
open('order.txt','w').write('\n'.join(order)+'\n')

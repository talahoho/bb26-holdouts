import json
D=[json.loads(l) for l in open('lo.jsonl')]
for T in (60000,30000,15000,8000):
    X=[d for d in D if d['T']==T]; print(T,'sum proofs',sum(len(d['w']) for d in X),'time',round(sum(d['t'] for d in X)),'union',len(set().union(*[set(d['w']) for d in X])))
cov=set();pick=[];T=0
while len(pick)<60:
    d=max(D,key=lambda d:(len(set(d['w'])-cov)/(d['t']+1)))
    g=len(set(d['w'])-cov)
    if not g: break
    cov|=set(d['w']);T+=d['t'];pick.append(d)
    if len(pick)%4==0 or len(pick)<5: print(len(pick),'T%d'%d['T'],g,len(cov),'ms',round(T/12,1),'n/h(280k,2core)',round(len(cov)/12000*280862/(T/12000*280862/3600/2)),'wall h',round(T/12000*280862/3600/2,2))
json.dump(pick,open('greedy2.json','w'))

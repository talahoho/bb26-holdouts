import json,sys
def load(f): 
    return {x['r']:x for x in map(json.loads,open(f))}
def greedy(files,extra_t=0.0,stop=1):
    pools=[load(f) for f in files[0]]
    rows={}
    for i,d in enumerate(pools):
        for r,x in d.items():
            y=rows.setdefault(r,dict(r=r,set=set(),t=0,n=0))
            y['set']|={(i,m) for m in x['p']}; y['t']+=x['t'] if x['t']<1e8 else 150; y['n']+=1
    cov=set(); out=[]; rest=[y for y in rows.values()]
    while True:
        b=max(rest,key=lambda y:len(y['set']-cov)/(y['t']+0.2),default=None)
        if b is None or len(b['set']-cov)<stop: break
        new=len(b['set']-cov); cov|=b['set']; rest.remove(b); out.append((b,new,len(cov)))
    return out,cov

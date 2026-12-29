exec(open('feat.py').read())
A=[json.loads(l) for f in ('db5.jsonl',) for l in open(f)]
A.sort(key=lambda x:-len(x['p'])/(x['t']+1))
bases=[]; seen=set()
for x in A:
    d=P(x['r']); k=tuple(d.get(y,0) for y in ('Ln','Lm','La','ex','ev','mir'))
    if d['ex']==5 and k not in seen: seen.add(k); bases.append(d)
    if len(bases)==16: break
jobs=[]
for rg in [5,26]+list(range(32,49)):
    for b in bases:
        d=dict(b,rg=rg,rg2=0,gf=0,gm=2,gs=0); jobs.append(('c%d'%rg,S(d)))
    if rg>=32:
        for b in bases[:8]:
            d=dict(b,rg=rg,rg2=0,gf=1,gm=2,gs=0); jobs.append(('p%d'%rg,S(d)))
with ThreadPoolExecutor(2) as ex, open('screen6.jsonl','w') as f:
    for (n,r),x in zip(jobs,ex.map(lambda j:ev(j[1],'tr4','./bdfa6',40),jobs)):
        x['n']=n; f.write(json.dumps(x)+'\n'); f.flush()
import collections,glob
seen=set(m for f in glob.glob('*.jsonl') if f!='screen6.jsonl' for l in open(f) for m in json.loads(l)['p'])
U=collections.defaultdict(set)
for l in open('screen6.jsonl'):
    x=json.loads(l); U[x['n']]|=set(x['p'])
for n,u in sorted(U.items(),key=lambda x:-len(x[1])): print(n,len(u),len(u-seen),end='; ')
print('\nprev',len(seen),'now',len(seen|set().union(*U.values())))

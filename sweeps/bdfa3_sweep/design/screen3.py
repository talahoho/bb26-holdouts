exec(open('feat.py').read())
g=random.Random(3)
A=[json.loads(l) for f in ('screen.jsonl','db1.jsonl') for l in open(f)]
A=[x for x in A if x['p']]
for x in A: x['d']=P(x['r']); x['d'].pop('gm',None); x['d'].pop('gs',None)
A.sort(key=lambda x:-len(x['p'])/(x['t']+1))
# bases: strong settings with different history shapes
bases=[]; seen=set()
for x in A:
    d=x['d']; k=tuple(d.get(y,0) for y in ('Ln','Lm','La','ex','ev','mir'))
    if k not in seen: seen.add(k); bases.append(d)
    if len(bases)==20: break
F={}
for gf in (1,2,3,4,6,8,11,12,14): F['gf%d'%gf]=dict(gf=gf)
for gm in (3,4,8,16,64): F['gf5_%d'%gm]=dict(gf=5,gm=gm,wv=sum(((i*5+1)%7)<<(3*i) for i in range(1,6)))
for gm in (2,3,4): F['gf9_%d'%gm]=dict(gf=9,gm=gm)
for gm in (3,5): F['gf10_%d'%gm]=dict(gf=10,gm=gm,wv=0o3210)
for gm in (16,64): F['gf7_%d'%gm]=dict(gf=7,gm=gm,gs=gm); F['gf13_%d'%gm]=dict(gf=13,gm=gm,gs=gm)
jobs=[]
for n,f in F.items():
    for b in bases:
        d=dict(b); d.update(f); d['rg']=0; d['rg2']=0
        jobs.append((n,S(d)))
        if n in('gf1','gf3','gf9_2'):
            d=dict(d,rg=19 if n!='gf1' else 2); jobs.append((n+'r',S(d)))
with ThreadPoolExecutor(2) as ex, open('screen3.jsonl','w') as f:
    for (n,r),x in zip(jobs,ex.map(lambda j:ev(j[1],'tr4','./bdfa4',40),jobs)):
        x['n']=n; f.write(json.dumps(x)+'\n'); f.flush()
import collections
seen=set(m for f in ('screen.jsonl','db1.jsonl','screen2.jsonl') for l in open(f) for m in json.loads(l)['p'])
U=collections.defaultdict(set)
for l in open('screen3.jsonl'):
    x=json.loads(l); U[x['n']]|=set(x['p'])
for n,u in sorted(U.items(),key=lambda x:-len(x[1])): print(n,len(u),len(u-seen))
print('prev',len(seen),'now',len(seen|set().union(*U.values())))

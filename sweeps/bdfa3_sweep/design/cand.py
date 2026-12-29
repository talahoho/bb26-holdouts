import json,collections,glob
exec(open('feat.py').read())
exec(open('search7.py').read().split("db=[]\nfor f in SEEDS")[0].split("DB=sys.argv[2]")[1].split("\n",1)[1])
db={}
for f in ('db1','screen2','seed3','db4','screen4','db5','screen6','db6','db7','db8'):
    for l in open(f+'.jsonl'):
        x=json.loads(l)
        if x['p']: x['set']=set(x['p']); db[x['r']]=x
db=list(db.values())
cnt=collections.Counter(m for x in db for m in x['set'])
sel={}
def add(x): sel[x['r']]=x
gr,cov=greedy(2000,db); [add(x) for x in gr]
print('greedy',len(gr),len(cov))
# second and third disjoint greedy layers for held-out diversity
rest=[x for x in db if x['r'] not in sel]
for _ in range(3):
    g2,_c=greedy(2000,rest); [add(x) for x in g2]; rest=[x for x in rest if x['r'] not in sel]
for x in sorted(db,key=lambda x:-len(x['set'])/(x['t']+1))[:150]: add(x)
for x in sorted(db,key=lambda x:-sum(1/cnt[m]**2 for m in x['set'])/(x['t']+2))[:200]: add(x)
C=list(sel)
esc=[]
for x in sorted(sel.values(),key=lambda x:-len(x['set'])/(x['t']+1))[:60]+gr[:60]:
    for S_,T in ((1500,25000),(8000,120000),(40000,600000)):
        d=P(x['r'])
        if d.get('S',300)<S_:
            d.update(S=S_,T=T); r=S(d)
            if r not in sel and r not in esc: esc.append(r)
C+=esc
print('cands',len(C),'esc',len(esc))
open('cands.txt','w').write('\n'.join(C)+'\n')

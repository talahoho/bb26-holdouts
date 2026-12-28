exec(open('/tmp/p/feat.py').read())
src=open('/tmp/p/search.py').read(); exec(src[src.index('def full(d)'):src.index('def mut1')]+src[src.index('def greedy'):src.index('for x in db:')])
db=[]
for l in open('screen.jsonl'): db+=json.loads(l)['res']
db+=[json.loads(l) for l in open('db.jsonl') if l.endswith('\n')]
for x in db: x['set']=set(x['p'])
good=[x for x in db if x['set']]
gr,cov=greedy(220,good)
C=[x['r'] for x in gr]
C+=[x['r'] for x in sorted(good,key=lambda x:-len(x['set'])/(x['t']+.3))[:150]]
C+=[x['r'] for x in sorted(good,key=lambda x:-len(x['set']))[:100]]
C+=[S(dict(P(x['r']),mir=1-P(x['r']).get('mir',0))) for x in gr[:120]]
for x in gr[:30]:
    for s,t in ((3000,40000),(10000,150000)): C.append(S(dict(P(x['r']),S=s,T=t)))
for x in gr[:30]: C.append(S(dict(P(x['r']),S=300,T=4000)))
for l in open('oldladder').read().split('\n'):
    if l: C.append(S(dict(P(l),S=min(P(l)['S'],3000),T=min(P(l)['T'],40000))))
# canonical de-duplication
seen=set(); out=[]
for r in C:
    k=norm(P(r)) if 'bag=' in r else r
    if k not in seen: seen.add(k); out.append(r)
open('cand','w').write('\n'.join(out)+'\n'); print(len(db),len(cov),len(out))

exec(open('s2.py').read().split("def report")[0].split("# greedy top")[0])
top=[kv(l) for l in load('g100.txt')[:24]]
base=set().union(*[set(r['h']) for r in E if r['set']=='nb'])
for name,kw in [('rs',dict(rs='1')),('st300k',dict(st='300000')),('b4',dict(b='4')),('b6',dict(b='6',ph='3')),('S20k',dict(S='15000',T='200000'))]:
    U=run([S(dict(d,**kw)) for d in top],'s4',chunk=12)
    print(name,'hits',len(U),'new',len(U-base),flush=True); base|=U

exec(open('feat.py').read())
g=random.Random(1)
bases=[L[i] for i in (0,1,2,3,4,5,6,7,8,9,10,11,12,13,16,17)]
def v(d,**k): e=dict(d); e.update(k); return S(e)
F={}
for rg in (20,21,22,30,31,32,33,34,35,36,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54):
    F['rg%d_ex5'%rg]=dict(rg=rg,ex=5)
F['rg40_ex11']=dict(rg=40,ex=11); F['rg43_nx']=dict(rg=43)
for m in (16,64): 
    for s in (1,2): F['rand%d_%d'%(m,s)]=dict(rg=55,ex=5,gs=s,gm=m)
F['randr']=dict(rg=56,ex=5,gs=3,gm=32)
for e in (12,13,14,15,16,17): F['ex%d'%e]=dict(ex=e)
for m in (3,8):
    F['xrand%d'%m]=dict(ex=20,xm=m,xs=m)
for b in (21,22,23,24,25,26): F['bag%d'%b]=dict(bag=b)
F['ht1_c']=dict(ht=1,hp=0,hk=3,hm=2,hx=2)
F['ht1_w']=dict(ht=1,hp=1,hk=2,hm=2,hx=1)
F['ht4']=dict(ht=4,hp=0,hk=4)
F['ht2_nz']=dict(ht=2,hp=1,hk=2,hm=2,hx=62)
F['ht2_hi']=dict(ht=2,hp=0,hk=3,hm=3,hx=56)
F['ht3']=dict(ht=3,hp=0,hk=4,hm=2)
F['ht3_w']=dict(ht=3,hp=1,hk=3,hm=1)
F['ht5']=dict(ht=5,hp=1,hk=3)
F['cap3']=dict(S=30000,T=500000)
def mut(d):
    d=dict(d)
    k=g.choice(['b','Ln','Lm','La','Lz','pm','bag','wd','vc','vm','ev','ex','keep','rg','mir','um'])
    d[k]=g.choice(dict(b=[1,2,3],Ln=[1,2,3,4],Lm=[1,2,3],La=[1,2,3,4,5],Lz=[0,1,2],pm=[0,2,3,4],bag=[0,5,8,16],wd=[1,2,3,4],vc=[0,2,4],vm=[2,3,6,12],ev=[0,3,6,7,12],ex=[0,1,5,6,10],keep=[0,1],rg=[0,1,2,8,9],mir=[0,1],um=[1,2,3])[k])
    if k=='um' and d.get('um',1)>1 and not d.get('ue'): d['ue']=g.choice([3,5,6])
    return d
jobs=[]
for n,f in F.items():
    for i,b in enumerate(bases):
        if n=='cap3' and i>=6: continue
        jobs.append((n,v(P(b),**f)))
for i in range(64):
    for j,b in enumerate(bases): jobs.append(('ctl%d'%i,S(mut(mut(P(b)) if g.random()<.5 else P(b))))) if i<8 else None
with ThreadPoolExecutor(2) as ex, open('screen.jsonl','w') as f:
    for (n,r),x in zip(jobs,ex.map(lambda j:ev(j[1],'tr4'),jobs)):
        x['n']=n; f.write(json.dumps(x)+'\n'); f.flush()

exec(open('/tmp/p/feat.py').read())
import sys,itertools
DB='/tmp/p/db.jsonl'; POOL='/tmp/p/tr4'
db=[]
for f in ('screen.jsonl',):
    for l in open(f): db+=json.loads(l)['res']
if os.path.exists(DB):
    db+=[json.loads(l) for l in open(DB)]
def full(d):
    base=dict(b=1,Ln=1,Lm=2,La=2,Lz=1,Rn=1,Rm=2,Ra=2,Rz=1,pm=0,pmw=0,wv=0,wt=0,bag=0,off=0,wd=1,vc=0,vm=2,ev=3,ex=0,keep=0,rg=0,S=800,T=12000,mir=0,em=0,rm=0,xe=0,xm=2,bs=0,ue=0,um=1)
    base.update(d); return base
def norm(d):
    d=full(d); d['off']%=d['b']
    if d['pm']<2: d['pmw']=0; d['wv']=0; d['wt']=0; d['pm']=0
    if d['pmw']!=6: d['wv']=0; d['wt']=0
    if d['um']<2: d['um']=1; d['ue']=0
    if not d['bag']: d['bs']=0
    if d['ev']!=16: d['em']=0; d['rm']=0
    if d['ex']!=12: d['xe']=0; d['xm']=2
    if 13<=d['ev']<=15 and d['vm'] not in (4,8,16,32): d['vm']=8
    d['vc']=min(d['vc'],8); d['vm']=max(1,min(d['vm'],32))
    return S(d)
def mut1(d,g):
    k=g.choice(['b','b','Ln','Lm','La','Lz','Rn','Rm','Ra','Rz','hist','sym','pm','pmw','bag','bag','bag','bs','u','u','wd','vc','vm','ev','ev','ev','ex','ex','keep','rg','mir','off','cap'])
    ch=lambda xs:g.choice(xs)
    if k=='b': d['b']=ch([1,1,2,2,3,3,4,5,6])
    elif k in('Ln','Rn'): d[k]=ch([1,1,2,3,4,6])
    elif k in('Lm','Rm'): d[k]=ch([1,2,3,4])
    elif k in('La','Ra'): d[k]=ch([1,1,2,3,4,5])
    elif k in('Lz','Rz'): d[k]=ch([0,1,1,2,3])
    elif k=='hist': h=dict(Ln=ch([1,1,2,3,4]),Lm=ch([1,1,2,3]),La=ch([1,2,3,4]),Lz=ch([0,1,2,3])); d.update(h); d.update({'R'+x[1]:v for x,v in h.items()})
    elif k=='sym':
        side=ch('LR'); o='R' if side=='L' else 'L'
        for x in 'nmaz': d[o+x]=d[side+x]
    elif k=='pm': d['pm']=ch([0,2,2,3,4]); d['pmw']=ch([0,1,2,5,6]); d['wv']=sum(g.randrange(0,4)<<(3*i) for i in range(1,6))
    elif k=='pmw': d['pm']=ch([2,2,3,4]); d['pmw']=ch([1,2,4,5,6,6]); d['wv']=sum(g.randrange(0,4)<<(3*i) for i in range(1,6)); d['wt']=ch([0,0,1])
    elif k=='bag': d['bag']=ch([0,5,5,5,5,7,8,9,11,13,14,15,16,17,18,19,20,21])
    elif k=='bs': d['bs']=ch([0,1,2])
    elif k=='u': d['um']=ch([1,2,2,2,3,3,4]); d['ue']=ch([0,1,2,3,4,5,6,7,8])
    elif k=='wd': d['wd']=ch([0,1,1,2,2,3,4])
    elif k=='vc': d['vc']=ch([0,0,1,2,3,4,6])
    elif k=='vm': d['vm']=ch([2,2,3,3,4,5,6,8,12]) if not 13<=d['ev']<=15 else ch([4,8,16])
    elif k=='ev':
        d['ev']=ch([0,1,3,3,4,5,6,7,10,12,16,16,16,16,16])
        if d['ev']==16:
            if d.get('em',0)==0 or g.random()<.5: d['em']=g.randrange(1,256); d['rm']=ch([0,0,g.randrange(256)&~d['em'],(1<<g.randrange(8))&~d['em']])
            else: d['em']^=1<<g.randrange(8); d['rm']^=ch([0,1<<g.randrange(8)])
    elif k=='ex': d['ex']=ch([0,0,0,0,1,1,2,5,6,7,9,10,10,12]); d['xe']=g.randrange(1,256); d['xm']=ch([2,2,3,3,4])
    elif k=='keep': d['keep']^=1
    elif k=='rg': d['rg']=ch([0,0,0,8,8,9,9,1,2,6,10,12])
    elif k=='mir': d['mir']^=1
    elif k=='off': d['off']=ch([0,0,1,2,3]); d['b']=max(d['b'],2)
    elif k=='cap': d['S'],d['T']=ch([(300,4000),(800,12000),(800,12000),(1600,25000),(3000,40000)])
    return d
def greedy(k,rows):
    cov=set(); out=[]; rest=rows[:]
    for _ in range(k):
        b=max(rest,key=lambda x:len(x['set']-cov)/(x['t']+0.3),default=None)
        if b is None or not b['set']-cov: break
        out.append(b); cov|=b['set']; rest.remove(b)
    return out,cov
for x in db: x['set']=set(x['p'])
seen={x['r'] for x in db}
g=random.Random(len(db)); t0=time.time(); dur=float(sys.argv[1]); last=0
with ThreadPoolExecutor(2) as ex, open(DB,'a') as f:
    while time.time()-t0<dur:
        good=[x for x in db if x['set']]
        gr,cov=greedy(80,good)
        top=sorted(good,key=lambda x:-len(x['set'])/(x['t']+1))[:80]
        big=sorted(good,key=lambda x:-len(x['set']))[:40]
        parents=[full(P(x['r'])) for x in gr+top+big]
        c=[]
        while len(c)<64:
            d=dict(g.choice(parents))
            if g.random()<.25:
                e=g.choice(parents); grp=g.choice([['b','mir','off'],['Ln','Lm','La','Lz','Rn','Rm','Ra','Rz'],['pm','pmw','wv','wt','bag','bs'],['wd','vc','vm','ev','em','rm','ex','xe','xm','keep','rg','ue','um']])
                for k in grp: d[k]=e[k]
            for _ in range(g.choice([1,1,1,2,2,3,4])): d=mut1(d,g)
            s=norm(d)
            if s not in seen: seen.add(s); c.append(s)
        for x in ex.map(lambda r:ev(r,POOL),c):
            f.write(json.dumps(x)+'\n'); x['set']=set(x['p']); db.append(x)
        f.flush()
        if time.time()-last>240:
            last=time.time(); gr,cov=greedy(2000,[x for x in db if x['set']])
            tot=0;cum=set();marks=[]
            for i,x in enumerate(gr):
                tot+=x['t'];cum|=x['set']
                if i+1 in(10,30,60,120,250): marks.append((i+1,len(cum),round(tot/4*1000/1000,1)))
            print('rungs',len(db),'union',len(cov),'best1',max(len(x['set']) for x in db),'greedy(n,cov,ms/mach)',marks,flush=True)

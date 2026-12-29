exec(open('feat.py').read())
import collections
DB=sys.argv[2]; POOL=sys.argv[3]; SEEDS=sys.argv[4:]
REG=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31]+list(range(32,49))
def size(k): return {0:1,1:4,2:2,3:2,6:2,8:2,17:2,4:3,7:3,18:3,5:4,9:4,30:4,10:6,11:6,12:6,21:6,13:9,14:8,15:36,16:36,19:36,20:36,22:36,23:216,24:216,25:64,26:64,27:12,28:18,29:72,31:36,32:8,33:16,34:32,35:64,36:5,37:6,38:12,39:16,40:8,41:32,42:8,43:16,44:64,45:8,46:64,47:8,48:16}[k]
base=dict(wv2=0,gf=0,gm=2,gs=0,br=0,bk=0,bm=0,b=1,Ln=1,Lm=2,La=2,Lz=0,Rn=1,Rm=2,Ra=2,Rz=0,pm=0,pmw=0,wv=0,wt=0,bag=0,bs=0,wd=2,vc=0,vm=3,ev=7,em=0,rm=0,ex=0,keep=0,rg=0,rg2=0,wk=0,ue=0,um=1,S=300,T=4000,mir=0,ht=0,hk=2,hm=1,hp=0,hx=2,hs=0,xs=0,xm=2)
def full(d): e=dict(base); e.update(d); return e
def norm(d):
    d=full(d)
    gsz={15:0,16:0,20:0,1:32,2:243,3:16,4:1024,6:1024,8:16,11:64,12:32,14:64}
    if d['gf'] not in (5,7,9,10,13,15,16,20): d['gm']=2; d['gs']=0
    else:
        if d['gf'] in(7,13):
            d['gm']=max(2,1<<(int(d['gm']).bit_length()-1))
        elif d['gf']!=20: d['gs']=0
        if d['gf'] in(15,16): d['gm']=min(max(d['gm'],2),8)
        if d['gf']==20:
            if d['gm'] not in(3,5,7,11): d['gm']=3
            if not 1<=d['gs']<d['gm']: d['gs']=d['gm']-1
        if d['gf']==9: d['gm']=min(d['gm'],8)
    if d['gf'] not in(15,16): d['wv2']=0
    elif not d['wv2']: d['wv2']=0o1010
    if d['gf'] in(5,10,15,16,20) and not d['wv']: d['wv']=sum(((i*5+1)%7)<<(3*i) for i in range(1,6))
    if not d['br']: d['bk']=0
    if not d['bag']: d['br']=d['bk']=d['bm']=0
    if d['pm']<2: d.update(pm=0,pmw=0)
    if d['pmw']!=6: d['wt']=0
    if d['pmw']!=6 and d['gf'] not in(5,10,15,16,20): d['wv']=0
    if d['um']<2: d.update(um=1,ue=0)
    elif d['ue']<2: d['ue']=3
    if not d['bag']: d['bs']=0
    if d['ev']!=16: d.update(em=0,rm=0)
    if d['ex']!=20: d.update(xs=0,xm=2)
    if not d['ht']: d.update(hk=2,hm=1,hp=0,hx=2,hs=0)
    if d['rg'] not in REG and d['rg']!=0: d['rg']=0
    if d['rg2'] not in REG: d['rg2']=0
    if not d['rg']: d['rg'],d['rg2']=d['rg2'],0
    gz=d['gm']**2 if d['gf'] in(15,16) else d['gm'] if d['gf']==20 else gsz.get(d['gf'],d['gm'])
    if gz>1024: d['gf']=1; gz=32; d['gm']=2; d['gs']=0
    if d['rg'] and d['rg2'] and size(d['rg'])*size(d['rg2'])*gz>1024: d['rg2']=0
    if size(d['rg'])*gz>1024:
        d['rg']=0; d['rg2']=0
    if d['S']>1600: d['S'],d['T']=1500,25000
    return S(d)
def fromold(r):
    d=P(r); m={0:0,1:1,2:2,4:5,8:10,9:11,12:14}
    d['rg']=m.get(d.get('rg',0),0); return d
def mut1(d,g):
    k=g.choice(['gf','gf','gf','gf','gf','bseg','b','hist','hist','side','side','pm','bag','bag','bag','bs','u','wd','vc','vm','ev','ev','ex','ex','keep','rg','rg','rg','rg','rg2','rg2','rg2','wk','wk','mir','mir','cap','ht'])
    ch=g.choice
    if k=='gf':
        d['gf']=ch([0,0,0,0,0,0,1,1,1,1,3,4,5,5,5,5,7,7,8,11,12,14,14,14,15,15,15,16,16,20]); d['gm']=ch([2,2,2,3,4,8,16,32,64]); d['gs']=g.randrange(999)
        rw=lambda:sum(ch([0,0,0,1,1,2,3,4,5,7])<<(3*i) for i in range(1,6))
        d['wv']=rw(); d['wv2']=rw()
        if d['gf']==20: d['gm']=ch([3,3,5,7]); d['gs']=d['gm']-1 if g.random()<.6 else g.randrange(1,d['gm'])
    elif k=='bseg': d['br']=ch([0,0,1,2,3,6]); d['bk']=ch([0,1,2]); d['bm']=ch([0,0,62,56,7,6,48])
    elif k=='b': d['b']=ch([1,1,1,1,2,2,3])
    elif k=='hist':
        h=dict(Ln=ch([1,1,2,3,4]),Lm=ch([1,1,2,3]),La=ch([1,2,2,3,4,5]),Lz=ch([0,0,1,2,3])); d.update(h); d.update({'R'+x[1]:v for x,v in h.items()})
    elif k=='side':
        x=ch(['Ln','Lm','La','Lz','Rn','Rm','Ra','Rz']); d[x]=ch({'n':[1,2,3,4,6],'m':[1,2,3,4],'a':[1,2,3,4,5],'z':[0,1,2,3]}[x[1]])
    elif k=='pm': d['pm']=ch([0,2,2,3,4]); d['pmw']=ch([0,1,2,5,6]); d['wv']=sum(g.randrange(0,4)<<(3*i) for i in range(1,6)); d['wt']=ch([0,0,1])
    elif k=='bag': d['bag']=ch([0,5,5,5,5,7,8,9,11,13,16,19,21,22,22,23,24,25,26,27,28,29])
    elif k=='bs': d['bs']=ch([0,1,2])
    elif k=='u': d['um']=ch([1,1,2,2,3,4]); d['ue']=ch([2,3,4,5,6,7,8])
    elif k=='wd': d['wd']=ch([0,1,2,2,3,4,5])
    elif k=='vc': d['vc']=ch([0,0,1,2,3,4,6])
    elif k=='vm': d['vm']=ch([1,2,3,4,5,6,8,12])
    elif k=='ev':
        d['ev']=ch([0,1,3,4,5,6,7,7,7,10,12,16,16,16])
        if d['ev']==16:
            d['em']=g.randrange(1,1024); d['rm']=ch([0,0,g.randrange(1024)&~d['em'],(1<<g.randrange(8))&~d['em']])
    elif k=='ex': d['ex']=ch([0,1,5,5,5,5,5,5,5,6,10,11,11,12,12,13,14,15,15,16,17,20]); d['xs']=g.randrange(99); d['xm']=ch([2,3,4,8])
    elif k=='keep': d['keep']^=1
    elif k in('rg','rg2'): d[k]=ch([0]+REG+[23,24,27,16,3,2,26,26,26]+2*list(range(32,49)))
    elif k=='xx': pass
    elif k=='wk': d['wk']=ch([0,0,1,2,3,4,5,6,7,8])
    elif k=='mir': d['mir']^=1
    elif k=='cap': d['S'],d['T']=ch([(100,1500),(150,2000),(300,4000),(300,4000),(800,12000),(1500,25000)])
    elif k=='ht':
        d['ht']=ch([0,0,1,3,4]); d['hp']=ch([0,1,2,3,4]); d['hk']=ch([1,2,3,4]); d['hm']=ch([1,2,3]); d['hx']=ch([1,2,3]); d['hs']=ch([0,1,2])
    return d
def greedy(k,rows):
    cov=set(); out=[]; rest=rows[:]
    for _ in range(k):
        b=max(rest,key=lambda x:len(x['set']-cov)/(x['t']+0.3),default=None)
        if b is None or not b['set']-cov: break
        out.append(b); cov|=b['set']; rest.remove(b)
    return out,cov
db=[]
for f in SEEDS:
    for l in open(f):
        x=json.loads(l)
        if x['p']: db.append(x)
if os.path.exists(DB): db+=[json.loads(l) for l in open(DB)]
for x in db: x['set']=set(x['p'])
seen={x['r'] for x in db}
g=random.Random(len(db)+len(POOL)); t0=time.time(); dur=float(sys.argv[1]); last=0
with ThreadPoolExecutor(2) as ex, open(DB,'a') as f:
    while time.time()-t0<dur:
        good=[x for x in db if x['set']]
        cnt=collections.Counter(m for x in good for m in x['set'])
        rare=sorted(good,key=lambda x:-sum(1/cnt[m]**2 for m in x['set'])/(x['t']+2))[:80]
        gr,cov=greedy(100,good)
        top=sorted(good,key=lambda x:-len(x['set'])/(x['t']+1))[:60]
        parents=[x['r'] for x in gr+top+rare]
        c=[]
        while len(c)<64:
            d=full(fromold(g.choice(L)) if g.random()<.08 else P(g.choice(parents)))
            if g.random()<.35:
                e=full(P(g.choice(parents))); grp=g.choice([['b','mir'],['Ln','Lm','La','Lz','Rn','Rm','Ra','Rz'],['pm','pmw','wv','wt','bag','bs','ht','hk','hm','hp','hx','hs'],['wd','vc','vm','ev','em','rm','ex','xs','xm','keep','wk','ue','um'],['rg','rg2'],['gf','gm','gs','wv','wv2'],['br','bk','bm']])
                for k in grp: d[k]=e[k]
            for _ in range(g.choice([1,1,1,2,2,3,4])): d=mut1(d,g)
            s=norm(d)
            if s not in seen: seen.add(s); c.append(s)
        for x in ex.map(lambda r:ev(r,POOL,'./bdfa6',14),c):
            f.write(json.dumps(x)+'\n'); x['set']=set(x['p']); 
            if x['p']: db.append(x)
        f.flush()
        if time.time()-last>200:
            last=time.time(); gr,cov=greedy(2000,[x for x in db if x['set']])
            tot=0;cum=set();marks=[]
            for i,x in enumerate(gr):
                tot+=x['t'];cum|=x['set']
                if i+1 in(10,30,60,120,250,400): marks.append((i+1,len(cum),round(tot/4,1)))
            print('t',int(time.time()-t0),'rungs',len(seen),'hits',len(db),'union',len(cov),'best1',max(len(x['set']) for x in db),'greedy(n,cov,ms/mach)',marks,flush=True)

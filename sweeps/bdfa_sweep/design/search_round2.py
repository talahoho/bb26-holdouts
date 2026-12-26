import gzip,random,subprocess,json,os,sys,time,glob
from concurrent.futures import ThreadPoolExecutor
S='/home/claude/bb26-holdouts/sweeps/bdfa_sweep'
L=[l for l in gzip.open(S+'/../../data/undecided_current.txt.gz','rt').read().split('\n') if l]
random.seed(200); pool=random.sample(L,9000)
top=open('/tmp/p/order').read().split()[:8]; open('/tmp/p/top8','w').write('\n'.join(top))
o=subprocess.run([S+'/bdfa','/tmp/p/top8'],input='\n'.join(pool),capture_output=True,text=True).stdout
won={x.split()[1] for x in o.split('\n') if x.startswith('P ')}
train=[l for l in pool if l.split()[0] not in won][:6000]; blob='\n'.join(train)+'\n'
H=[(1,1),(1,0),(2,0),(0,1),(0,2),(2,1),(1,2),(3,0),(3,1),(2,2),(4,1),(5,0),(1,3),(4,0),(5,2),(2,3),(6,1),(0,3)]
T=[2,3,5,6,10,11,12,13,30,31,32,33]+[31,32]*3+list(range(60,68))+[70,71,72,73]+list(range(80,88))*2+[90,91]
def rnd(rg):
    g=lambda:[rg.choice([1,1,2,3,4]),rg.choice([1,1,1,2,3]),*rg.choice(H)]
    l=g(); r=l if rg.random()<.6 else g()
    return [rg.choice([1,1,2,2,3,3,4,5,6]),*l,*r,rg.choice([0,0,0,2,3]),rg.choice([6,6,11,31,41,51,5,2]+T),800,12000,rg.randint(0,1)]
def mut(r,rg):
    r=r[:]
    for _ in range(rg.choice([1,1,1,2,2,3])):
        k=rg.choice(['b','L','R','LR','pm','tag','tag','mir'])
        h=lambda:[rg.choice([1,2,3,4]),rg.choice([1,1,2,3]),*rg.choice(H)]
        if k=='b': r[0]=max(1,min(8,r[0]+rg.choice([-1,1,2])))
        elif k=='LR': r[1:5]=r[5:9]=h()
        elif k in 'LR':
            o=1 if k=='L' else 5; j=rg.randrange(3)
            if j==0: r[o]=max(1,min(6,r[o]+rg.choice([-1,1])))
            elif j==1: r[o+1]=max(1,min(4,r[o+1]+rg.choice([-1,1])))
            else: r[o+2:o+4]=rg.choice(H)
        elif k=='pm': r[9]=rg.choice([0,2,3,4])
        elif k=='tag': r[10]=rg.choice(T)
        else: r[13]^=1
    return r
def ev(r):
    s=','.join(map(str,r)); f='/tmp/p/rg%d'%(hash(s)%10**12); open(f,'w').write(s+'\n')
    t=time.time(); o=subprocess.run([S+'/bdfa',f],input=blob,capture_output=True,text=True).stdout; os.remove(f)
    return {'r':s,'t':round(time.time()-t,2),'p':[x.split()[1] for x in o.split('\n') if x.startswith('P ')]}
DB='/tmp/p/search2.jsonl'
db=[json.loads(l) for l in open(DB)] if os.path.exists(DB) else []
seen={d['r'] for d in db}
def greedy(k):
    cov=set(); out=[]
    while len(out)<k:
        b=max(db,key=lambda d:(len(set(d['p'])-cov)/(d['t']+1), 0)); n=len(set(b['p'])-cov)
        if not n: break
        cov|=set(b['p']); out.append((b,n))
    return out,cov
def run(cands,f,ex):
    for d in ex.map(ev,cands):
        db.append(d); f.write(json.dumps(d)+'\n'); f.flush()
def fresh(c,cands):
    s=','.join(map(str,c))
    if s not in seen: seen.add(s); cands.append(c)
rg=random.Random(len(db)+5); t0=time.time()
with open(DB,'a') as f, ThreadPoolExecutor(2) as ex:
    if not db:
        c=[]
        old=[json.loads(l) for l in open('/tmp/p/search1.jsonl')]
        for d in sorted(old,key=lambda d:-len(d['p'])/(d['t']+.3))[:40]:
            r=list(map(int,d['r'].split(',')))
            for tg in (rg.sample([60,61,64,65,71,81,82,85,86,90],3)): fresh(r[:10]+[tg]+r[11:],c)
        run(c,f,ex)
    while time.time()-t0<float(sys.argv[1]):
        g,cov=greedy(25)
        parents=[list(map(int,d['r'].split(','))) for d,_ in g]+[list(map(int,d['r'].split(','))) for d in sorted(db,key=lambda d:-len(d['p']))[:25]]
        c=[]
        while len(c)<40: fresh(mut(rg.choice(parents),rg) if rg.random()<.85 else rnd(rg),c)
        run(c,f,ex)
        g,cov=greedy(200)
        print('rungs',len(db),'union',len(set().union(*[d['p'] for d in db])),'best1',max(len(d['p']) for d in db),flush=True)

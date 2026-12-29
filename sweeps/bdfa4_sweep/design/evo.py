from scr import *
import random,sys,threading,collections
lock=threading.Lock()
base=[json.loads(l) for l in open('rs.jsonl')]; base=[d for d in base if 'w' in d]
cov=set(); seeds=[]
for i in range(40):
    d=max(base,key=lambda d:len(set(d['w'])-cov)/(d['t']+3)); 
    if not set(d['w'])-cov: break
    cov|=set(d['w']); seeds.append(d['r'])
seeds+= [d['r'] for d in sorted(base,key=lambda d:-len(d['w']))[:12] if d['r'] not in seeds]
DEC=['bag','bs','rg','rg2','ex','ev','wd','vc','vm','wk','ue','um','keep','gf','gm','wv','wv2','gs','br','bk','bm','pm','pmw','ht','hk','hm','hp','hx','hs','em','rm','xs','xm','wt']
allr=[P(d['r']) for d in base]+[P(l) for l in L]
DB={}
if os.path.exists('evo.jsonl'):
    for l in open('evo.jsonl'): d=json.loads(l); DB[d['r']]=d
def evalr(r):
    n='/dev/shm/e'+hashlib.md5(r.encode()).hexdigest()[:12]; open(n,'w').write(r+'\n')
    p=subprocess.run(['./bdfa4n',n,'--all'],stdin=open('e12'),capture_output=True,text=True); os.unlink(n)
    if p.returncode: d={'r':r,'bad':p.stderr[:100],'w':{},'t':99}
    else:
        R=[l.split() for l in p.stdout.split('\n') if l.startswith('R ')]
        d={'r':r,'t':sum(int(x[4]) for x in R)/1e6,'w':{x[1]:[int(x[4]),int(x[5]),int(x[6])] for x in R if x[3]=='1'}}
    with lock: DB[r]=d; open('evo.jsonl','a').write(json.dumps(d)+'\n')
def mutate(rng,a):
    d=dict(a); 
    for _ in range(rng.choice([1,1,1,2,2,3])):
        m=rng.random()
        if m<0.18: d['b']=str(rng.choice([1,2,3,4,5,6,7,8]))
        elif m<0.45:
            k=rng.choice(['Ln','Lm','La','Lz'])
            d[k]=str(rng.choice({'Ln':[1,2,3,4,5,6,8,12],'Lm':[1,2,3,4,5,6],'La':[1,2,3,4,5,6,7,8],'Lz':[0,1,2,3]}[k]))
        elif m<0.78:
            o=rng.choice(allr); k=rng.choice(DEC)
            if k in o:
                d[k]=o[k]
                if k in('gf','gm','wv','wv2','gs'):
                    for j in ('gf','gm','wv','wv2','gs'):
                        if j in o: d[j]=o[j]
                if k.startswith('h'):
                    for j in ('ht','hk','hm','hp','hx','hs'):
                        if j in o: d[j]=o[j]
        elif m<0.9:
            o=rng.choice(allr)
            for k in DEC:
                if k in o and rng.random()<0.4: d[k]=o[k]
        else:
            k=rng.choice(['bag','rg','rg2','ex','ev','wd','vc','vm','wk','ue','um','keep','ht','hk','hm','hp','hx','br','bk','pm','pmw'])
            d[k]=str(rng.choice({'bag':[0,1,5,7,8,9,11,13,16,19,21,22,23,24,25,26,27,28,29],'rg':range(49),'rg2':[0,0,*range(49)],'ex':[0,1,5,6,7,9,10,11,12,13,14,15,16,17,20],'ev':[0,1,3,4,5,6,7,10,12],'wd':[0,1,2,3,4,5],'vc':[0,1,2,3,4],'vm':[1,2,4,8,12,16],'wk':range(9),'ue':[0,2,3,4,5,6,7,8],'um':[1,2,3,4,8],'keep':[0,1],'ht':range(6),'hk':[1,2,3,4,6],'hm':[1,2,3,4],'hp':range(6),'hx':[1,2,3,5,7],'br':range(7),'bk':[0,1,2],'pm':[0,2,3,4,8],'pmw':range(7)}[k]))
    if int(d.get('La',1))+int(d.get('Lz',1))>8: d['Lz']='0'
    d.update(pds='1',S='3000',T='60000')
    if rng.random()<0.97: d['mir']='0'
    else: d['mir']='1'
    return S(d)
def pickparent(rng):
    with lock: items=list(DB.values())
    cnt=collections.Counter()
    for d in items: cnt.update(d['w'].keys())
    sc=[(sum(1.0/cnt[m] for m in d['w'])/(d['t']+15),d['r']) for d in items]
    sc.sort(reverse=True); sc=sc[:40]
    return rng.choices([r for s,r in sc],weights=[s+1e-6 for s,r in sc])[0]
T0=time.time(); dur=float(sys.argv[1])
def worker(w):
    rng=random.Random(w+len(DB)*7)
    for r in seeds[w::2]:
        if time.time()-T0>dur: return
        if r not in DB: evalr(r)
    while time.time()-T0<dur:
        r=mutate(rng,P(pickparent(rng)))
        if r not in DB: evalr(r)
with ThreadPoolExecutor(2) as ex: list(ex.map(worker,[0,1]))

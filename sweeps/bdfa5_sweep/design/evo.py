from scr import *
from an2 import valid
import random,sys,threading,collections,glob
lock=threading.Lock(); DB={}
if os.path.exists('evo.jsonl'):
    for l in open('evo.jsonl'): d=json.loads(l); DB[d['r']]=d
old=lad('bdfa4')+lad('bdfa3')+lad('bdfa2')
allr=[P(r) for r in old]
seeds=[d['r'] for f in ('s4.json',) for v in json.load(open(f)).values() for d in v if d['w']]
def norm(d):
    d.setdefault('S','1200'); d.setdefault('T','15000'); d['lf']='1'; 
    if int(d.get('La',1))+int(d.get('Lz',1))>8: d['Lz']='0'
    return S(d)
seeds+=[norm(P(r)) for r in lad('bdfa4')]
DEC=['bag','bs','rg','rg2','ex','ev','wd','vc','vm','wk','ue','um','keep','gf','gm','wv','wv2','gs','br','bk','bm','pm','pmw','ht','hk','hm','hp','hx','hs','em','rm','xs','xm','wt','wn','wr','wc','wi']
def evalr(r):
    d=ev(r,'N')
    with lock: DB[r]=d; open('evo.jsonl','a').write(json.dumps(d)+'\n')
def mutate(rng,a):
    d=dict(a)
    for _ in range(rng.choice([1,1,1,2,2,3])):
        m=rng.random()
        if m<0.14: d['b']=str(rng.choice([1,1,2,2,3,3,4,5,6,8]))
        elif m<0.36:
            k=rng.choice(['Ln','Lm','La','Lz'])
            d[k]=str(rng.choice({'Ln':[1,2,3,4,5,6,8,12],'Lm':[1,2,3,4,5,6],'La':[0,1,2,3,4,5,6,7,8],'Lz':[0,1,2,3]}[k]))
        elif m<0.52:
            d['wn']=str(rng.choice([0,1,2,3,4,5,6,8,10]))
            if rng.random()<0.3: d['wr']=str(rng.choice([0,1])); d['wc']=str(rng.choice([2,4,8]))
            if rng.random()<0.3: d['wi']=str(rng.choice([0,1,2,3]))
        elif m<0.60:
            d['gr']=str(rng.choice([0,0,2,4,8,12,20,30,60])); d['gt']=str(rng.choice([12,14,16])); d['gk']=str(rng.choice([2,4,8]))
        elif m<0.74:
            o=rng.choice(allr); k=rng.choice(DEC)
            if k in o:
                d[k]=o[k]
                if k in('gf','gm','wv','wv2','gs'):
                    for j in ('gf','gm','wv','wv2','gs'):
                        if j in o: d[j]=o[j]
                if k.startswith('h'):
                    for j in ('ht','hk','hm','hp','hx','hs'):
                        if j in o: d[j]=o[j]
        elif m<0.84:
            o=rng.choice(allr)
            for k in DEC:
                if k in o and rng.random()<0.4: d[k]=o[k]
        else:
            k=rng.choice(['bag','rg','rg2','ex','ev','wd','vc','vm','wk','ue','um','keep','ht','hk','hm','hp','hx','br','bk','pm','pmw','rd'])
            d[k]=str(rng.choice({'bag':[0,1,5,7,8,9,11,13,16,19,21,22,23,24,25,26,27,28,29],'rg':range(49),'rg2':[0,0,0,*range(49)],'ex':[0,1,5,6,7,9,10,11,12,13,14,15,16,17,20],'ev':[0,1,3,4,5,6,7,10,12],'wd':[0,1,2,3,4,5],'vc':[0,1,2,3,4],'vm':[1,2,4,8,12,16],'wk':range(9),'ue':[0,2,3,4,5,6,7,8],'um':[1,2,3,4,8],'keep':[0,1],'ht':range(6),'hk':[1,2,3,4,6],'hm':[1,2,3,4],'hp':range(6),'hx':[1,2,3,5,7],'br':range(7),'bk':[0,1,2],'pm':[0,2,3,4,8],'pmw':range(7),'rd':[0,0,2,3,5]}[k]))
            if k=='rd': d['rp']=str(rng.randrange(5)); d['rs']=str(rng.randrange(1000))
    d['mir']='1' if rng.random()<0.45 else '0'
    if rng.random()<0.15: d['S'],d['T']=rng.choice([('400','4000'),('800','10000'),('1200','15000'),('2000','25000'),('3000','40000')])
    return norm(d)
cache=[0,[],[]]
def pickparent(rng):
    with lock:
        if len(DB)>=cache[0]+10 or not cache[1]:
            items=[d for d in DB.values() if d['w'] and valid(d['r'])]; cnt=collections.Counter()
            for d in items: cnt.update(d['w'].keys())
            sc=sorted(((sum(1.0/cnt[m]**1.5 for m in d['w'])/(d['t']+0.7),d['r']) for d in items),reverse=True)[:60]
            cache[:]=[len(DB),[r for s,r in sc],[s+1e-6 for s,r in sc]]
        return rng.choices(cache[1],weights=cache[2])[0]
T0=time.time(); dur=float(sys.argv[1])
def worker(w):
    rng=random.Random(w+len(DB)*7+11)
    for r in seeds[w::2]:
        if time.time()-T0>dur: return
        if r not in DB: evalr(r)
    while time.time()-T0<dur:
        r=mutate(rng,P(pickparent(rng)))
        if r not in DB and valid(r): evalr(r)
with ThreadPoolExecutor(2) as ex: list(ex.map(worker,[0,1]))

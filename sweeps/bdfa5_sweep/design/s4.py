from scr import *
import random,json
bases=[0,1,2,3,5,7,9,10,12,13,15,18]
def M(extra):
    out=[]; rng=random.Random(5)
    for i in bases:
        d=P(L[i]); d.update(S='1200',T='15000',lf='1')
        for k,v in extra(d,rng).items(): d[k]=str(v)
        out.append(S(d))
    return out
V={'ctl':lambda d,r:{r.choice(['Ln','Lm','La','b']):r.choice([1,2,3,4,5]),r.choice(['wd','vc','vm']):r.choice([1,2,3,4])},
 'wn4':lambda d,r:{'wn':4},'wn3r':lambda d,r:{'wn':3,'wr':1},
 'gr8':lambda d,r:{'gr':8,'b':1,'La':3},'gr30':lambda d,r:{'gr':30,'b':1,'La':3},'gr30w':lambda d,r:{'gr':30,'b':1,'La':3,'wn':3},'gr12b2':lambda d,r:{'gr':12,'La':3},'gr30gt16':lambda d,r:{'gr':30,'gt':16,'b':1,'La':3,'Lz':1}}
res={}
for k,f in V.items():
    r=many(M(f),'N'); res[k]=r
    u=set().union(*[set(d['w']) for d in r]); o=set().union(*[set().union(*[set(d['w']) for d in r2]) for k2,r2 in res.items() if k2!=k],set())
    print(k,len(u),'time',round(sum(d['t'] for d in r)),'new vs earlier',len(u-o),flush=True)
    json.dump(res,open('s4.json','w'))

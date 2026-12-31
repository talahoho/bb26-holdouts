from lib import *
import json,random,sys
nb=load('nb.txt')
E=[json.loads(l) for l in open('evals.jsonl')]
def run(rungs,tag,setname='nb',machines=nb,chunk=30):
    seen={r['r'] for r in map(json.loads,open('evals.jsonl')) if r['set']==setname}
    rungs=[r for r in dict.fromkeys(rungs) if r not in seen]
    done=open('evals.jsonl','a'); U=set()
    for i in range(0,len(rungs),chunk):
        t=time.time(); h,s=evaluate(rungs[i:i+chunk],machines,tag)
        for r,hh,ss in zip(rungs[i:i+chunk],h,s): done.write(json.dumps({'r':r,'h':sorted(hh),'s':ss,'set':setname})+'\n')
        done.flush(); U|=set().union(*h)
    return U
def cap(d,S_=1200,T=15000):
    d['S']=str(min(int(d.get('S',800)),S_)); d['T']=str(min(int(d.get('T',12000)),T)); return d
# greedy top
cov=set(); top=[]; left=list(E)
for k in range(12):
    best=max(left,key=lambda r:len(set(r['h'])-cov)/max(r['s'],.3)); cov|=set(best['h']); top.append(kv(best['r'])); left.remove(best)
base=set().union(*[set(r['h']) for r in E])
def report(name,U): 
    global base
    print(name,'hits',len(U),'new',len(U-base),flush=True); base=base|U
report('st-values',run([S(dict(d,st=str(n))) for d in top for n in (500,1000,1001,3000,3001,8000,30000,30001,60000,100000,300000)],'s2'))
for name,kw in [('ph2',dict(b='2',ph='1')),('b2',dict(b='2')),('b3',dict(b='3')),('b4',dict(b='4')),('fo',dict(fo='200')),('fo2',dict(fo='600',fk='2')),('big',dict(S='6000',T='80000')),('mir',None),('wn',dict(wn='3',wr='1',wc='4')),('pm2',dict(pm='2'))]:
    R=[]
    for d in top:
        for n in ('3000','20000'):
            e=dict(d,st=n); 
            if kw is None: e['mir']=str(1-int(e.get('mir','0')))
            else: e.update(kw)
            R.append(S(e))
    report(name,run(R,'s2'))
report('old-ladders',run([S(cap(dict(kv(l),st=str(n)))) for l in load('l3.txt')[:30] for n in (3000,30000)],'s2'))
print('union',len(base))

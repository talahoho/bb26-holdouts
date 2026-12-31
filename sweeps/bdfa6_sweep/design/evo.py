from lib import *
import json,random,collections,sys
nb=load('nb.txt'); rng=random.Random(int(sys.argv[1]))
E=[json.loads(l) for l in open('evals.jsonl') if '"set": "nb"' in l]
vals=collections.defaultdict(list)
for l in load('l5.txt')+load('l4.txt')+load('l3.txt'):
    for k,v in kv(l).items(): vals[k].append(v)
vals['st']=['500','1000','3000','3000','8000','20000','20000','60000','100000','300000']
vals['ph']=['0','0','0','1']; vals['fo']=['0','0','0','100','200','600']; vals['S']=['1200','3000','6000']; vals['b']=['1','1','2','3','4']; 
keys=[k for k in vals if k not in ('S','T')]
def norm(d):
    d['T']={'400':'4000','1200':'15000','3000':'40000','6000':'80000'}.get(d.get('S','1200'),'15000')
    if int(d.get('ph','0'))>=int(d.get('b','1')): d['ph']='0'
    return S(d)
seen={r['r'] for r in E}
import subprocess,time
T0=time.time()
def valid(rungs):
    out=[]
    for r in rungs:
        open('chk.rung','w').write(r+'\n')
        if subprocess.run(['./bdfa6','chk.rung'],input='',capture_output=True,text=True).returncode: continue
        try:
            import blockdfa_pds_check as C; C.parse_rung(r)
        except Exception: continue
        out.append(r)
    return out
sys.path.insert(0,'/home/claude/bb26-holdouts/tools/deciders')
done=open('evals.jsonl','a'); it=0
while time.time()-T0<float(sys.argv[2]):
    cnt=collections.Counter(i for r in E for i in r['h'])
    score=lambda r:sum(1/cnt[i]**1.5 for i in r['h'])/(r['s']+1.0)**.5 if r.get('set')=='nb' else 0
    par=sorted(E,key=score,reverse=True)[:80]
    new=[]
    while len(new)<60:
        d=kv(rng.choice(par)['r'])
        if rng.random()<.35:   # crossover
            o=kv(rng.choice(par)['r'])
            for k in o:
                if rng.random()<.4: d[k]=o[k]
        for _ in range(rng.choice([1,1,2,2,3,4,6])):
            k=rng.choice(keys+['st','st','st','fo','S','S']); d[k]=rng.choice(vals[k])
        r=norm(d)
        if r not in seen: seen.add(r); new.append(r)
    new=valid(new)[:30]
    before=len(cnt); h,s=evaluate(new,nb,'evo')
    for r,hh,ss in zip(new,h,s):
        e={'r':r,'h':sorted(hh),'s':ss,'set':'nb'}; E.append(e); done.write(json.dumps(e)+'\n')
    done.flush(); it+=1
    print(it,len(set(i for r in E for i in r['h'])),int(time.time()-T0),flush=True)

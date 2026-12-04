#!/usr/bin/env python3
"""hunt3.py - stage 2q tournament: unbounded hashlife (hl2) over (initial level, start offset) and Cascade (casc) over window sizes.
usage: hunt3.py OUT.jsonl IDS.txt [--secs-hl 0.5] [--secs-casc 0.5] [--budget 500] [--workers 2] [--configs default|deep:ID,l0,phase,secs]
Resumable: ids already in OUT.jsonl are skipped.  Prints nothing but a summary; rows are JSON lines {id, rows:[{eng,cfg,status,steps,log}]}.
Reach numbers are exact lower bounds (steps the machine ran without halting); status 1 is an exact halt (to be confirmed by plain C)."""
import sys,json,subprocess,re,time,os
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__))
BIN=os.environ.get('BIN','/home/claude/bb')
LIST=os.path.join(HERE,'..','list','holdouts_500000_500500.txt')
L=open(LIST).read().split('\n')
def run(args,timeout):
    try: o=subprocess.run(args,capture_output=True,text=True,timeout=timeout).stdout
    except subprocess.TimeoutExpired: return None
    m=re.search(r'RES status=(\d+) steps=(\d+)',o)
    return (int(m.group(1)),int(m.group(2))) if m else None
def job(a):
    mid,hl,hs,cs,cfgs=a
    M=L[mid-500000];rows=[]
    for (eng,p) in cfgs:
        if eng=='hl': l0,ph,secs=p;args=[BIN+'/hl2',M,str(secs),'25','0','0',str(ph),str(l0)];cfg=f'l{l0}/p{ph}'
        else: k1,k2,secs=p;args=[BIN+'/casc',M,str(k1),str(k2),str(secs)];cfg=f'k{k1},{k2}'
        r=run(args,secs+30)
        if r:
            st,steps=r;import math
            rows.append(dict(eng=eng,cfg=cfg,secs=secs,status=st,steps=steps,log=round(math.log10(steps),3) if steps else 0))
    return dict(id=mid,rows=rows)
def default_cfgs(shl,scs):
    c=[('hl',(l0,ph,shl)) for l0 in (10,12,14) for ph in (3,21845,40000,60001)]
    c+=[('casc',(k,k,scs)) for k in (4,6,8,10)]
    return [(('hl' if e=='hl' else 'casc'),p) for e,p in c]
if __name__=='__main__':
    out,idsf=sys.argv[1],sys.argv[2];opt=dict(zip(sys.argv[3::2],sys.argv[4::2]))
    shl=float(opt.get('--secs-hl',0.5));scs=float(opt.get('--secs-casc',0.5));budget=float(opt.get('--budget',500));w=int(opt.get('--workers',2))
    ids=[int(x) for x in open(idsf).read().split()]
    done=set()
    if os.path.exists(out): done={json.loads(l)['id'] for l in open(out)}
    todo=[i for i in ids if i not in done]
    cf=default_cfgs(shl,scs)
    if '--cfgs' in opt:  # e.g. hl:12:40000:2,hl:14:40000:2,casc:8:8:1  (engine:l0:phase:secs | casc:kL:kR:secs)
        cf=[]
        for t in opt['--cfgs'].split(','):
            p=t.split(':')
            cf.append(('hl',(int(p[1]),int(p[2]),float(p[3]))) if p[0]=='hl' else ('casc',(int(p[1]),int(p[2]),float(p[3]))))
    t0=time.time();n=0
    with Pool(w) as P,open(out,'a') as f:
        it=P.imap_unordered(job,[(i,0,0,0,cf) for i in todo])
        for r in it:
            f.write(json.dumps(r)+'\n');f.flush();n+=1
            if time.time()-t0>budget: P.terminate();break
    print('done this call',n,'remaining',len(todo)-n)

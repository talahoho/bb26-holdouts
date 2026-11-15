#!/usr/bin/env python3
"""deep3.py OUT.jsonl SCREEN.jsonl IDS.txt SECS [--budget 500]: stage 2q round 2. For each id take the two best distinct hl2 configs and the best Cascade window of the screen
and rerun them for SECS seconds each (Cascade also at k=11,11 with a 2^25 table). Resumable. Rows as in hunt3.py."""
import sys,json,subprocess,re,time,os,math
from multiprocessing import Pool
BIN=os.environ.get('BIN','/home/claude/bb')
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','list','holdouts_500000_500500.txt')).read().split('\n')
def run(args,t):
    try:o=subprocess.run(args,capture_output=True,text=True,timeout=t).stdout
    except subprocess.TimeoutExpired:return None
    m=re.search(r'RES status=(\d+) steps=(\d+)',o);return (int(m.group(1)),int(m.group(2))) if m else None
def job(a):
    mid,secs,hlc,cck=a;M=L[mid-500000];rows=[]
    plan=[('hl',c) for c in hlc]+[('casc',k) for k in cck]
    for eng,c in plan:
        if eng=='hl':
            l0,ph=c;args=[BIN+'/hl2',M,str(secs),'25','0','0',str(ph),str(l0)];cfg=f'l{l0}/p{ph}'
        else:
            args=[BIN+'/casc',M,str(c),str(c),str(secs),'0','0','25'];cfg=f'k{c},{c}'
        r=run(args,secs+40)
        if r:rows.append(dict(eng=eng,cfg=cfg,secs=secs,status=r[0],steps=r[1],log=round(math.log10(r[1]),3) if r[1] else 0))
    return dict(id=mid,rows=rows)
if __name__=='__main__':
    out,scr,idsf,secs=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]);opt=dict(zip(sys.argv[5::2],sys.argv[6::2]));budget=float(opt.get('--budget',500))
    S={}
    for l in open(scr):
        r=json.loads(l);S[r['id']]=r['rows']
    ids=[int(x) for x in open(idsf).read().split()]
    done=set()
    if os.path.exists(out):done={json.loads(l)['id'] for l in open(out)}
    jobs=[]
    for i in ids:
        if i in done or i not in S:continue
        h=sorted([x for x in S[i] if x['eng']=='hl'],key=lambda x:-x['log']);seen=[];hl=[]
        for x in h:
            m=re.match(r'l(\d+)/p(\d+)',x['cfg']);c=(int(m.group(1)),int(m.group(2)))
            if c not in seen:seen.append(c)
            if len(seen)==2:break
        c=sorted([x for x in S[i] if x['eng']=='casc'],key=lambda x:-x['log'])
        k=int(re.match(r'k(\d+)',c[0]['cfg']).group(1)) if c else 8
        cks=sorted({k,11})
        jobs.append((i,secs,seen,cks))
    t0=time.time();n=0
    with Pool(2) as P,open(out,'a') as f:
        for r in P.imap_unordered(job,jobs):
            f.write(json.dumps(r)+'\n');f.flush();n+=1
            if time.time()-t0>budget:P.terminate();break
    print('done',n,'remaining',len(jobs)-n)

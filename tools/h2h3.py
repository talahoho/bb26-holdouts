#!/usr/bin/env python3
"""h2h3.py OUT.jsonl IDS.txt N SEED SECS: equal-time head-to-head on a random sample. Old engine acck (6 configs) vs new (hl2 x4, casc x2), same SECS per config."""
import sys,json,subprocess,re,random,math,os,time
from multiprocessing import Pool
BIN=os.environ.get('BIN','/home/claude/bb')
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','list','holdouts_500000_500500.txt')).read().split('\n')
def run(a,t):
    try:o=subprocess.run(a,capture_output=True,text=True,timeout=t).stdout
    except subprocess.TimeoutExpired:return None
    m=re.search(r'RES status=(\d+) steps=(\d+)',o);return (int(m.group(1)),int(m.group(2))) if m else None
def job(a):
    mid,S=a;M=L[mid-500000];rows=[]
    for b,ph in [(12,6),(16,8),(20,0),(-10,0),(-12,0),(6,3)]:
        r=run([BIN+'/acck',M,str(b),str(ph),str(S),'1'],S+30)
        if r:rows.append(dict(eng='acck',cfg=f'b{b}/p{ph}',status=r[0],steps=r[1]))
    for l0,ph in [(12,21845),(12,40000),(10,21845),(14,40000)]:
        r=run([BIN+'/hl2',M,str(S),'25','0','0',str(ph),str(l0)],S+30)
        if r:rows.append(dict(eng='hl2',cfg=f'l{l0}/p{ph}',status=r[0],steps=r[1]))
    for k in (6,10):
        r=run([BIN+'/casc',M,str(k),str(k),str(S)],S+30)
        if r:rows.append(dict(eng='casc',cfg=f'k{k}',status=r[0],steps=r[1]))
    for x in rows:x['log']=round(math.log10(x['steps']),3) if x['steps'] else 0
    return dict(id=mid,rows=rows)
if __name__=='__main__':
    out,idsf,N,seed,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
    ids=[int(x) for x in open(idsf).read().split()];random.Random(seed).shuffle(ids);ids=ids[:N]
    done=set()
    if os.path.exists(out):done={json.loads(l)['id'] for l in open(out)}
    t0=time.time()
    with Pool(2) as P,open(out,'a') as f:
        for r in P.imap_unordered(job,[(i,S) for i in ids if i not in done]):
            f.write(json.dumps(r)+'\n');f.flush()
            if time.time()-t0>470:P.terminate();break
    print('rows',sum(1 for _ in open(out)))

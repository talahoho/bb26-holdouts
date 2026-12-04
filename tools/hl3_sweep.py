import subprocess,re,json,sys,random,time
from multiprocessing import Pool
L=[l.strip() for l in open('list.txt')]
def run(job):
    id,tool,args,T=job
    m=L[id-500000]
    t=time.time()
    if tool.startswith('hl2'):
        # args: (level0, phase)
        cmd=['./'+tool,m,str(T),'24','0','0',str(args[1]),str(args[0])]
    else:
        B,r,s,wl,ph,sl=args
        cmd=['./hl3',m,str(T),'24',str(B),str(r),str(s),str(wl),str(ph),str(sl)]
    o=subprocess.run(cmd,capture_output=True,text=True).stdout
    wall=time.time()-t
    mm=re.search(r'status=(\d+) steps=(\d+) log=([\d.]+) level=(\d+)',o)
    nn=re.search(r'nodes=(\d+) gcs=(\d+) calls=(\d+)',o)
    if not mm: return dict(id=id,tool=tool,args=args,T=T,err=o[:100])
    return dict(id=id,tool=tool,args=args,T=T,status=int(mm.group(1)),steps=int(mm.group(2)),log=float(mm.group(3)),level=int(mm.group(4)),nodes=int(nn.group(1)),gcs=int(nn.group(2)),calls=int(nn.group(3)),wall=round(wall,3))
if __name__=='__main__':
    jobsfile,out=sys.argv[1],sys.argv[2]
    jobs=[tuple(json.loads(l)) for l in open(jobsfile)]
    jobs=[(a,b,tuple(c) if isinstance(c,list) else c,d) for a,b,c,d in jobs]
    with Pool(2) as p, open(out,'a') as f:
        for i,r in enumerate(p.imap_unordered(run,jobs,chunksize=1)):
            f.write(json.dumps(r)+'\n');f.flush()

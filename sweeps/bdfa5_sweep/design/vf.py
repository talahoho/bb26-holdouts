import json,subprocess,sys,time,os
sys.path.insert(0,'chk/deciders'); import blockdfa_pds_check as C
import multiprocessing as mp
M={l.split()[0]:l.split()[1] for l in open('N')}
def one(p):
    mid,r=p
    open('/dev/shm/v%d'%os.getpid(),'w').write(r+'\n')
    out=subprocess.run(['./bdfa5','/dev/shm/v%d'%os.getpid(),'--cert'],input='%s %s\n'%(mid,M[mid]),capture_output=True,text=True).stdout
    c=[l for l in out.split('\n') if l.startswith('CERT ')]
    if not c: return mid,'nocert',0
    t=time.time(); ok,msg,st=C.check(M[mid],json.loads(c[0].split(' ',2)[2]))
    return mid,'OK' if ok else msg,time.time()-t
if __name__=='__main__':
    D=[json.loads(l) for l in open('evo.jsonl')]
    best={}
    for d in sorted(D,key=lambda d:-len(d['w'])):
        for m in d['w']: best.setdefault(m,d['r'])
    T=time.time()
    res=mp.Pool(2).map(one,list(best.items()),chunksize=1)
    import collections
    print(collections.Counter(r[1] for r in res), 'checker s', sum(r[2] for r in res), 'wall',time.time()-T)

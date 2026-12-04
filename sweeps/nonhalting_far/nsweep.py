#!/usr/bin/env python3
"""nsweep.py - resumable chunked NON-HALTING decider sweep over the 2x6 holdout list (FAR via SAT; project decider far.py).
  nsweep.py init STAGE            build chunk inputs for a stage from its input spec
  nsweep.py run STAGE [--workers N] [--max-seconds S]
  nsweep.py status                progress, proofs so far, ETA
  nsweep.py report                intermediate report (counts per stage, yields, timing)
  nsweep.py survivors STAGE       write the machines not proved so far (input for the next stage)
State in RUN (default ./nrun).  Chunk outputs are written to tmp and renamed; killing the run loses only chunks in flight.
Certificates of proofs are stored per chunk (certs_XXXXX.jsonl.gz) and are re-checked later by the project's independent checker.
"""
import os,sys,json,time,glob,gzip,argparse,collections,signal
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__))
RUN=os.environ.get('NS_RUN',os.path.join(HERE,'nrun'))
REPO=os.path.dirname(os.path.dirname(HERE))
SWEEPS=os.path.dirname(HERE)
FARDIR=os.environ.get('FAR_DIR',os.path.join(REPO,'tools','deciders'))
LIST=os.environ.get('NS_LIST',os.path.join(SWEEPS,'data','holdouts_389503.txt.gz'))
HALT313=os.path.join(SWEEPS,'data','halters_313.txt')
STAGES=json.load(open(os.path.join(HERE,'stages.json'))) if os.path.exists(os.path.join(HERE,'stages.json')) else {}
def jr(msg):
    os.makedirs(RUN,exist_ok=True)
    with open(os.path.join(RUN,'journal.log'),'a') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+msg+'\n'); f.flush(); os.fsync(f.fileno())
def sd(stage): d=os.path.join(RUN,stage); os.makedirs(d,exist_ok=True); return d
def read_list():
    return [l.split()[0] for l in (gzip.open(LIST,'rt') if LIST.endswith('.gz') else open(LIST)) if l.strip()]
def known_halters():
    return {l.split()[1] for l in open(HALT313).read().splitlines()[1:]}
def init(stage):
    S=STAGES[stage]; d=sd(stage)
    if os.path.exists(os.path.join(d,'meta.json')): print('already initialised'); return
    codes=read_list(); ids={}
    for i,c in enumerate(codes,1): ids.setdefault(c,i)
    kh=known_halters()
    if S.get('input_file'): cand=[l.rstrip('\n').split('\t')[1] for l in open(os.path.join(RUN,S['input_file']))]
    elif S.get('input','all')=='all': cand=[c for c in codes if c not in kh]
    else:
        prev=S['input']; cand=[l.rstrip('\n').split('\t')[1] for l in open(os.path.join(RUN,prev,'survivors.tsv'))]
    if S.get('shuffle'):
        import random; random.Random(S['shuffle']).shuffle(cand)
    if S.get('limit'): cand=cand[:S['limit']]
    n=S.get('chunk',1000); k=0
    for i in range(0,len(cand),n):
        p=os.path.join(d,'in_%05d.tsv'%k); open(p+'.tmp','w').write(''.join('%d\t%s\n'%(ids[c],c) for c in cand[i:i+n])); os.rename(p+'.tmp',p); k+=1
    json.dump(dict(stage=stage,chunks=k,machines=len(cand),spec=S,built=time.time()),open(os.path.join(d,'meta.json'),'w'))
    jr('BUILT %s chunks=%d machines=%d'%(stage,k,len(cand))); print('%s: %d machines, %d chunks'%(stage,len(cand),k))
def work(a):
    stage,k=a; d=sd(stage); o=os.path.join(d,'out_%05d.tsv'%k)
    if os.path.exists(o): return None
    sys.path.insert(0,FARDIR); sys.path.insert(0,os.path.join(FARDIR,'..'))
    import far
    S=STAGES[stage]; t0=time.time(); rows=[]; certs=[]
    for l in open(os.path.join(d,'in_%05d.tsv'%k)):
        i,c=l.rstrip('\n').split('\t'); t=time.time()
        r=far.decide(c,S['d'],S.get('shared',False),S.get('det',False),S['conflicts'])
        rows.append('%s\t%s\t%s\t%.4f\n'%(i,c,r['result'],time.time()-t))
        if r['result']=='PROVED_NONHALT': certs.append(json.dumps({'id':int(i),'code':c,'cert':r['cert']}))
    cp=os.path.join(d,'certs_%05d.jsonl.gz'%k)
    with gzip.open(cp+'.tmp','wt') as f: f.write('\n'.join(certs)+('\n' if certs else ''))
    os.rename(cp+'.tmp',cp)
    open(o+'.tmp','w').write(''.join(rows)); os.rename(o+'.tmp',o)
    dt=time.time()-t0; jr('DONE %s %05d %.1fs proved=%d'%(stage,k,dt,len(certs))); return k
def run(stage,workers,maxsec):
    d=sd(stage); meta=json.load(open(os.path.join(d,'meta.json')))
    todo=[k for k in range(meta['chunks']) if not os.path.exists(os.path.join(d,'out_%05d.tsv'%k))]
    print('%s: %d/%d chunks to do'%(stage,len(todo),meta['chunks']),flush=True); t0=time.time()
    pool=Pool(workers,initializer=lambda: signal.signal(signal.SIGINT,signal.SIG_IGN))
    def stop(*a): pool.terminate(); sys.exit(1)
    signal.signal(signal.SIGTERM,stop)
    try:
        it=pool.imap_unordered(work,[(stage,k) for k in todo],chunksize=1); n=0
        for r in it:
            n+=1
            if n%10==0: print('%s: %d chunks this run (%.0f s)'%(stage,n,time.time()-t0),flush=True)
            if maxsec and time.time()-t0>maxsec: pool.terminate(); break
        else: pool.close()
    finally: pool.join()
    left=len([k for k in range(meta['chunks']) if not os.path.exists(os.path.join(d,'out_%05d.tsv'%k))])
    print('%s: finished this run; %d chunks remaining'%(stage,left),flush=True)
def rows(stage):
    for f in sorted(glob.glob(os.path.join(RUN,stage,'out_*.tsv'))):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>=4: yield p
def status():
    tot=0
    for s in STAGES:
        d=os.path.join(RUN,s)
        if not os.path.exists(os.path.join(d,'meta.json')): continue
        m=json.load(open(os.path.join(d,'meta.json'))); dn=len(glob.glob(os.path.join(d,'out_*.tsv')))
        c=collections.Counter(); secs=0.0; n=0
        for p in rows(s): c[p[2]]+=1; secs+=float(p[3]); n+=1
        pr=c['PROVED_NONHALT']; tot+=pr
        eta=(secs/max(n,1))*(m['machines']-n)/2/3600
        print('%-6s %5d/%-5d chunks  done %-7d/%-7d proved %-5d (%.3f%%)  LIMIT %-6d NOAUT %-6d  %.4f s/mach  core-s %.0f  ETA(2 cores) %.2f h'%(s,dn,m['chunks'],n,m['machines'],pr,100.0*pr/max(n,1),c['LIMIT'],c['NO_AUTOMATON'],secs/max(n,1),secs,eta))
    print('total proofs so far:',tot)
def survivors(stage):
    kh=known_halters(); out=[]
    for p in rows(stage):
        if p[2]!='PROVED_NONHALT': out.append((int(p[0]),p[1]))
    out.sort(); open(os.path.join(RUN,stage,'survivors.tsv'),'w').write(''.join('%d\t%s\n'%x for x in out)); print(len(out),'survivors')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('stage',nargs='?'); ap.add_argument('--workers',type=int,default=2); ap.add_argument('--max-seconds',type=float,default=0)
    a=ap.parse_args()
    if a.cmd=='init': init(a.stage)
    elif a.cmd=='run': run(a.stage,a.workers,a.max_seconds)
    elif a.cmd=='status': status()
    elif a.cmd=='survivors': survivors(a.stage)

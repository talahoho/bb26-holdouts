#!/usr/bin/env python3
"""sweepd.py - resumable chunked sweep controller (Cascade + smart hashlife) for the 2x6 holdout list.
All state lives in RUN (default ./run).  Every chunk output is written to a temp file and renamed on completion, then journalled;
a killed/interrupted run loses at most the chunks in flight.  Re-run the same command to resume.
  sweepd.py init                      build stage inputs that need no earlier results (S1, S3 priority order)
  sweepd.py run STAGE [--workers 2] [--max-seconds N]
  sweepd.py select S2 | select S4     build a later stage's input from earlier outputs
  sweepd.py status                    progress per stage, halters so far
  sweepd.py halters                   aggregate all halters (excluding the known 148) -> run/halters_new.tsv
  sweepd.py pack                      tar.gz of the whole state (for download / moving to another session)
"""
import os,sys,json,time,subprocess,signal,glob,tarfile,collections,threading,math
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));RUN=os.environ.get('SWEEP_RUN',os.path.join(HERE,'run'));S3RUN=os.path.join(HERE,'run');BIN=os.path.join(HERE,'bin')
SP=os.path.dirname(HERE)
LIST=os.path.join(SP,'in','2x6_holdouts_389503.txt');KNOWN=os.path.join(SP,'hashlife halters 271.txt')
CFG12="18:12345,9:62000,15:26000,16:33333,16:21845,8:30000,10:47000,13:17000,12:2222,14:8000,20:50001,18:55555"
STAGES={
 'S1':dict(desc='Cascade width screen, all machines (k=9,9, 4 ms)',chunk=2000,
   cmd=lambda i,o:[BIN+'/hcasc','B',i,'9','9','0.004','14']),
 'S2a':dict(desc='Cascade k=14,14 (60 ms) on narrow-tape machines with S1 reach >= 1e8',chunk=50,
   cmd=lambda i,o:[BIN+'/hcasc','B',i,'14','14','0.06','17']),
 'S2b':dict(desc='Cascade k=20,20 (0.1 s) on the confined (bounded-width) machines found by S2a',chunk=100,
   cmd=lambda i,o:[BIN+'/hcasc','B',i,'20','20','0.1','20']),
 'S2c':dict(desc='Smart hashlife (no bounce cap), 1 config 0.15 s, on the confined machines',chunk=100,
   cmd=lambda i,o:[BIN+'/hlz','B',i,'0.15','0','20','18',"16:33333",'1']),
 'S3':dict(desc='Tiered smart-hashlife portfolio over the whole list, prior-ordered (chunk lines: code TAB ncfg)',chunk=500,
   cmd=lambda i,o:[BIN+'/hlz','B',i,'0.012','4','19','17',CFG12,'1']),
 'S5':dict(desc='Fresh-parameter hashlife sweep: configs (5,51000)(5,7000)(7,28000)(6,7000)(5,59000)(9,19000), 15 ms base, extension up to 4 (chunk lines: code TAB ncfg)',chunk=500,
   cmd=lambda i,o:[BIN+'/hlz','B',i,'0.015','4','19','17',"5:51000,5:7000,7:28000,6:7000,5:59000,9:19000",'1']),
 'S4':dict(desc='Deep hashlife on best candidates: 6 configs x 4 s, bigger tables, health extension',chunk=10,
   cmd=lambda i,o:[BIN+'/hlz','B',i,'4','8','22','21',"16:33333,18:12345,8:30000,9:62000,15:26000,16:21845",'1']),
}
def sdir(s):d=os.path.join(RUN,s);os.makedirs(d,exist_ok=True);return d
def journal(msg):
    with open(os.path.join(RUN,'journal.log'),'a') as f:f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+msg+'\n');f.flush();os.fsync(f.fileno())
def known():
    return {l.split()[1] for l in list(open(KNOWN))[1:]}
def write_chunks(stage,lines):
    d=sdir(stage);n=STAGES[stage]['chunk'];k=0
    for i in range(0,len(lines),n):
        p=os.path.join(d,'in_%05d.txt'%k);tmp=p+'.tmp'
        with open(tmp,'w') as f:f.write('\n'.join(lines[i:i+n])+'\n')
        os.rename(tmp,p);k+=1
    json.dump(dict(stage=stage,chunks=k,machines=len(lines),desc=STAGES[stage]['desc'],built=time.time()),open(os.path.join(d,'meta.json'),'w'))
    journal('BUILT %s chunks=%d machines=%d'%(stage,k,len(lines)));return k
def prior_scores():
    """max log10 reach seen for each machine in the earlier hashlife sessions (scratchpad data), 0 if unavailable"""
    sc=collections.defaultdict(float)
    for pat,col in (('out/p1_*.out',3),('out/q1_*.out',3),('out/p2_*.out',3),('out/p3_*.out',3)):
        for f in glob.glob(os.path.join(SP,pat)):
            for l in open(f):
                p=l.split()
                if p and p[0]=='R':sc[p[2]]=max(sc[p[2]],float(p[col]))
    for pat in ('ad/A_*.tsv','ad/B_[01].tsv','ad/Bp_*.tsv','ad/C_*.tsv','ad/D_[01].tsv','ad/E_*.tsv'):
        for f in glob.glob(os.path.join(SP,pat)):
            for l in open(f):
                p=l.rstrip('\n').split('\t')
                if len(p)>5:sc[p[0]]=max(sc[p[0]],float(p[4]))
    return sc
def init5():
    os.makedirs(RUN,exist_ok=True);kn=known()
    codes=[l.strip() for l in open(LIST) if l.strip() and l.strip() not in kn]
    # liveness prior from the previous sweep (S3 per-config rows): max reach + 1.5 if the health extension was used
    sc=collections.defaultdict(float)
    for f in glob.glob(os.path.join(S3RUN,'S3','out_*.tsv')):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>13:
                try:v=float(p[4])+(1.5 if int(p[13])>0 else 0.0)
                except ValueError:continue
                if v>sc[p[0]]:sc[p[0]]=v
    order=sorted(codes,key=lambda m:-sc.get(m,0.0));n=len(order);t6=int(n*0.30)
    lines=['%s\t%d'%(m,6 if i<t6 else 4) for i,m in enumerate(order)]
    json.dump(dict(n=n,tier6=t6,tier4=n-t6),open(os.path.join(RUN,'tiers.json'),'w'))
    write_chunks('S5',lines);print('init5: %d machines (271 known halters excluded); 6 configs for %d, 4 for %d'%(n,t6,n-t6))
def init():
    os.makedirs(RUN,exist_ok=True);kn=known()
    codes=[l.strip() for l in open(LIST) if l.strip() and l.strip() not in kn]
    open(os.path.join(RUN,'machines.txt'),'w').write('\n'.join(codes)+'\n')
    write_chunks('S1',codes)
    sc=prior_scores();order=sorted(codes,key=lambda m:-sc.get(m,0.0))
    n=len(order);t1=int(n*0.06);t2=int(n*0.30)
    lines=[]
    for i,m in enumerate(order):lines.append('%s\t%d'%(m,12 if i<t1 else 6 if i<t2 else 3))
    json.dump(dict(n=n,tier12=t1,tier6=t2-t1,tier3=n-t2,prior_cut_tier12=sc.get(order[t1],0),prior_cut_tier6=sc.get(order[t2],0)),open(os.path.join(RUN,'tiers.json'),'w'))
    write_chunks('S3',lines)
    print('init: %d machines (known halters excluded: %d); tiers 12/6/3 = %d/%d/%d'%(n,len(kn),t1,t2-t1,n-t2))
CHILD=set();STOP=threading.Event()
def run_chunk(stage,idx):
    d=sdir(stage);i=os.path.join(d,'in_%05d.txt'%idx);o=os.path.join(d,'out_%05d.tsv'%idx)
    if os.path.exists(o) or STOP.is_set():return None
    tmp=o+'.tmp.%d'%os.getpid();t=time.time()
    with open(tmp,'w') as f:
        p=subprocess.Popen(STAGES[stage]['cmd'](i,o),stdout=f,stderr=subprocess.DEVNULL);CHILD.add(p)
        rc=p.wait();CHILD.discard(p)
    if rc!=0 or STOP.is_set():
        try:os.remove(tmp)
        except OSError:pass
        return None
    os.rename(tmp,o);dt=time.time()-t
    journal('DONE %s %05d %.1fs'%(stage,idx,dt));return dt
def run(stage,workers=2,maxsec=None):
    meta=json.load(open(os.path.join(sdir(stage),'meta.json')));n=meta['chunks']
    todo=[k for k in range(n) if not os.path.exists(os.path.join(sdir(stage),'out_%05d.tsv'%k))]
    print('%s: %d/%d chunks to do'%(stage,len(todo),n),flush=True);t0=time.time()
    def stop(*a):
        STOP.set()
        for p in list(CHILD):
            try:p.kill()
            except Exception:pass
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    def work(k):
        if maxsec and time.time()-t0>maxsec:return None
        return run_chunk(stage,k)
    done=0
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(work,todo):
            if r is not None:
                done+=1
                if done%10==0:print('%s: %d chunks done this run (%.0f s)'%(stage,done,time.time()-t0),flush=True)
    left=len([k for k in range(n) if not os.path.exists(os.path.join(sdir(stage),'out_%05d.tsv'%k))])
    print('%s: finished this run; %d chunks remaining'%(stage,left),flush=True)
def rows(stage):
    for f in sorted(glob.glob(os.path.join(RUN,stage,'out_*.tsv'))):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>=3:yield p
def halts(stage):
    h={}
    for p in rows(stage):
        if stage in ('S1','S2a','S2b'):
            if p[1]=='1':h[p[0]]=int(p[2])
        else:
            if p[2]=='1':h[p[0]]=int(p[3])
    return h
def select(stage):
    kn=known()
    if stage=='S2':   # narrow-tape machines from the Cascade screen: tape stayed narrow while reaching a lot, not halted, not table-bound
        cand=[];stat=collections.Counter()
        for p in rows('S1'):
            code,st,steps,lg,wins,hit,ent,width=p[0],int(p[1]),int(p[2]),float(p[3]),int(p[4]),float(p[5]),int(p[6]),int(p[7])
            if st==1:continue
            if width<=45 and lg>=8.0 and st in (0,8):cand.append((-lg,width,code));stat['narrow_hi_reach']+=1
            elif st==8:stat['st8_wide']+=1
        cand.sort();codes=[c for l,w,c in cand]
        STAGES['S2a']['chunk']=50;write_chunks('S2a',codes);print('S2a input: %d narrow machines'%len(codes),dict(stat))
    elif stage in ('S2b','S2c'):
        codes=[]
        for p in rows('S2a'):
            code,st,width=p[0],int(p[1]),int(p[7])
            if st==8 or (st==0 and width<=70):codes.append(code)
        write_chunks(stage,codes);print('%s input: %d confined machines (S2a window ran >2M steps, or stayed <=70 cells)'%(stage,len(codes)))
    elif stage=='S4':
        # best candidates after S3: alive (not halted), healthy growth (ext used) or high reach, not at level cap
        best={};halted=set()
        for p in rows('S3'):
            code,cfg,st,steps,lg,lvl,nodes,gcs,calls,hits,t,r25,r50,ext,hc=p[:15]
            if int(st)==1:halted.add(code);continue
            lg=float(lg);e=int(ext)
            if lg>=19.5:continue
            sc=lg+(1.5 if e>0 else 0)+(0.5 if int(gcs)==0 else 0)
            if code not in best or sc>best[code]:best[code]=sc
        cand=[c for c in sorted(best,key=lambda c:-best[c]) if c not in halted and c not in kn]
        n=int(sys.argv[3]) if len(sys.argv)>3 else 1500
        write_chunks('S4',cand[:n]);print('S4 input: top %d of %d alive candidates (score = reach + extension bonus)'%(min(n,len(cand)),len(cand)))
def status():
    for s in STAGES:
        d=os.path.join(RUN,s)
        if not os.path.exists(os.path.join(d,'meta.json')):continue
        m=json.load(open(os.path.join(d,'meta.json')));n=m['chunks'];dn=len(glob.glob(os.path.join(d,'out_*.tsv')))
        h=halts(s);print('%-4s %5d/%-5d chunks  (%.1f%%)  machines %-7d halters seen %-4d  %s'%(s,dn,n,100.0*dn/max(1,n),m['machines'],len(h),m['desc']))
def halters_report():
    kn=known();allh=collections.defaultdict(dict)
    for s in STAGES:
        for m,st in halts(s).items():allh[m][s]=st
    out=[];conf=0
    for m,d in allh.items():
        if m in kn:continue
        vals=set(d.values())
        if len(vals)>1:conf+=1
        out.append((min(vals),m,d))
    out.sort()
    pos={l.strip():i for i,l in enumerate(open(LIST),1)}
    with open(os.path.join(RUN,'halters_new.tsv'),'w') as f:
        f.write('list_index\tmachine\tsteps\tfound_by\tconflict\n')
        for s,m,d in out:f.write('%d\t%s\t%d\t%s\t%s\n'%(pos.get(m,0),m,s,','.join(sorted(d)),'YES' if len(set(d.values()))>1 else ''))
    print('new halters (not in the 148): %d ; step-count conflicts between tools: %d ; -> run/halters_new.tsv'%(len(out),conf))
def pack():
    fn=os.path.join(HERE,'sweep_checkpoint_%s.tar.gz'%time.strftime('%Y%m%d_%H%M'))
    with tarfile.open(fn,'w:gz') as t:
        t.add(RUN,arcname='run');
        for f in ('sweepd.py',):t.add(os.path.join(HERE,f),arcname=f)
        for f in glob.glob(os.path.join(HERE,'src','*')):t.add(f,arcname='src/'+os.path.basename(f))
    print(fn,os.path.getsize(fn)//1024,'KB')
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='init':init()
    elif c=='init5':init5()
    elif c=='run':
        w=2;ms=None
        if '--workers' in sys.argv:w=int(sys.argv[sys.argv.index('--workers')+1])
        if '--max-seconds' in sys.argv:ms=float(sys.argv[sys.argv.index('--max-seconds')+1])
        run(sys.argv[2],w,ms)
    elif c=='select':select(sys.argv[2])
    elif c=='status':status()
    elif c=='halters':halters_report()
    elif c=='pack':pack()
    else:print(__doc__)

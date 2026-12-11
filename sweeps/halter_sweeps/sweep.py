#!/usr/bin/env python3
"""sweep.py - self-contained, resumable, chunked sweep driver for the 2x6 holdout list (hlz / hcasc stages).

  python3 sweep.py list                       show stage presets
  python3 sweep.py run STAGE [--workers N] [--run DIR] [--input FILE] [--max-seconds S]
  python3 sweep.py status [--run DIR]
  python3 sweep.py halters [--run DIR]        aggregate halters from all stage outputs -> DIR/halters.tsv

Every chunk is written to a temp file and renamed when complete, then journalled, so a killed run loses only the chunks in flight.
Re-run the same command to resume.  Default input files are in data/ (see README.md).  Stage presets reproduce the parameters used
in sessions 3-5; use --input to run any stage on a different list (one machine per line; 'code<TAB>ncfg' lines choose how many of the
stage's configs (in the listed order) each machine gets).  Machine ID = 1-based line number in data/holdouts_389503.txt.gz.
"""
import os,sys,json,time,subprocess,signal,glob,gzip,argparse,threading,collections
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));BIN=os.path.join(HERE,'bin');DATA=os.path.join(HERE,'data')
def dp(n):
    for d in (DATA,os.path.join(HERE,'inputs'),os.path.join(HERE,'..','..','data')):
        for x in (n,n+'.gz'):
            if os.path.exists(os.path.join(d,x)): return os.path.join(d,x)
    return os.path.join(DATA,n)
CFG12="18:12345,9:62000,15:26000,16:33333,16:21845,8:30000,10:47000,13:17000,12:2222,14:8000,20:50001,18:55555"
CFG6S4="16:33333,18:12345,8:30000,9:62000,15:26000,16:21845"
CFG6S5="5:51000,5:7000,7:28000,6:7000,5:59000,9:19000"
# kind: 'hlz' = hlz B CHUNK base_secs maxext mb hl CFGS stop ; 'casc' = hcasc B CHUNK kL kR secs hashbits
ST={
 'S1': dict(kind='casc',args=['9','9','0.004','14'],chunk=2000,input='holdouts_389503.txt.gz',desc='Cascade width screen k=9/9, 4 ms (finds no halters; used for narrow-tape selection)'),
 'S2a':dict(kind='casc',args=['14','14','0.06','17'],chunk=50,input='S2a_input_narrow_tape.txt',desc='Cascade k=14/14, 60 ms on 24,553 narrow-tape machines'),
 'S2b':dict(kind='casc',args=['20','20','0.1','20'],chunk=100,input='S2c_input_confined.txt',desc='Cascade k=20/20 diagnostic on the confined machines'),
 'S2c':dict(kind='hlz',args=['0.15','0','20','18','16:33333'],chunk=100,input='S2c_input_confined.txt',desc='smart hashlife, 1 config, 0.15 s, no extension, on 24,537 confined machines'),
 'S3': dict(kind='hlz',args=['0.012','4','19','17',CFG12],chunk=500,input='S3_input_tiered.tsv.gz',desc='tiered portfolio (12/6/3 configs by prior reach), base 12 ms, health extension up to 4'),
 'S4': dict(kind='hlz',args=['4','8','22','21',CFG6S4],chunk=10,input='S4_input_top150.tsv',desc='deep run: top 150 alive candidates, 6 configs x 4 s, ext 8, 2^22/2^21'),
 'S5': dict(kind='hlz',args=['0.015','4','19','17',CFG6S5],chunk=500,input='S5_input_tiered.tsv.gz',desc='fresh-parameter sweep: 6 configs, tiered 6/4(->3), base 15 ms, ext 4'),
}
STOP=threading.Event();CHILD=set()
def opn(p): return gzip.open(p,'rt') if p.endswith('.gz') else open(p)
def cmd(stage,i):
    s=ST[stage]
    if s['kind']=='hlz': a=[BIN+'/hlz','B',i]+s['args']+['1']
    else: a=[BIN+'/hcasc','B',i]+s['args']
    return a
def journal(run,msg):
    with open(os.path.join(run,'journal.log'),'a') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+msg+'\n'); f.flush(); os.fsync(f.fileno())
def sdir(run,stage): d=os.path.join(run,stage); os.makedirs(d,exist_ok=True); return d
def build_chunks(run,stage,inp):
    d=sdir(run,stage)
    if os.path.exists(os.path.join(d,'meta.json')): return json.load(open(os.path.join(d,'meta.json')))['chunks']
    lines=[l.rstrip('\n') for l in opn(inp) if l.strip()]
    n=ST[stage]['chunk'];k=0
    for i in range(0,len(lines),n):
        p=os.path.join(d,'in_%05d.txt'%k);open(p+'.tmp','w').write('\n'.join(lines[i:i+n])+'\n');os.rename(p+'.tmp',p);k+=1
    json.dump(dict(stage=stage,chunks=k,machines=len(lines),input=os.path.basename(inp),desc=ST[stage]['desc']),open(os.path.join(d,'meta.json'),'w'))
    journal(run,'BUILT %s chunks=%d machines=%d'%(stage,k,len(lines)));return k
def run_chunk(run,stage,k):
    d=sdir(run,stage);i=os.path.join(d,'in_%05d.txt'%k);o=os.path.join(d,'out_%05d.tsv'%k)
    if os.path.exists(o) or STOP.is_set(): return
    tmp=o+'.tmp.%d'%os.getpid();t=time.time()
    with open(tmp,'w') as f:
        p=subprocess.Popen(cmd(stage,i),stdout=f,stderr=subprocess.DEVNULL);CHILD.add(p);rc=p.wait();CHILD.discard(p)
    if rc!=0 or STOP.is_set():
        try: os.remove(tmp)
        except OSError: pass
        return
    os.rename(tmp,o);journal(run,'DONE %s %05d %.1fs'%(stage,k,time.time()-t))
def do_run(a):
    if not os.path.exists(BIN+'/hlz'): sys.exit('binaries missing: run ./build.sh first')
    stage=a.stage;inp=a.input or dp(ST[stage]['input']);os.makedirs(a.run,exist_ok=True)
    n=build_chunks(a.run,stage,inp);d=sdir(a.run,stage)
    todo=[k for k in range(n) if not os.path.exists(os.path.join(d,'out_%05d.tsv'%k))]
    print('%s: %d/%d chunks to do'%(stage,len(todo),n),flush=True);t0=time.time()
    def stop(*x):
        STOP.set()
        for p in list(CHILD):
            try: p.kill()
            except Exception: pass
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    def work(k):
        if a.max_seconds and time.time()-t0>a.max_seconds: return
        run_chunk(a.run,stage,k)
    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(work,todo))
    left=len([k for k in range(n) if not os.path.exists(os.path.join(d,'out_%05d.tsv'%k))])
    print('%s: finished this run; %d chunks remaining'%(stage,left),flush=True)
def rows(run,stage):
    for f in sorted(glob.glob(os.path.join(run,stage,'out_*.tsv'))):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>=3: yield p
def halts(run,stage):
    h={}
    for p in rows(run,stage):
        if ST[stage]['kind']=='casc':
            if p[1]=='1': h[p[0]]=(int(p[2]),'')
        elif p[2]=='1': h[p[0]]=(int(p[3]),p[1]+' halt cell '+p[-1])   # hlz row: code cfg status steps ... haltcell
    return h
def do_status(a):
    for s in ST:
        d=os.path.join(a.run,s)
        if not os.path.exists(os.path.join(d,'meta.json')): continue
        m=json.load(open(os.path.join(d,'meta.json')));dn=len(glob.glob(os.path.join(d,'out_*.tsv')))
        print('%-4s %5d/%-5d chunks  machines %-7d halters seen %-4d %s'%(s,dn,m['chunks'],m['machines'],len(halts(a.run,s)),m['desc']))
def do_halters(a):
    pos={l.split()[0]:i for i,l in enumerate(opn(dp('holdouts_389503.txt.gz')),1)}
    known={l.split()[1] for l in list(open(dp('halters.txt')))[1:]}
    allh=collections.defaultdict(dict)
    for s in ST:
        for m,v in halts(a.run,s).items(): allh[m][s]=v
    out=sorted((min(v[0] for v in d.values()),m,d) for m,d in allh.items())
    fn=os.path.join(a.run,'halters.tsv')
    with open(fn,'w') as f:
        f.write('machine_id\tmachine\tsteps\tfound_by\tconfig_and_halt_cell\tstep_conflict\tin_known_313\n')
        for s,m,d in out:
            f.write('%d\t%s\t%d\t%s\t%s\t%s\t%s\n'%(pos.get(m,0),m,s,','.join(sorted(d)),' | '.join(v[1] for k,v in sorted(d.items()) if v[1]),'YES' if len({v[0] for v in d.values()})>1 else '','yes' if m in known else 'NEW'))
    print('%d halters (%d not in the 313 known) -> %s'%(len(out),sum(1 for s,m,d in out if m not in known),fn))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cmd');ap.add_argument('stage',nargs='?')
    ap.add_argument('--workers',type=int,default=2);ap.add_argument('--run',default=os.path.join(HERE,'run'))
    ap.add_argument('--input');ap.add_argument('--max-seconds',type=float,default=0)
    a=ap.parse_args()
    if a.cmd=='list':
        for k,v in ST.items(): print('%-4s %-5s %s\n     input data/%s ; chunk %d ; args %s'%(k,v['kind'],v['desc'],v['input'],v['chunk'],' '.join(v['args'])))
    elif a.cmd=='run':
        if a.stage not in ST: sys.exit('unknown stage; try: sweep.py list')
        do_run(a)
    elif a.cmd=='status': do_status(a)
    elif a.cmd=='halters': do_halters(a)
    else: sys.exit(__doc__)

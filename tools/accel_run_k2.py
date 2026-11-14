#!/usr/bin/env python3
"""run_k2.py - budgeted decider run (stage 2p).  Resumable, 2 workers.  Rounds:
  r0  screen: 19 configs x 0.12 s, fit off (direct block b in 2,4,6,8,12,16,20 at phase 0 + mid phase for 4,8,12,16; hashlife levels 5,6,8,10 at phase 0 + one odd phase)
  r1  best direct config + hashlife levels 10 and 12 x 3 s, fit on (hashlife is ranked unfairly by a 0.12 s screen)
  r2  top R2N machines by priority, best config, R2S seconds
  r3  top R3N machines by priority, best config, R3S seconds
 priority = accelerability g (log10 reach growth per log10 time between r0 and r1, g>1 = compounding) + 0.1*reach,
 machines that are 'regular and non-halting' (verified polynomial series, extrapolated reach >= 1e18) are excluded from halt-hunting rounds (they go to the rule-extraction list).
 A halt found anywhere ends the machine's run; halts are logged for plain-C confirmation."""
import subprocess, json, sys, os, math
import gzip
def _op(f):
    return gzip.open(f+".gz","rt") if not os.path.exists(f) and os.path.exists(f+".gz") else open(f)
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); ACK=os.path.join(HERE,"..",".cache","acck"); R=os.path.join(HERE,"..","list","accel")
LIST=os.path.join(HERE,"..","list","holdouts_500000_500500.txt"); TSV=os.path.join(HERE,"..","list","ruleset_sweep_2n.tsv")
KNOWN={500026,500179,500187,500352,500451}
CFG=[(b,0) for b in (2,4,6,8,12,16,20)]+[(4,2),(8,4),(12,6),(16,8)]+[(-5,0),(-6,0),(-8,0),(-10,0),(-5,7),(-6,19),(-8,101),(-10,401)]
S0=0.12; S1=3.0; R2N=int(os.environ.get("R2N",100)); R2S=float(os.environ.get("R2S",40)); R3N=int(os.environ.get("R3N",15)); R3S=float(os.environ.get("R3S",180))
def run(code,b,ph,secs,fit):
    try: out=subprocess.run([ACK,code,str(b),str(ph),str(secs),str(fit)],capture_output=True,text=True,timeout=secs+60).stdout.strip().splitlines()[0]
    except Exception as e: return dict(status=-1,steps=0,sim=0,why=str(e)[:50],b=b,ph=ph)
    d=dict(kv.split("=",1) for kv in out.split()[1:] if "=" in kv); d["why"]=out.split("why=")[-1]
    for k in("status","steps","sim","jumped","jumps","verified","failed","fits","fitdeg","fitp"): d[k]=int(d.get(k,0))
    d["b"]=b; d["ph"]=ph; d["secs"]=secs; return d
def w0(a):
    i,code=a; rows=[run(code,b,p,S0,0) for b,p in CFG]; return dict(id=i,code=code,rows=rows)
def w1(a):
    i,code,cfgs=a; rows=[run(code,b,p,S1,1) for b,p in cfgs]; return dict(id=i,code=code,rows=rows)
def w2(a):
    i,code,b,p,secs=a; return dict(id=i,code=code,rows=[run(code,b,p,secs,1)])
def lg(x): return math.log10(x) if x>0 else 0.0
def load(n):
    f=os.path.join(R,n+".jsonl"); return {json.loads(l)["id"]:json.loads(l) for l in _op(f)} if os.path.exists(f) or os.path.exists(f+".gz") else {}
def stage(name,fn,items):
    done=load(name); todo=[x for x in items if x[0] not in done]; print(name,"todo",len(todo),flush=True)
    if todo:
        with Pool(2) as p, open(os.path.join(R,name+".jsonl"),"a") as f:
            for r in p.imap_unordered(fn,todo): f.write(json.dumps(r)+"\n"); f.flush()
    return load(name)
def decided(r): return any(x["status"] in(1,2,7) for x in r["rows"])
if __name__=="__main__":
    os.makedirs(R,exist_ok=True); lines=open(LIST).read().split()
    ids=[int(l.split("\t")[0]) for l in open(TSV).read().splitlines()[1:]]; ids=[i for i in ids if i not in KNOWN]
    up_to=sys.argv[1] if len(sys.argv)>1 else "r3"
    lim=int(sys.argv[2]) if len(sys.argv)>2 else None
    if lim: ids=ids[:lim]
    r0=stage("k2_r0",w0,[(i,lines[i-500000]) for i in ids])
    if up_to=="r0": sys.exit()
    items=[]
    for i in ids:
        dr=sorted([x for x in r0[i]["rows"] if x["status"]>=0 and x["b"]>0],key=lambda x:-x["sim"])
        cf=[(dr[0]["b"],dr[0]["ph"])]+[(-10,0),(-12,0)]
        if not decided(r0[i]): items.append((i,lines[i-500000],cf))
    r1=stage("k2_r1",w1,items)
    if up_to=="r1": sys.exit()
    prio={}
    for i in ids:
        if i not in r1: continue
        a=max(x["sim"] for x in r0[i]["rows"]); fb=max(r1[i]["rows"],key=lambda x:x["sim"]); b=fb["sim"]
        g=(lg(b)-lg(a))/math.log10(S1/S0) if a>0 and b>0 else 0
        reg=any(x["fitdeg"]>=0 and lg(x["steps"])>=18 and x["status"]==0 for x in r1[i]["rows"])
        prio[i]=(g+0.1*lg(b), g, lg(b), reg, (fb["b"],fb["ph"]))
    json.dump({str(k):v for k,v in prio.items()},open(os.path.join(R,"k2_prio.json"),"w"))
    hunt=sorted([i for i in prio if not prio[i][3] and not decided(r1[i])],key=lambda i:-prio[i][0])
    r2=stage("k2_r2",w2,[(i,lines[i-500000],prio[i][4][0],prio[i][4][1],R2S) for i in hunt[:R2N]])
    if up_to=="r2": sys.exit()
    hunt3=sorted([i for i in r2 if not decided(r2[i])],key=lambda i:-(lg(r2[i]["rows"][0]["sim"])+prio[i][1]))
    stage("k2_r3",w2,[(i,lines[i-500000],prio[i][4][0],prio[i][4][1],R3S) for i in hunt3[:R3N]])

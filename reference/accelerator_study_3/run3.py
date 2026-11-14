#!/usr/bin/env python3
"""run3.py - 38-tool acceleration study over BB(6) holdouts (3 s wall per machine).
 python3 run3.py batch START END   portfolio: every tool a short slice, then the best two exact tools continue (resumable)
 python3 run3.py deep N SEED       N random machines, EVERY tool gets the full 3 s (equal-budget comparison)"""
import sys, os, json, subprocess, time, random, math
from fractions import Fraction as F
HERE=os.path.dirname(os.path.abspath(__file__)); BIN=os.path.join(HERE,"acc3"); OUT=os.path.join(HERE,"results3"); os.makedirs(OUT,exist_ok=True)
SRC="/mnt/project/1RB1RF_1LC1LB_1RD1LD_1RE0RA_---0LB_0LF0RC.md"
FAMILY={}
for fam,ts in dict(direct="plain thread bits regc packed bitscan java node",compiled="jit jitscan win6 win10",cascade="cascade",sweep="sweep sweepx",
   block="mac6 macopt macbig multi ens var smart phase",hashlife="hl6 hl10 hlauto",ligocki="ligocki",inductive="ind_base ind_desc ind_nofam ind_b2 ind_b4 ind_eager",
   longitudinal="lgedge lgroll lgsync lgquad lgrec").items():
    for t in ts.split(): FAMILY[t]=fam
CTOOLS="plain thread bits regc packed bitscan jit jitscan win6 win10 cascade sweep sweepx mac6 macopt macbig multi ens var smart phase hl6 hl10 hlauto".split()
LG=["lgedge","lgroll","lgsync","lgquad"]; IND=["ind_base","ind_desc","ind_nofam","ind_b2","ind_b4","ind_eager"]
EXACT=CTOOLS+["java","node","ligocki"]+IND
def machines(): return [l.strip() for l in open(SRC) if l.strip()]
def parse_res(line):
    kv={}; body=line[4:]; note=""
    if " note=" in body: body,note=body.split(" note=",1)
    for tok in body.split(" "):
        if "=" in tok: a,b=tok.split("=",1); kv[a]=b
    return dict(status=int(kv.get("status",-2)),log=float(kv.get("log",0)),ext=float(kv.get("extlog",0)),note=note.strip()[:90],tool=kv.get("tool"))
def call(tool,code,secs):
    t=time.time(); raw=""
    try:
        if tool=="java": cmd=["java","-Xshare:auto","-XX:-UsePerfData","-XX:+UseSerialGC","-cp",os.path.join(HERE,"jsim"),"Sim",code,str(secs)]
        elif tool=="node": cmd=["node",os.path.join(HERE,"jsim","sim.js"),code,str(secs)]
        elif tool.startswith("ind_") or tool=="ligocki": cmd=[sys.executable,os.path.join(HERE,"ind.py"),code,"%s:%s"%(tool,secs)]
        elif tool=="lgrec": cmd=[BIN,"rec",code,str(secs)]
        else: cmd=[BIN,tool,code,str(secs)]
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=secs+8); raw=p.stdout
    except subprocess.TimeoutExpired: return dict(tool=tool,status=-1,log=0.0,ext=0.0,note="timeout",wall=round(time.time()-t,3)),raw
    line=[l for l in raw.split("\n") if l.startswith("RES ")]
    d=parse_res(line[0]) if line else dict(status=-2,log=0.0,ext=0.0,note="nooutput")
    d["tool"]=tool; d["wall"]=round(time.time()-t,3); return d,raw
def solve(A,b):
    n=len(A);M=[[F(x) for x in r]+[F(y)] for r,y in zip(A,b)]
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]!=0),None)
        if p is None: return None
        M[i],M[p]=M[p],M[i];M[i]=[x/M[i][i] for x in M[i]]
        for r in range(n):
            if r!=i and M[r][i]!=0:
                f=M[r][i];M[r]=[x-f*y for x,y in zip(M[r],M[i])]
    return [M[i][n] for i in range(n)]
def fit_recurrence(s,maxo=4,val=3):
    for off in range(0,6):
        t=s[off:]
        for o in range(1,maxo+1):
            rows=[[t[n-i] for i in range(1,o+1)]+[1] for n in range(o,len(t))];rhs=[t[n] for n in range(o,len(t))]
            if len(rows)<o+1+val: break
            c=solve(rows[:o+1],rhs[:o+1])
            if c and all(sum(ci*x for ci,x in zip(c,rows[j]))==rhs[j] for j in range(len(rows))): return dict(order=o,offset=off,coef=[str(x) for x in c],points=len(t),validation=len(rows)-o-1)
    return None
def fit_poly(s,maxd=4,val=4):
    for off in range(0,8):
        t=s[off:]
        for d in range(1,maxd+1):
            if len(t)<d+1+val: break
            x=t
            for _ in range(d+1): x=[b-a for a,b in zip(x,x[1:])]
            if x and all(v==0 for v in x): return dict(degree=d,offset=off,points=len(t))
    return None
def predict_rec(s,fit,N):
    o=fit["order"];c=[F(x) for x in fit["coef"]];t=[F(v) for v in s[fit["offset"]:]]
    for _ in range(N-len(t)): t.append(sum(c[i-1]*t[-i] for i in range(1,o+1))+c[o])
    return int(t[-1])
def predict_poly(s,fit,N):
    t=s[fit["offset"]:];d=fit["degree"];xs=list(range(len(t)-d-1,len(t)));ys=t[-d-1:];tot=F(0)
    for i,xi in enumerate(xs):
        w=F(ys[i])
        for j,xj in enumerate(xs):
            if j!=i: w*=F(N-xj,xi-xj)
        tot+=w
    return int(tot)
def rec_tools(code,secs):
    d,raw=call('rec',code,secs); res={}
    seqs={}
    for l in raw.split("\n"):
        if l[:2] in("L:","R:"): seqs[l[0]]=[int(x) for x in l[2:].split(",") if x]
    d['rec_counts']={k:len(v) for k,v in seqs.items()}
    rr=[];pp=[]
    for k,v in seqs.items():
        if len(v)<9: continue
        f=fit_recurrence(v)
        if f: rr.append((k,f,math.log10(max(1,predict_rec(v,f,300)))))
        g=fit_poly(v)
        if g: pp.append((k,g,math.log10(max(1,predict_poly(v,g,100000)))))
    # accept only when both edges (if both have enough points) fit
    need=[k for k,v in seqs.items() if len(v)>=9]
    d['rec_fit']=dict(recurrence=[(k,f['order']) for k,f,_ in rr] if len(rr)==len(need) and rr else None,
                      poly=[(k,g['degree']) for k,g,_ in pp] if len(pp)==len(need) and pp else None,
                      rec_pred_log10=max([x for *_,x in rr]) if len(rr)==len(need) and rr else 0,
                      poly_pred_log10=max([x for *_,x in pp]) if len(pp)==len(need) and pp else 0)
    return d

def rec_tool(code,secs):
    d,raw=call('lgrec',code,secs); seqs={}
    for l in raw.split("\n"):
        if l[:2] in("L:","R:"): seqs[l[0]]=[int(x) for x in l[2:].split(",") if x]
    rr=[];pp=[]; need=[k for k,v in seqs.items() if len(v)>=9]
    for k in need:
        v=seqs[k]; f=fit_recurrence(v); g=fit_poly(v)
        if f: rr.append((k,f['order'],math.log10(max(1,predict_rec(v,f,300)))))
        if g: pp.append((k,g['degree'],math.log10(max(1,predict_poly(v,g,100000)))))
    d['rec_fit']=dict(recurrence=[(k,o) for k,o,_ in rr] if need and len(rr)==len(need) else None,poly=[(k,o) for k,o,_ in pp] if need and len(pp)==len(need) else None,
        rec_pred=max([x for *_,x in rr]) if need and len(rr)==len(need) else 0,poly_pred=max([x for *_,x in pp]) if need and len(pp)==len(need) else 0,counts={k:len(v) for k,v in seqs.items()})
    return d
S=0.02
def portfolio(code,total=3.0):
    t0=time.time(); p1={}
    def chk(d): return d['status'] in (1,2) and d['tool'] not in LG
    for t in CTOOLS:
        d,_=call(t,code,S); p1[t]=d
        if chk(d): return finish(code,t0,p1,{},None)
    for t in ("java","node"):
        d,_=call(t,code,S); p1[t]=d
        if chk(d): return finish(code,t0,p1,{},None)
    for t in LG: d,_=call(t,code,0.03); p1[t]=d
    rd=rec_tool(code,0.05); p1['lgrec']=rd
    # python inductive family: ONE process (import once), several short slices
    t=time.time(); items=["%s:%s"%(x,0.05 if x!="ligocki" else 0.08) for x in IND+["ligocki"]]
    try:
        pr=subprocess.run([sys.executable,os.path.join(HERE,"ind.py"),code]+items,capture_output=True,text=True,timeout=6)
        for l in pr.stdout.split("\n"):
            if l.startswith("RES "):
                d=parse_res(l); d['wall']=0; p1[d['tool']]=d
    except subprocess.TimeoutExpired: pass
    for x in IND+["ligocki"]:
        if x in p1 and chk(p1[x]): return finish(code,t0,p1,{},rd)
    cands=sorted([t for t in EXACT if t in p1 and p1[t]['status'] in (0,3,5,8,9)],key=lambda t:-p1[t]['log'])[:2]
    left=max(0.2,total-(time.time()-t0)-0.08); p2={}
    for t in cands:
        d,_=call(t,code,left/len(cands)); p2[t]=d
        if chk(d): break
    return finish(code,t0,p1,p2,rd)
def finish(code,t0,p1,p2,rd):
    allr=list(p1.values())+list(p2.values())
    ex=[d for d in allr if d['tool'] in EXACT and d['status'] in (0,1,3,5,8,9)]
    best=max(ex,key=lambda d:d['log']) if ex else None
    dec=[(d['tool'],d['status'],d['note'][:60],d['log']) for d in allr if d['tool'] in EXACT and d['status'] in (1,2)]
    ext=[d for d in allr if d['tool'] in LG and d.get('ext',0)>0]; be=max(ext,key=lambda d:d['ext']) if ext else None
    return dict(code=code,wall=round(time.time()-t0,2),best_tool=best['tool'] if best else None,best_log=best['log'] if best else 0,best_phase=('p2' if best in p2.values() else 'p1') if best else None,
      decided=dec,ext_tool=be['tool'] if be else None,ext_log=be['ext'] if be else 0,lg_status={d['tool']:(d['status'],d['log'],d.get('ext',0)) for d in allr if d['tool'] in LG},
      rec=rd.get('rec_fit') if rd else None,p1={t:(d['status'],d['log']) for t,d in p1.items() if t!='lgrec'},p2={t:(d['status'],d['log']) for t,d in p2.items()})
def deep(code,secs=3.0):
    R={}
    for t in CTOOLS+["java","node","ligocki"]+IND+LG:
        d,_=call(t,code,secs); R[t]=(d['status'],d['log'],d.get('ext',0),d['note'][:70])
    rd=rec_tool(code,secs); R['lgrec']=(rd['status'],rd['log'],0,json.dumps(rd['rec_fit'])[:160]); return dict(code=code,res=R)
if __name__=="__main__":
    ms=machines(); mode=sys.argv[1]
    if mode=="batch":
        a,b=int(sys.argv[2]),int(sys.argv[3]); fn=os.path.join(OUT,"holdout_main3.jsonl")
        done=set()
        if os.path.exists(fn): done={json.loads(l)['idx'] for l in open(fn)}
        with open(fn,"a") as f:
            for i in range(a,min(b,len(ms))):
                if i in done: continue
                r=portfolio(ms[i]); r['idx']=i; f.write(json.dumps(r)+"\n"); f.flush()
    elif mode=="deep":
        n,seed=int(sys.argv[2]),int(sys.argv[3]); idx=sorted(random.Random(seed).sample(range(len(ms)),n)); fn=os.path.join(OUT,"holdout_deep3.jsonl")
        done=set()
        if os.path.exists(fn): done={json.loads(l)['idx'] for l in open(fn)}
        with open(fn,"a") as f:
            for i in idx:
                if i in done: continue
                r=deep(ms[i]); r['idx']=i; f.write(json.dumps(r)+"\n"); f.flush()


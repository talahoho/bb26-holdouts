#!/usr/bin/env python3
"""run_k.py - decider run of acck over the undecided BB(2,6) list machines (resumable, 2 workers).
 stage 1: 15 (block,phase) configs x 0.2 s, fit off (exact reach, comparable);  stage 2: best two configs x 4 s with fit on.
 output: results/run_k.jsonl (one row per machine)"""
import subprocess, json, sys, os, re
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); ACK=os.path.join(HERE,"..",".cache","acck")
LIST=os.path.join(HERE,"..","list","holdouts_500000_500500.txt"); TSV=os.path.join(HERE,"..","list","ruleset_sweep_2n.tsv")
OUT=os.path.join(HERE,"..","list","accel","run_k.jsonl")
CFG=[(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(8,0),(10,0),(12,0),(16,0),(4,2),(6,3),(8,4),(12,6),(16,8)]
S1=0.2; S2=4.0
def run(code,b,ph,secs,fit):
    r=subprocess.run([ACK,code,str(b),str(ph),str(secs),str(fit)],capture_output=True,text=True,timeout=secs+60).stdout.strip().splitlines()[0]
    d=dict(kv.split("=",1) for kv in r.split()[1:] if "=" in kv); d["status"]=int(d["status"]); d["steps"]=int(d["steps"]); d["why"]=r.split("why=")[-1]; return d
def work(args):
    mid,code=args; rows=[]
    for b,ph in CFG:
        try: d=run(code,b,ph,S1,0)
        except Exception as e: d=dict(status=-1,steps=0,why=str(e))
        d["b"]=b;d["ph"]=ph;rows.append(d)
    dec=[d for d in rows if d["status"] in (1,2,7)]
    ok=sorted([d for d in rows if d["status"]>=0],key=lambda d:-d["steps"])
    cand=dec[:1] if dec else ok[:2]
    finals=[]
    for d in cand:
        f=run(code,d["b"],d["ph"],S2,1); f["b"]=d["b"];f["ph"]=d["ph"]; finals.append(f)
    return dict(id=mid,code=code,slice=[(d["b"],d["ph"],d["status"],d["steps"]) for d in rows],finals=finals)
if __name__=="__main__":
    ids=[int(l.split("\t")[0]) for l in open(TSV).read().splitlines()[1:]]
    lines=open(LIST).read().split()
    done=set()
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    if os.path.exists(OUT):
        for l in open(OUT): done.add(json.loads(l)["id"])
    todo=[(i,lines[i-500000]) for i in ids if i not in done]
    if len(sys.argv)>1: todo=todo[:int(sys.argv[1])]
    with Pool(2) as p, open(OUT,"a") as f:
        for r in p.imap_unordered(work,todo):
            f.write(json.dumps(r)+"\n"); f.flush()

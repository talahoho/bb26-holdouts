#!/usr/bin/env python3
"""analyze_k.py: summary of results/run_k.jsonl -> results/run_k_summary.tsv + printed statistics"""
import json, math, collections, statistics, os
import gzip
def _op(f):
    return gzip.open(f+".gz","rt") if not os.path.exists(f) and os.path.exists(f+".gz") else open(f)
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,"..","list","accel")
rows=[json.loads(l) for l in _op(os.path.join(R,"run_k.jsonl"))]
rows.sort(key=lambda r:r["id"])
def lg(x): return math.log10(x) if x>0 else 0.0
out=[]; st=collections.Counter(); phase_gain=[]; wins=collections.Counter(); base=[]; best_l=[]; ext=[]
for r in rows:
    sl=r["slice"]; b1=[s[3] for s in sl if s[0]==1][0]
    ok=[s for s in sl if s[2]>=0]; best=max(ok,key=lambda s:s[3])
    nph=max([s[3] for s in sl if s[1]==0] or [0]); pph=max([s[3] for s in sl if s[1]!=0] or [0])
    f=max(r["finals"],key=lambda f:(f["status"] in (1,2,7), f["steps"])) if r["finals"] else None
    status=f["status"] if f else -1; steps=f["steps"] if f else 0
    sim=int(f.get("sim",0)) if f else 0; jumped=int(f.get("jumped",0)) if f else 0
    st[status]+=1
    wins[("phase" if best[1] else "aligned0", best[0])]+=1
    phase_gain.append(lg(pph)-lg(nph)); base.append(lg(b1)); best_l.append(lg(best[3]))
    row=[r["id"],status,steps,round(lg(steps),2),f["b"] if f else "",f["ph"] if f else "",int(f.get("jumps",0)) if f else 0,int(f.get("verified",0)) if f else 0,int(f.get("fitdeg",-1)) if f else -1,int(f.get("fitp",0)) if f else 0,round(lg(jumped),2) if jumped else 0,f["why"][:60] if f else ""]
    out.append(row)
hdr="id status steps log10 b ph jumps verified fitdeg fitp log10_jumped why".split()
open(os.path.join(R,"run_k_summary.tsv"),"w").write("\t".join(hdr)+"\n"+"\n".join("\t".join(map(str,x)) for x in out)+"\n")
print("machines",len(rows),"final status",dict(st))
for x in out:
    if x[1] in (1,2,7): print("DECIDED?",x)
print("slice (0.2 s, exact) log10 reach: b=1 median %.2f ; best-of-15 median %.2f ; best gain over b=1 median %.2f"%(statistics.median(base),statistics.median(best_l),statistics.median([a-b for a,b in zip(best_l,base)])))
print("phase configs vs aligned-0 configs: median gain %.2f, machines where a phase config beats every phase-0 config by >0.3: %d, by >1: %d"%(statistics.median(phase_gain),sum(g>0.3 for g in phase_gain),sum(g>1 for g in phase_gain)))
print("winning (class,b):",wins.most_common(12))
fl=[x[3] for x in out]; print("final 4 s reach log10: min %.2f median %.2f max %.2f"%(min(fl),statistics.median(fl),max(fl)))
fits=[x for x in out if x[8]>=0]; print("machines with a verified-fit series:",len(fits),"degrees",collections.Counter(x[8] for x in fits),"periods",collections.Counter(x[9] for x in fits))
jm=[x for x in out if x[6]>0]; print("machines with jumps:",len(jm),"; with >=3 verified jumps:",sum(x[7]>=3 for x in out))
print("top extrapolated reach:",sorted([(x[3],x[0],x[8],x[9],x[6],x[7]) for x in out],reverse=True)[:12])

import json,math,collections,os,statistics
import gzip
def _op(f):
    return gzip.open(f+".gz","rt") if not os.path.exists(f) and os.path.exists(f+".gz") else open(f)
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","list","accel")
def load(n):
    f=os.path.join(R,n+".jsonl"); return {json.loads(l)["id"]:json.loads(l) for l in _op(f)} if os.path.exists(f) or os.path.exists(f+".gz") else {}
r0,r1,r2,r3=[load("k2_r%d"%i) for i in range(4)]
lg=lambda x:math.log10(x) if x>0 else 0
KNOWN={500026,500179,500187,500352,500451}
halts={};summ=[]
for i in sorted(r0):
    best=None;rounds=[]
    for nm,rr in (("r0",r0),("r1",r1),("r2",r2),("r3",r3)):
        if i in rr:
            for x in rr[i]["rows"]:
                rounds.append((nm,x))
                if x["status"] in(1,7): halts.setdefault(i,[]).append((nm,x["status"],x["steps"],x["b"],x["ph"]))
    mx=max(rounds,key=lambda t:t[1]["sim"]); ex=max(rounds,key=lambda t:t[1]["steps"] if t[1]["status"] in(0,) else 0)
    fit=max((x["fitdeg"] for _,x in rounds),default=-1)
    summ.append((i,mx[1]["status"],lg(mx[1]["sim"]),mx[0],mx[1]["b"],mx[1]["ph"],fit,max(x["steps"] for _,x in rounds),max(x["jumps"] for _,x in rounds)))
print("machines",len(r0),"r1",len(r1),"r2",len(r2),"r3",len(r3))
print("NEW halters:")
for i,v in halts.items():
    steps=set(x[2] for x in v); print(" ",i,"steps",sorted(steps),"found in",sorted(set(x[0] for x in v)),"configs",sorted(set((x[3],x[4]) for x in v)))
st=collections.Counter()
for i in r0: 
    w=[x["status"] for rr in (r0,r1,r2,r3) if i in rr for x in rr[i]["rows"]]
    st[tuple(sorted(set(w)))]+=1
print("status sets",dict(st))
ex=[s[2] for s in summ]; print("best exact reach log10: median %.2f q3 %.2f max %.2f; >=1e12 %d >=1e13 %d >=1e14 %d"%(statistics.median(ex),statistics.quantiles(ex,n=4)[2],max(ex),sum(e>=12 for e in ex),sum(e>=13 for e in ex),sum(e>=14 for e in ex)))
print("top reach (no halt):",sorted([(round(s[2],2),s[0],s[4],s[5]) for s in summ if s[0]==0],reverse=True)[:12])
# winners by engine class among r1 (3 configs) : direct vs hashlife
c=collections.Counter()
for i,r in r1.items():
    b=max(r["rows"],key=lambda x:x["sim"]); c["hashlife" if b["b"]<0 else "direct"]+=1
print("r1 winner class (3 s, same time):",dict(c))
c2=collections.Counter(); gap=[]
for i,r in r1.items():
    d=[x["sim"] for x in r["rows"] if x["b"]>0]; h=[x["sim"] for x in r["rows"] if x["b"]<0]
    if d and h: gap.append(lg(max(h))-lg(max(d)))
print("r1 hashlife minus best direct (log10): median %.2f; hashlife ahead on %d of %d, by >1 order on %d"%(statistics.median(gap),sum(g>0 for g in gap),len(gap),sum(g>1 for g in gap)))
g=[]; 
prio=json.load(_op(os.path.join(R,"k2_prio.json")))
print("priority table: regular(excluded from hunt)",sum(1 for v in prio.values() if v[3]),"of",len(prio),"; g>1.0 (compounding):",sum(1 for v in prio.values() if v[1]>1.0),"; g median %.2f"%statistics.median(v[1] for v in prio.values()))
fits=[s for s in summ if s[6]>=0]; print("machines with verified polynomial series:",len(fits),collections.Counter(s[6] for s in fits))
out=open(os.path.join(R,"k2_summary.tsv"),"w");out.write("id\tstatus_best\tlog10_exact_reach\tround\tb\tph\tfitdeg\tmax_steps\tmax_jumps\thalt_steps\n")
for s in summ: out.write("\t".join(map(str,s))+"\t"+(str(sorted(set(x[2] for x in halts[s[0]]))[0]) if s[0] in halts else "")+"\n")
